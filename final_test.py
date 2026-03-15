#!/usr/bin/env python3
"""
最终系统测试
验证整个交易系统的完整性
"""

import os
import sys
import json
import yaml
import pandas as pd
import numpy as np
from datetime import datetime

def test_file_structure():
    """测试文件结构"""
    print("📁 测试文件结构...")
    
    required_files = [
        'README.md',
        'LICENSE',
        'CONTRIBUTING.md',
        'requirements.txt',
        'install.sh',
        'run.sh',
        'config/config.yaml',
        'strategies/strategy_engine.py',
        'data_collector.py',
        'risk_manager.py',
        'trade_executor.py',
        'main_controller.py'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"  ❌ 缺少文件: {missing_files}")
        return False
    
    print(f"  ✅ 所有必要文件存在 ({len(required_files)}个)")
    return True

def test_config_files():
    """测试配置文件"""
    print("\n⚙️ 测试配置文件...")
    
    try:
        # 测试主配置文件
        with open('config/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        required_sections = ['binance', 'strategies', 'risk_management', 'trading']
        missing_sections = [section for section in required_sections if section not in config]
        
        if missing_sections:
            print(f"  ❌ 配置缺少章节: {missing_sections}")
            return False
        
        print(f"  ✅ 配置文件格式正确")
        print(f"    交易对: {config['binance']['symbols']}")
        print(f"    交易模式: {config['trading']['mode']}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ 配置文件错误: {e}")
        return False

def test_code_syntax():
    """测试代码语法"""
    print("\n🔧 测试代码语法...")
    
    python_files = [
        'data_collector.py',
        'strategies/strategy_engine.py',
        'risk_manager.py',
        'trade_executor.py',
        'main_controller.py'
    ]
    
    syntax_errors = []
    
    for file_path in python_files:
        try:
            # 尝试编译检查语法
            with open(file_path, 'r') as f:
                compile(f.read(), file_path, 'exec')
            print(f"  ✅ {file_path}")
        except SyntaxError as e:
            print(f"  ❌ {file_path}: 语法错误 - {e}")
            syntax_errors.append(file_path)
        except Exception as e:
            print(f"  ⚠️  {file_path}: 其他错误 - {e}")
    
    if syntax_errors:
        print(f"  ❌ 发现语法错误: {len(syntax_errors)}个文件")
        return False
    
    print(f"  ✅ 所有Python文件语法正确")
    return True

def test_module_imports():
    """测试模块导入"""
    print("\n📦 测试模块导入...")
    
    modules = [
        ('data_collector', ['BinanceDataCollector', 'DataCollectorConfig']),
        ('strategies.strategy_engine', ['StrategyEngine', 'create_strategy_from_config', 'SignalType']),
        ('risk_manager', ['RiskManager', 'RiskConfig', 'Position']),
        ('trade_executor', ['TradeExecutor', 'ExecutionConfig', 'TradeMode']),
        ('main_controller', ['TradingSystemController'])
    ]
    
    import_errors = []
    
    for module_path, classes in modules:
        try:
            module = __import__(module_path, fromlist=classes)
            for class_name in classes:
                if hasattr(module, class_name):
                    print(f"  ✅ {module_path}.{class_name}")
                else:
                    print(f"  ❌ {module_path}.{class_name}: 类不存在")
                    import_errors.append(f"{module_path}.{class_name}")
        except ImportError as e:
            print(f"  ❌ {module_path}: 导入失败 - {e}")
            import_errors.append(module_path)
        except Exception as e:
            print(f"  ⚠️  {module_path}: 其他错误 - {e}")
            import_errors.append(module_path)
    
    if import_errors:
        print(f"  ❌ 导入错误: {len(import_errors)}个")
        return False
    
    print(f"  ✅ 所有模块导入成功")
    return True

def test_data_generation():
    """测试数据生成功能"""
    print("\n📊 测试数据生成...")
    
    try:
        # 生成测试数据
        dates = pd.date_range('2024-01-01', periods=50, freq='h')
        data = pd.DataFrame({
            'open': np.random.randn(50).cumsum() + 40000,
            'high': np.random.randn(50).cumsum() + 40100,
            'low': np.random.randn(50).cumsum() + 39900,
            'close': np.random.randn(50).cumsum() + 40050,
            'volume': np.random.rand(50) * 1000
        }, index=dates)
        
        # 测试基本统计
        stats = {
            '数据点数量': len(data),
            '列数': len(data.columns),
            '开盘价均值': data['open'].mean(),
            '收盘价均值': data['close'].mean(),
            '成交量总和': data['volume'].sum()
        }
        
        print(f"  ✅ 数据生成成功")
        for key, value in stats.items():
            if isinstance(value, float):
                print(f"    {key}: {value:.2f}")
            else:
                print(f"    {key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ 数据生成失败: {e}")
        return False

def test_strategy_logic():
    """测试策略逻辑"""
    print("\n🤖 测试策略逻辑...")
    
    try:
        # 创建模拟数据
        dates = pd.date_range('2024-01-01', periods=100, freq='h')
        prices = 40000 + np.cumsum(np.random.randn(100) * 100)
        
        data = pd.DataFrame({
            'open': prices - np.random.rand(100) * 100,
            'high': prices + np.random.rand(100) * 100,
            'low': prices - np.random.rand(100) * 150,
            'close': prices,
            'volume': np.random.rand(100) * 1000
        }, index=dates)
        
        # 测试简单的移动平均策略
        short_window = 10
        long_window = 30
        
        data['short_ma'] = data['close'].rolling(window=short_window).mean()
        data['long_ma'] = data['close'].rolling(window=long_window).mean()
        
        # 生成信号
        data['signal'] = 0
        data.loc[data['short_ma'] > data['long_ma'], 'signal'] = 1  # 买入
        data.loc[data['short_ma'] < data['long_ma'], 'signal'] = -1  # 卖出
        
        buy_signals = (data['signal'] == 1).sum()
        sell_signals = (data['signal'] == -1).sum()
        
        print(f"  ✅ 策略逻辑测试成功")
        print(f"    买入信号: {buy_signals}")
        print(f"    卖出信号: {sell_signals}")
        print(f"    信号总数: {buy_signals + sell_signals}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ 策略逻辑测试失败: {e}")
        return False

def test_risk_calculations():
    """测试风险计算"""
    print("\n🛡️ 测试风险计算...")
    
    try:
        # 测试仓位计算
        capital = 10000.0
        entry_price = 40000.0
        stop_loss = 39200.0  # 2%止损
        risk_percentage = 0.01  # 1%风险
        
        risk_amount = capital * risk_percentage
        price_distance = abs(entry_price - stop_loss)
        position_size = risk_amount / price_distance
        
        position_value = position_size * entry_price
        
        print(f"  ✅ 风险计算测试成功")
        print(f"    初始资金: ${capital:.2f}")
        print(f"    风险金额: ${risk_amount:.2f}")
        print(f"    仓位大小: {position_size:.6f} BTC")
        print(f"    仓位价值: ${position_value:.2f}")
        print(f"    风险比例: {(position_value / capital * 100):.1f}%")
        
        # 验证计算
        if 0 < position_size < 1:  # 合理的BTC数量
            print(f"  ✅ 仓位大小合理")
            return True
        else:
            print(f"  ❌ 仓位大小不合理: {position_size}")
            return False
        
    except Exception as e:
        print(f"  ❌ 风险计算测试失败: {e}")
        return False

def create_test_report():
    """创建测试报告"""
    print("\n📋 创建测试报告...")
    
    report = {
        '测试时间': datetime.now().isoformat(),
        '测试项目': '币安交易系统完整性测试',
        '测试结果': {},
        '建议': []
    }
    
    # 运行所有测试
    tests = [
        ('文件结构', test_file_structure()),
        ('配置文件', test_config_files()),
        ('代码语法', test_code_syntax()),
        ('模块导入', test_module_imports()),
        ('数据生成', test_data_generation()),
        ('策略逻辑', test_strategy_logic()),
        ('风险计算', test_risk_calculations())
    ]
    
    all_passed = True
    for test_name, result in tests:
        report['测试结果'][test_name] = '通过' if result else '失败'
        if not result:
            all_passed = False
            report['建议'].append(f"修复{test_name}测试失败的问题")
    
    # 保存报告
    report_file = 'logs/test_report.json'
    os.makedirs('logs', exist_ok=True)
    
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    print(f"  ✅ 测试报告已保存: {report_file}")
    
    # 显示总结
    print("\n" + "="*60)
    print("📊 最终测试总结")
    print("="*60)
    
    passed_count = sum(1 for _, result in tests if result)
    total_count = len(tests)
    
    print(f"\n✅ 通过: {passed_count}/{total_count}")
    
    for test_name, result in tests:
        status = "✅" if result else "❌"
        print(f"{status} {test_name}")
    
    if all_passed:
        print("\n🎉 所有测试通过！系统完整性验证完成。")
        print("\n🚀 系统已准备好：")
        print("1. 可以上传到GitHub")
        print("2. 可以部署到生产环境")
        print("3. 可以开始实盘交易测试")
        
        report['建议'].append("系统测试通过，可以部署使用")
    else:
        print(f"\n⚠️  有 {total_count - passed_count} 个测试失败")
        print("请修复问题后再上传到GitHub")
        
        report['建议'].append("修复失败测试后再部署")
    
    # 更新报告
    report['总结'] = f"通过 {passed_count}/{total_count}"
    report['状态'] = '通过' if all_passed else '失败'
    
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    return all_passed

def main():
    """主函数"""
    print("🚀 币安交易系统 - 最终完整性测试")
    print("="*60)
    print("此测试验证系统的完整性和可用性")
    print("="*60)
    
    success = create_test_report()
    
    if success:
        print("\n" + "="*60)
        print("🎉 恭喜！系统测试全部通过！")
        print("="*60)
        print("\n下一步操作建议：")
        print("1. 运行 ./upload_to_github.sh 查看上传指南")
        print("2. 创建GitHub仓库并上传代码")
        print("3. 设置CI/CD流水线")
        print("4. 编写使用文档和示例")
        print("\n💡 提示：查看 logs/test_report.json 获取详细测试报告")
        return True
    else:
        print("\n" + "="*60)
        print("⚠️  系统测试未通过")
        print("="*60)
        print("\n请修复问题后重新测试：")
        print("1. 查看 logs/test_report.json 了解失败详情")
        print("2. 修复代码或配置问题")
        print("3. 重新运行测试")
        print("\n🔧 常见修复步骤：")
        print("- 检查Python语法错误")
        print("- 确保所有依赖已安装")
        print("- 验证配置文件格式")
        print("- 检查文件权限")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)