# 部署指南 — 计算机岗位招聘数据分析网站

## 方案一：芝加哥 VPS 部署（推荐，支持 100 人访问）

你的服务器配置 **1 核 2G Ubuntu 24.04** 完全够用——纯静态网站，Nginx 占 ~50MB 内存，每个连接 < 1MB。

### 第一步：上传文件到服务器

```bash
# 在自己笔记本上（Windows PowerShell），先压缩 output 文件夹
cd "c:\Users\Administrator\Desktop\python_hw"
tar -czf output.tar.gz output/

# 上传到芝加哥 VPS（替换 YOUR_IP 为实际 IP）
scp output.tar.gz root@YOUR_IP:/tmp/
```

### 第二步：SSH 登录服务器部署

```bash
ssh root@YOUR_IP

# 安装 Nginx
apt update && apt install -y nginx

# 解压网站文件
mkdir -p /var/www/job-report
cd /var/www/job-report
tar -xzf /tmp/output.tar.gz --strip-components=1

# 配置 Nginx
cat > /etc/nginx/sites-available/job-report << 'EOF'
server {
    listen 80;
    server_name _;  # 用 _ 匹配所有域名，或改成你的 ax.com

    root /var/www/job-report;
    index index.html;

    # 静态文件缓存（1小时）
    location ~* \.(html|css|js|json|csv|ttf)$ {
        expires 1h;
        add_header Cache-Control "public, immutable";
    }

    # gzip 压缩（减少传输大小 70%+）
    gzip on;
    gzip_types text/html text/css application/javascript application/json text/csv;
    gzip_min_length 500;
}
EOF

# 启用站点
ln -sf /etc/nginx/sites-available/job-report /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# 测试配置 & 启动
nginx -t && systemctl restart nginx
```

### 第三步：绑定域名（Cloudflare）

1. 登录 Cloudflare → DNS → 添加 A 记录：
   - **名称**: `@`（或 `jobs` 做子域名如 `jobs.ax.com`）
   - **IPv4**: 填芝加哥 VPS 的 IP
   - **Proxy**: 打开（橙色云朵 ☁️ → 隐藏真实 IP + 自动 CDN 加速）

2. 等待 DNS 生效（通常 1-5 分钟）

3. 访问 `http://你的域名` 即可看到网站！

---

## 方案二：本地笔记本 + 同 WiFi 展示（最简单）

```powershell
# 笔记本上启动服务
cd "c:\Users\Administrator\Desktop\python_hw\output"
python -m http.server 8080

# 查看本地 IP
ipconfig | findstr "IPv4"
# 例如: 192.168.1.100
```

同学在浏览器访问 `http://192.168.1.100:8080` 即可。

---

## 方案三：Ngrok 临时公网（无需服务器）

```powershell
# 1. 下载 ngrok: https://ngrok.com/download
# 2. 注册免费账号 → 获取 authtoken
ngrok config add-authtoken YOUR_TOKEN

# 3. 启动
python -m http.server 8080 --directory "c:\Users\Administrator\Desktop\python_hw\output"
# 另一个终端:
ngrok http 8080
```

Ngrok 给你一个公网 URL（如 `https://abc123.ngrok.io`），任何人可访问。

---

## 性能参考（1 核 2G VPS + Nginx）

| 并发人数 | 响应时间 | 说明 |
|----------|---------|------|
| 10 | < 50ms | 秒开 |
| 50 | < 100ms | 流畅 |
| 100 | < 200ms | 正常 |
| 500+ | < 1s | 需要 CDN |

> 课堂展示 10-100 人完全没压力。

---

## 安全建议

- Cloudflare 打开 Proxy 可隐藏服务器真实 IP
- 纯静态文件无注入风险，无需额外安全配置
- 如需 HTTPS：Cloudflare 一键开启 SSL（Flexible 模式即可）
