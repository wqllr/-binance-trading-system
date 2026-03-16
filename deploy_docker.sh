#!/bin/bash
# 币安交易系统 - Docker部署脚本
# 使用Docker Compose一键部署

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查是否为root用户
check_root() {
    if [[ $EUID -ne 0 ]]; then
        log_error "请使用root用户运行此脚本"
        exit 1
    fi
}

# 检查Docker是否安装
check_docker() {
    log_info "检查Docker环境..."
    
    if ! command -v docker &> /dev/null; then
        log_warning "Docker未安装，开始安装Docker..."
        install_docker
    else
        log_success "Docker已安装: $(docker --version)"
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_warning "Docker Compose未安装，开始安装..."
        install_docker_compose
    else
        log_success "Docker Compose已安装: $(docker-compose --version)"
    fi
}

# 安装Docker
install_docker() {
    log_info "安装Docker..."
    
    # 卸载旧版本
    yum remove -y docker docker-client docker-client-latest docker-common \
        docker-latest docker-latest-logrotate docker-logrotate docker-engine
    
    # 安装依赖
    yum install -y yum-utils device-mapper-persistent-data lvm2
    
    # 添加Docker仓库
    yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
    
    # 安装Docker
    yum install -y docker-ce docker-ce-cli containerd.io
    
    # 启动Docker
    systemctl enable --now docker
    
    # 验证安装
    docker --version
    
    log_success "Docker安装完成"
}

# 安装Docker Compose
install_docker_compose() {
    log_info "安装Docker Compose..."
    
    # 下载最新版本
    COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
    
    curl -L "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" \
        -o /usr/local/bin/docker-compose
    
    # 设置权限
    chmod +x /usr/local/bin/docker-compose
    
    # 创建符号链接
    ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose
    
    # 验证安装
    docker-compose --version
    
    log_success "Docker Compose安装完成"
}

# 创建Docker网络和卷
create_docker_resources() {
    log_info "创建Docker资源..."
    
    # 创建网络
    if ! docker network ls | grep -q binance-network; then
        docker network create binance-network
        log_success "创建网络: binance-network"
    else
        log_warning "网络 binance-network 已存在"
    fi
    
    # 创建数据卷
    if ! docker volume ls | grep -q binance-data; then
        docker volume create binance-data
        log_success "创建数据卷: binance-data"
    else
        log_warning "数据卷 binance-data 已存在"
    fi
    
    if ! docker volume ls | grep -q binance-logs; then
        docker volume create binance-logs
        log_success "创建日志卷: binance-logs"
    else
        log_warning "日志卷 binance-logs 已存在"
    fi
}

# 创建Docker Compose配置文件
create_docker_compose_config() {
    log_info "创建Docker Compose配置..."
    
    # 完整的docker-compose.yml
    cat > docker-compose.prod.yml << 'EOF'
version: '3.8'

services:
  # Redis缓存服务
  redis:
    image: redis:7-alpine
    container_name: binance-redis
    restart: unless-stopped
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD:-changeme123}
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    networks:
      - binance-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  # PostgreSQL数据库
  postgres:
    image: postgres:15-alpine
    container_name: binance-postgres
    restart: unless-stopped
    environment:
      POSTGRES_DB: binance_trading
      POSTGRES_USER: ${DB_USER:-binance}
      POSTGRES_PASSWORD: ${DB_PASSWORD:-changeme123}
    ports:
      - "5432:5432"
    volumes:
      - postgres-data:/var/lib/postgresql/data
      - ./init-db.sql:/docker-entrypoint-initdb.d/init.sql
    networks:
      - binance-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER:-binance}"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Web界面服务
  web:
    build:
      context: .
      dockerfile: Dockerfile.web
    container_name: binance-web
    restart: unless-stopped
    ports:
      - "5000:5000"
    environment:
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - REDIS_PASSWORD=${REDIS_PASSWORD:-changeme123}
      - DB_HOST=postgres
      - DB_PORT=5432
      - DB_USER=${DB_USER:-binance}
      - DB_PASSWORD=${DB_PASSWORD:-changeme123}
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY:-your-secret-key-here}
    volumes:
      - binance-data:/app/data
      - binance-logs:/app/logs
      - ./config:/app/config
    depends_on:
      redis:
        condition: service_healthy
      postgres:
        condition: service_healthy
    networks:
      - binance-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Nginx反向代理
  nginx:
    image: nginx:alpine
    container_name: binance-nginx
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
      - nginx-logs:/var/log/nginx
    depends_on:
      - web
    networks:
      - binance-network

  # 监控服务 (Prometheus + Grafana)
  monitoring:
    image: prom/prometheus:latest
    container_name: binance-monitoring
    restart: unless-stopped
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
      - '--storage.tsdb.retention.time=200h'
      - '--web.enable-lifecycle'
    networks:
      - binance-network

volumes:
  redis-data:
  postgres-data:
  binance-data:
  binance-logs:
  nginx-logs:
  prometheus-data:

networks:
  binance-network:
    driver: bridge
EOF

    # 创建环境变量文件
    cat > .env.prod << EOF
# 币安交易系统 - 生产环境配置

# 数据库配置
DB_HOST=postgres
DB_PORT=5432
DB_USER=binance
DB_PASSWORD=$(openssl rand -base64 32)

# Redis配置
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=$(openssl rand -base64 32)

# Web应用配置
FLASK_ENV=production
SECRET_KEY=$(openssl rand -base64 64)
DEBUG=0

# 交易配置
BINANCE_API_KEY=${BINANCE_API_KEY:-your_api_key_here}
BINANCE_API_SECRET=${BINANCE_API_SECRET:-your_api_secret_here}
TRADE_MODE=paper  # paper 或 live

