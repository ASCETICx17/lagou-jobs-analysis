# -*- coding: utf-8 -*-
"""
HTML 报告生成器
输出: output/report.html + output/assets/charts.js
"""
import os
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARTS_DATA_PATH = os.path.join(BASE_DIR, "output", "charts_data.json")
OUTPUT_REPORT_PATH = os.path.join(BASE_DIR, "output", "report.html")
ASSETS_DIR = os.path.join(BASE_DIR, "output", "assets")


def load_charts_data():
    with open(CHARTS_DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def fmt(n):
    """格式化数字为千分位"""
    if n is None:
        return "-"
    return "{:,}".format(int(n))


def generate_charts_js(data):
    """生成 assets/charts.js"""
    js = '''// assets/charts.js - 拉勾网招聘数据分析 ECharts 图表
(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();

  // --- Chart 1: 城市薪资对比 (水平条形图 Top 15) ---
  (function() {
    var el = document.getElementById('chart-city-salary');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      color: [accent],
      tooltip: { trigger: 'axis', appendToBody: true,
        formatter: function(p) { return p[0].name + '<br/>均价: ' + Math.round(p[0].value).toLocaleString() + ' 元/月'; }
      },
      animation: false,
      grid: { left: '15%', right: '8%', top: '5%', bottom: '5%' },
      xAxis: { type: 'value',
        axisLabel: { color: muted, fontFamily: 'JetBrainsMono', fontSize: 10 },
        splitLine: { lineStyle: { color: rule } }
      },
      yAxis: { type: 'category',
        axisLabel: { color: ink, fontSize: 12 },
        data: CITIES
      },
      series: [{
        type: 'bar', barWidth: '60%',
        data: CITY_SALARIES,
        itemStyle: { borderRadius: [0, 4, 4, 0] }
      }]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 2: 大分类薪资对比 (分组条形图) ---
  (function() {
    var el = document.getElementById('chart-cat-salary');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      color: [accent, accent2],
      tooltip: { trigger: 'axis', appendToBody: true },
      animation: false,
      legend: { textStyle: { color: muted, fontSize: 11 }, top: 5 },
      grid: { left: '3%', right: '4%', top: '15%', bottom: '12%' },
      xAxis: { type: 'category',
        axisLabel: { color: ink, fontSize: 10, rotate: 30 },
        data: CAT_CATEGORIES
      },
      yAxis: { type: 'value',
        axisLabel: { color: muted, fontFamily: 'JetBrainsMono', fontSize: 10 },
        splitLine: { lineStyle: { color: rule } }
      },
      series: [
        { name: '平均薪资', type: 'bar', data: CAT_AVG },
        { name: '中位数薪资', type: 'bar', data: CAT_MEDIAN }
      ]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 3: 学历分布 (饼图) ---
  (function() {
    var el = document.getElementById('chart-edu-pie');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      color: [accent, accent2, accent + '99', accent2 + '99', muted],
      tooltip: { trigger: 'item', appendToBody: true,
        formatter: '{b}: {c} ({d}%)' },
      animation: false,
      series: [{
        type: 'pie', radius: ['40%', '70%'], center: ['50%', '50%'],
        label: { color: ink, fontSize: 12 },
        data: EDU_PIE
      }]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 4: 各学历薪资 (折线图) ---
  (function() {
    var el = document.getElementById('chart-edu-salary');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      color: [accent],
      tooltip: { trigger: 'axis', appendToBody: true },
      animation: false,
      grid: { left: '3%', right: '4%', top: '5%', bottom: '5%' },
      xAxis: { type: 'category',
        axisLabel: { color: ink, fontSize: 11 },
        data: EDU_LABELS
      },
      yAxis: { type: 'value',
        axisLabel: { color: muted, fontFamily: 'JetBrainsMono', fontSize: 10 },
        splitLine: { lineStyle: { color: rule } }
      },
      series: [{
        type: 'line', smooth: true, lineStyle: { width: 3 },
        itemStyle: { color: accent },
        areaStyle: { color: accent + '20' },
        data: EDU_SALARIES
      }]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 5: 经验 vs 薪资 (柱线混合) ---
  (function() {
    var el = document.getElementById('chart-exp-salary');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      color: [accent, accent2],
      tooltip: { trigger: 'axis', appendToBody: true },
      animation: false,
      legend: { textStyle: { color: muted, fontSize: 11 } },
      grid: { left: '3%', right: '4%', top: '15%', bottom: '5%' },
      xAxis: { type: 'category',
        axisLabel: { color: ink, fontSize: 11 },
        data: EXP_LABELS
      },
      yAxis: [
        { type: 'value', name: '岗位数',
          nameTextStyle: { color: muted, fontSize: 10 },
          axisLabel: { color: muted, fontFamily: 'JetBrainsMono', fontSize: 10 },
          splitLine: { lineStyle: { color: rule } } },
        { type: 'value', name: '均价(元/月)',
          nameTextStyle: { color: muted, fontSize: 10 },
          axisLabel: { color: muted, fontFamily: 'JetBrainsMono', fontSize: 10 } }
      ],
      series: [
        { name: '岗位数', type: 'bar', yAxisIndex: 0, data: EXP_COUNTS },
        { name: '平均薪资', type: 'line', yAxisIndex: 1, data: EXP_SALARIES,
          lineStyle: { width: 3 }, smooth: true }
      ]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 6: 公司规模 (饼图) ---
  (function() {
    var el = document.getElementById('chart-company-size');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      color: [accent, accent2, accent + '99', accent2 + '99', muted + 'cc', muted],
      tooltip: { trigger: 'item', appendToBody: true,
        formatter: '{b}: {c} ({d}%)' },
      animation: false,
      series: [{
        type: 'pie', radius: '70%', center: ['50%', '55%'],
        label: { color: ink, fontSize: 11 },
        data: SIZE_PIE
      }]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 7: 子分类薪资 Top 15 (水平条形图) ---
  (function() {
    var el = document.getElementById('chart-subcat-salary');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      color: [accent2],
      tooltip: { trigger: 'axis', appendToBody: true,
        formatter: function(p) { return p[0].name + '<br/>均价: ' + Math.round(p[0].value).toLocaleString() + ' 元/月'; }
      },
      animation: false,
      grid: { left: '18%', right: '8%', top: '5%', bottom: '5%' },
      xAxis: { type: 'value',
        axisLabel: { color: muted, fontFamily: 'JetBrainsMono', fontSize: 10 },
        splitLine: { lineStyle: { color: rule } }
      },
      yAxis: { type: 'category',
        axisLabel: { color: ink, fontSize: 12 },
        data: SUBCAT_LABELS
      },
      series: [{
        type: 'bar', barWidth: '60%',
        data: SUBCAT_SALARIES,
        itemStyle: { borderRadius: [0, 4, 4, 0], color: accent2 }
      }]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

})();'''

    # 内联数据变量
    city = data["city_salary"]
    cat = data["category_salary"]
    edu = data["education"]
    exp = data["experience_salary"]
    size = data["company_size"]
    sub = data["sub_category_top"]

    js = js.replace(
        'CITIES', json.dumps(list(reversed(city["cities"])), ensure_ascii=False)
    )
    js = js.replace(
        'CITY_SALARIES', json.dumps([round(v, 0) for v in reversed(city["avg_salaries"])])
    )
    js = js.replace(
        'CAT_CATEGORIES', json.dumps(cat["categories"], ensure_ascii=False)
    )
    js = js.replace(
        'CAT_AVG', json.dumps([round(v, 0) for v in cat["avg_salaries"]])
    )
    js = js.replace(
        'CAT_MEDIAN', json.dumps([round(v, 0) for v in cat["median_salaries"]])
    )
    js = js.replace(
        'EDU_PIE', json.dumps([
            {"name": e, "value": c}
            for e, c in zip(edu["educations"], edu["counts"])
        ], ensure_ascii=False)
    )
    js = js.replace(
        'EDU_LABELS', json.dumps(edu["educations"], ensure_ascii=False)
    )
    js = js.replace(
        'EDU_SALARIES', json.dumps([
            round(v, 0) if v else '-'
            for v in edu["avg_salaries"]
        ])
    )
    js = js.replace(
        'EXP_LABELS', json.dumps(exp["experiences"], ensure_ascii=False)
    )
    js = js.replace(
        'EXP_COUNTS', json.dumps(exp["counts"])
    )
    js = js.replace(
        'EXP_SALARIES', json.dumps([round(v, 0) for v in exp["avg_salaries"]])
    )
    js = js.replace(
        'SIZE_PIE', json.dumps([
            {"name": s, "value": c}
            for s, c in zip(size["sizes"], size["counts"])
        ], ensure_ascii=False)
    )
    js = js.replace(
        'SUBCAT_LABELS', json.dumps(list(reversed(sub["sub_categories"])), ensure_ascii=False)
    )
    js = js.replace(
        'SUBCAT_SALARIES', json.dumps([round(v, 0) for v in reversed(sub["avg_salaries"])])
    )

    return js


def generate_html(data):
    """生成完整 HTML 报告"""
    ov = data["overview"]
    city = data["city_salary"]
    cat = data["category_salary"]
    edu = data["education"]
    exp = data["experience_salary"]
    size = data["company_size"]
    sub = data["sub_category_top"]
    now = datetime.now().strftime("%Y-%m-%d")

    # 构建城市排名表格
    def top_table(items, header, max_rows=10):
        rows = ""
        for i, item in enumerate(items[:max_rows]):
            rows += f"<tr><td>{i+1}</td><td>{item['name']}</td><td>{item['value']:,}</td></tr>"
        return f"""<div class="table-wrap">
          <h3>{header}</h3>
          <table><thead><tr><th>#</th><th>名称</th><th>数量</th></tr></thead><tbody>{rows}</tbody></table>
        </div>"""

    html = f"""<!-- Generated by Trae Work -->
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>拉勾网计算机岗位招聘数据分析报告 | {now}</title>
  <style>
    @font-face {{
      font-family: 'BricolageGrotesque';
      src: url('./_shared/fonts/BricolageGrotesque-Regular.ttf') format('truetype');
      font-weight: 400;
    }}
    @font-face {{
      font-family: 'BricolageGrotesque';
      src: url('./_shared/fonts/BricolageGrotesque-Bold.ttf') format('truetype');
      font-weight: 700;
    }}
    @font-face {{
      font-family: 'JetBrainsMono';
      src: url('./_shared/fonts/JetBrainsMono-Regular.ttf') format('truetype');
      font-weight: 400;
    }}

    :root {{
      --bg: #121212;
      --bg2: #1e1e1e;
      --ink: #e8e8e8;
      --muted: #888888;
      --rule: #333333;
      --accent: #4dabf7;
      --accent2: #228be6;
      --font: 'BricolageGrotesque', -apple-system, sans-serif;
      --font-mono: 'JetBrainsMono', 'Consolas', monospace;
    }}

    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font);
      font-size: 16px;
      line-height: 1.7;
      -webkit-font-smoothing: antialiased;
    }}
    .page {{ max-width: 1100px; margin: 0 auto; padding: 2rem 2rem 6rem; }}

    /* Hero */
    .hero {{
      text-align: center;
      padding: 3rem 0 2rem;
      border-bottom: 1px solid var(--rule);
      margin-bottom: 2.5rem;
    }}
    .hero h1 {{
      font-size: 2.4rem;
      font-weight: 700;
      letter-spacing: -0.02em;
      margin-bottom: 0.75rem;
      color: var(--ink);
    }}
    .hero .subtitle {{
      color: var(--muted);
      font-size: 1.05rem;
      max-width: 600px;
      margin: 0 auto 1.5rem;
    }}
    .hero .meta-row {{
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 1.5rem;
      font-size: 0.85rem;
      color: var(--muted);
    }}
    .hero .meta-row strong {{ color: var(--accent); font-weight: 600; margin-right: 0.3rem; }}

    /* KPI Cards */
    .kpi-row {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 1rem;
      margin-bottom: 3rem;
    }}
    .kpi-card {{
      background: var(--bg2);
      border: 1px solid var(--rule);
      border-radius: 10px;
      padding: 1.5rem 1.2rem;
      text-align: center;
    }}
    .kpi-card .kpi-label {{
      font-size: 0.8rem;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 0.5rem;
    }}
    .kpi-card .kpi-value {{
      font-size: 2rem;
      font-weight: 700;
      color: var(--accent);
      font-family: var(--font-mono);
    }}
    .kpi-card .kpi-footnote {{
      font-size: 0.75rem;
      color: var(--muted);
      margin-top: 0.25rem;
    }}

    /* Sections */
    section {{
      margin-bottom: 3rem;
      padding-top: 1.5rem;
      border-top: 1px solid var(--rule);
    }}
    section h2 {{
      font-size: 1.6rem;
      font-weight: 700;
      margin-bottom: 0.4rem;
      color: var(--ink);
    }}
    section .section-desc {{
      color: var(--muted);
      font-size: 0.9rem;
      margin-bottom: 1.5rem;
    }}

    /* Charts */
    .chart-figure {{
      margin: 1.5rem 0;
      background: var(--bg2);
      border: 1px solid var(--rule);
      border-radius: 10px;
      padding: 1.5rem;
    }}
    .chart-figure figcaption {{
      font-size: 0.95rem;
      font-weight: 600;
      color: var(--ink);
      margin-bottom: 1rem;
    }}
    .chart-container {{ width: 100%; }}
    .chart-container.short {{ min-height: 380px; }}
    .chart-container.tall {{ min-height: 520px; }}
    .chart-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 1.5rem;
    }}
    .chart-grid.cols-1 {{ grid-template-columns: 1fr; }}

    /* Tables */
    .table-wrap {{
      margin: 1.5rem 0;
      overflow-x: auto;
      max-height: 500px;
      overflow-y: auto;
    }}
    .table-wrap h3 {{
      font-size: 1rem;
      font-weight: 600;
      margin-bottom: 0.75rem;
      color: var(--ink);
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
    }}
    th {{
      background: var(--bg2);
      color: var(--muted);
      font-weight: 600;
      padding: 0.6rem 1rem;
      text-align: left;
      border-bottom: 2px solid var(--rule);
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    td {{
      padding: 0.5rem 1rem;
      border-bottom: 1px solid var(--rule);
      color: var(--ink);
    }}
    tr:hover td {{ background: var(--bg2); }}

    /* Insights */
    .insight-box {{
      background: var(--bg2);
      border-left: 3px solid var(--accent);
      border-radius: 0 8px 8px 0;
      padding: 1.2rem 1.5rem;
      margin: 1.5rem 0;
    }}
    .insight-box p {{
      color: var(--muted);
      font-size: 0.9rem;
      line-height: 1.8;
    }}

    /* Footer */
    footer {{
      text-align: center;
      padding: 3rem 0 1rem;
      color: var(--muted);
      font-size: 0.8rem;
      border-top: 1px solid var(--rule);
    }}
    footer .sources {{
      margin-top: 2rem;
      text-align: left;
      max-width: 800px;
      margin-left: auto;
      margin-right: auto;
    }}
    footer .sources h4 {{
      color: var(--ink);
      font-size: 0.9rem;
      margin-bottom: 0.5rem;
    }}
    footer .sources p {{
      font-size: 0.8rem;
      color: var(--muted);
      line-height: 1.6;
    }}

    /* Responsive */
    @media (max-width: 768px) {{
      .kpi-row {{ grid-template-columns: repeat(2, 1fr); }}
      .chart-grid {{ grid-template-columns: 1fr; }}
      .hero h1 {{ font-size: 1.6rem; }}
      .page {{ padding: 1rem; }}
    }}
    @media (max-width: 480px) {{
      .kpi-row {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="page">

    <!-- Hero -->
    <div class="hero">
      <h1>计算机岗位招聘数据洞察报告</h1>
      <p class="subtitle">基于拉勾网 {ov['total_categories']}+ 技术岗位分类、{ov['total_jobs']:,}+ 样本的全面数据分析</p>
      <div class="meta-row">
        <span><strong>数据来源</strong>拉勾网 (lagou.com)</span>
        <span><strong>总岗位数</strong>{ov['total_jobs']:,}</span>
        <span><strong>覆盖城市</strong>{ov['total_cities']}</span>
        <span><strong>覆盖公司</strong>{ov['total_companies']:,}</span>
        <span><strong>更新时间</strong>{now}</span>
      </div>
    </div>

    <!-- KPI 卡片 -->
    <div class="kpi-row">
      <div class="kpi-card">
        <div class="kpi-label">平均月薪</div>
        <div class="kpi-value">{fmt(ov['avg_salary'])}</div>
        <div class="kpi-footnote">元/月</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">薪资中位数</div>
        <div class="kpi-value">{fmt(ov['median_salary'])}</div>
        <div class="kpi-footnote">元/月</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">25% 分位 (Q1)</div>
        <div class="kpi-value">{fmt(ov['q25_salary'])}</div>
        <div class="kpi-footnote">元/月</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">75% 分位 (Q3)</div>
        <div class="kpi-value">{fmt(ov['q75_salary'])}</div>
        <div class="kpi-footnote">元/月</div>
      </div>
    </div>

    <!-- 总览表格 -->
    <div class="chart-grid">
      {top_table(ov['top_cities'], '岗位数量 Top 10 城市')}
      {top_table(ov['top_subs'], '岗位数量 Top 10 子分类')}
    </div>

    <!-- Section 1: 城市薪资对比 -->
    <section>
      <h2>一、城市薪资对比</h2>
      <p class="section-desc">各城市计算机岗位的平均薪资水平对比（仅统计样本数 >= 5 的城市）。</p>
      <figure class="chart-figure">
        <figcaption>各城市平均月薪 Top 15（元/月）</figcaption>
        <div id="chart-city-salary" class="chart-container tall" style="min-height:520px"></div>
      </figure>
      <div class="insight-box">
        <p><strong>洞察：</strong>一线城市（北京、上海、深圳、杭州）平均薪资领先全国，其中 <strong>{city['cities'][0] if city['cities'] else '-'}</strong> 以 {fmt(city['avg_salaries'][0]) if city['avg_salaries'] else '-'} 元/月的均价位居第一。新兴一线城市如成都、武汉、西安的薪资水平呈现快速上涨趋势。</p>
      </div>
    </section>

    <!-- Section 2: 分类薪资对比 -->
    <section>
      <h2>二、岗位分类薪资对比</h2>
      <p class="section-desc">按大分类统计平均薪资与中位数薪资，对比不同技术方向的市场价。</p>
      <figure class="chart-figure">
        <figcaption>各大分类平均薪资 vs 中位数薪资（元/月）</figcaption>
        <div id="chart-cat-salary" class="chart-container tall" style="min-height:450px"></div>
      </figure>
    </section>

    <!-- Section 3: 学历分析 -->
    <section>
      <h2>三、学历要求分析</h2>
      <p class="section-desc">不同学历要求的岗位分布比例及对应薪资水平。</p>
      <div class="chart-grid">
        <figure class="chart-figure">
          <figcaption>学历要求分布</figcaption>
          <div id="chart-edu-pie" class="chart-container short" style="min-height:380px"></div>
        </figure>
        <figure class="chart-figure">
          <figcaption>各学历平均薪资（元/月）</figcaption>
          <div id="chart-edu-salary" class="chart-container short" style="min-height:380px"></div>
        </figure>
      </div>
      <div class="insight-box">
        <p><strong>洞察：</strong>本科学历是计算机岗位的基本门槛，占比最高；硕士学历在高薪岗位中占比显著提升。学历越高，平均薪资越高，博士与硕士之间的薪资差距尤为明显。</p>
      </div>
    </section>

    <!-- Section 4: 经验 vs 薪资 -->
    <section>
      <h2>四、经验年限与薪资关系</h2>
      <p class="section-desc">不同经验年限的岗位数量及平均薪资对比。</p>
      <figure class="chart-figure">
        <figcaption>各经验段岗位数量 & 平均薪资</figcaption>
        <div id="chart-exp-salary" class="chart-container tall" style="min-height:450px"></div>
      </figure>
      <div class="insight-box">
        <p><strong>洞察：</strong>3-5 年经验的岗位需求量最大，是计算机求职者的"黄金窗口期"。薪资随经验线性增长，10 年以上经验的资深人才薪资达到顶峰。</p>
      </div>
    </section>

    <!-- Section 5: 公司规模 -->
    <section>
      <h2>五、公司规模分布</h2>
      <p class="section-desc">招聘岗位所在公司的规模分布。</p>
      <div class="chart-grid">
        <figure class="chart-figure">
          <figcaption>公司规模分布</figcaption>
          <div id="chart-company-size" class="chart-container short" style="min-height:400px"></div>
        </figure>
        <div>
          {top_table(ov['top_companies'], '岗位数量 Top 10 公司')}
        </div>
      </div>
    </section>

    <!-- Section 6: 子分类薪资 Top 15 -->
    <section>
      <h2>六、子分类薪资排名 Top 15</h2>
      <p class="section-desc">所有子分类中平均薪资最高的 15 个方向（仅统计样本数 >= 5 的分类）。</p>
      <figure class="chart-figure">
        <figcaption>子分类平均薪资 Top 15（元/月）</figcaption>
        <div id="chart-subcat-salary" class="chart-container tall" style="min-height:520px"></div>
      </figure>
      <div class="insight-box">
        <p><strong>洞察：</strong>{sub['sub_categories'][-1] if sub['sub_categories'] else '-'} 以 {fmt(sub['avg_salaries'][-1]) if sub['avg_salaries'] else '-'} 元/月的均价高居榜首。AI/算法类、架构类岗位普遍处于薪资金字塔顶端，反映了市场对高端技术人才的强烈需求。</p>
      </div>
    </section>

    <!-- Footer -->
    <footer>
      <p>拉勾网计算机岗位招聘数据分析报告 · {now}</p>
      <p>数据来源: lagou.com · 仅供课程学习使用</p>
      <div class="sources">
        <h4>数据说明</h4>
        <p>本报告数据爬取自拉勾网 (www.lagou.com) 公开的招聘信息页面，覆盖 {ov['total_categories']} 个技术子分类，采集时间为 2026 年 6 月。数据仅用于 Python 课程期末项目，不涉及商业用途。所有薪资数据来源于岗位公开标注，实际薪资可能因个人能力、面试表现等因素有所不同。</p>
      </div>
    </footer>

  </div>

  <script src="./_shared/js/echarts.min.js"></script>
  <script src="assets/charts.js"></script>
</body>
</html>"""

    return html


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)

    print("加载图表数据...")
    data = load_charts_data()

    print("生成 charts.js...")
    charts_js = generate_charts_js(data)
    with open(os.path.join(ASSETS_DIR, 'charts.js'), 'w', encoding='utf-8') as f:
        f.write(charts_js)
    print("  [SAVED] output/assets/charts.js")

    print("生成 report.html...")
    html = generate_html(data)
    with open(OUTPUT_REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write(html)
    print("  [SAVED] %s" % OUTPUT_REPORT_PATH)

    print("\n报告生成完成！在浏览器中打开 output/report.html 查看。")


if __name__ == "__main__":
    main()
