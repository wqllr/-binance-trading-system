# 🌐 币安交易系统 - Web可视化界面

一个功能完整的Web界面，用于实时监控和管理币安交易系统。

## ✨ 功能特性

- 📊 **实时仪表板**：总资产、余额、盈亏、系统状态一目了然
- 📈 **价格图表**：交互式K线图，支持多种时间周期
- 💰 **实时价格**：主流币种价格实时更新，24小时涨跌数据
- 🏦 **持仓管理**：当前持仓、平均成本、盈亏统计
- 🔄 **交易执行**：直接在Web界面执行买入/卖出操作
- 📋 **交易历史**：最近交易记录查看
- ⚡ **实时更新**：WebSocket实时数据推送，延迟极低
- 🎨 **现代化UI**：暗色/亮色主题，响应式设计

## 🚀 快速启动

### 方法1：使用Python直接运行（推荐）

```bash
# 进入项目目录
cd binance_trading_system

# 启动Web界面
./start_web.sh
```

### 方法2：使用Docker运行

```bash
# 使用Docker Compose启动
docker-compose -f docker-compose.web.yml up -d

# 查看运行状态
docker-compose -f docker-compose.web.yml ps

# 查看日志
docker-compose -f docker-compose.web.yml logs -f
```

### 方法3：手动启动

```bash
# 安装依赖
pip install -r requirements_web.txt

# 启动应用
python web_interface.py
```

## 🌐 访问地址

启动成功后，在浏览器中访问：

```
http://localhost:5000
```

如果需要在其他设备访问，请将 `localhost` 替换为服务器的IP地址。

## 📱 界面预览

### 仪表板概览
![仪表板](https://via.placeholder.com/800x400/1a73e8/ffffff?text=交易系统仪表板)

### 价格图表
![价格图表](https://via.placeholder.com/800x400/0d9d58/ffffff?text=实时价格图表)

### 交易界面
![交易界面](https://via.placeholder.com/800x400/ea4335/ffffff?text=快速交易界面)

## 🔧 配置说明

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `FLASK_ENV` | `production` | Flask运行环境 |
| `FLASK_DEBUG` | `0` | 调试模式 |
| `SECRET_KEY` | 自动生成 | 会话加密密钥 |

### 端口配置

默认使用 `5000` 端口，如需修改可在 `web_interface.py` 中修改：

```python
socketio.run(app, host='0.0.0.0', port=5000, debug=True)
```

## 🔌 API接口

### REST API

| 端点 | 方法 | 说明 |
|------|------|------|
| `/dashboard` | GET | 获取仪表板数据 |
| `/prices` | GET | 获取所有价格数据 |
| `/positions` | GET | 获取持仓数据 |
| `/trades` | GET | 获取交易历史 |
| `/signals` | GET | 获取交易信号 |
| `/price_chart/<symbol>` | GET | 获取价格图表数据 |
| `/execute_trade` | POST | 执行交易 |
| `/system_status` | GET | 获取系统状态 |

### WebSocket事件

| 事件 | 方向 | 说明 |
|------|------|------|
| `connect` | 客户端→服务器 | 连接建立 |
| `disconnect` | 客户端→服务器 | 连接断开 |
| `price_update` | 服务器→客户端 | 价格更新推送 |
| `dashboard_update` | 服务器→客户端 | 仪表板数据更新 |

## 🛠️ 开发指南

### 项目结构

```
binance_trading_system/
├── web_interface.py          # Web应用主文件
├── templates/
│   └── index.html           # 主页面模板
├── static/
│   ├── css/
│   │   └── style.css       # 样式文件
│   └── js/                 # JavaScript文件
├── requirements_web.txt     # Web依赖包
├── start_web.sh            # 启动脚本
├── Dockerfile.web          # Docker镜像配置
└── docker-compose.web.yml  # Docker编排配置
```

### 添加新功能

1. **添加新的API端点**：
   ```python
   @app.route('/new_endpoint')
   def new_endpoint():
       return jsonify({'data': 'new data'})
   ```

2. **添加新的WebSocket事件**：
   ```python
   @socketio.on('new_event')
   def handle_new_event(data):
       emit('new_event_response', {'result': 'success'})
   ```

3. **添加新的页面**：
   - 在 `templates/` 目录下创建新的HTML文件
   - 添加对应的路由处理函数

## 🔒 安全建议

1. **生产环境部署**：
   - 使用Nginx反向代理
   - 启用HTTPS
   - 设置防火墙规则

2. **访问控制**：
   - 添加用户认证
   - 限制IP访问
   - 使用API密钥

3. **数据安全**：
   - 定期备份数据
   - 加密敏感信息
   - 监控异常访问

## 🐛 故障排除

### 常见问题

1. **端口被占用**：
   ```bash
   # 查看占用端口的进程
   lsof -i :5000
   
   # 杀死进程
   kill -9 <PID>
   ```

2. **依赖安装失败**：
   ```bash
   # 升级pip
   pip install --upgrade pip
   
   # 使用国内镜像源
   pip install -r requirements_web.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

3. **Docker启动失败**：
   ```bash
   # 查看Docker日志
   docker logs binance-trading-web
   
   # 重新构建镜像
   docker-compose -f docker-compose.web.yml build --no-cache
   ```

### 日志查看

```bash
# Python运行日志
tail -f nohup.out

# Docker日志
docker-compose -f docker-compose.web.yml logs -f
```

## 📞 支持与反馈

如有问题或建议，请：

1. 查看项目GitHub Issues
2. 提交新的Issue
3. 联系开发团队

## 📄 许可证

MIT License - 详见 [LICENSE](../LICENSE) 文件

---

**🚀 开始使用币安交易系统Web界面，享受便捷的交易管理体验！**