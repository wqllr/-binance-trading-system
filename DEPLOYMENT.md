# 🚀 币安交易系统 - 部署指南

本文档提供币安交易系统的完整部署方案，包含三种部署方式。

## 📋 部署方案对比

| 方案 | 难度 | 适合场景 | 优点 | 缺点 |
|------|------|----------|------|------|
| **传统部署** | ⭐⭐⭐⭐ | 生产环境 | 稳定性高，性能好 | 配置复杂 |
| **Docker部署** | ⭐⭐ | 快速测试/开发 | 部署简单，环境隔离 | 资源占用稍高 |
| **自动化一键部署** | ⭐ | 初学者/快速上线 | 全自动，包含监控备份 | 定制性较差 |

## 📦 环境要求

### 最低要求
- **CPU**: 2核
- **内存**: 2GB
- **硬盘**: 20GB
- **操作系统**: CentOS 7+/Ubuntu 18.04+/OpenCloudOS

### 推荐配置
- **CPU**: 4核
- **内存**: 4GB
- **硬盘**: 50GB
- **操作系统**: CentOS 8/Ubuntu 20.04

## 🛠️ 方案A：传统部署（生产环境推荐）

### 1. 准备服务器
```bash
# 更新系统
yum update -y  # CentOS/OpenCloudOS
# 或
apt update && apt upgrade -y  # Ubuntu/Debian
```

### 2. 运行部署脚本
```bash
# 进入项目目录
cd binance_trading_system

# 给脚本执行权限
chmod +x deploy_traditional.sh

# 运行部署脚本（需要root权限）
sudo ./deploy_traditional.sh
```

### 3. 部署流程
脚本会自动执行以下步骤：
1. ✅ 检查系统环境
2. ✅ 安装系统依赖
3. ✅ 创建应用用户
4. ✅ 部署应用代码
5. ✅ 安装Python依赖
6. ✅ 配置Systemd服务
7. ✅ 配置Nginx反向代理
8. ✅ 配置防火墙
9. ✅ 配置日志轮转
10. ✅ 启动所有服务

### 4. 验证部署
```bash
# 检查服务状态
systemctl status binance-web
systemctl status binance-trading
systemctl status nginx
systemctl status redis

# 检查端口监听
netstat -tuln | grep -E ':(5000|80|6379)'

# 测试Web访问
curl http://localhost:5000/health
```

## 🐳 方案B：Docker部署（快速测试）

### 1. 安装Docker和Docker Compose
```bash
# 如果未安装Docker，运行：
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. 运行部署脚本
```bash
# 进入项目目录
cd binance_trading_system

# 给脚本执行权限
chmod +x deploy_docker.sh

# 运行部署脚本（需要root权限）
sudo ./deploy_docker.sh
```

### 3. 部署流程
脚本会自动执行以下步骤：
1. ✅ 检查Docker环境
2. ✅ 安装Docker（如未安装）
3. ✅ 创建Docker网络和卷
4. ✅ 创建Docker Compose配置
5. ✅ 配置防火墙
6. ✅ 构建和启动服务

### 4. 验证部署
```bash
# 检查容器状态
docker-compose -f docker-compose.prod.yml ps

# 查看容器日志
docker-compose -f docker-compose.prod.yml logs -f web

# 测试Web访问
curl http://localhost:5000
```

### 5. 管理命令
```bash
# 启动服务
docker-compose -f docker-compose.prod.yml up -d

# 停止服务
docker-compose -f docker-compose.prod.yml down

# 重启服务
docker-compose -f docker-compose.prod.yml restart

# 查看日志
docker-compose -f docker-compose.prod.yml logs -f

# 更新服务
docker-compose -f docker-compose.prod.yml up -d --build
```

## 🤖 方案C：自动化一键部署（初学者推荐）

### 1. 运行自动化脚本
```bash
# 进入项目目录
cd binance_trading_system

# 给脚本执行权限
chmod +x deploy_auto.sh

# 运行部署脚本（需要root权限）
sudo ./deploy_auto.sh
```

### 2. 部署流程
脚本会自动执行以下步骤：
1. ✅ 检查系统要求
2. ✅ 安装基础依赖
3. ✅ 配置系统优化
4. ✅ 创建应用目录结构
5. ✅ 部署应用代码
6. ✅ 设置Python虚拟环境
7. ✅ 创建应用配置文件
8. ✅ 配置数据库（PostgreSQL）
9. ✅ 配置Redis
10. ✅ 配置Systemd服务
11. ✅ 配置Nginx
12. ✅ 配置防火墙
13. ✅ 配置监控和日志
14. ✅ 启动所有服务

### 3. 验证部署
```bash
# 运行监控脚本检查状态
/opt/binance/trading-system/scripts/monitor.sh

