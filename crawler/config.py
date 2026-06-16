# -*- coding: utf-8 -*-
"""
拉勾网爬虫 - 全局配置
包含: 分类配置、API配置、延迟策略、UA轮换池
"""
import os

# ============ 分类配置 ============
# 按大类组织，每个子分类有 kd (搜索关键词) 和 label (中文名)
CATEGORIES = {
    "后端开发": [
        {"kd": "Java", "label": "Java开发"},
        {"kd": "C++", "label": "C/C++开发"},
        {"kd": "PHP", "label": "PHP开发"},
        {"kd": "Python", "label": "Python开发"},
        {"kd": "C#.NET", "label": "C#.NET开发"},
        {"kd": "Golang", "label": "Golang开发"},
        {"kd": "Node.js", "label": "Node.js开发"},
        {"kd": "全栈工程师", "label": "全栈工程师"},
        {"kd": "区块链", "label": "区块链工程师"},
        {"kd": "GIS", "label": "GIS工程师"},
        {"kd": "高性能计算", "label": "高性能计算工程师"},
        {"kd": "软件项目经理", "label": "软件项目经理"},
    ],
    "前端移动开发": [
        {"kd": "前端开发", "label": "前端开发工程师"},
        {"kd": "Android", "label": "Android开发"},
        {"kd": "iOS", "label": "iOS开发"},
        {"kd": "U3D", "label": "U3D开发"},
        {"kd": "UE4", "label": "UE4开发"},
        {"kd": "Cocos", "label": "Cocos开发"},
        {"kd": "JavaScript", "label": "JavaScript开发"},
        {"kd": "鸿蒙", "label": "鸿蒙开发工程师"},
    ],
    "测试": [
        {"kd": "测试工程师", "label": "测试工程师"},
        {"kd": "自动化测试", "label": "自动化测试"},
        {"kd": "测试开发", "label": "测试开发"},
        {"kd": "功能测试", "label": "功能测试"},
        {"kd": "性能测试", "label": "性能测试"},
        {"kd": "游戏测试", "label": "游戏测试"},
        {"kd": "渗透测试", "label": "渗透测试"},
        {"kd": "硬件测试", "label": "硬件测试"},
        {"kd": "软件测试", "label": "软件测试"},
        {"kd": "测试经理", "label": "测试经理"},
    ],
    "运维技术支持": [
        {"kd": "运维工程师", "label": "运维工程师"},
        {"kd": "IT技术支持", "label": "IT技术支持"},
        {"kd": "网络工程师", "label": "网络工程师"},
        {"kd": "网络安全", "label": "网络安全"},
        {"kd": "系统工程师", "label": "系统工程师"},
        {"kd": "运维开发", "label": "运维开发工程师"},
        {"kd": "DBA", "label": "DBA"},
        {"kd": "系统管理员", "label": "系统管理员"},
        {"kd": "技术文档工程师", "label": "技术文档工程师"},
    ],
    "人工智能": [
        {"kd": "算法工程师", "label": "算法工程师"},
        {"kd": "机器学习", "label": "机器学习"},
        {"kd": "深度学习", "label": "深度学习"},
        {"kd": "自然语言处理", "label": "自然语言处理"},
        {"kd": "图像算法", "label": "图像算法"},
        {"kd": "数据挖掘", "label": "数据挖掘"},
        {"kd": "推荐算法", "label": "推荐算法"},
        {"kd": "搜索算法", "label": "搜索算法"},
        {"kd": "大模型", "label": "大模型算法"},
        {"kd": "自动驾驶", "label": "自动驾驶系统工程师"},
        {"kd": "语音算法", "label": "语音算法"},
        {"kd": "风控算法", "label": "风控算法"},
        {"kd": "SLAM", "label": "SLAM算法"},
        {"kd": "数据标注", "label": "数据标注/AI训练师"},
    ],
    "数据": [
        {"kd": "数据分析师", "label": "数据分析师"},
        {"kd": "数据开发", "label": "数据开发"},
        {"kd": "数据仓库", "label": "数据仓库"},
        {"kd": "ETL", "label": "ETL工程师"},
        {"kd": "数据架构师", "label": "数据架构师"},
        {"kd": "爬虫工程师", "label": "爬虫工程师"},
        {"kd": "数据采集", "label": "数据采集"},
        {"kd": "数据治理", "label": "数据治理"},
    ],
    "技术项目管理": [
        {"kd": "项目经理", "label": "项目经理/主管"},
        {"kd": "实施工程师", "label": "实施工程师"},
        {"kd": "实施顾问", "label": "实施顾问"},
        {"kd": "需求分析", "label": "需求分析工程师"},
        {"kd": "项目专员", "label": "项目专员/助理"},
    ],
    "高端技术职位": [
        {"kd": "技术经理", "label": "技术经理"},
        {"kd": "架构师", "label": "架构师"},
        {"kd": "技术总监", "label": "技术总监"},
        {"kd": "CTO", "label": "CTO/CIO"},
        {"kd": "技术合伙人", "label": "技术合伙人"},
    ],
}

# ============ 请求配置 ============
API_URL = "https://www.lagou.com/jobs/positionAjax.json?needAddtionalResult=false"

# 每个分类最多爬取页数 (每页约 15 条)
MAX_PAGES_PER_CATEGORY = 10  # 即 150 条/分类

# 请求间隔 (秒) - 随机范围
MIN_DELAY = 5
MAX_DELAY = 15

# 每个大分类爬完后暂停 (秒) - 随机范围
BATCH_PAUSE_MIN = 60
BATCH_PAUSE_MAX = 180

# 遇到反爬 (403/429) 时的等待时间 (秒)
BLOCK_WAIT = 300  # 5 分钟

# 最大重试次数
MAX_RETRIES = 3

# ============ User-Agent 轮换池 ============
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
]

# ============ 文件路径 ============
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DATA_CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
COOKIES_FILE = os.path.join(BASE_DIR, "crawler", "cookies.pkl")
