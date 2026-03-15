# 贡献指南

感谢您对币安交易系统的兴趣！我们欢迎各种形式的贡献。

## 🎯 如何贡献

### 1. 报告问题
- 使用 [GitHub Issues](https://github.com/yourusername/binance-trading-system/issues) 报告bug或提出建议
- 在创建issue前，请先搜索是否已有类似问题
- 提供详细的问题描述，包括：
  - 复现步骤
  - 期望行为
  - 实际行为
  - 相关截图或日志

### 2. 提交代码
1. Fork项目仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开Pull Request

### 3. 改进文档
- 修正拼写错误
- 改进文档结构
- 添加使用示例
- 翻译文档

## 📋 开发规范

### 代码风格
- 遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 规范
- 使用类型注解
- 添加适当的注释
- 保持函数简洁（不超过50行）

### 提交信息
使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：
```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

类型说明：
- `feat`: 新功能
- `fix`: bug修复
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建过程或辅助工具

示例：
```
feat(strategy): 添加机器学习策略支持

- 集成TensorFlow模型
- 添加特征工程模块
- 更新策略配置格式

Closes #123
```

### 测试要求
- 为新功能添加单元测试
- 确保所有测试通过
- 测试覆盖率不低于80%

## 🏗️ 项目结构

```
binance-trading-system/
├── config/              # 配置文件
├── data/               # 数据文件
├── logs/               # 日志文件
├── strategies/         # 策略模块
├── backtest/          # 回测模块
├── monitor/           # 监控模块
├── tests/             # 测试文件
├── docs/              # 文档
└── scripts/           # 脚本文件
```

## 🔧 开发环境设置

### 1. 克隆仓库
```bash
git clone https://github.com/yourusername/binance-trading-system.git
cd binance-trading-system
```

### 2. 安装依赖
```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -r requirements-dev.txt
```

### 3. 运行测试
```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_strategies.py

# 生成测试报告
pytest --cov=. --cov-report=html
```

## 📚 文档编写

### 代码文档
- 使用Google风格文档字符串
- 为所有公共API添加文档
- 提供使用示例

示例：
```python
def calculate_position_size(symbol: str, price: float, risk: float) -> float:
    """
    计算仓位大小。
    
    Args:
        symbol: 交易对符号
        price: 入场价格
        risk: 风险比例（0-1）
    
    Returns:
        仓位大小
        
    Examples:
        >>> calculate_position_size("BTCUSDT", 40000, 0.01)
        0.0025
    """
```

### 用户文档
- 在 `docs/` 目录下编写
- 使用Markdown格式
- 包含示例和截图

## 🧪 测试指南

### 单元测试
```python
# tests/test_strategies.py
import pytest
from strategies.strategy_engine import MACrossoverStrategy

def test_ma_crossover():
    strategy = MACrossoverStrategy(config)
    signals = strategy.calculate_signals(test_data)
    assert len(signals) > 0
```

### 集成测试
```python
# tests/integration_test.py
async def test_trading_flow():
    # 测试完整交易流程
    pass
```

### 性能测试
```python
# tests/performance_test.py
def test_strategy_performance():
    # 测试策略性能
    pass
```

## 🔍 代码审查

### 审查要点
1. **功能正确性**
   - 代码是否按预期工作？
   - 是否有边界情况处理？

2. **代码质量**
   - 是否遵循编码规范？
   - 是否有重复代码？
   - 是否添加了适当的注释？

3. **测试覆盖**
   - 是否有相应的测试？
   - 测试是否充分？

4. **文档更新**
   - 是否更新了相关文档？
   - 是否有使用示例？

### 审查流程
1. 创建Pull Request
2. 等待CI检查通过
3. 等待维护者审查
4. 根据反馈修改代码
5. 合并到主分支

## 🚀 发布流程

### 版本管理
使用 [Semantic Versioning](https://semver.org/)：
- MAJOR: 不兼容的API修改
- MINOR: 向下兼容的功能新增
- PATCH: 向下兼容的问题修复

### 发布步骤
1. 更新版本号
2. 更新CHANGELOG.md
3. 运行完整测试
4. 创建Git tag
5. 发布到PyPI

## 🤝 行为准则

### 我们的承诺
我们致力于为所有贡献者营造一个开放、友好的环境。

### 我们的标准
- 使用友好和包容的语言
- 尊重不同的观点和经验
- 接受建设性批评
- 关注社区的最佳利益

### 不可接受的行为
- 使用性暗示的语言或图像
- 挑衅、侮辱或贬损的评论
- 公开或私人的骚扰
- 未经明确许可发布他人的私人信息

## 📞 联系

- 问题反馈：[GitHub Issues](https://github.com/yourusername/binance-trading-system/issues)
- 讨论交流：[GitHub Discussions](https://github.com/yourusername/binance-trading-system/discussions)
- 邮件联系：your-email@example.com

## 🙏 致谢

感谢所有贡献者的付出！您的每一次贡献都让这个项目变得更好。

---

**让我们一起打造更好的交易系统！** 🚀