# 检查服务状态
systemctl status binance-web

# 测试Web访问
curl http://localhost:5000
```

## 🔧 部署后配置

### 1. 配置币安API密钥
```bash
# 编辑配置文件
vim /opt/binance/trading-system/config/app.config

# 修改以下部分：
[binance]
api_key = "你的API密钥"
api_secret = "你的API密钥"
trade_mode = "paper"  # 测试模式，改为"live"启用实盘交易
```

### 2. 配置SSL证书（HTTPS）
```bash
# 使用Let's Encrypt获取免费证书
sudo yum install -y certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期证书
sudo certbot renew --dry-run
```

### 3. 配置数据库备份
```bash
# 编辑备份脚本
vim /opt/binance/trading-system/scripts/backup.sh

# 添加数据库备份
pg_dump -U binance binance_trading > backup_$(date +%Y%m%d).sql
```

## 📊 监控和维护

### 1. 系统监控
```bash
# 查看系统资源
htop
df -h
free -h

# 查看服务日志
journalctl -u binance-web -f
tail -f /opt/binance/trading-system/logs/app.log
```

### 2. 性能监控
```bash
# 安装监控工具
yum install -y nmon iftop iotop

# 实时监控
nmon
iftop
iotop
```

### 3. 定期维护
```bash
# 清理日志
find /opt/binance/trading-system/logs -name "*.log" -mtime +30 -delete

# 更新系统
yum update -y

# 重启服务（每月一次）
systemctl restart binance-web
systemctl restart binance-trading
```

## 🔍 故障排除

### 常见问题1：端口被占用
```bash
# 查看占用端口的进程
lsof -i :5000

# 杀死进程
kill -9 <PID>

# 或者修改应用端口
vim /opt/binance/trading-system/config/app.config
# 修改 port = 5001
```

### 常见问题2：数据库连接失败
```bash
# 检查PostgreSQL状态
systemctl status postgresql-15

# 检查连接
psql -U binance -d binance_trading -h localhost

# 查看PostgreSQL日志
tail -f /var/lib/pgsql/15/data/log/postgresql-*.log
```

### 常见问题3：Redis连接失败
```bash
# 检查Redis状态
systemctl status redis

# 测试Redis连接
redis-cli -a your_password ping

# 查看Redis日志
tail -f /var/log/redis/redis.log
```

### 常见问题4：Nginx配置错误
```bash
# 测试Nginx配置
nginx -t

# 查看Nginx错误日志
tail -f /var/log/nginx/error.log

# 重启Nginx
systemctl restart nginx
```

## 🔒 安全建议

### 1. 防火墙配置
```bash
# 只开放必要端口
firewall-cmd --permanent --remove-service=ssh
firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="你的IP" port port="22" protocol="tcp" accept'
firewall-cmd --reload
```

### 2. 用户权限
```bash
# 创建专用用户
useradd -r -s /bin/false binance

# 设置目录权限
chown -R binance:binance /opt/binance
chmod 750 /opt/binance
```

### 3. 定期更新
```bash
# 设置自动安全更新
yum install -y yum-cron
systemctl enable --now yum-cron

# 或使用unattended-upgrades（Ubuntu）
apt install -y unattended-upgrades
dpkg-reconfigure unattended-upgrades
```

## 📞 支持与帮助

### 1. 查看文档
```bash
# 查看项目文档
cat README.md
cat WEB_INTERFACE.md
cat DEPLOYMENT.md
```

### 2. 查看日志
```bash
# 应用日志
tail -f /opt/binance/trading-system/logs/app.log

# 系统日志
journalctl -u binance-web -f

# Nginx日志
tail -f /var/log/nginx/binance-access.log
```

### 3. 获取帮助
- **GitHub Issues**: https://github.com/wqllr/-binance-trading-system/issues
- **查看错误代码**: 查看 `/opt/binance/trading-system/logs/error.log`
- **系统状态**: 运行 `/opt/binance/trading-system/scripts/monitor.sh`

## 🎯 下一步

### 1. 配置域名和HTTPS
- 购买域名
- 配置DNS解析
- 安装SSL证书
- 配置Nginx HTTPS

### 2. 设置监控告警
- 配置Prometheus + Grafana
- 设置邮件/短信告警
- 配置自动伸缩

### 3. 实现高可用
- 部署多节点集群
- 配置负载均衡
- 设置数据库主从复制

### 4. 优化性能
- 配置Redis集群
- 优化数据库索引
- 启用CDN加速

---

**🚀 部署完成！现在可以通过浏览器访问你的币安交易系统了！**

访问地址: `http://你的服务器IP`

如果有任何问题，请查看日志文件或运行监控脚本进行诊断。