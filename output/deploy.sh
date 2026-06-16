#!/bin/bash
# =====================================
# 一键部署脚本 — 芝加哥 VPS (Ubuntu 24.04)
# 使用方法: bash deploy.sh
# =====================================
set -e

echo "=== 拉勾网招聘数据分析 — 一键部署 ==="
echo ""

# 1. 安装 Nginx
echo "[1/5] 安装 Nginx..."
sudo apt update -qq && sudo apt install -y nginx

# 2. 创建网站目录
echo "[2/5] 创建网站目录..."
sudo mkdir -p /var/www/job-report

# 3. 复制文件（假设当前在 output 目录下运行）
echo "[3/5] 部署网站文件..."
sudo cp -r ./* /var/www/job-report/
sudo chown -R www-data:www-data /var/www/job-report

# 4. 配置 Nginx
echo "[4/5] 配置 Nginx..."
sudo tee /etc/nginx/sites-available/job-report > /dev/null << 'NGINX'
server {
    listen 80;
    server_name _;

    root /var/www/job-report;
    index index.html;

    # 首页 + 报告 + 下载页
    location / {
        try_files $uri $uri/ =404;
    }

    # 静态文件缓存 1 小时
    location ~* \.(html|css|js|json|csv|ttf|md)$ {
        expires 1h;
        add_header Cache-Control "public, immutable";
    }

    # gzip 压缩
    gzip on;
    gzip_types text/html text/css application/javascript application/json text/csv text/plain;
    gzip_min_length 500;
}
NGINX

sudo ln -sf /etc/nginx/sites-available/job-report /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# 5. 启动
echo "[5/5] 测试配置 & 启动 Nginx..."
sudo nginx -t && sudo systemctl restart nginx

echo ""
echo "========================================="
echo "  ✅ 部署完成！"
echo ""
echo "  本地测试: curl http://localhost/"
echo "  外网访问: http://$(curl -s ifconfig.me)/"
echo ""
echo "  下一步: 在 Cloudflare DNS 添加 A 记录"
echo "  指向此服务器 IP: $(curl -s ifconfig.me)"
echo "========================================="
