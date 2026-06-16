# -*- coding: utf-8 -*-
"""
拉勾网 Python 爬虫 — 最终方案：Selenium 真浏览器 + JS 注入
============================================================
技术路线：
  1. 学习 LagouSpider (github.com/nnngu/LagouSpider) 的 API 调用思路
  2. 发现纯 requests 方案因 Cloudflare WAF 已失效
  3. 验证 JS Console 同源 fetch 可绕过 WAF（浏览器自动带完整 cookie + token）
  4. 借助 Chrome CDP 协议导出完整 cookies（含 httpOnly）
  5. 最终方案：Selenium 控制真浏览器 → execute_script 调用 API → 数据收集

核心优势：
  - 真浏览器指纹 + 完整 cookies → 绕过 WAF
  - 从浏览器内部执行 fetch → 同源无 CORS
  - Python 全流程控制，可调度、可断点续爬

依赖安装: pip install selenium
ChromeDriver: 系统 Chrome 自动匹配 (Selenium 4.6+ 自带 Selenium Manager)
"""
import csv
import json
import os
import random
import time
import logging
from datetime import datetime
from urllib.parse import quote

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# === 配置 ===
MAX_PAGES_PER_KW = 3          # 每个关键词 3 页 (共45条)
PAGE_DELAY_MIN = 2.5          # 页间最小延迟
PAGE_DELAY_MAX = 5.0          # 页间最大延迟
CATEGORY_PAUSE = 20           # 大类完成后的暂停

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

CATEGORIES = {
    "后端开发": ["Java", "Python", "Golang", "C++", "PHP", "Node.js", "全栈工程师", "C#", "区块链"],
    "前端移动开发": ["前端开发", "Android", "iOS", "JavaScript", "鸿蒙", "U3D"],
    "测试": ["测试工程师", "自动化测试", "测试开发", "软件测试", "性能测试", "功能测试"],
    "运维技术支持": ["运维工程师", "网络工程师", "网络安全", "DBA", "运维开发", "系统工程师"],
    "人工智能": ["算法工程师", "机器学习", "深度学习", "自然语言处理", "图像算法", "数据挖掘", "推荐算法", "大模型", "自动驾驶", "语音算法"],
    "数据": ["数据分析师", "数据开发", "ETL", "爬虫工程师", "数据仓库", "数据架构师"],
    "技术项目管理": ["项目经理", "实施工程师", "需求分析", "项目专员"],
    "高端技术职位": ["技术经理", "架构师", "技术总监", "CTO", "技术合伙人"],
}

