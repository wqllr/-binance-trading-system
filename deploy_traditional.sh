#!/bin/bash
# 币安交易系统 - 传统部署脚本
# 适用于生产环境部署（Python + Nginx + Systemd）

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

# 检查系统
check_system() {
    log_info "检查系统环境..."
    
    if [ -f /etc/redhat-release ]; then
        OS="centos"
    elif [ -f /etc/debian_version ]; then
        OS="debian"
    elif [ -f /etc/opencloudos-release ]; then
        OS="opencloudos"
    else
        log_error "不支持的操作系统"
        exit 1
    fi
    
    log_success "检测到系统: $OS"
}

# 安装系统依赖
install_system_deps() {
    log_info "安装系统依赖包..."
    
    if [ "$OS" == "centos" ] || [ "$OS" == "opencloudos" ]; then
        yum install -y epel-release
        yum install -y python3 python3-pip python3-devel gcc make \
            nginx supervisor redis \
            git wget curl vim tmux htop net-tools \
            firewalld policycoreutils-python-utils
    elif [ "$OS" == "debian" ]; then
        apt-get update
        apt-get install -y python3 python3-pip python3-dev build-essential \
            nginx supervisor redis-server \
            git wget curl vim tmux htop net-tools \
            ufw
    fi
    
    log_success "系统依赖安装完成"
}

# 创建应用用户
create_app_user() {
    log_info "创建应用用户..."
    
    if ! id -u binance >/dev/null 2>&1; then
        useradd -r -s /bin/false -m -d /opt/binance binance
        log_success "创建用户: binance"
    else
        log_warning "用户 binance 已存在"
    fi
}

