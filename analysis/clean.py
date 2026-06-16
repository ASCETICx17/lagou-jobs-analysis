# -*- coding: utf-8 -*-
"""
数据清洗模块
输入: data/raw/*.csv
输出: data/cleaned/all_jobs.csv + data/cleaned/knowledge_base.csv
"""
import os
import re
import glob
import sys
import pandas as pd
import numpy as np

# 确保路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")


def load_all_raw():
    """加载所有 raw CSV 文件并合并"""
    csv_files = glob.glob(os.path.join(RAW_DIR, "*.csv"))
    if not csv_files:
        print("[ERROR] 没有找到 raw CSV 文件! 目录: %s" % RAW_DIR)
        sys.exit(1)

    print("找到 %d 个 raw CSV 文件:" % len(csv_files))
    dfs = []
    for f in csv_files:
        print("  - %s" % os.path.basename(f))
        try:
            df = pd.read_csv(f, encoding='utf-8-sig')
            # 过滤掉空行
            df = df.dropna(subset=['job_title'])
            dfs.append(df)
        except Exception as e:
            print("  [WARN] 读取失败: %s" % e)

    merged = pd.concat(dfs, ignore_index=True)
    print("\n合并后总记录数: %d" % len(merged))
    return merged


def parse_salary(salary_raw):
    """
    薪资解析，返回 (salary_min, salary_max, salary_unit)。

    支持格式:
    - "15k-25k" → (15000, 25000, "月")
    - "15K-25K" → (15000, 25000, "月")
    - "15-25k" → (15000, 25000, "月")
    - "25k以上" → (25000, NaN, "月")
    - "3k-5k·13薪" → (3000, 5000, "月")
    - "15000-25000元/月" → (15000, 25000, "月")
    - "200-300元/天" → (4400, 6600, "月")  # 按22天折算
    - "面议" / "" / NaN → (NaN, NaN, None)
    """
    if pd.isna(salary_raw) or str(salary_raw).strip() == '':
        return np.nan, np.nan, None

    s = str(salary_raw).strip().replace(' ', '').replace('·', '')

    # 面议
    if '面议' in s:
        return np.nan, np.nan, None

    # 日薪模式: "200-300元/天"
    day_match = re.match(r'(\d+)-(\d+)元?/天', s)
    if day_match:
        return int(day_match.group(1)) * 22, int(day_match.group(2)) * 22, '月'

    # 日薪单值: "300元/天"
    day_single = re.match(r'(\d+)元?/天', s)
    if day_single:
        v = int(day_single.group(1)) * 22
        return v, v, '月'

    # K 模式: "15k-25k", "15K-25K", "15-25k", "15-25K"
    k_match = re.match(r'(\d+\.?\d*)[kK]?\s*-\s*(\d+\.?\d*)[kK]', s)
    if k_match:
        vmin = float(k_match.group(1))
        vmax = float(k_match.group(2))
        # 如果数字较小(如 15)且原始字符串中有 k/K，或 vmin < 100，说明单位是 K
        if vmin < 100 and vmax < 1000:
            return int(vmin * 1000), int(vmax * 1000), '月'
        elif 'k' in s.lower():
            return int(vmin * 1000), int(vmax * 1000), '月'
        else:
            return int(vmin), int(vmax), '月'

    # "25k以上" / "25K以上"
    above_match = re.match(r'(\d+\.?\d*)[kK]以上', s)
    if above_match:
        return int(float(above_match.group(1)) * 1000), np.nan, '月'

    # "15000-25000元/月" 或 "15000-25000"
    raw_match = re.match(r'(\d+)-(\d+)元?', s)
    if raw_match:
        vmin = int(raw_match.group(1))
        vmax = int(raw_match.group(2))
        if vmin < 100 and vmax < 1000:
            return int(vmin * 1000), int(vmax * 1000), '月'
        return vmin, vmax, '月'

    # "15000元/月" 单值
    single_match = re.match(r'(\d+)元?', s)
    if single_match:
        v = int(single_match.group(1))
        if v < 100:
            return int(v * 1000), int(v * 1000), '月'
        return v, v, '月'

    return np.nan, np.nan, None


def normalize_city(city_str):
    """城市标准化: 去'市'后缀, 处理简写"""
    if pd.isna(city_str):
        return city_str
    s = str(city_str).strip()
    # 去除末尾"市"
    s = re.sub(r'市$', '', s)
    # 常见简写映射
    mapping = {
        'bj': '北京', 'sh': '上海', 'gz': '广州', 'sz': '深圳',
        'hz': '杭州', 'cd': '成都', 'nj': '南京', 'wh': '武汉',
        'xa': '西安', 'tj': '天津', 'cq': '重庆',
    }
    return mapping.get(s.lower(), s)