CSV_FIELDS = [
    "job_title", "company_name", "salary_raw",
    "city", "district", "education", "experience",
    "category", "sub_category", "job_desc",
    "company_size", "job_tags", "crawl_time",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(BASE_DIR, "crawler", "python_crawler.log"), encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class LagouPythonCrawler:
    """
    拉勾网 Python 爬虫 — Selenium 真浏览器方案

    工作原理：
      driver.execute_script() 在浏览器内执行 JavaScript fetch，
      浏览器自动携带完整的 cookies 和 WAF token。
      这与手动在 Console 运行的机制完全一致。
    """

    def __init__(self):
        self.driver = None
        self.total = 0

    def start_browser(self, headless=False):
        """启动 Chrome 浏览器"""
        logger.info("启动 Chrome 浏览器...")

        options = Options()

        # 使用已有 Chrome 用户数据 —— 包含你的登录态
        # 这样不需要重新登录，WAF token 也被保留
        user_data = os.path.join(
            os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
            "Google", "Chrome", "User Data"
        )
        if os.path.exists(user_data):
            options.add_argument(f"--user-data-dir={user_data}")
            options.add_argument("--profile-directory=Default")
            logger.info("  使用已有 Chrome Profile: %s", user_data)
        else:
            logger.warning("  未找到 Chrome Profile，将需要手动登录")

        # 反检测配置
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        # 禁用图片加载加速
        prefs = {"profile.managed_default_content_settings.images": 2}
        options.add_experimental_option("prefs", prefs)

        if headless:
            # 注意：headless + WAF 可能触发反爬，建议 headless=False
            options.add_argument("--headless=new")

        # Selenium 4.6+ 自动管理 ChromeDriver
        self.driver = webdriver.Chrome(options=options)
        self.driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        logger.info("  浏览器启动成功")

    def ensure_logged_in(self):
        """
        确保已登录拉勾。
        如果 Profile 中有登录态则直接可用，否则等待手动登录。
        """
        self.driver.get("https://www.lagou.com/")
        time.sleep(3)

        # 检查是否跳转到登录页
        current_url = self.driver.current_url
        if "login" in current_url or "passport" in current_url:
            logger.warning("未检测到登录态！请在打开的浏览器中手动登录 lagou.com")
            logger.warning("登录完成后按 Enter 继续...")
            input()
        else:
            logger.info("  ✅ 拉勾网登录态有效")

    def fetch_via_js(self, keyword: str, page: int) -> dict:
        """
        在浏览器内执行 JS fetch → 调用拉勾 API。
        浏览器自动携带完整 cookies + WAF token。
        """
        first_flag = "true" if page == 1 else "false"

        js_code = f"""
        return (async () => {{
            let fd = new URLSearchParams();
            fd.append('first', '{first_flag}');
            fd.append('pn', '{page}');
            fd.append('kd', '{keyword}');
            try {{
                let r = await fetch('/jobs/positionAjax.json?needAddtionalResult=false', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                        'X-Requested-With': 'XMLHttpRequest',
                    }},
                    body: fd.toString(),
                }});
                return await r.text();
            }} catch(e) {{
                return JSON.stringify({{error: e.message}});
            }}
        }})();
        """

        # 第一步：导航到拉勾首页，确保 Referer 合法
        self.driver.get("https://www.lagou.com/")
        time.sleep(1)

        # 第二步：执行 fetch
        result = self.driver.execute_script(js_code)
        time.sleep(0.5)  # 等异步完成

        if result is None:
            return {"success": False, "msg": "JS执行返回None"}

        # 解析返回
        if isinstance(result, str):
            try:
                return json.loads(result)
            except json.JSONDecodeError:
                if "aliyun_waf" in result or "verify" in result.lower():
                    return {"success": False, "msg": "WAF拦截"}
                return {"success": False, "msg": f"JSON解析失败: {result[:100]}"}

        return result

    def extract_jobs(self, data: dict, category: str, keyword: str) -> list:
        """从 API 响应提取岗位信息"""
        results = (
            data.get("content", {})
            .get("positionResult", {})
            .get("result", [])
        )
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        jobs = []
        for item in results:
            if not isinstance(item, dict):
                continue
            jobs.append({
                "job_title": item.get("positionName", ""),
                "company_name": item.get("companyFullName", ""),
                "salary_raw": item.get("salary", ""),
                "city": item.get("city", ""),
                "district": item.get("district", ""),
                "education": item.get("education", ""),
                "experience": item.get("workYear", ""),
                "category": category,
                "sub_category": keyword,
                "job_desc": "",
                "company_size": item.get("companySize", ""),
                "job_tags": ",".join(item.get("positionLables", []))
                if item.get("positionLables") else "",
                "crawl_time": now,
            })
        return jobs

    def scrape_category(self, cat_name: str, keywords: list, csv_writer):
        """爬取一个大分类"""
        logger.info("=" * 50)
        logger.info("分类: %s (%d 个关键词)", cat_name, len(keywords))
        logger.info("=" * 50)

        for kw in keywords:
            sub_total = 0
            for page in range(1, MAX_PAGES_PER_KW + 1):
                try:
                    data = self.fetch_via_js(kw, page)
                except Exception as e:
                    logger.error("  [%s] P%d: 请求异常 %s", kw, page, e)
                    break

                if not data.get("success"):
                    msg = data.get("msg", "未知错误")
                    logger.warning("  [%s] P%d: %s", kw, page, msg)
                    if "频繁" in str(msg):
                        logger.info("  触发频率限制，等待60秒...")
                        time.sleep(60)
                        continue
                    break  # 其他错误（WAF/登录过期等）就跳过

                results = data.get("content", {}).get("positionResult", {}).get("result", [])
                if not results:
                    logger.info("  [%s] P%d: 无数据 (可能已到末页)", kw, page)
                    break

                jobs = self.extract_jobs(data, cat_name, kw)
                csv_writer.writerows(jobs)

                count = len(jobs)
                sub_total += count
                self.total += count

                total_count = data.get("content", {}).get("positionResult", {}).get("totalCount", 999)
                logger.info(
                    "  [%s] P%d: +%d 条 | 子类:%d | 全局:%d",
                    kw, page, count, sub_total, self.total
                )

                if page * len(results) >= total_count:
                    break  # 已爬完全部

                # 页间延迟
                delay = random.uniform(PAGE_DELAY_MIN, PAGE_DELAY_MAX)
                time.sleep(delay)

            # 关键词间延迟
            if keywords.index(kw) < len(keywords) - 1:
                time.sleep(random.uniform(1, 3))

        logger.info("  分类 %s 完成，暂停 %d 秒...", cat_name, CATEGORY_PAUSE)
        time.sleep(CATEGORY_PAUSE)

    def run(self):
        """主流程"""
        batch_name = datetime.now().strftime("python_batch_%Y%m%d_%H%M")
        csv_path = os.path.join(RAW_DIR, f"{batch_name}.csv")

        total_kw = sum(len(v) for v in CATEGORIES.values())
        logger.info("=" * 60)
        logger.info("拉勾网 Python 爬虫启动")
        logger.info("  批次: %s", batch_name)
        logger.info("  分类: %d 大类, %d 关键词", len(CATEGORIES), total_kw)
        logger.info("  输出: %s", csv_path)
        logger.info("=" * 60)

        self.start_browser(headless=False)

        try:
            self.ensure_logged_in()

            with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
                writer.writeheader()

                for cat_name, keywords in CATEGORIES.items():
                    try:
                        self.scrape_category(cat_name, keywords, writer)
                        f.flush()
                    except KeyboardInterrupt:
                        logger.info("用户中断")
                        break
                    except Exception as e:
                        logger.error("分类 %s 异常: %s", cat_name, e, exc_info=True)
                        continue

        finally:
            self.driver.quit()

        logger.info("=" * 60)
        logger.info("爬取完成！共 %d 条", self.total)
        logger.info("数据: %s", csv_path)
        logger.info("=" * 60)


if __name__ == "__main__":
    crawler = LagouPythonCrawler()
    crawler.run()
