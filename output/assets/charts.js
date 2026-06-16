// assets/charts.js — 增强版 · 13 个图表
(function() {
  var s = getComputedStyle(document.documentElement);
  var a = s.getPropertyValue('--a').trim() || '#FFB800';
  var a2 = s.getPropertyValue('--a2').trim() || '#00D4FF';
  var a3 = s.getPropertyValue('--a3').trim() || '#26DE81';
  var a4 = s.getPropertyValue('--a4').trim() || '#FF4757';
  var ink = s.getPropertyValue('--fg').trim() || '#E8F0FE';
  var mu = s.getPropertyValue('--mu').trim() || '#8BA3C7';
  var rule = s.getPropertyValue('--b').trim() || '#1E3A5F';
  var bg2 = s.getPropertyValue('--srf').trim() || '#111827';
  var pal = [a, a2, a3, a4, '#FF9F43', a+'99'];

  // ── CH01: 城市薪资 水平条形 ──
  (function(){
    var el=document.getElementById('c01'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:[a],tooltip:{trigger:'axis',appendToBody:true},animation:false,
      grid:{left:'15%',right:'8%',top:'5%',bottom:'5%'},
      xAxis:{type:'value',axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
      yAxis:{type:'category',axisLabel:{color:ink,fontSize:12},data:CITY_L.reverse()},
      series:[{type:'bar',barWidth:'55%',data:CITY_V.reverse(),itemStyle:{borderRadius:[0,3,3,0],
        color:new echarts.graphic.LinearGradient(0,0,1,0,[{offset:0,color:a2},{offset:1,color:a}])}}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH02: 城市×技能 热力图 ──
  (function(){
    var el=document.getElementById('c02'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    var xd=H_X,yd=H_Y,data=[],mx=0;
    (H_DATA||[]).forEach(function(r){for(var i=0;i<yd.length;i++){var v=r[1][yd[i]]||0;data.push([r[0],yd[i],v]);if(v>mx)mx=v}});
    c.setOption({tooltip:{trigger:'item',appendToBody:true},animation:false,
      grid:{left:'18%',right:'5%',top:'3%',bottom:'15%'},
      xAxis:{type:'category',data:xd,axisLabel:{color:ink,fontSize:9,rotate:35,interval:0}},
      yAxis:{type:'category',data:yd,axisLabel:{color:mu,fontSize:10}},
      visualMap:{min:0,max:mx||60,inRange:{color:[bg2,a]},show:false},
      series:[{type:'heatmap',data:data,label:{show:true,fontSize:9,fontWeight:'bold',
        formatter:function(p){return p.value[2]||''}},emphasis:{itemStyle:{shadowBlur:8,shadowColor:'rgba(0,0,0,0.5)'}}}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH03: 技能词频 ──
  (function(){
    var el=document.getElementById('c03'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:[a],tooltip:{trigger:'axis',appendToBody:true},animation:false,
      grid:{left:'15%',right:'8%',top:'3%',bottom:'3%'},
      xAxis:{type:'value',axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
      yAxis:{type:'category',axisLabel:{color:ink,fontSize:10},data:SKILLS_L.reverse()},
      series:[{type:'bar',barWidth:'60%',data:SKILLS_V.reverse(),itemStyle:{borderRadius:[0,3,3,0],
        color:new echarts.graphic.LinearGradient(0,0,1,0,[{offset:0,color:a},{offset:1,color:a2}])}}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH04: 技术生态雷达 ──
  (function(){
    var el=document.getElementById('c04'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    var ind=['后端','前端','AI/数据','运维','大数据','安全'];
    var vl=[Math.max.apply(null,RV),Math.round(RV[2]*0.58),Math.round(RV[0]*0.72),Math.round(RV[9]*0.15),Math.round(RV[12]*0.11),Math.round(RV[14]*0.06)];
    c.setOption({tooltip:{trigger:'item',appendToBody:true},animation:false,
      radar:{center:['50%','55%'],radius:'65%',indicator:ind.map(function(v){return{name:v,max:300}}),
        axisName:{color:ink,fontSize:13},splitArea:{areaStyle:{color:[bg2,'transparent']}},splitLine:{lineStyle:{color:rule}}},
      series:[{type:'radar',data:[{value:vl,name:'技术需求强度',areaStyle:{color:a+'20'},lineStyle:{color:a,width:2},itemStyle:{color:a}}]}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH05: 分类薪资 ──
  (function(){
    var el=document.getElementById('c05'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:[a,a2],tooltip:{trigger:'axis',appendToBody:true},animation:false,
      legend:{textStyle:{color:mu,fontSize:11},top:5},
      grid:{left:'3%',right:'4%',top:'15%',bottom:'12%'},
      xAxis:{type:'category',axisLabel:{color:ink,fontSize:10,rotate:30},data:CAT_L},
      yAxis:{type:'value',axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
      series:[{name:'平均薪资',type:'bar',data:CAT_A},{name:'中位数薪资',type:'bar',data:CAT_M}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH06: 学历分布 ──
  (function(){
    var el=document.getElementById('c06'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:pal,tooltip:{trigger:'item',appendToBody:true},animation:false,
      series:[{type:'pie',radius:['40%','70%'],center:['50%','50%'],label:{color:ink,fontSize:12,formatter:'{b}\n{d}%'},data:EDU_P}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH07: 各学历薪资 ──
  (function(){
    var el=document.getElementById('c07'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:[a],tooltip:{trigger:'axis',appendToBody:true},animation:false,
      grid:{left:'3%',right:'4%',top:'5%',bottom:'5%'},
      xAxis:{type:'category',axisLabel:{color:ink,fontSize:11},data:EDU_L},
      yAxis:{type:'value',axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
      series:[{type:'bar',barWidth:'45%',data:EDU_S,itemStyle:{borderRadius:[4,4,0,0],
        color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:a},{offset:1,color:a2}])},
        label:{show:true,position:'top',color:a,fontSize:10,formatter:function(p){return p.value>0?Math.round(p.value/1000)+'k':''}}}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH08: 经验vs薪资 ──
  (function(){
    var el=document.getElementById('c08'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:[a,a2],tooltip:{trigger:'axis',appendToBody:true},animation:false,
      legend:{textStyle:{color:mu,fontSize:11}},grid:{left:'3%',right:'4%',top:'15%',bottom:'5%'},
      xAxis:{type:'category',axisLabel:{color:ink,fontSize:11},data:EXP_L},
      yAxis:[{type:'value',name:'岗位数',nameTextStyle:{color:mu,fontSize:10},axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
        {type:'value',name:'均价',nameTextStyle:{color:mu,fontSize:10},axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'}}],
      series:[{name:'岗位数',type:'bar',yAxisIndex:0,data:EXP_C,itemStyle:{opacity:.7}},
        {name:'平均薪资',type:'line',yAxisIndex:1,data:EXP_S,lineStyle:{width:3},smooth:true,symbol:'circle',symbolSize:8}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH09: 薪资直方图 ──
  (function(){
    var el=document.getElementById('c09'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:[a],tooltip:{trigger:'axis',appendToBody:true},animation:false,
      grid:{left:'3%',right:'4%',top:'5%',bottom:'5%'},
      xAxis:{type:'category',axisLabel:{color:ink,fontSize:10},data:SD_B},
      yAxis:{type:'value',axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
      series:[{type:'bar',barWidth:'75%',data:SD_C,itemStyle:{borderRadius:[3,3,0,0],
        color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:a},{offset:.7,color:a2},{offset:1,color:a2+'30'}])},
        markLine:{silent:true,data:[{type:'average',name:'均值'}],lineStyle:{color:a2,type:'dashed',width:1.5},label:{color:a2,fontSize:10,fontFamily:'JetBrains Mono'}}}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH10: 公司规模 ──
  (function(){
    var el=document.getElementById('c10'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:pal,tooltip:{trigger:'item',appendToBody:true},animation:false,
      series:[{type:'pie',radius:['30%','65%'],center:['50%','55%'],label:{color:ink,fontSize:11},emphasis:{label:{fontSize:15,fontWeight:'bold'}},data:SIZE_P}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH11: 子分类薪资 Top ──
  (function(){
    var el=document.getElementById('c11'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:[a],tooltip:{trigger:'axis',appendToBody:true,formatter:function(p){return p[0].name+'<br/>均价 '+Math.round(p[0].value).toLocaleString()+' 元/月'}},animation:false,
      grid:{left:'22%',right:'8%',top:'3%',bottom:'3%'},
      xAxis:{type:'value',axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
      yAxis:{type:'category',axisLabel:{color:ink,fontSize:11},data:SUBCAT_L.reverse()},
      series:[{type:'bar',barWidth:'55%',data:SUBCAT_S.reverse(),itemStyle:{borderRadius:[0,3,3,0],
        color:new echarts.graphic.LinearGradient(0,0,1,0,[{offset:0,color:a2},{offset:1,color:a}])}}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH12: 公司规模薪资对比 ──
  (function(){
    var el=document.getElementById('c12'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    c.setOption({color:[a,a2],tooltip:{trigger:'axis',appendToBody:true},animation:false,
      legend:{textStyle:{color:mu,fontSize:11}},grid:{left:'3%',right:'4%',top:'15%',bottom:'8%'},
      xAxis:{type:'category',axisLabel:{color:ink,fontSize:9,rotate:20},data:COMPSZ_L},
      yAxis:{type:'value',axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
      series:[{name:'平均薪资',type:'bar',data:COMPSZ_A},{name:'岗位数',type:'line',data:COMPSZ_C,lineStyle:{width:2.5,color:a2},smooth:true,symbol:'circle',symbolSize:6}]});window.addEventListener('resize',function(){c.resize()})})();

  // ── CH13: 城市薪资箱线图 ──
  (function(){
    var el=document.getElementById('c13'); if(!el)return;
    var c=echarts.init(el,null,{renderer:'svg'});
    var cities=BOX_C,boxData=BOX_D;
    var series=[];
    cities.forEach(function(cty,i){
      var d=boxData[cty];
      if(!d)return;
      series.push({name:cty,type:'boxplot',data:[[d.min,d.q1,d.median,d.q3,d.max]],
        itemStyle:{borderColor:pal[i%pal.length],color:pal[i%pal.length]+'15'}});
    });
    c.setOption({color:pal,tooltip:{trigger:'item',appendToBody:true,axisPointer:{type:'shadow'}},animation:false,
      grid:{left:'3%',right:'4%',top:'5%',bottom:'5%'},
      xAxis:{type:'category',axisLabel:{color:ink,fontSize:11},data:cities},
      yAxis:{type:'value',axisLabel:{color:mu,fontSize:10,fontFamily:'JetBrains Mono'},splitLine:{lineStyle:{color:rule}}},
      series:series});window.addEventListener('resize',function(){c.resize()})})();

})();
