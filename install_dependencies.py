#!/usr/bin/env python3
"""
安装依赖脚本
用于快速安装所有必要的Python包
"""

import subprocess
import sys
import os

def run_command(cmd, description):
    """运行命令并显示进度"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  ✅ 完成")
            return True
        else:
            print(f"  ❌ 失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"  ❌ 异常: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始安装币安交易系统依赖")
    print("="*60)
    
    # 检查Python版本
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print(f"❌ Python版本过低: {python_version.major}.{python_version.minor}")
        print("需要Python 3.8或更高版本")
        return False
    
    print(f"✅ Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # 升级pip
    run_command("python3 -m pip install --upgrade pip", "升级pip")
    
    # 安装核心依赖
    dependencies = [
        "pandas>=1.5.0",
        "numpy>=1.23.0",
        "pyyaml>=6.0",
        "websocket-client>=1.5.0",
        "python-binance>=1.0.19",
        "sqlalchemy>=2.0.0",
        "redis>=5.0.0",
        "fastapi>=0.100.0",
        "uvicorn>=0.23.0",
        "pydantic>=2.0.0",
        "matplotlib>=3.7.0",
        "seaborn>=0.12.0",
        "scikit-learn>=1.3.0",
        "loguru>=0.7.0",
        "colorama>=0.4.6",
        "rich>=13.0.0",
        "python-dotenv>=1.0.0",
        "schedule>=1.2.0",
        "ccxt>=4.2.0",
        "backtrader>=1.9.0"
    ]
    
    print("\n📦 安装核心依赖...")
    for dep in dependencies:
        if not run_command(f"pip install {dep}", f"安装 {dep}"):
            print(f"⚠️  依赖安装失败: {dep}")
    
    # 创建requirements.txt
    print("\n📄 创建requirements.txt...")
    with open('requirements.txt', 'w') as f:
        for dep in dependencies:
            f.write(f"{dep}\n")
    
    print("✅ requirements.txt已创建")
    
    # 检查TA-LIB
    print("\n🔧 检查TA-LIB...")
    try:
        import talib
        print("✅ TA-LIB已安装")
    except ImportError:
        print("⚠️  TA-LIB未安装")
        print("    Ubuntu/Debian: sudo apt-get install ta-lib")
        print("    macOS: brew install ta-lib")
        print("    Windows: 下载安装包从 http://ta-lib.org/")
    
    # 验证安装
    print("\n🧪 验证安装...")
    modules_to_check = [
        ('pandas', 'pd'),
        ('numpy', 'np'),
        ('yaml', 'yaml'),
        ('websocket', 'websocket'),
        ('binance', 'binance'),
        ('sqlalchemy', 'sqlalchemy'),
        ('fastapi', 'fastapi'),
        ('pydantic', 'pydantic')
    ]
    
    all_passed = True
    for module_name, import_name in modules_to_check:
        try:
            __import__(module_name)
            print(f"  ✅ {module_name}")
        except ImportError:
            print(f"  ❌ {module_name} 未安装")
            all_passed = False
    
    # 生成安装报告
    print("\n" + "="*60)
    print("📊 安装报告")
    print("="*60)
    
    if all_passed:
        print("🎉 所有核心依赖安装成功！")
        print("\n下一步操作：")
        print("1. 运行 ./install.sh 完成系统安装")
        print("2. 编辑 config/config.yaml 配置文件")
        print("3. 运行 ./run.sh 启动交易系统")
        print("\n💡 提示：首次运行建议使用模拟交易模式")
        return True
    else:
        print("⚠️  部分依赖安装失败")
        print("请手动安装缺失的依赖包")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)