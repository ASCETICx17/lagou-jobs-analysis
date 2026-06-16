# -*- coding: utf-8 -*-
"""
纯 requests 爬虫方案 — 需要先通过 CDP 获取完整 cookies（含 httpOnly）
================================================================
技术原理：
  1. Chrome DevTools Protocol (CDP) 可读取浏览器所有 cookie，包括 httpOnly
  2. 将完整 cookies 注入 requests.Session
  3. requests 模拟浏览器请求参数（UA + Referer + Origin + Content-Type + Cookie）

使用方法：
  首先启动带调试端口的 Chrome：
    "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222

  然后运行本脚本：
    python crawler/cdp_requests_crawler.py

前置条件：Chrome 中需已登录 lagou.com

理论分析：
  WAF 通过以下机制识别非浏览器请求：
  1. 缺少 httpOnly cookies (JSESSIONID, user_trace_token 等)
  2. TLS 指纹 (ja3)
  3. HTTP/2 帧特征
  4. Header 顺序和完整性

  方案 1（本脚本）+ 方案 4（requests 兼容浏览器 headers）可绕过大部分。
  如果 WAF 依赖 ja3/HTTP2 指纹，则仍需 Selenium 方案。
"""
import csv
import json
import os
import pickle
import random
import sys
import time
import logging
import urllib.request
from datetime import datetime

import requests

# === 配置 ===
CDP_HOST = "http://127.0.0.1:9222"
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

CATEGORIES = {
    "后端开发": ["Java", "Python", "Golang", "C++", "PHP", "Node.js"],
    "前端移动开发": ["前端开发", "Android", "iOS"],
    "测试": ["测试工程师", "自动化测试", "测试开发"],
    "运维技术支持": ["运维工程师", "网络工程师", "DBA"],
    "人工智能": ["算法工程师", "机器学习", "深度学习", "大模型"],
    "数据": ["数据分析师", "数据开发", "爬虫工程师"],
}

