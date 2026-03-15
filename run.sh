#!/bin/bash
# 币安交易系统启动脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 函数定义
print_header() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║               币安交易系统启动器                          ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_success() {
    echo -e "${GREEN}[✓] $1${NC}"
}

print_error() {
    echo -e "${RED}[✗] $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}[!] $1${NC}"
}

print_info() {
    echo -e "${BLUE}[i] $1${NC}"
}

# 检查环境
check_environment() {
    print_info "检查运行环境..."
    
    # 检查Python
    if ! command -v python3 &> /dev/null; then
        print_error "未找到Python3，请先安装Python3"
        exit 1
    fi
    
    # 检查虚拟环境
    if [ -d "venv" ]; then
        print_info "检测到虚拟环境，正在激活..."
        source venv/bin/activate
        print_success "虚拟环境已激活"
    fi
    
    # 检查依赖
    print_info "检查Python依赖..."
    if ! python3 -c "import pandas, numpy, talib, binance" 2>/dev/null; then
        print_warning "缺少Python依赖，正在安装..."
        pip install -r requirements.txt
        print_success "依赖安装完成"
    fi
    
    # 检查配置文件
    if [ ! -f "config/config.yaml" ]; then
        print_error "配置文件 config/config.yaml 不存在"
        print_info "请复制 config/config.yaml.example 并修改"
        exit 1
    fi
    
    # 检查数据目录
    mkdir -p data logs backtest
    
    print_success "环境检查完成"
}

# 启动Redis
start_redis() {
    print_info "检查Redis服务..."
    
    if ! command -v redis-cli &> /dev/null; then
        print_warning "Redis未安装，跳过Redis检查"
        return 0
    fi
    
    if ! redis-cli ping &> /dev/null; then
        print_warning "Redis未运行，尝试启动..."
        
        if [[ "$OSTYPE" == "darwin"* ]]; then
            brew services start redis
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            sudo systemctl start redis
        fi
        
        sleep 2
        
        if redis-cli ping &> /dev/null; then
            print_success "Redis已启动"
        else
            print_warning "Redis启动失败，系统将使用SQLite存储"
        fi
    else
        print_success "Redis已在运行"
    fi
}

# 显示系统信息
show_system_info() {
    print_info "系统信息："
    echo "----------------------------------------"
    echo "Python版本: $(python3 --version | cut -d' ' -f2)"
    echo "工作目录: $(pwd)"
    echo "配置文件: config/config.yaml"
    echo "数据目录: data/"
    echo "日志目录: logs/"
    echo "----------------------------------------"
}

# 选择运行模式
select_mode() {
    echo ""
    print_info "请选择运行模式："
    echo "1) 完整交易系统"
    echo "2) 数据采集器"
    echo "3) 策略回测"
    echo "4) 模拟交易"
    echo "5) 系统监控"
    echo "6) 退出"
    echo ""
    
    read -p "请输入选项 (1-6): " mode
    
    case $mode in
        1)
            run_full_system
            ;;
        2)
            run_data_collector
            ;;
        3)
            run_backtest
            ;;
        4)
            run_paper_trading
            ;;
        5)
            run_monitoring
            ;;
        6)
            print_info "退出系统"
            exit 0
            ;;
        *)
            print_error "无效选项"
            select_mode
            ;;
    esac
}

# 运行完整系统
run_full_system() {
    print_header
    print_info "启动完整交易系统..."
    
    # 检查API密钥
    if grep -q "YOUR_API_KEY" config/config.yaml; then
        print_warning "检测到默认API密钥，请先更新配置文件"
        read -p "是否继续使用模拟模式？(y/n): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            print_info "请编辑 config/config.yaml 后重新启动"
            exit 0
        fi
    fi
    
    # 启动Redis
    start_redis
    
    # 显示配置摘要
    print_info "配置摘要："
    python3 -c "
import yaml
with open('config/config.yaml', 'r') as f:
    config = yaml.safe_load(f)
    
symbols = config['binance']['symbols']
mode = config['trading']['mode']
balance = config['trading']['paper_balance']
strategies = [k for k, v in config['strategies'].items() if v.get('enabled', True)]

print(f'交易对: {len(symbols)}个')
print(f'交易模式: {mode}')
print(f'模拟余额: {balance} USDT')
print(f'启用策略: {len(strategies)}个')
"
    
    echo ""
    print_warning "按 Ctrl+C 停止系统"
    echo ""
    
    # 启动主控制器
    python3 main_controller.py
}

