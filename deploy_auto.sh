#!/bin/bash
# 币安交易系统 - 自动化一键部署脚本
# 全自动部署，包含监控、日志、备份

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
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

log_step() {
    echo -e "${CYAN}[STEP]${NC} $1"
}

log_debug() {
    echo -e "${MAGENTA}[DEBUG]${NC} $1"
}

# 横幅显示
show_banner() {
    clear
    echo ""
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║                                                          ║"
    echo "║   🚀 币安交易系统 - 自动化一键部署                      ║"
    echo "║                                                          ║"
    echo "║   全自动部署生产环境，包含监控、日志、备份              ║"
    echo "║                                                          ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo ""
}

# 检查系统要求
check_requirements() {
    log_step "检查系统要求..."
    
    # 检查操作系统
    if [ -f /etc/redhat-release ]; then
        OS="centos"
        OS_VERSION=$(cat /etc/redhat-release | grep -oE '[0-9]+\.[0-9]+' | head -1)
    elif [ -f /etc/opencloudos-release ]; then
        OS="opencloudos"
        OS_VERSION=$(cat /etc/opencloudos-release | grep -oE '[0-9]+\.[0-9]+' | head -1)
    elif [ -f /etc/debian_version ]; then
        OS="debian"
        OS_VERSION=$(cat /etc/debian_version)
    else
        log_error "不支持的操作系统"
        exit 1
    fi
    
    log_info "操作系统: $OS $OS_VERSION"
    
    # 检查内存
    MEM_TOTAL=$(free -m | awk '/^Mem:/{print $2}')
    if [ $MEM_TOTAL -lt 1024 ]; then
        log_warning "内存较低 (${MEM_TOTAL}MB)，建议至少 1GB"
    else
        log_info "系统内存: ${MEM_TOTAL}MB"
    fi
    
    # 检查磁盘空间
    DISK_FREE=$(df -h / | awk 'NR==2 {print $4}')
    log_info "磁盘可用空间: $DISK_FREE"
    
    # 检查Python
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | awk '{print $2}')
        log_info "Python版本: $PYTHON_VERSION"
    else
        log_error "Python3未安装"
        exit 1
    fi
    
    log_success "系统要求检查通过"
}

# 安装基础依赖
install_base_deps() {
    log_step "安装基础依赖..."
    
    if [ "$OS" == "centos" ] || [ "$OS" == "opencloudos" ]; then
        yum install -y epel-release
        yum install -y git wget curl vim tmux htop net-tools \
            lsof telnet nc tar gzip zip unzip bzip2 \
            python3-pip python3-devel gcc make \
            openssl openssl-devel ca-certificates \
            cronie logrotate rsync
            
    elif [ "$OS" == "debian" ]; then
        apt-get update
        apt-get install -y git wget curl vim tmux htop net-tools \
            lsof telnet netcat-openbsd tar gzip zip unzip bzip2 \
            python3-pip python3-dev build-essential \
            openssl libssl-dev ca-certificates \
            cron logrotate rsync
    fi
    
    log_success "基础依赖安装完成"
}

# 配置系统优化
configure_system_optimization() {
    log_step "配置系统优化..."
    
    # 增加文件描述符限制
    cat >> /etc/security/limits.conf << EOF
* soft nofile 65536
* hard nofile 65536
* soft nproc 65536
* hard nproc 65536
EOF
    
    # 优化内核参数
    cat >> /etc/sysctl.conf << EOF
# 网络优化
net.core.somaxconn = 65535
net.ipv4.tcp_max_syn_backlog = 65535
net.core.netdev_max_backlog = 65535
net.ipv4.tcp_syncookies = 1
net.ipv4.tcp_tw_reuse = 1
net.ipv4.tcp_tw_recycle = 0
net.ipv4.tcp_fin_timeout = 30
net.ipv4.tcp_keepalive_time = 1200
net.ipv4.ip_local_port_range = 10000 65000

# 内存优化
vm.swappiness = 10
vm.vfs_cache_pressure = 50
EOF
    
    # 应用内核参数
    sysctl -p
    
    log_success "系统优化配置完成"
}