CSV_FIELDS = [
    "job_title", "company_name", "salary_raw",
    "city", "education", "experience",
    "category", "sub_category", "job_desc",
    "company_size", "job_tags", "crawl_time",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(BASE_DIR, "crawler", "requests_crawler.log"), encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


def get_all_cookies_via_cdp():
    """
    通过 CDP HTTP API 获取 Chrome 中 lagou.com 的全部 cookies
    包括 httpOnly cookies（这是 document.cookie 拿不到的）
    """
    # 1. 获取打开的标签页列表
    try:
        with urllib.request.urlopen(f"{CDP_HOST}/json", timeout=5) as resp:
            targets = json.loads(resp.read())
    except Exception as e:
        logger.error("无法连接 CDP: %s", e)
        logger.error("请先以调试模式启动 Chrome:")
        logger.error('  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port=9222')
        return None

    # 2. 找到 lagou.com 标签页
    lagou_target = None
    for t in targets:
        url = t.get("url", "")
        if "lagou" in url.lower():
            lagou_target = t
            break

    if not lagou_target:
        logger.warning("未找到打开的 lagou.com 标签页，尝试使用 Activity 接口获取 cookies")
        return get_cookies_via_browser_object()

    # 3. 使用 CDP 协议获取 cookies
    ws_url = lagou_target.get("webSocketDebuggerUrl")
    if not ws_url:
        logger.error("无法获取 WebSocket URL")
        return None

    # CDP 通过 WebSocket 执行命令
    try:
        import websocket
    except ImportError:
        logger.error("需要安装 websocket-client: pip install websocket-client")
        return None

    ws = websocket.create_connection(ws_url, timeout=10)

    def cdp(method, params=None):
        """发送 CDP 命令"""
        msg_id = random.randint(100000, 999999)
        ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
        ws.settimeout(10)
        while True:
            data = json.loads(ws.recv())
            if data.get("id") == msg_id:
                return data.get("result", {})

    # Network.getCookies 返回所有 cookies（包括 httpOnly）
    result = cdp("Network.getCookies")
    ws.close()

    cookies = result.get("cookies", [])
    logger.info("CDP 获取到 %d 条 cookies (含 httpOnly)", len(cookies))

    # 检查关键 cookie
    key_list = ["user_trace_token", "JSESSIONID", "__lg_stoken__",
                 "LGRID", "LGSID", "X_HTTP_TOKEN", "gate_login_token"]
    for k in key_list:
        found = [c for c in cookies if c.get("name") == k]
        if found:
            logger.info("  ✓ %s: %s...", k, found[0]["value"][:30])

    return cookies


def get_cookies_via_browser_object():
    """备用方案：如果 CDP 找不到标签页，提示手动步骤"""
    logger.info("=" * 60)
    logger.info("无法通过 CDP 自动获取 cookies。")
    logger.info("替代方案：在已登录 lagou 的 Chrome Console 中执行:")
    logger.info("")
    logger.info("  copy(JSON.stringify(")
    logger.info("    Array.from(document.cookie.split('; ')).map(c => {")
    logger.info("      let [n,v] = c.split('=');")
    logger.info("      return {name:n, value:v};")
    logger.info("    })")
    logger.info("  ))")
    logger.info("")
    logger.info("然后粘贴到 cookies.json 文件中")
    logger.info("=" * 60)
    return None


def cookies_to_session(cookies_raw, session):
    """将 CDP cookie 列表注入 requests.Session"""
    for c in cookies_raw:
        name = c.get("name", "")
        value = c.get("value", "")
        domain = c.get("domain", ".lagou.com")
        path = c.get("path", "/")
        session.cookies.set(name, value, domain=domain, path=path)


def fetch_position_page(session, keyword, page):
    """调用拉勾 positionAjax API"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://www.lagou.com",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "X-Requested-With": "XMLHttpRequest",
        "X-Anit-Forge-Code": "0",
        "Referer": f"https://www.lagou.com/jobs/list_{keyword}?city=全国",
    }

    params = {
        "first": "true" if page == 1 else "false",
        "pn": str(page),
        "kd": keyword,
    }

    resp = session.post(
        "https://www.lagou.com/jobs/positionAjax.json?needAddtionalResult=false",
        data=params,
        headers=headers,
        timeout=15,
    )

    text = resp.text[:600]
    logger.debug("  Status: %d, Body[%d]", resp.status_code, len(text))

    if "aliyun_waf" in text or "验证" in text:
        return {"success": False, "msg": "WAF拦截 (ja3/HTTP2指纹) → 请使用 Selenium 方案"}
    if not text.startswith("{"):
        return {"success": False, "msg": f"非JSON响应: {text[:80]}"}

    try:
        return json.loads(text)
    except:
        return {"success": False, "msg": "JSON解析失败"}


def extract_jobs(data, category, keyword):
    """提取岗位信息"""
    results = (data.get("content", {}).get("positionResult", {}).get("result", []))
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
            "education": item.get("education", ""),
            "experience": item.get("workYear", ""),
            "category": category,
            "sub_category": keyword,
            "job_desc": "",
            "company_size": item.get("companySize", ""),
            "job_tags": ",".join(item.get("positionLables", [])) if item.get("positionLables") else "",
            "crawl_time": now,
        })
    return jobs


def main():
    logger.info("=" * 60)
    logger.info("requests 爬虫方案 — CDP cookies 注入")
    logger.info("=" * 60)

    # 1. 获取完整 cookies
    cookies = get_all_cookies_via_cdp()
    if not cookies:
        logger.error("无法获取 cookies，退出")
        sys.exit(1)

    # 2. 创建 session 并注入 cookies
    session = requests.Session()
    cookies_to_session(cookies, session)
    logger.info("cookies 已注入 Session，共 %d 条", len(cookies))

    # 3. 开始爬取
    batch = datetime.now().strftime("requests_%Y%m%d_%H%M")
    csv_path = os.path.join(RAW_DIR, f"{batch}.csv")
    total = 0

    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()

        for cat_name, keywords in CATEGORIES.items():
            logger.info("--- %s ---", cat_name)
            for kw in keywords:
                for page in range(1, 4):
                    data = fetch_position_page(session, kw, page)

                    if not data.get("success"):
                        logger.warning("  [%s] P%d: %s", kw, page, data.get("msg"))
                        break

                    jobs = extract_jobs(data, cat_name, kw)
                    if not jobs:
                        break

                    writer.writerows(jobs)
                    f.flush()
                    total += len(jobs)
                    logger.info("  [%s] P%d: +%d | total:%d", kw, page, len(jobs), total)

                    total_count = data.get("content", {}).get("positionResult", {}).get("totalCount", 999)
                    if page * 15 >= total_count:
                        break

                    time.sleep(random.uniform(3, 6))

                time.sleep(random.uniform(1, 3))
            time.sleep(random.uniform(15, 30))

    logger.info("完成！共 %d 条 → %s", total, csv_path)


if __name__ == "__main__":
    main()
