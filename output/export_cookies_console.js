// 在拉勾网已登录的页面 Console 中运行
// 把 cookies 复制到剪贴板（用于 Python 爬虫）

var allCookies = document.cookie;
console.log("=== 拉勾网 Cookies ===");
console.log(allCookies);
console.log("");

// 格式化为 name=value 列表
var pairs = allCookies.split(';').map(function(c) {
  return c.trim();
}).filter(function(c) { return c.length > 0; });

console.log("=== 逐条复制给 Python ===");
pairs.forEach(function(p) {
  var eq = p.indexOf('=');
  var name = p.substring(0, eq);
  var value = p.substring(eq + 1);
  console.log(name + "=" + value + ";");
});

// 复制到剪贴板
var text = pairs.join(';') + ';';
navigator.clipboard.writeText(text).then(function() {
  console.log("\n[OK] 完整 Cookie 字符串已复制到剪贴板！");
}).catch(function() {
  console.log("\n[!] 请手动复制上面的 Cookie 串");
});