def normalize_education(edu_str):
    """学历标准化"""
    if pd.isna(edu_str) or str(edu_str).strip() == '':
        return '不限'
    s = str(edu_str).strip()
    mapping = {
        '大专': '大专', '本科': '本科', '硕士': '硕士',
        '博士': '博士', '不限': '不限', '学历不限': '不限',
    }
    for k, v in mapping.items():
        if k in s:
            return v
    return s


def normalize_experience(exp_str):
    """经验标准化"""
    if pd.isna(exp_str) or str(exp_str).strip() == '':
        return '不限'
    s = str(exp_str).strip()
    mapping = {
        '应届毕业生': '应届生', '1年以下': '1年以下',
        '1-3年': '1-3年', '3-5年': '3-5年',
        '5-10年': '5-10年', '10年以上': '10年以上',
        '不限': '不限', '经验不限': '不限',
    }
    for k, v in mapping.items():
        if k in s:
            return v
    return s


def clean_data(df):
    """完整清洗流程"""
    # 1. 解析薪资
    print("解析薪资...")
    parsed = df['salary_raw'].apply(lambda x: pd.Series(parse_salary(x)))
    df['salary_min'] = parsed[0]
    df['salary_max'] = parsed[1]
    df['salary_unit'] = parsed[2]

    # 2. 计算薪资中位数 (用于分析)
    df['salary_mid'] = df[['salary_min', 'salary_max']].mean(axis=1)

    # 3. 城市标准化
    print("标准化城市...")
    df['city'] = df['city'].apply(normalize_city)

    # 4. 学历标准化
    print("标准化学历...")
    df['education'] = df['education'].apply(normalize_education)

    # 5. 经验标准化
    print("标准化经验...")
    df['experience'] = df['experience'].apply(normalize_experience)

    # 6. 去重 (同公司+同岗位+同城市视为重复)
    print("去重...")
    before = len(df)
    df = df.drop_duplicates(
        subset=['job_title', 'company_name', 'city'],
        keep='first'
    )
    after = len(df)
    print("  去重: %d -> %d (删除 %d 条)" % (before, after, before - after))

    # 7. 去除薪资异常 (min > max)
    df = df[
        (df['salary_min'].isna()) |
        (df['salary_max'].isna()) |
        (df['salary_min'] <= df['salary_max'])
    ]

    # 8. 删除 job_title 为空
    df = df.dropna(subset=['job_title'])

    print("\n清洗后有效记录数: %d" % len(df))
    return df


def print_summary(df):
    """打印数据摘要"""
    print("\n" + "=" * 50)
    print("数据摘要")
    print("=" * 50)
    print("  总职位数:     %d" % len(df))
    print("  覆盖城市数:   %d" % df['city'].nunique())
    print("  覆盖公司数:   %d" % df['company_name'].nunique())
    print("  覆盖大类数:   %d" % df['category'].nunique())
    print("  覆盖子类数:   %d" % df['sub_category'].nunique())
    has_salary = df['salary_mid'].notna().sum()
    print("  有薪资记录:   %d (%.1f%%)" % (has_salary, has_salary / len(df) * 100))
    if has_salary > 0:
        print("  平均薪资:     %.0f 元/月" % df['salary_mid'].mean())
        print("  薪资中位数:   %.0f 元/月" % df['salary_mid'].median())
    print("=" * 50)


def main():
    os.makedirs(CLEANED_DIR, exist_ok=True)

    # 加载
    df = load_all_raw()

    # 清洗
    df_clean = clean_data(df)

    # 打印摘要
    print_summary(df_clean)

    # 保存主数据
    all_path = os.path.join(CLEANED_DIR, "all_jobs.csv")
    df_clean.to_csv(all_path, index=False, encoding='utf-8-sig')
    print("\n[SAVED] %s" % all_path)

    # 生成知识库 (精简版，用于直接查阅)
    kb_cols = [
        'job_title', 'company_name', 'salary_raw', 'salary_mid',
        'city', 'education', 'experience', 'category',
        'sub_category', 'company_size', 'job_tags',
    ]
    kb = df_clean[kb_cols].copy()
    kb_path = os.path.join(CLEANED_DIR, "knowledge_base.csv")
    kb.to_csv(kb_path, index=False, encoding='utf-8-sig')
    print("[SAVED] %s" % kb_path)

    # 按分类输出统计
    print("\n--- 各分类数据量 ---")
    for cat in ['后端开发', '前端移动开发', '测试', '运维技术支持', '人工智能', '数据', '技术项目管理', '高端技术职位']:
        cat_count = len(df_clean[df_clean['category'] == cat])
        if cat_count > 0:
            print("  %s: %d 条" % (cat, cat_count))

    # 按城市 Top 10
    print("\n--- 城市 Top 10 ---")
    for city, count in df_clean['city'].value_counts().head(10).items():
        print("  %s: %d 条" % (city, count))

    # 子分类数据量 Top 10
    print("\n--- 子分类 Top 10 ---")
    for sub, count in df_clean['sub_category'].value_counts().head(10).items():
        print("  %s: %d 条" % (sub, count))


if __name__ == "__main__":
    main()
