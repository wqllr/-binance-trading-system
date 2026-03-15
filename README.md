# 🚀 币安交易系统

[![CI/CD Pipeline](https://github.com/YOUR_USERNAME/binance-trading-system/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/binance-trading-system/actions/workflows/ci.yml)
[![Codecov](https://codecov.io/gh/YOUR_USERNAME/binance-trading-system/branch/main/graph/badge.svg)](https://codecov.io/gh/YOUR_USERNAME/binance-trading-system)
[![PyPI version](https://badge.fury.io/py/binance-trading-system.svg)](https://pypi.org/project/binance-trading-system/)
[![Python Versions](https://img.shields.io/pypi/pyversions/binance-trading-system.svg)](https://pypi.org/project/binance-trading-system/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/YOUR_USERNAME/binance-trading-system.svg)](https://github.com/YOUR_USERNAME/binance-trading-system/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/YOUR_USERNAME/binance-trading-system.svg)](https://github.com/YOUR_USERNAME/binance-trading-system/network)
[![GitHub issues](https://img.shields.io/github/issues/YOUR_USERNAME/binance-trading-system.svg)](https://github.com/YOUR_USERNAME/binance-trading-system/issues)
[![Docker Pulls](https://img.shields.io/docker/pulls/YOUR_USERNAME/binance-trading-system.svg)](https://hub.docker.com/r/YOUR_USERNAME/binance-trading-system)

一个完整的币安加密货币交易系统，支持实时数据采集、策略交易、风险管理和自动执行。

## ✨ 特性

- 📊 **实时数据采集**：WebSocket实时数据流，支持交易数据、K线、深度数据
- 🤖 **多策略引擎**：MA交叉、RSI、布林带等经典策略，支持自定义策略
- 🛡️ **风险管理**：仓位管理、止损止盈、风险控制、资金管理
- ⚡ **交易执行**：支持实盘交易和模拟交易，自动订单管理
- 📈 **回测系统**：历史数据回测，策略性能评估
- 📊 **监控面板**：实时监控系统状态和交易表现
- 🔧 **模块化设计**：易于扩展和维护

## 📋 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                   币安完整交易系统                        │
├─────────────────────────────────────────────────────────┤
│ 1. 数据采集层   2. 策略引擎层   3. 风险管理层   4. 执行层  │
└─────────────────────────────────────────────────────────┘
```

### 核心模块

1. **数据采集器** (`data_collector.py`)
   - WebSocket实时数据流
   - 多数据源支持（Redis/SQLite/MySQL）
   - 历史数据获取

2. **策略引擎** (`strategies/strategy_engine.py`)
   - 技术指标策略（MA、RSI、布林带）
   - 机器学习策略
   - 信号生成和处理

3. **风险管理器** (`risk_manager.py`)
   - 仓位管理
   - 止损止盈
   - 风险控制
   - 资金管理

4. **交易执行器** (`trade_executor.py`)
   - 实盘交易
   - 模拟交易
   - 订单管理
   - 执行监控

5. **主控制器** (`main_controller.py`)
   - 系统集成
   - 流程控制
   - 状态管理

## 🚀 快速开始

### 1. 安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/binance-trading-system.git
cd binance-trading-system

# 运行安装脚本
./install.sh

# 或手动安装
pip install -r requirements.txt
```

### 2. 配置

1. 复制配置文件：
```bash
cp config/config.yaml.example config/config.yaml
```

2. 编辑配置文件：
```yaml
binance:
  api_key: "YOUR_API_KEY"
  api_secret: "YOUR_API_SECRET"
  symbols:
    - "BTCUSDT"
    - "ETHUSDT"
    
trading:
  mode: "paper"  # paper 或 live
  paper_balance: 10000
```

3. 获取币安API密钥：
   - 访问 [Binance](https://www.binance.com/)
   - 创建API密钥（建议启用只读权限）
   - 复制API Key和Secret Key到配置文件

### 3. 运行

```bash
# 启动完整系统
./run.sh

# 或指定模式
./run.sh paper      # 模拟交易
./run.sh data       # 仅数据采集
./run.sh backtest   # 策略回测
```

## 📊 使用指南

### 数据采集

```python
from data_collector import BinanceDataCollector, DataCollectorConfig

config = DataCollectorConfig(
    api_key="your_api_key",
    api_secret="your_api_secret",
    symbols=["BTCUSDT", "ETHUSDT"]
)

collector = BinanceDataCollector(config)
await collector.initialize()

# 获取历史数据
historical_data = await collector.get_historical_data(
    symbol="BTCUSDT",
    interval="1h",
    limit=1000
)
```

### 策略交易

```python
from strategies.strategy_engine import StrategyEngine, create_strategy_from_config

# 创建策略引擎
engine = StrategyEngine()

# 添加策略
strategy_config = {
    'name': 'MA交叉策略',
    'type': 'ma_crossover',
    'enabled': True,
    'symbols': ['BTCUSDT'],
    'params': {
        'short_window': 10,
        'long_window': 30
    }
}

strategy = create_strategy_from_config(strategy_config)
engine.register_strategy(strategy)

# 运行策略
signals = engine.run_strategies()
```

### 风险管理

```python
from risk_manager import RiskManager, RiskConfig

risk_config = RiskConfig(
    max_position_size=0.1,
    max_daily_loss=0.05,
    stop_loss=0.02,
    take_profit=0.03
)

risk_manager = RiskManager(risk_config)

# 计算仓位大小
position_size = risk_manager.calculate_position_size(
    symbol="BTCUSDT",
    entry_price=40000,
    stop_loss_price=39200
)
```

### 交易执行

```python
from trade_executor import TradeExecutor, ExecutionConfig

exec_config = ExecutionConfig(
    mode="paper",  # 模拟交易
    paper_balance={"USDT": 10000}
)

executor = TradeExecutor(exec_config)
await executor.connect()

# 下单
order = await executor.place_order(
    symbol="BTCUSDT",
    side="BUY",
    order_type="MARKET",
    quantity=0.01
)
```

## 🔧 配置说明

### 主要配置项

```yaml
# config/config.yaml

binance:
  api_key: ""           # API密钥
  api_secret: ""        # API密钥
  symbols:              # 交易对列表
    - "BTCUSDT"
    - "ETHUSDT"
    - "BNBUSDT"

strategies:
  ma_crossover:         # MA交叉策略
    enabled: true
    short_window: 10
    long_window: 30
    
  rsi_strategy:         # RSI策略
    enabled: true
    period: 14
    oversold: 30
    overbought: 70

risk_management:
  max_position_size: 0.1    # 最大仓位比例
  max_daily_loss: 0.05      # 最大日亏损
  stop_loss: 0.02           # 止损比例
  take_profit: 0.03         # 止盈比例

trading:
  mode: "paper"             # paper 或 live
  paper_balance: 10000      # 模拟账户余额
  fee_rate: 0.001           # 手续费率
```

## 📈 策略开发

### 创建自定义策略

```python
from strategies.strategy_engine import BaseStrategy, Signal, SignalType
import talib

class CustomStrategy(BaseStrategy):
    def __init__(self, config):
        super().__init__(config)
        self.param1 = config.params.get('param1', 14)
        
    def calculate_signals(self, data):
        # 计算技术指标
        data['rsi'] = talib.RSI(data['close'], timeperiod=self.param1)
        
        # 生成信号
        latest = data.iloc[-1]
        if latest['rsi'] < 30:
            return [Signal(
                symbol=self.symbols[0],
                signal_type=SignalType.BUY,
                strength=0.8,
                price=latest['close'],
                timestamp=pd.Timestamp.now(),
                strategy_name=self.name
            )]
        return []
```

### 策略回测

```bash
# 创建回测脚本
python3 backtest/custom_backtest.py \
    --strategy ma_crossover \
    --symbol BTCUSDT \
    --start 2024-01-01 \
    --end 2024-12-31 \
    --initial_capital 10000
```

## 🛡️ 风险管理

### 风险控制策略

1. **仓位管理**
   - 单笔交易风险不超过总资金的1%
   - 总敞口不超过30%
   - 最大同时持仓5个

2. **止损止盈**
   - 默认止损2%
   - 默认止盈3%
   - 支持追踪止损

3. **风险监控**
   - 日亏损不超过5%
   - 连续亏损不超过3次
   - 实时风险警报

## 📊 监控和日志

### 日志系统

```bash
# 查看实时日志
tail -f logs/trading_system.log

# 查看错误日志
grep "ERROR" logs/trading_system.log

# 查看交易记录
cat logs/trades.json
```

### 系统监控

```bash
# 启动监控面板
./run.sh monitor

# 或使用Web界面
python3 monitor/web_dashboard.py
```

## 🔄 部署

### 生产环境部署

1. **使用Docker**
```bash
# 构建镜像
docker build -t binance-trading-system .

# 运行容器
docker run -d \
  --name trading-system \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  binance-trading-system
```

2. **使用Systemd**
```bash
# 创建服务文件
sudo cp systemd/trading-system.service /etc/systemd/system/

# 启动服务
sudo systemctl start trading-system
sudo systemctl enable trading-system
```

### 备份和恢复

```bash
# 备份数据
./run.sh backup

# 恢复数据
tar -xzf backup/backup_20240101_120000.tar.gz -C /
```

## 🧪 测试

### 单元测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试
python -m pytest tests/test_strategies.py

# 生成测试报告
python -m pytest --cov=. --cov-report=html
```

### 集成测试

```bash
# 模拟交易测试
python3 tests/integration_test.py --mode paper

# 性能测试
python3 tests/performance_test.py --duration 3600
```

## 📚 API文档

### 数据API

```python
# 获取实时价格
GET /api/v1/price/{symbol}

# 获取K线数据
GET /api/v1/klines/{symbol}?interval=1h&limit=100

# 获取账户信息
GET /api/v1/account
```

### 交易API

```python
# 下单
POST /api/v1/order
{
    "symbol": "BTCUSDT",
    "side": "BUY",
    "type": "MARKET",
    "quantity": 0.01
}

# 查询订单
GET /api/v1/order/{order_id}

# 取消订单
DELETE /api/v1/order/{order_id}
```

## 🤝 贡献

欢迎贡献代码！请阅读[贡献指南](CONTRIBUTING.md)。

1. Fork项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看[LICENSE](LICENSE)文件了解详情。

## ⚠️ 风险提示

1. **加密货币交易具有高风险**，可能导致资金损失
2. **仅使用风险资金**进行交易
3. **充分测试策略**后再投入实盘
4. **定期备份数据**和配置文件
5. **监控系统运行**状态

## 📞 支持

- 问题反馈：[GitHub Issues](https://github.com/yourusername/binance-trading-system/issues)
- 文档：[Wiki](https://github.com/yourusername/binance-trading-system/wiki)
- 讨论：[Discussions](https://github.com/yourusername/binance-trading-system/discussions)

## 🎯 路线图

- [ ] 机器学习策略集成
- [ ] 多交易所支持
- [ ] Web交易界面
- [ ] 移动端应用
- [ ] 社区策略市场

---

**祝您交易顺利！** 🚀

> 注意：本系统为教育目的开发，实际交易前请充分测试和理解风险。