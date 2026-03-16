#!/bin/bash
# 币安交易系统 - Web界面启动脚本

echo "🚀 启动币安交易系统可视化界面..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到Python3，请先安装Python3"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建Python虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📦 安装依赖包..."
pip install --upgrade pip
pip install -r requirements_web.txt

# 启动Web界面
echo "🌐 启动Web服务器..."
echo "📊 访问地址: http://localhost:5000"
echo "📈 实时数据: WebSocket已启用"
echo "🔄 按 Ctrl+C 停止服务"

python web_interface.py