# 部署应用代码
deploy_app_code() {
    log_info "部署应用代码..."
    
    APP_DIR="/opt/binance/trading-system"
    
    # 创建应用目录
    mkdir -p $APP_DIR
    chown -R binance:binance $APP_DIR
    
    # 复制当前目录的文件
    cp -r ./* $APP_DIR/
    
    # 设置权限
    chown -R binance:binance $APP_DIR
    chmod 755 $APP_DIR
    
    log_success "应用代码部署完成: $APP_DIR"
}

# 安装Python依赖
install_python_deps() {
    log_info "安装Python依赖..."
    
    APP_DIR="/opt/binance/trading-system"
    
    # 切换到应用目录
    cd $APP_DIR
    
    # 创建虚拟环境
    python3 -m venv venv
    source venv/bin/activate
    
    # 升级pip
    pip install --upgrade pip
    
    # 安装依赖
    pip install -r requirements.txt
    pip install -r requirements_web.txt
    
    # 安装gunicorn（用于生产环境）
    pip install gunicorn gevent
    
    log_success "Python依赖安装完成"
}

# 配置Systemd服务
configure_systemd() {
    log_info "配置Systemd服务..."
    
    # Web服务
    cat > /etc/systemd/system/binance-web.service << EOF
[Unit]
Description=Binance Trading System Web Interface
After=network.target redis.service
Requires=redis.service

[Service]
Type=simple
User=binance
Group=binance
WorkingDirectory=/opt/binance/trading-system
Environment="PATH=/opt/binance/trading-system/venv/bin"
ExecStart=/opt/binance/trading-system/venv/bin/python web_interface.py
Restart=always
RestartSec=10
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=binance-web

[Install]
WantedBy=multi-user.target
EOF

    # 交易系统服务
    cat > /etc/systemd/system/binance-trading.service << EOF
[Unit]
Description=Binance Trading System Core
After=network.target redis.service
Requires=redis.service

[Service]
Type=simple
User=binance
Group=binance
WorkingDirectory=/opt/binance/trading-system
Environment="PATH=/opt/binance/trading-system/venv/bin"
ExecStart=/opt/binance/trading-system/venv/bin/python main_controller.py
Restart=always
RestartSec=10
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=binance-trading

[Install]
WantedBy=multi-user.target
EOF

    # 重新加载systemd
    systemctl daemon-reload
    
    log_success "Systemd服务配置完成"
}

# 配置Nginx
configure_nginx() {
    log_info "配置Nginx反向代理..."
    
    # 创建Nginx配置
    cat > /etc/nginx/conf.d/binance-trading.conf << EOF
# 币安交易系统 - Nginx配置
upstream binance_web {
    server 127.0.0.1:5000;
    keepalive 32;
}

server {
    listen 80;
    server_name _;
    
    # 安全头
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    
    # 静态文件
    location /static/ {
        alias /opt/binance/trading-system/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # WebSocket支持
    location /socket.io/ {
        proxy_pass http://binance_web;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # WebSocket超时设置
        proxy_read_timeout 86400;
        proxy_send_timeout 86400;
    }
    
    # 应用主入口
    location / {
        proxy_pass http://binance_web;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # 超时设置
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
        proxy_read_timeout 300;
        
        # 缓冲区设置
        proxy_buffering off;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
    }
    
    # 访问日志
    access_log /var/log/nginx/binance-access.log;
    error_log /var/log/nginx/binance-error.log;
}
EOF

    # 测试Nginx配置
    nginx -t
    
    log_success "Nginx配置完成"
}

# 配置防火墙
configure_firewall() {
    log_info "配置防火墙..."
    
    if [ "$OS" == "centos" ] || [ "$OS" == "opencloudos" ]; then
        # 启动firewalld
        systemctl enable --now firewalld
        
        # 开放端口
        firewall-cmd --permanent --add-service=http
        firewall-cmd --permanent --add-service=https
        firewall-cmd --reload
        
        log_success "防火墙配置完成 (firewalld)"
        
    elif [ "$OS" == "debian" ]; then
        # 使用ufw
        ufw allow ssh
        ufw allow http
        ufw allow https
        ufw --force enable
        
        log_success "防火墙配置完成 (ufw)"
    fi
}

# 配置日志轮转
configure_logrotate() {
    log_info "配置日志轮转..."
    
    cat > /etc/logrotate.d/binance-trading << EOF
/var/log/binance-*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 640 binance binance
    sharedscripts
    postrotate
        systemctl reload binance-web > /dev/null 2>&1 || true
        systemctl reload binance-trading > /dev/null 2>&1 || true
    endscript
}
EOF
    
    log_success "日志轮转配置完成"
}

# 启动服务
start_services() {
    log_info "启动服务..."
    
    # 启动Redis
    systemctl enable --now redis
    
    # 启动Nginx
    systemctl enable --now nginx
    
    # 启动应用服务
    systemctl enable --now binance-web
    systemctl enable --now binance-trading
    
    # 检查服务状态
    sleep 3
    
    log_info "检查服务状态..."
    systemctl status redis --no-pager
    systemctl status nginx --no-pager
    systemctl status binance-web --no-pager
    systemctl status binance-trading --no-pager
    
    log_success "所有服务已启动"
}

# 显示部署信息
show_deploy_info() {
    echo ""
    echo "================================================"
    echo "🎉 币安交易系统部署完成！"
    echo "================================================"
    echo ""
    echo "📊 部署信息："
    echo "   应用目录: /opt/binance/trading-system"
    echo "   应用用户: binance"
    echo "   日志目录: /var/log/binance-*.log"
    echo ""
    echo "🚀 服务状态："
    echo "   Redis:     systemctl status redis"
    echo "   Nginx:     systemctl status nginx"
    echo "   Web界面:   systemctl status binance-web"
    echo "   交易系统:  systemctl status binance-trading"
    echo ""
    echo "🌐 访问地址："
    echo "   http://$(curl -s ifconfig.me)"
    echo "   或 http://服务器IP地址"
    echo ""
    echo "🔧 管理命令："
    echo "   查看日志:   journalctl -u binance-web -f"
    echo "   重启服务:   systemctl restart binance-web"
    echo "   停止服务:   systemctl stop binance-web"
    echo ""
    echo "📝 配置文件："
    echo "   Nginx:     /etc/nginx/conf.d/binance-trading.conf"
    echo "   Systemd:   /etc/systemd/system/binance-*.service"
    echo ""
    echo "================================================"
    echo ""
}

# 主函数
main() {
    log_info "开始部署币安交易系统..."
    log_info "部署模式: 传统部署 (Python + Nginx + Systemd)"
    echo ""
    
    # 执行部署步骤
    check_root
    check_system
    install_system_deps
    create_app_user
    deploy_app_code
    install_python_deps
    configure_systemd
    configure_nginx
    configure_firewall
    configure_logrotate
    start_services
    
    show_deploy_info
    
    log_success "部署完成！"
}

# 执行主函数
main "$@"