# 网络配置
WEB_PORT=5000
NGINX_HTTP_PORT=80
NGINX_HTTPS_PORT=443
PROMETHEUS_PORT=9090
EOF

    # 创建Nginx配置
    cat > nginx.conf << 'EOF'
# 币安交易系统 - Nginx配置
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;

    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;

    # Gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/xml text/javascript 
               application/json application/javascript application/xml+rss 
               application/atom+xml image/svg+xml;

    # 上游服务
    upstream binance_web {
        server web:5000;
        keepalive 32;
    }

    # HTTP服务器 (重定向到HTTPS)
    server {
        listen 80;
        server_name _;
        
        # 重定向到HTTPS
        return 301 https://$host$request_uri;
    }

    # HTTPS服务器
    server {
        listen 443 ssl http2;
        server_name _;
        
        # SSL证书路径
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        
        # SSL配置
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;
        ssl_session_cache shared:SSL:10m;
        ssl_session_timeout 10m;
        
        # 安全头
        add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Referrer-Policy "strict-origin-when-cross-origin";
        
        # 静态文件
        location /static/ {
            alias /app/static/;
            expires 1y;
            add_header Cache-Control "public, immutable";
            access_log off;
        }
        
        # WebSocket支持
        location /socket.io/ {
            proxy_pass http://binance_web;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket超时设置
            proxy_read_timeout 86400;
            proxy_send_timeout 86400;
            
            # 缓冲区设置
            proxy_buffering off;
        }
        
        # 健康检查
        location /health {
            proxy_pass http://binance_web/health;
            access_log off;
        }
        
        # 应用主入口
        location / {
            proxy_pass http://binance_web;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # 超时设置
            proxy_connect_timeout 300;
            proxy_send_timeout 300;
            proxy_read_timeout 300;
            
            # 缓冲区设置
            proxy_buffering off;
            proxy_buffer_size 4k;
            proxy_buffers 8 4k;
        }
    }
}
EOF

    # 创建Prometheus配置
    cat > prometheus.yml << 'EOF'
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'binance-web'
    static_configs:
      - targets: ['web:5000']
        labels:
          service: 'binance-web'
          environment: 'production'

  - job_name: 'redis'
    static_configs:
      - targets: ['redis:9121']
        labels:
          service: 'redis'
          environment: 'production'

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:9187']
        labels:
          service: 'postgres'
          environment: 'production'

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']
        labels:
          service: 'node-exporter'
          environment: 'production'
EOF

    log_success "Docker Compose配置创建完成"
}

# 构建和启动服务
build_and_start_services() {
    log_info "构建和启动Docker服务..."
    
    # 构建镜像
    log_info "构建Web服务镜像..."
    docker-compose -f docker-compose.prod.yml build
    
    # 启动服务
    log_info "启动所有服务..."
    docker-compose -f docker-compose.prod.yml up -d
    
    # 等待服务启动
    log_info "等待服务启动..."
    sleep 10
    
    # 检查服务状态
    log_info "检查服务状态..."
    docker-compose -f docker-compose.prod.yml ps
    
    log_success "Docker服务启动完成"
}

# 配置防火墙（Docker版本）
configure_firewall_docker() {
    log_info "配置防火墙..."
    
    # 开放必要端口
    firewall-cmd --permanent --add-port=80/tcp
    firewall-cmd --permanent --add-port=443/tcp
    firewall-cmd --permanent --add-port=5000/tcp
    firewall-cmd --reload
    
    log_success "防火墙配置完成"
}

# 显示部署信息
show_deploy_info() {
    echo ""
    echo "================================================"
    echo "🎉 币安交易系统Docker部署完成！"
    echo "================================================"
    echo ""
    echo "🐳 容器服务："
    echo "   Web界面:    http://localhost:5000"
    echo "   Nginx代理:  http://localhost:80 -> https"
    echo "   Redis:      端口 6379"
    echo "   PostgreSQL: 端口 5432"
    echo "   监控面板:   http://localhost:9090"
    echo ""
    echo "🔧 管理命令："
    echo "   查看日志:   docker-compose -f docker-compose.prod.yml logs -f"
    echo "   重启服务:   docker-compose -f docker-compose.prod.yml restart"
    echo "   停止服务:   docker-compose -f docker-compose.prod.yml down"
    echo "   更新服务:   docker-compose -f docker-compose.prod.yml up -d --build"
    echo ""
    echo "🌐 公网访问："
    echo "   临时测试:   http://$(curl -s ifconfig.me):5000"
    echo "   生产环境:   配置域名和SSL证书后通过Nginx访问"
    echo ""
    echo "📝 配置文件："
    echo "   环境变量:   .env.prod"
    echo "   Docker配置: docker-compose.prod.yml"
    echo "   Nginx配置:  nginx.conf"
    echo ""
    echo "⚠️  重要提示："
    echo "   1. 修改 .env.prod 中的默认密码"
    echo "   2. 配置SSL证书到 ./ssl/ 目录"
    echo "   3. 设置正确的BINANCE_API_KEY和BINANCE_API_SECRET"
    echo ""
    echo "================================================"
    echo ""
}

# 主函数
main() {
    log_info "开始部署币安交易系统..."
    log_info "部署模式: Docker Compose部署"
    echo ""
    
    # 执行部署步骤
    check_root
    check_docker
    create_docker_resources
    create_docker_compose_config
    configure_firewall_docker
    build_and_start_services
    
    show_deploy_info
    
    log_success "部署完成！"
}

# 执行主函数
main "$@"