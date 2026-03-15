#!/bin/bash
# 币安交易系统安装脚本

set -e

echo "🚀 开始安装币安交易系统..."

# 检查Python版本
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "Python版本: $PYTHON_VERSION"

# 检查是否在虚拟环境中
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  建议在虚拟环境中运行"
    read -p "是否创建虚拟环境？(y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        python3 -m venv venv
        source venv/bin/activate
        echo "虚拟环境已激活"
    fi
fi

# 安装依赖
echo "📦 安装依赖包..."
pip install --upgrade pip

# 检查TA-LIB依赖
if ! command -v ta-lib-config &> /dev/null; then
    echo "📋 检测到需要安装TA-LIB系统依赖..."
    
    # 根据系统类型安装
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        brew install ta-lib
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Ubuntu/Debian
        sudo apt-get update
        sudo apt-get install -y build-essential python3-dev
        wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
        tar -xzf ta-lib-0.4.0-src.tar.gz
        cd ta-lib/
        ./configure --prefix=/usr
        make
        sudo make install
        cd ..
        rm -rf ta-lib ta-lib-0.4.0-src.tar.gz
    else
        echo "❌ 不支持的操作系统: $OSTYPE"
        echo "请手动安装TA-LIB: http://ta-lib.org/"
        exit 1
    fi
fi

# 安装Python包
echo "📦 安装Python依赖..."
pip install -r requirements.txt

# 创建必要目录
echo "📁 创建目录结构..."
mkdir -p config data logs strategies backtest

# 复制配置文件示例
if [ ! -f "config/config.yaml" ]; then
    echo "📄 创建配置文件示例..."
    cp config/config.yaml.example config/config.yaml 2>/dev/null || echo "请手动创建config/config.yaml"
fi

# 创建环境文件示例
if [ ! -f ".env.example" ]; then
    echo "🔧 创建环境变量文件示例..."
    cat > .env.example << EOF
# 币安API配置
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here

# 数据库配置
DB_TYPE=sqlite
DB_PATH=data/trading.db

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# 交易模式
TRADE_MODE=paper  # paper 或 live
PAPER_BALANCE=10000

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=logs/trading.log
EOF
    echo "请复制 .env.example 为 .env 并填写您的配置"
fi

# 初始化数据库
echo "🗄️  初始化数据库..."
python3 -c "
import sqlite3
import os

db_path = 'data/trading.db'
if not os.path.exists('data'):
    os.makedirs('data')

conn = sqlite3.connect(db_path)
print('数据库已创建: {}'.format(db_path))
conn.close()
"

# 测试安装
echo "🧪 测试安装..."
python3 -c "
import sys
try:
    import pandas
    import numpy
    import talib
    from binance import Client
    print('✅ 核心依赖安装成功')
except ImportError as e:
    print(f'❌ 依赖安装失败: {e}')
    sys.exit(1)
"

# 设置执行权限
chmod +x run.sh
chmod +x start_trading.py

echo ""
echo "🎉 安装完成！"
echo ""
echo "下一步操作："
echo "1. 编辑 config/config.yaml 配置文件"
echo "2. 复制 .env.example 为 .env 并填写API密钥"
echo "3. 运行 ./run.sh 启动交易系统"
echo ""
echo "📚 文档："
echo "- 查看 README.md 获取详细使用说明"
echo "- 查看 docs/ 目录获取API文档"
echo ""
echo "💡 提示：首次运行建议使用模拟交易模式"

# 检查是否要安装Redis
read -p "是否安装Redis？(y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 安装Redis..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install redis
        brew services start redis
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get install -y redis-server
        sudo systemctl start redis
        sudo systemctl enable redis
    fi
    echo "✅ Redis已安装并启动"
fi

echo ""
echo "🚀 安装完成！可以开始交易了！"