# 运行数据采集器
run_data_collector() {
    print_info "启动数据采集器..."
    python3 data_collector.py
}

# 运行回测
run_backtest() {
    print_info "启动策略回测..."
    
    if [ ! -f "backtest/backtester.py" ]; then
        print_error "回测模块不存在"
        print_info "请先创建 backtest/backtester.py"
        return 1
    fi
    
    python3 backtest/backtester.py
}

# 运行模拟交易
run_paper_trading() {
    print_info "启动模拟交易..."
    
    # 修改配置为模拟模式
    python3 -c "
import yaml
with open('config/config.yaml', 'r') as f:
    config = yaml.safe_load(f)

config['trading']['mode'] = 'paper'
config['binance']['api_key'] = 'paper_trading'
config['binance']['api_secret'] = 'paper_trading'

with open('config/config.yaml', 'w') as f:
    yaml.dump(config, f, default_flow_style=False)

print('已切换到模拟交易模式')
"
    
    python3 main_controller.py
}

# 运行系统监控
run_monitoring() {
    print_info "启动系统监控..."
    
    if [ ! -f "monitor/dashboard.py" ]; then
        print_error "监控面板不存在"
        print_info "请先创建 monitor/dashboard.py"
        return 1
    fi
    
    python3 monitor/dashboard.py
}

# 清理日志
clean_logs() {
    print_info "清理旧日志..."
    find logs/ -name "*.log" -type f -mtime +7 -delete
    print_success "日志清理完成"
}

# 备份数据
backup_data() {
    print_info "备份数据..."
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_DIR="backup/backup_$TIMESTAMP"
    
    mkdir -p $BACKUP_DIR
    cp -r data/ $BACKUP_DIR/
    cp -r logs/ $BACKUP_DIR/
    cp config/config.yaml $BACKUP_DIR/
    
    print_success "数据已备份到 $BACKUP_DIR"
}

# 主函数
main() {
    print_header
    
    # 检查环境
    check_environment
    
    # 显示系统信息
    show_system_info
    
    # 清理旧日志
    clean_logs
    
    # 显示菜单
    while true; do
        select_mode
        
        if [ $? -ne 0 ]; then
            print_error "运行失败"
        fi
        
        # 询问是否继续
        echo ""
        read -p "是否继续运行其他模式？(y/n): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            print_info "退出系统"
            
            # 询问是否备份
            read -p "是否备份数据？(y/n): " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                backup_data
            fi
            
            break
        fi
    done
}

# 处理参数
case "$1" in
    "install")
        ./install.sh
        ;;
    "data")
        check_environment
        run_data_collector
        ;;
    "backtest")
        check_environment
        run_backtest
        ;;
    "paper")
        check_environment
        run_paper_trading
        ;;
    "monitor")
        check_environment
        run_monitoring
        ;;
    "clean")
        clean_logs
        ;;
    "backup")
        backup_data
        ;;
    "help")
        echo "用法: $0 [command]"
        echo ""
        echo "命令:"
        echo "  install    安装系统"
        echo "  data       运行数据采集器"
        echo "  backtest   运行策略回测"
        echo "  paper      运行模拟交易"
        echo "  monitor    运行系统监控"
        echo "  clean      清理日志"
        echo "  backup     备份数据"
        echo "  help       显示帮助"
        echo ""
        echo "无参数: 启动交互式菜单"
        ;;
    *)
        # 无参数，运行主函数
        main
        ;;
esac