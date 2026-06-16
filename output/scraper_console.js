// ============================================
// 拉勾网爬虫 - 浏览器控制台版（F12 → Console → 粘贴 → 回车）
// 在 lagou.com 搜索结果页面运行，同源无 CORS
// ============================================

var CATEGORIES = {
  "后端开发": ["Java","Python","Golang","C++","PHP","Node.js","全栈工程师","C#","区块链"],
  "前端移动开发": ["前端开发","Android","iOS","JavaScript","鸿蒙","U3D"],
  "测试": ["测试工程师","自动化测试","测试开发","软件测试","性能测试","功能测试"],
  "运维技术支持": ["运维工程师","网络工程师","网络安全","DBA","运维开发","系统工程师"],
  "人工智能": ["算法工程师","机器学习","深度学习","自然语言处理","图像算法","数据挖掘","推荐算法","大模型","自动驾驶","语音算法"],
  "数据": ["数据分析师","数据开发","ETL工程师","爬虫工程师","数据仓库","数据架构师"],
  "技术项目管理": ["项目经理","实施工程师","需求分析","项目专员"],
  "高端技术职位": ["技术经理","架构师","技术总监","CTO","技术合伙人"]
};

var ALL_JOBS = [];
var STOPPED = false;
var DELAY = 3000;  // 页间延迟ms

async function fetchPage(keyword, page) {
  var fd = new URLSearchParams();
  fd.append('first', page === 1 ? 'true' : 'false');
  fd.append('pn', String(page));
  fd.append('kd', keyword);
  
  var resp = await fetch('/jobs/positionAjax.json?needAddtionalResult=false', {
    method: 'POST',
    headers: {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'},
    body: fd.toString()
  });
  return await resp.json();
}

function extract(data, category, keyword) {
  var results = (data.content||{}).positionResult||{};
  var list = results.result||[];
  var now = new Date().toISOString().replace('T',' ').substring(0,19);
  return list.map(function(item) {
    return {
      job_title: item.positionName||'',
      company_name: item.companyFullName||'',
      salary_raw: item.salary||'',
      city: item.city||'',
      education: item.education||'',
      experience: item.workYear||'',
      category: category,
      sub_category: keyword,
      job_desc: '',
      company_size: item.companySize||'',
      job_tags: (item.positionLables||[]).join(','),
      crawl_time: now
    };
  });
}

function sleep(ms) { return new Promise(function(r){setTimeout(r,ms);}); }

async function scrape(keyword, category, maxPages) {
  for (var page=1; page<=maxPages; page++) {
    if (STOPPED) break;
    try {
      var data = await fetchPage(keyword, page);
      if (!data.success) {
        console.log('['+keyword+'] P'+page+': API失败 - '+data.msg);
        break;
      }
      var jobs = extract(data, category, keyword);
      ALL_JOBS = ALL_JOBS.concat(jobs);
      console.log('['+keyword+'] P'+page+': +'+jobs.length+'条, 累计'+ALL_JOBS.length);
      var total = (data.content.positionResult||{}).totalCount||0;
      if (page*15 >= total && total > 0) break;
    } catch(e) {
      console.error('['+keyword+'] P'+page+': '+e.message);
      break;
    }
    if (page < maxPages) await sleep(DELAY + Math.random()*2000);
  }
}

async function start() {
  console.log('=== 开始爬取，每关键词3页 ===');
  var done=0, total=0;
  for (var k in CATEGORIES) total += CATEGORIES[k].length;
  
  for (var cat in CATEGORIES) {
    if (STOPPED) break;
    console.log('--- '+cat+' ('+CATEGORIES[cat].length+'个) ---');
    for (var i=0; i<CATEGORIES[cat].length; i++) {
      if (STOPPED) break;
      await scrape(CATEGORIES[cat][i], cat, 3);
      done++;
      if (!STOPPED) await sleep(2000+Math.random()*2000);
    }
    if (!STOPPED) { console.log('=== '+cat+' 完成 ==='); await sleep(5000); }
  }
  
  console.log('=== 爬取完成! 共 '+ALL_JOBS.length+' 条 ===');
  console.log('输入 download() 下载 CSV');
}

function download() {
  var fields = ['job_title','company_name','salary_raw','city','education','experience','category','sub_category','job_desc','company_size','job_tags','crawl_time'];
  var csv = '\uFEFF' + fields.join(',') + '\n';
  ALL_JOBS.forEach(function(j){
    csv += fields.map(function(f){
      var v = String(j[f]||'');
      return v.indexOf(',')>-1 || v.indexOf('"')>-1 ? '"'+v.replace(/"/g,'""')+'"' : v;
    }).join(',') + '\n';
  });
  var b = new Blob([csv],{type:'text/csv'});
  var a = document.createElement('a');
  a.href = URL.createObjectURL(b);
  a.download = 'lagou_real_'+ALL_JOBS.length+'条.csv';
  a.click();
  console.log('下载: '+a.download);
}

// ===== 执行 =====
console.clear();
console.log('拉勾爬虫就绪。输入 start() 开始爬取。');
console.log('修改延迟: DELAY=5000 (5秒)');
console.log('随时输入 STOPPED=true 停止');
console.log('爬完后输入 download() 下载CSV');
