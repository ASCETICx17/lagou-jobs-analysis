# -*- coding: utf-8 -*-
"""
数据分析模块
输入: data/cleaned/all_jobs.csv
输出: output/charts_data.json (ECharts 图表配置数据)
"""
import os
import json
import sys
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(BASE_DIR, "data", "cleaned", "all_jobs.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


def load_cleaned():
    if not os.path.exists(CLEANED_PATH):
        print("[ERROR] 清洗后数据不存在: %s" % CLEANED_PATH)
        print("请先运行: python analysis/clean.py")
        sys.exit(1)
    df = pd.read_csv(CLEANED_PATH, encoding='utf-8-sig')
    print("加载数据: %d 条" % len(df))
    return df


def compute_overview(df):
    """整体统计"""
    total = len(df)
    has_salary = df['salary_mid'].notna().sum()
    avg_salary = float(df['salary_mid'].mean()) if has_salary else 0
    median_salary = float(df['salary_mid'].median()) if has_salary else 0
    q25 = float(df['salary_mid'].quantile(0.25)) if has_salary else 0
    q75 = float(df['salary_mid'].quantile(0.75)) if has_salary else 0

    top_cities = df['city'].value_counts().head(10)
    top_companies = df['company_name'].value_counts().head(10)
    top_subs = df['sub_category'].value_counts().head(10)

    return {
        "total_jobs": total,
        "has_salary": int(has_salary),
        "avg_salary": round(avg_salary, 0),
        "median_salary": round(median_salary, 0),
        "q25_salary": round(q25, 0),
        "q75_salary": round(q75, 0),
        "total_cities": int(df['city'].nunique()),
        "total_companies": int(df['company_name'].nunique()),
        "total_categories": int(df['sub_category'].nunique()),
        "top_cities": [{"name": k, "value": int(v)} for k, v in top_cities.items()],
        "top_companies": [{"name": k, "value": int(v)} for k, v in top_companies.items()],
        "top_subs": [{"name": k, "value": int(v)} for k, v in top_subs.items()],
        "salary_pct": round(has_salary / total * 100, 1) if total else 0,
    }


def city_salary_analysis(df):
    """城市薪资对比 (Top 15)"""
    city_stats = df[df['salary_mid'].notna()].groupby('city').agg(
        avg_salary=('salary_mid', 'mean'),
        count=('salary_mid', 'count'),
    ).reset_index()
    city_stats = city_stats[city_stats['count'] >= 5]
    city_stats = city_stats.sort_values('avg_salary', ascending=False).head(15)

    return {
        "cities": city_stats['city'].tolist(),
        "avg_salaries": [round(v, 0) for v in city_stats['avg_salary'].tolist()],
        "counts": [int(v) for v in city_stats['count'].tolist()],
    }


def category_salary_analysis(df):
    """大分类薪资对比"""
    cat_stats = df[df['salary_mid'].notna()].groupby('category').agg(
        avg_salary=('salary_mid', 'mean'),
        median_salary=('salary_mid', 'median'),
        count=('salary_mid', 'count'),
    ).reset_index()
    cat_stats = cat_stats.sort_values('avg_salary', ascending=False)

    return {
        "categories": cat_stats['category'].tolist(),
        "avg_salaries": [round(v, 0) for v in cat_stats['avg_salary'].tolist()],
        "median_salaries": [round(v, 0) for v in cat_stats['median_salary'].tolist()],
        "counts": [int(v) for v in cat_stats['count'].tolist()],
    }


def education_analysis(df):
    """学历要求分析"""
    edu_stats = df.groupby('education').agg(
        count=('education', 'count'),
        avg_salary=('salary_mid', 'mean'),
    ).reset_index()
    edu_stats = edu_stats.sort_values('count', ascending=False)

    return {
        "educations": edu_stats['education'].tolist(),
        "counts": [int(v) for v in edu_stats['count'].tolist()],
        "avg_salaries": [
            round(v, 0) if pd.notna(v) else None
            for v in edu_stats['avg_salary'].tolist()
        ],
    }


def experience_salary_analysis(df):
    """经验 vs 薪资"""
    exp_order = ['应届生', '1年以下', '1-3年', '3-5年', '5-10年', '10年以上', '不限']
    exp_stats = df[df['salary_mid'].notna()].groupby('experience').agg(
        count=('experience', 'count'),
        avg_salary=('salary_mid', 'mean'),
    ).reset_index()
    # 按经验级别排序
    exp_stats['rank'] = exp_stats['experience'].apply(
        lambda x: exp_order.index(x) if x in exp_order else 999
    )
    exp_stats = exp_stats.sort_values('rank')

    return {
        "experiences": exp_stats['experience'].tolist(),
        "counts": [int(v) for v in exp_stats['count'].tolist()],
        "avg_salaries": [round(v, 0) for v in exp_stats['avg_salary'].tolist()],
    }


def company_size_distribution(df):
    """公司规模分布"""
    size_order = [
        '少于15人', '15-50人', '50-150人', '150-500人',
        '500-2000人', '2000人以上',
    ]
    size_stats = df.groupby('company_size').size().reset_index(name='count')
    size_stats['rank'] = size_stats['company_size'].apply(
        lambda x: size_order.index(x) if x in size_order else 999
    )
    size_stats = size_stats.sort_values('rank')

    return {
        "sizes": size_stats['company_size'].tolist(),
        "counts": [int(v) for v in size_stats['count'].tolist()],
    }


def sub_category_top_salary(df, top_n=15):
    """子分类平均薪资 Top N"""
    sub_stats = df[df['salary_mid'].notna()].groupby('sub_category').agg(
        avg_salary=('salary_mid', 'mean'),
        count=('salary_mid', 'count'),
    ).reset_index()
    sub_stats = sub_stats[sub_stats['count'] >= 5]
    sub_stats = sub_stats.sort_values('avg_salary', ascending=False).head(top_n)

    return {
        "sub_categories": sub_stats['sub_category'].tolist(),
        "avg_salaries": [round(v, 0) for v in sub_stats['avg_salary'].tolist()],
        "counts": [int(v) for v in sub_stats['count'].tolist()],
    }


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df = load_cleaned()

    charts_data = {
        "overview": compute_overview(df),
        "city_salary": city_salary_analysis(df),
        "category_salary": category_salary_analysis(df),
        "education": education_analysis(df),
        "experience_salary": experience_salary_analysis(df),
        "company_size": company_size_distribution(df),
        "sub_category_top": sub_category_top_salary(df),
    }

    # 保存
    output_path = os.path.join(OUTPUT_DIR, "charts_data.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(charts_data, f, ensure_ascii=False, indent=2)

    print("\n[SAVED] %s" % output_path)

    # 打印关键统计
    ov = charts_data["overview"]
    print("\n=== 核心统计 ===")
    print("  总岗位:     %d" % ov["total_jobs"])
    print("  平均月薪:   %s 元" % ("{:,}".format(int(ov["avg_salary"]))))
    print("  薪资中位数: %s 元" % ("{:,}".format(int(ov["median_salary"]))))
    print("  薪资 Q1:    %s 元" % ("{:,}".format(int(ov["q25_salary"]))))
    print("  薪资 Q3:    %s 元" % ("{:,}".format(int(ov["q75_salary"]))))
    print("  覆盖城市:   %d" % ov["total_cities"])
    print("  覆盖公司:   %d" % ov["total_companies"])

    print("\n  城市 Top 5:")
    for item in ov["top_cities"][:5]:
        print("    %s: %d 岗位" % (item["name"], item["value"]))


if __name__ == "__main__":
    main()