# 创建应用目录结构
create_app_structure() {
    log_step "创建应用目录结构..."
    
    APP_BASE="/opt/binance"
    APP_DIR="$APP_BASE/trading-system"
    
    # 创建目录
    mkdir -p $APP_DIR/{data,logs,config,backup,certs,scripts}
    mkdir -p $APP_DIR/static/{css,js,images}
    mkdir -p $APP_DIR/templates
    
    # 设置权限
    chmod 755 $APP_BASE
    chmod 755 $APP_DIR
    
    # 创建必要的空文件
    touch $APP_DIR/logs/app.log
    touch $APP_DIR/logs/error.log
    touch $APP_DIR/logs/access.log
    
    log_info "应用目录: $APP_DIR"
    log_success "应用目录结构创建完成"
}

# 部署应用代码
deploy_app_code() {
    log_step "部署应用代码..."
    
    APP_DIR="/opt/binance/trading-system"
    
    # 复制所有文件
    log_info "复制应用文件..."
    cp -r ./* $APP_DIR/
    
    # 确保执行权限
    chmod +x $APP_DIR/*.sh
    chmod +x $APP_DIR/scripts/*.sh 2>/dev/null || true
    
    log_success "应用代码部署完成"
}

# 安装Python虚拟环境和依赖
setup_python_environment() {
    log_step "设置Python环境..."
    
    APP_DIR="/opt/binance/trading-system"
    
    cd $APP_DIR
    
    # 创建虚拟环境
    log_info "创建Python虚拟环境..."
    python3 -m venv venv
    
    # 激活虚拟环境
    source venv/bin/activate
    
    # 升级pip
    log_info "升级pip..."
    pip install --upgrade pip
    
    # 安装依赖
    log_info "安装Python依赖..."
    pip install -r requirements.txt
    pip install -r requirements_web.txt
    
    # 安装生产环境依赖
    log_info "安装生产环境依赖..."
    pip install gunicorn gevent psycopg2-binary redis
    
    log_success "Python环境设置完成"
}

# 创建应用配置文件
create_app_config() {
    log_step "创建应用配置文件..."
    
    APP_DIR="/opt/binance/trading-system"
    CONFIG_DIR="$APP_DIR/config"
    
    # 主配置文件
    cat > $CONFIG_DIR/app.config << EOF
# 币安交易系统 - 应用配置

[app]
name = "Binance Trading System"
version = "1.0.0"
environment = "production"
debug = false
secret_key = "$(openssl rand -base64 32)"

[database]
host = "localhost"
port = 5432
name = "binance_trading"
user = "binance"
password = "$(openssl rand -base64 32)"
pool_size = 10
max_overflow = 20

[redis]
host = "localhost"
port = 6379
password = "$(openssl rand -base64 32)"
db = 0
pool_size = 10

[binance]
api_key = "${BINANCE_API_KEY:-your_api_key_here}"
api_secret = "${BINANCE_API_SECRET:-your_api_secret_here}"
trade_mode = "paper"  # paper 或 live

[web]
host = "0.0.0.0"
port = 5000
workers = 4
threads = 2
timeout = 300

[logging]
level = "INFO"
format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
file = "/opt/binance/trading-system/logs/app.log"
max_size = 10485760  # 10MB
backup_count = 10
EOF

    # 环境变量文件
    cat > $APP_DIR/.env << EOF
# 币安交易系统 - 环境变量
APP_NAME="Binance Trading System"
APP_ENV="production"
APP_DEBUG="false"
APP_SECRET="$(openssl rand -base64 64)"

# 数据库
DB_HOST="localhost"
DB_PORT="5432"
DB_NAME="binance_trading"
DB_USER="binance"
DB_PASS="$(openssl rand -base64 32)"

# Redis
REDIS_HOST="localhost"
REDIS_PORT="6379"
REDIS_PASS="$(openssl rand -base64 32)"

# Binance
BINANCE_API_KEY="\${BINANCE_API_KEY}"
BINANCE_API_SECRET="\${BINANCE_API_SECRET}"
TRADE_MODE="paper"
EOF

    log_success "应用配置文件创建完成"
}

# 配置数据库（PostgreSQL）
setup_database() {
    log_step "配置数据库..."
    
    # 检查PostgreSQL是否安装
    if ! command -v psql &> /dev/null; then
        log_info "安装PostgreSQL..."
        
        if [ "$OS" == "centos" ] || [ "$OS" == "opencloudos" ]; then
            yum install -y https://download.postgresql.org/pub/repos/yum/reporpms/EL-7-x86_64/pgdg-redhat-repo-latest.noarch.rpm
            yum install -y postgresql15-server postgresql15-contrib
            
            # 初始化数据库
            /usr/pgsql-15/bin/postgresql-15-setup initdb
            
            # 启动服务
            systemctl enable --now postgresql-15
            
        elif [ "$OS" == "debian" ]; then
            apt-get install -y postgresql-15 postgresql-contrib
        fi
    fi
    
    # 获取数据库密码
    DB_PASS=$(grep -oP 'password = "\K[^"]+' /opt/binance/trading-system/config/app.config | head -1)
    
    # 创建数据库和用户
    log_info "创建数据库用户..."
    sudo -u postgres psql << EOF
CREATE USER binance WITH PASSWORD '$DB_PASS';
CREATE DATABASE binance_trading OWNER binance;
GRANT ALL PRIVILEGES ON DATABASE binance_trading TO binance;
\c binance_trading
GRANT ALL ON SCHEMA public TO binance;
EOF
    
    # 配置PostgreSQL
    PG_CONF="/var/lib/pgsql/15/data/postgresql.conf"
    if [ -f "$PG_CONF" ]; then
        sed -i "s/#listen_addresses = 'localhost'/listen_addresses = '*'/" $PG_CONF
        sed -i "s/#port = 5432/port = 5432/" $PG_CONF
    fi
    
    # 配置访问控制
    PG_HBA="/var/lib/pgsql/15/data/pg_hba.conf"
    if [ -f "$PG_HBA" ]; then
        echo "host    all             all             0.0.0.0/0               md5" >> $PG_HBA
    fi
    
    # 重启PostgreSQL
    systemctl restart postgresql-15
    
    log_success "数据库配置完成"
}

# 配置Redis
setup_redis() {
    log_step "配置Redis..."
    
    # 获取Redis密码
    REDIS_PASS=$(grep -oP 'password = "\K[^"]+' /opt/binance/trading-system/config/app.config | tail -1)
    
    # 配置Redis
    REDIS_CONF="/etc/redis.conf"
    if [ -f "$REDIS_CONF" ]; then
        # 设置密码
        sed -i "s/# requirepass foobared/requirepass $REDIS_PASS/" $REDIS_CONF
        
        # 允许远程访问
        sed -i "s/bind 127.0.0.1/#bind 127.0.0.1/" $REDIS_CONF
        
        # 启用持久化
        sed -i "s/save 900 1/save 900 1/" $REDIS_CONF
        sed -i "s/save 300 10/save 300 10/" $REDIS_CONF
        sed -i "s/save 60 10000/save 60 10000/" $REDIS_CONF
    fi
    
    # 重启Redis
    systemctl enable --now redis
    systemctl restart redis
    
    log_success "Redis配置完成"
}

# 配置Systemd服务
configure_systemd_services() {
    log_step "配置Systemd服务..."
    
    # Web服务
    cat > /etc/systemd/system/binance-web.service << EOF
[Unit]
Description=Binance Trading System Web Interface
After=network.target postgresql-15.service redis.service
Requires=postgresql-15.service redis.service
Wants=network.target

[Service]
Type=simple
User=binance
Group=binance
WorkingDirectory=/opt/binance/trading-system
Environment="PATH=/opt/binance/trading-system/venv/bin"
EnvironmentFile=/opt/binance/trading-system/.env
ExecStart=/opt/binance/trading-system/venv/bin/gunicorn \
    --bind 0.0.0.0:5000 \
    --workers 4 \
    --threads 2 \
    --timeout 300 \
    --access-logfile /opt/binance/trading-system/logs/access.log \
    --error-logfile /opt/binance/trading-system/logs/error.log \
    --log-level info \
    web_interface:app
Restart=always
RestartSec=10
StartLimitInterval=60
StartLimitBurst=5
LimitNOFILE=65536
LimitNPROC=65536
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=binance-web

# 安全设置
PrivateTmp=true
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/binance/trading-system/logs /opt/binance/trading-system/data

[Install]
WantedBy=multi-user.target
EOF

    # 交易系统服务
    cat > /etc/systemd/system/binance-trading.service << EOF
[Unit]
Description=Binance Trading System Core
After=network.target postgresql-15.service redis.service
Requires=postgresql-15.service redis.service
Wants=network.target

[Service]
Type=simple
User=binance
Group=binance
WorkingDirectory=/opt/binance/trading-system
Environment="PATH=/opt/binance/trading-system/venv/bin"
EnvironmentFile=/opt/binance/trading-system/.env
ExecStart=/opt/binance/trading-system/venv/bin/python main_controller.py
Restart=always
RestartSec=10
StartLimitInterval=60
StartLimitBurst=5
LimitNOFILE=65536
LimitNPROC=65536
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=binance-trading

# 安全设置
PrivateTmp=true
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/binance/trading-system/logs /opt/binance/trading-system/data

[Install]
WantedBy=multi-user.target
EOF

    # 重新加载systemd
    systemctl daemon-reload
    
    log_success "Systemd服务配置完成"
}

# 配置Nginx
configure_nginx() {
    log_step "配置Nginx..."
    
    # 安装Nginx
    if ! command -v nginx &> /dev/null; then
        log_info "安装Nginx..."
        
        if [ "$OS" == "centos" ] || [ "$OS" == "opencloudos" ]; then
            yum install -y nginx
        elif [ "$OS" == "debian" ]; then
            apt-get install -y nginx
        fi
    fi
    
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
    add_header Referrer-Policy "strict-origin-when-cross-origin";
    
    # 静态文件
    location /static/ {
        alias /opt/binance/trading-system/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
        access_log off;
    }
    
    # 健康检查
    location /health {
        proxy_pass http://binance_web/health;
        access_log off;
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
        
        # 缓冲区设置
        proxy_buffering off;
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
    
    # 启动Nginx
    systemctl enable --now nginx
    
    log_success "Nginx配置完成"
}

# 配置防火墙
configure_firewall() {
    log_step "配置防火墙..."
    
    # 开放端口
    firewall-cmd --permanent --add-service=http
    firewall-cmd --permanent --add-service=https
    firewall-cmd --permanent --add-port=5000/tcp
    firewall-cmd --permanent --add-port=5432/tcp
    firewall-cmd --permanent --add-port=6379/tcp
    firewall-cmd --reload
    
    log_success "防火墙配置完成"
}

# 配置监控和日志
configure_monitoring() {
    log_step "配置监控和日志..."
    
    APP_DIR="/opt/binance/trading-system"
    
    # 创建日志轮转配置
    cat > /etc/logrotate.d/binance-trading << EOF
/opt/binance/trading-system/logs/*.log {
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
    
    # 创建监控脚本
    cat > $APP_DIR/scripts/monitor.sh << 'EOF'
#!/bin/bash
# 币安交易系统 - 监控脚本

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 日志文件
LOG_FILE="/opt/binance/trading-system/logs/monitor.log"

# 记录日志
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> $LOG_FILE
}

# 检查服务状态
check_service() {
    SERVICE=$1
    if systemctl is-active --quiet $SERVICE; then
        echo -e "${GREEN}✓${NC} $SERVICE 运行正常"
        log "$SERVICE is running"
    else
        echo -e "${RED}✗${NC} $SERVICE 未运行"
        log "$SERVICE is not running"
        
        # 尝试重启服务
        systemctl restart $SERVICE
        log "Attempted to restart $SERVICE"
    fi
}

# 检查端口
check_port() {
    PORT=$1
    SERVICE=$2
    if netstat -tuln | grep -q ":$PORT "; then
        echo -e "${GREEN}✓${NC} 端口 $PORT ($SERVICE) 监听正常"
        log "Port $PORT ($SERVICE) is listening"
    else
        echo -e "${RED}✗${NC} 端口 $PORT ($SERVICE) 未监听"
        log "Port $PORT ($SERVICE) is not listening"
    fi
}

# 检查磁盘空间
check_disk() {
    THRESHOLD=80
    USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
    
    if [ $USAGE -gt $THRESHOLD ]; then
        echo -e "${YELLOW}⚠${NC} 磁盘使用率: ${USAGE}% (超过 ${THRESHOLD}%)"
        log "Disk usage is ${USAGE}% (above ${THRESHOLD}%)"
    else
        echo -e "${GREEN}✓${NC} 磁盘使用率: ${USAGE}%"
        log "Disk usage is ${USAGE}%"
    fi
}

# 检查内存使用
check_memory() {
    THRESHOLD=90
    USAGE=$(free | awk '/^Mem:/ {print int($3/$2 * 100)}')
    
    if [ $USAGE -gt $THRESHOLD ]; then
        echo -e "${YELLOW}⚠${NC} 内存使用率: ${USAGE}% (超过 ${THRESHOLD}%)"
        log "Memory usage is ${USAGE}% (above ${THRESHOLD}%)"
    else
        echo -e "${GREEN}✓${NC} 内存使用率: ${USAGE}%"
        log "Memory usage is ${USAGE}%"
    fi
}

# 主函数
main() {
    echo "🔍 开始系统监控检查..."
    echo ""
    
    # 检查服务
    echo "📊 服务状态检查:"
    check_service binance-web
    check_service binance-trading
    check_service nginx
    check_service postgresql-15
    check_service redis
    echo ""
    
    # 检查端口
    echo "🔌 端口监听检查:"
    check_port 5000 "Web服务"
    check_port 80 "Nginx"
    check_port 5432 "PostgreSQL"
    check_port 6379 "Redis"
    echo ""
    
    # 检查系统资源
    echo "💾 系统资源检查:"
    check_disk
    check_memory
    echo ""
    
    log "Monitoring check completed"
}

# 执行主函数
main "$@"
EOF
    
    chmod +x $APP_DIR/scripts/monitor.sh
    
    # 创建备份脚本
    cat > $APP_DIR/scripts/backup.sh << 'EOF'
#!/bin/bash
# 币安交易系统 - 备份脚本

# 备份目录
BACKUP_DIR="/opt/binance/trading-system/backup"
DATE=$(date '+%Y%m%d_%H%M%S')
BACKUP_FILE="$BACKUP_DIR/backup_$DATE.tar.gz"

# 创建备份目录
mkdir -p $BACKUP_DIR

# 执行备份
echo "📦 开始备份币安交易系统..."
tar -czf $BACKUP_FILE \
    /opt/binance/trading-system/data \
    /opt/binance/trading-system/config \
    /opt/binance/trading-system/logs \
    2>/dev/null

# 检查备份是否成功
if [ $? -eq 0 ]; then
    echo "✅ 备份完成: $BACKUP_FILE"
    
    # 清理旧备份（保留最近7天）
    find $BACKUP_DIR -name "backup_*.tar.gz" -mtime +7 -delete
    echo "🧹 已清理7天前的旧备份"
else
    echo "❌ 备份失败"
    exit 1
fi
EOF
    
    chmod +x $APP_DIR/scripts/backup.sh
    
    # 创建定时任务
    (crontab -l 2>/dev/null; echo "*/5 * * * * /opt/binance/trading-system/scripts/monitor.sh >> /opt/binance/trading-system/logs/monitor-cron.log 2>&1") | crontab -
    (crontab -l 2>/dev/null; echo "0 2 * * * /opt/binance/trading-system/scripts/backup.sh >> /opt/binance/trading-system/logs/backup-cron.log 2>&1") | crontab -
    
    log_success "监控和日志配置完成"
}

