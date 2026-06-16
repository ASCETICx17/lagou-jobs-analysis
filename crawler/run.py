# -*- coding: utf-8 -*-
"""
爬虫启动入口
支持: python run.py --batch N    (分批爬取)
      python run.py --cate "人工智能"  (指定分类)
      python run.py                (爬取全部)
"""
import os
import sys
import argparse
import logging
import requests
from datetime import datetime

# 确保能找到 crawler 模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.config import CATEGORIES, DATA_RAW_DIR
from crawler.login_manager import LoginManager
from crawler.lagou_crawler import LagouCrawler

# 配置日志: 同时输出到文件和控制台
LOG_FILE = os.path.join(os.path.dirname(__file__), 'crawler.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


def get_batch_categories(batch_num: int) -> dict:
    """
    将分类分组，方便分天爬取。
    batch 1: 后端 + 前端
    batch 2: 测试 + 运维 + AI
    batch 3: 数据 + 项目管理 + 高端
    """
    cat_items = list(CATEGORIES.items())
    batches = {
        1: cat_items[0:2],   # 后端开发 + 前端移动开发 (~20 子类)
        2: cat_items[2:5],   # 测试 + 运维 + 人工智能 (~33 子类)
        3: cat_items[5:],    # 数据 + 项目管理 + 高端 (~21 子类)
    }
    return dict(batches.get(batch_num, []))


def main():
    parser = argparse.ArgumentParser(description="拉勾网招聘数据爬虫")
    parser.add_argument(
        "--batch", type=int, choices=[1, 2, 3],
        help="分批编号 (1/2/3), 分 3 天爬完"
    )
    parser.add_argument(
        "--cate", type=str,
        help="指定分类名称 (逗号分隔), 如: 人工智能,数据"
    )
    parser.add_argument(
        "--pages", type=int, default=10,
        help="每个子分类最大爬取页数 (默认10)"
    )
    args = parser.parse_args()

    # 1. 确保输出目录存在
    os.makedirs(DATA_RAW_DIR, exist_ok=True)

    # 2. 创建 session 并加载 cookies
    session = requests.Session()
    login_mgr = LoginManager()

    if not login_mgr.load_cookies_to_session(session):
        logger.error("=" * 60)
        logger.error("Cookies 无效或不存在！")
        logger.error("请先在浏览器中登录 www.lagou.com")
        logger.error("然后运行: python crawler/login_manager.py")
        logger.error("根据提示交互式输入 cookies")
        logger.error("=" * 60)
        sys.exit(1)

    # 3. 确定本次要爬的分类
    if args.cate:
        requested = set(args.cate.split(","))
        target_categories = {
            k: v for k, v in CATEGORIES.items()
            if k in requested
        }
        if not target_categories:
            logger.error(
                "未找到指定分类: %s\n可用分类: %s",
                args.cate, ", ".join(CATEGORIES.keys())
            )
            sys.exit(1)
    elif args.batch:
        target_categories = get_batch_categories(args.batch)
        if not target_categories:
            logger.error("无效的批次: %d", args.batch)
            sys.exit(1)
    else:
        target_categories = CATEGORIES

    # 应用自定义页数
    import crawler.config as cfg
    cfg.MAX_PAGES_PER_CATEGORY = args.pages

    # 4. 创建爬虫实例
    crawler = LagouCrawler(session)

    # 5. 开始爬取
    batch_name = datetime.now().strftime("batch_%Y%m%d_%H%M")
    total_sub_cats = sum(len(v) for v in target_categories.values())

    logger.info("=" * 60)
    logger.info("拉勾网招聘数据爬虫 - 启动")
    logger.info("  批次名称: %s", batch_name)
    logger.info("  目标大类: %s", "、".join(target_categories.keys()))
    logger.info("  子分类数: %d", total_sub_cats)
    logger.info("  每分类页数: %d", cfg.MAX_PAGES_PER_CATEGORY)
    logger.info("  输出目录: %s", DATA_RAW_DIR)
    logger.info("=" * 60)

    try:
        for cat_name, sub_cats in target_categories.items():
            crawler.crawl_category(
                cat_name, sub_cats,
                DATA_RAW_DIR, batch_name
            )
    except KeyboardInterrupt:
        logger.info("[STOP] 用户中断，已爬取数据已保存到磁盘")
    except Exception as e:
        logger.error("[FATAL] 爬取异常: %s", e, exc_info=True)

    # 6. 输出统计
    logger.info("=" * 60)
    logger.info("爬取结束!")
    logger.info("  成功获取: %d 条", crawler.crawled_count)
    logger.info("  失败请求: %d 次", crawler.failed_count)
    logger.info("  数据目录: %s", DATA_RAW_DIR)
    logger.info("  日志文件: %s", LOG_FILE)
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
