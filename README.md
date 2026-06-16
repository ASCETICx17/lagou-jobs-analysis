# 拉勾网计算机岗位招聘数据分析系统

> 《Python 程序设计》课程期末大实验 · 2026年6月

## 项目简介

爬取拉勾网 8 大技术分类、48+ 子方向的计算机岗位招聘数据，完成数据清洗、多维统计分析和交互式可视化报告。

**最终成果**：1,810 条真实数据（清洗后），覆盖 84 城市 · 1,316 企业 · 52 技术方向。

## 技术栈

Python + Selenium + pandas + numpy + jieba + ECharts + HTML/CSS

## 核心发现

- 北京月薪 29,745 元居首，杭州/深圳紧随其后
- Python (200次) + Java (180次) 形成市场双核心
- 博士 39.4K > 硕士 29.8K > 本科 21.8K > 大专 12.6K
- CTO 以 87,738 元登顶高薪榜

## 文件结构

```
├── crawler/         # Python 爬虫模块（Selenium + JS Console 突破 WAF）
├── analysis/        # 数据分析模块（清洗 + 统计 + 词频）
├── data/            # 原始数据 + 清洗后 CSV
├── release/         # 自包含 HTML 报告（13 个 ECharts 图表）
├── demo/            # 离线展示文件夹
├── 项目终期报告.md   # 完整技术文档
└── 实验报告.md       # 课程实验报告（八板块）
```

## 快速开始

双击 `release/report.html` 即可在浏览器中查看完整交互式分析报告。

如需查看可编辑演示文稿，双击 `展示文稿.html`（Arrow 键翻页，E 键进入编辑模式）。

## 数据说明

- 数据来源：拉勾网 (www.lagou.com) 公开招聘信息
- 采集时间：2026 年 6 月
- 用途范围：课程期末学术项目，非商业用途

## 参考项目

- [LagouSpider](https://github.com/nnngu/LagouSpider) — API 逆向思路参考
- [PyLoom](https://github.com/speng4096/PyLoom) — 分布式爬虫框架参考
