# 🚀 币安交易系统 - 快速开始

## 1. 安装
```bash
# 克隆仓库
git clone <repository_url>
cd binance-trading-system

# 运行安装脚本
./install.sh

# 或手动安装
pip install -r requirements.txt
```

## 2. 配置
```bash
# 1. 复制配置文件
cp config/config.yaml.example config/config.yaml

# 2. 编辑配置文件
# 设置币安API密钥和交易对

# 3. 获取币安API
# 访问 https://www.binance.com/
# 创建API密钥（建议测试网）
```

## 3. 启动
```bash
# 启动完整系统
./run.sh

# 或选择模式
./run.sh paper      # 模拟交易
./run.sh data       # 仅数据采集
./run.sh backtest   # 策略回测
```

## 4. 测试
```bash
# 运行单元测试
python3 test_system.py

# 测试策略
python3 -c "
from strategies.strategy_engine import create_strategy_from_config
config = {'name': 'test', 'type': 'ma_crossover', 'symbols': ['BTCUSDT']}
strategy = create_strategy_from_config(config)
print('✅ 策略创建成功')
"
```

## 5. 监控
- 查看日志: `tail -f logs/trading_system.log`
- 查看数据: `ls -la data/`
- 系统状态: 查看 `logs/system_state.json`

## 🔧 故障排除

### 常见问题
1. **TA-LIB安装失败**
   ```
   Ubuntu: sudo apt-get install ta-lib
   macOS: brew install ta-lib
   ```

2. **API连接失败**
   - 检查API密钥是否正确
   - 确保网络连接正常
   - 尝试使用测试网

3. **权限问题**
   ```
   chmod +x *.sh
   ```

## 📞 支持
- 查看文档: README.md
- 报告问题: GitHub Issues
- 社区讨论: GitHub Discussions

---

**开始交易吧！** 🎉
