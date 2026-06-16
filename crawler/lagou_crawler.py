# -*- coding: utf-8 -*-
"""
拉勾网核心爬虫
基于 requests.Session + AJAX POST API (positionAjax.json)
"""
import json
import random
import time
import csv
import os
import re
import logging
from datetime import datetime
from typing import Optional
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import (
    API_URL, USER_AGENTS,
    MIN_DELAY, MAX_DELAY, BATCH_PAUSE_MIN, BATCH_PAUSE_MAX,
    MAX_PAGES_PER_CATEGORY, MAX_RETRIES, BLOCK_WAIT,
)

logger = logging.getLogger(__name__)

# CSV 字段定义
CSV_FIELDNAMES = [
    "job_title", "company_name", "salary_raw",
    "salary_min", "salary_max", "salary_unit",
    "city", "district", "education", "experience",
    "category", "sub_category", "job_desc",
    "company_size", "job_tags", "crawl_time",
]


class LagouCrawler:
    """拉勾网职位爬虫"""

    def __init__(self, session: requests.Session):
        self.session = session
        self._setup_session()
        self.crawled_count = 0
        self.failed_count = 0

    def _setup_session(self):
        """配置 session 的重试策略与连接池"""
        retry_strategy = Retry(
            total=MAX_RETRIES,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"],
        )
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=10,
            pool_maxsize=10
        )
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _random_delay(self, min_s=None, max_s=None):
        """随机延迟并记录"""
        if min_s is None:
            min_s = MIN_DELAY
        if max_s is None:
            max_s = MAX_DELAY
        delay = random.uniform(min_s, max_s)
        logger.debug("等待 %.1f 秒...", delay)
        time.sleep(delay)

    def _random_ua(self) -> str:
        return random.choice(USER_AGENTS)

    def _build_referer(self, keyword: str, city: str = "全国") -> str:
        """动态构建 Referer URL"""
        return f"https://www.lagou.com/jobs/list_{quote(keyword)}?city={quote(city)}"

    def fetch_position_page(
        self,
        keyword: str,
        page_no: int,
        city: str = "全国",
        first: bool = False,
    ) -> Optional[dict]:
        """
        调用 positionAjax.json 获取一页数据。

        POST 参数:
          - first: "true" | "false"
          - pn: 页码 (从 1 开始)
          - kd: 搜索关键词

        返回 JSON 解析后的 dict，失败返回 None。
        """
        params = {
            "first": "true" if first or page_no == 1 else "false",
            "pn": str(page_no),
            "kd": keyword,
        }

        referer = self._build_referer(keyword, city)

        headers = {
            "User-Agent": self._random_ua(),
            "Referer": referer,
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Origin": "https://www.lagou.com",
            "X-Requested-With": "XMLHttpRequest",
            "X-Anit-Forge-Code": "0",
            "Connection": "keep-alive",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
        }

        try:
            resp = self.session.post(
                API_URL,
                data=params,
                headers=headers,
                timeout=30,
            )

            if resp.status_code in (403, 429):
                logger.warning(
                    "[!] 触发反爬 (status=%d), 关键词=%s, 页码=%d, 等待 %d 秒",
                    resp.status_code, keyword, page_no, BLOCK_WAIT
                )
                time.sleep(BLOCK_WAIT)
                return None

            if resp.status_code != 200:
                logger.error(
                    "[X] 请求失败 status=%d, keyword=%s, pn=%d",
                    resp.status_code, keyword, page_no
                )
                return None

            data = resp.json()

            # 检查业务层错误
            if not data.get("success"):
                msg = data.get("msg", "未知错误")
                logger.warning(
                    "[!] API 返回失败: %s (keyword=%s, pn=%d)", msg, keyword, page_no
                )
                if "登录" in msg or "login" in msg.lower():
                    logger.error("[X] 需要重新登录！")
                    return None
                if "操作太频繁" in msg:
                    logger.warning("[!] 操作过频，等待 %d 秒", BLOCK_WAIT)
                    time.sleep(BLOCK_WAIT)
                return None

            return data

        except requests.exceptions.Timeout:
            logger.error("[X] 请求超时: keyword=%s, pn=%d", keyword, page_no)
            return None
        except requests.exceptions.RequestException as e:
            logger.error("[X] 请求异常: %s (keyword=%s, pn=%d)", e, keyword, page_no)
            return None
        except json.JSONDecodeError as e:
            logger.error("[X] JSON 解析失败: %s", e)
            return None

    def extract_jobs(self, api_response: dict, category: str, sub_category: str) -> list:
        """
        从 API 响应中提取职位信息列表。

        API 返回结构:
        {
          "success": true,
          "content": {
            "positionResult": {
              "result": [ ... 15条 ... ],
              "totalCount": 1234
            }
          }
        }
        """
        crawl_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        results = (
            api_response.get("content", {})
            .get("positionResult", {})
            .get("result", [])
        )

        if not results:
            return []

        jobs = []
        for item in results:
            if not isinstance(item, dict):
                continue

            job = {
                "job_title": item.get("positionName", ""),
                "company_name": item.get("companyFullName", ""),
                "salary_raw": item.get("salary", ""),
                "salary_min": "",
                "salary_max": "",
                "salary_unit": "",
                "city": item.get("city", ""),
                "district": item.get("district", ""),
                "education": item.get("education", ""),
                "experience": item.get("workYear", ""),
                "category": category,
                "sub_category": sub_category,
                "job_desc": self._clean_html(item.get("positionDetail", "")),
                "company_size": item.get("companySize", ""),
                "job_tags": ",".join(item.get("positionLables", [])) if item.get(
                    "positionLables") else "",
                "crawl_time": crawl_time,
            }
            jobs.append(job)
        return jobs

    @staticmethod
    def _clean_html(html_str: str) -> str:
        """去除 HTML 标签，保留纯文本"""
        if not html_str:
            return ""
        text = re.sub(r'<[^>]+>', '', html_str)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def crawl_category(
        self,
        category_name: str,
        sub_cats: list,
        output_dir: str,
        batch_name: str,
    ):
        """
        爬取一个大分类下的所有子分类。

        sub_cats: [{"kd": "Java", "label": "Java开发"}, ...]
        """
        logger.info("=" * 60)
        logger.info("开始爬取分类: %s (%d 个子分类)", category_name, len(sub_cats))
        logger.info("=" * 60)

        csv_path = os.path.join(output_dir, f"{batch_name}_{category_name}.csv")

        with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()

            for sub_cat in sub_cats:
                keyword = sub_cat["kd"]
                label = sub_cat["label"]
                logger.info("--- 子分类: %s (关键词: %s)", label, keyword)
                sub_total = 0
                empty_page_count = 0  # 连续空页计数

                for page in range(1, MAX_PAGES_PER_CATEGORY + 1):
                    is_first = (page == 1)
                    api_resp = self.fetch_position_page(
                        keyword=keyword,
                        page_no=page,
                        first=is_first,
                    )

                    if api_resp is None:
                        # 请求失败
                        self.failed_count += 1
                        break

                    # 检查是否有有效数据
                    results = (
                        api_resp.get("content", {})
                        .get("positionResult", {})
                        .get("result", [])
                    )

                    if not results:
                        empty_page_count += 1
                        if empty_page_count >= 2:
                            logger.info(
                                "子分类 %s 连续 %d 页无数据，结束该分类爬取",
                                label, empty_page_count
                            )
                            break
                        # 空页也继续尝试下一页
                        logger.debug("子分类 %s 第 %d 页无数据", label, page)
                        self._random_delay()
                        continue

                    empty_page_count = 0  # 重置空页计数

                    jobs = self.extract_jobs(api_resp, category_name, label)
                    writer.writerows(jobs)
                    f.flush()  # 确保数据不丢失

                    sub_total += len(jobs)
                    self.crawled_count += len(jobs)
                    logger.info(
                        "  -> %s 第%d页: +%d 条, 子类累计 %d, 全局累计 %d",
                        label, page, len(jobs), sub_total, self.crawled_count
                    )

                    # 检查是否已经是最后一页
                    total_count = (
                        api_resp.get("content", {})
                        .get("positionResult", {})
                        .get("totalCount", MAX_PAGES_PER_CATEGORY * 15 + 1)
                    )
                    if page * 15 >= total_count:
                        logger.info("子分类 %s 已爬完所有 %d 页", label, page)
                        break

                    # 每页爬完后随机延迟
                    self._random_delay()

                logger.info("[OK] 子分类 %s 完成: 共 %d 条", label, sub_total)

                # 子分类间短暂延迟
                if sub_cats.index(sub_cat) < len(sub_cats) - 1:
                    self._random_delay(3, 8)

        logger.info("[SAVED] 分类 %s -> %s", category_name, csv_path)

        # 每个大分类完成后长暂停
        pause = random.uniform(BATCH_PAUSE_MIN, BATCH_PAUSE_MAX)
        logger.info("[PAUSE] 分类 %s 完成，暂停 %.0f 秒...", category_name, pause)
        time.sleep(pause)