# 启动所有服务
start_all_services() {
    log_step "启动所有服务..."
    
    # 启动数据库服务
    systemctl restart postgresql-15
    systemctl restart redis
    
    # 启动应用服务
    systemctl enable --now binance-web
    systemctl enable --now binance-trading
    
    # 重启Nginx
    systemctl restart nginx
    
    # 等待服务启动
    sleep 5
    
    # 检查服务状态
    echo ""
    log_info "服务状态检查:"
    systemctl status binance-web --no-pager | head -10
    echo ""
    systemctl status binance-trading --no-pager | head -10
    echo ""
    systemctl status nginx --no-pager | head -10
    
    log_success "所有服务已启动"
}

# 显示部署完成信息
show_completion_info() {
    echo ""
    echo "════════════════════════════════════════════════════════════"
    echo "🎉 币安交易系统部署完成！"
    echo "════════════════════════════════════════════════════════════"
    echo ""
    
    # 获取服务器IP
    SERVER_IP=$(curl -s ifconfig.me)
    
    echo "📊 部署摘要:"
    echo "   操作系统: $OS $OS_VERSION"
    echo "   应用目录: /opt/binance/trading-system"
    echo "   数据库: PostgreSQL (端口 5432)"
    echo "   缓存: Redis (端口 6379)"
    echo "   Web服务: Gunicorn + Flask (端口 5000)"
    echo "   代理: Nginx (端口 80)"
    echo ""
    
    echo "🌐 访问地址:"
    echo "   直接访问: http://$SERVER_IP:5000"
    echo "   通过Nginx: http://$SERVER_IP"
    echo ""
    
    echo "🔧 管理命令:"
    echo "   启动服务: systemctl start binance-web"
    echo "   停止服务: systemctl stop binance-web"
    echo "   重启服务: systemctl restart binance-web"
    echo "   查看日志: journalctl -u binance-web -f"
    echo "   监控脚本: /opt/binance/trading-system/scripts/monitor.sh"
    echo "   备份脚本: /opt/binance/trading-system/scripts/backup.sh"
    echo ""
    
    echo "📝 配置文件:"
    echo "   应用配置: /opt/binance/trading-system/config/app.config"
    echo "   环境变量: /opt/binance/trading-system/.env"
    echo "   Nginx配置: /etc/nginx/conf.d/binance-trading.conf"
    echo "   Systemd服务: /etc/systemd/system/binance-*.service"
    echo ""
    
    echo "⚠️  重要提示:"
    echo "   1. 修改配置文件中的默认密码"
    echo "   2. 配置真实的币安API密钥"
    echo "   3. 定期检查备份和监控日志"
    echo "   4. 考虑配置SSL证书启用HTTPS"
    echo ""
    
    echo "🔍 验证部署:"
    echo "   curl http://localhost:5000/health"
    echo "   systemctl status binance-web"
    echo "   ps aux | grep gunicorn"
    echo ""
    
    echo "════════════════════════════════════════════════════════════"
    echo "🚀 部署完成，现在可以通过浏览器访问系统！"
    echo "════════════════════════════════════════════════════════════"
    echo ""
}

# 主部署流程
main_deployment() {
    show_banner
    
    # 检查系统要求
    check_requirements
    
    # 安装基础依赖
    install_base_deps
    
    # 系统优化
    configure_system_optimization
    
    # 创建应用结构
    create_app_structure
    
    # 部署代码
    deploy_app_code
    
    # 设置Python环境
    setup_python_environment
    
    # 创建配置文件
    create_app_config
    
    # 配置数据库
    setup_database
    
    # 配置Redis
    setup_redis
    
    # 配置Systemd服务
    configure_systemd_services
    
    # 配置Nginx
    configure_nginx
    
    # 配置防火墙
    configure_firewall
    
    # 配置监控和日志
    configure_monitoring
    
    # 启动所有服务
    start_all_services
    
    # 显示完成信息
    show_completion_info
}

# 主函数
main() {
    log_info "开始自动化一键部署..."
    echo ""
    
    # 确认部署
    read -p "是否继续部署币安交易系统？(y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "部署已取消"
        exit 0
    fi
    
    # 执行部署
    main_deployment
    
    log_success "自动化部署完成！"
}

# 执行主函数
main "$@"