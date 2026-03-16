#!/usr/bin/env python3
"""
币安交易系统 - 可视化Web界面
提供实时监控和交易管理的Web界面
"""

import os
import json
import time
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import pandas as pd
import plotly
import plotly.graph_objs as go
from plotly.subplots import make_subplots
import numpy as np

# 创建Flask应用
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = 'binance-trading-system-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# 模拟数据（实际使用时连接到真实交易系统）
class TradingSystemSimulator:
    def __init__(self):
        self.balance = 10000.0  # 初始余额
        self.positions = {}
        self.trades = []
        self.prices = {}
        self.signals = []
        self.system_status = "运行中"
        self.last_update = datetime.now()
        
        # 初始化一些模拟数据
        self.init_mock_data()
        
    def init_mock_data(self):
        """初始化模拟数据"""
        # 模拟币种价格
        symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'ADAUSDT']
        base_prices = {
            'BTCUSDT': 65000.0,
            'ETHUSDT': 3500.0,
            'BNBUSDT': 600.0,
            'SOLUSDT': 150.0,
            'ADAUSDT': 0.6
        }
        
        for symbol in symbols:
            self.prices[symbol] = {
                'current': base_prices.get(symbol, 100.0),
                'change_24h': np.random.uniform(-5, 5),
                'volume_24h': np.random.uniform(1000000, 50000000),
                'high_24h': base_prices.get(symbol, 100.0) * 1.05,
                'low_24h': base_prices.get(symbol, 100.0) * 0.95
            }
        
        # 模拟持仓
        self.positions = {
            'BTCUSDT': {
                'amount': 0.1,
                'avg_price': 62000.0,
                'current_value': 0.1 * self.prices['BTCUSDT']['current'],
                'pnl': 0.1 * (self.prices['BTCUSDT']['current'] - 62000.0),
                'pnl_percent': (self.prices['BTCUSDT']['current'] - 62000.0) / 62000.0 * 100
            }
        }
        
        # 模拟交易历史
        self.trades = [
            {
                'id': 1,
                'symbol': 'BTCUSDT',
                'side': 'BUY',
                'price': 62000.0,
                'amount': 0.1,
                'time': '2024-01-15 10:30:00',
                'fee': 0.001,
                'total': 6200.0
            },
            {
                'id': 2,
                'symbol': 'ETHUSDT',
                'side': 'SELL',
                'price': 3400.0,
                'amount': 0.5,
                'time': '2024-01-15 11:45:00',
                'fee': 0.001,
                'total': 1700.0
            }
        ]
        
        # 模拟信号
        self.signals = [
            {
                'id': 1,
                'symbol': 'BTCUSDT',
                'strategy': 'MA_CROSSOVER',
                'signal': 'BUY',
                'strength': 0.85,
                'time': '2024-01-15 14:20:00',
                'price': 65000.0
            },
            {
                'id': 2,
                'symbol': 'ETHUSDT',
                'strategy': 'RSI',
                'signal': 'SELL',
                'strength': 0.72,
                'time': '2024-01-15 15:30:00',
                'price': 3500.0
            }
        ]
    
    def update_prices(self):
        """更新价格数据"""
        for symbol in self.prices:
            current = self.prices[symbol]['current']
            change = np.random.uniform(-0.5, 0.5)  # 随机变化
            new_price = current * (1 + change / 100)
            
            self.prices[symbol]['current'] = new_price
            self.prices[symbol]['change_24h'] = np.random.uniform(-5, 5)
            self.prices[symbol]['volume_24h'] *= np.random.uniform(0.9, 1.1)
            
            # 更新持仓价值
            if symbol in self.positions:
                pos = self.positions[symbol]
                pos['current_value'] = pos['amount'] * new_price
                pos['pnl'] = pos['amount'] * (new_price - pos['avg_price'])
                pos['pnl_percent'] = (new_price - pos['avg_price']) / pos['avg_price'] * 100
        
        self.last_update = datetime.now()
        return self.prices
    
    def get_dashboard_data(self):
        """获取仪表板数据"""
        total_value = self.balance
        total_pnl = 0
        total_pnl_percent = 0
        
        for pos in self.positions.values():
            total_value += pos['current_value']
            total_pnl += pos['pnl']
        
        if total_value - self.balance > 0:
            total_pnl_percent = total_pnl / (total_value - total_pnl) * 100
        
        return {
            'balance': self.balance,
            'total_value': total_value,
            'total_pnl': total_pnl,
            'total_pnl_percent': total_pnl_percent,
            'positions_count': len(self.positions),
            'active_trades': len(self.trades),
            'system_status': self.system_status,
            'last_update': self.last_update.strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def get_price_chart_data(self, symbol='BTCUSDT', period='24h'):
        """获取价格图表数据"""
        # 生成模拟价格数据
        if period == '24h':
            points = 24
        elif period == '7d':
            points = 168
        elif period == '30d':
            points = 720
        else:
            points = 24
        
        base_price = self.prices[symbol]['current']
        prices = []
        for i in range(points):
            change = np.random.uniform(-2, 2)
            price = base_price * (1 + change / 100)
            prices.append(price)
            base_price = price
        
        times = []
        now = datetime.now()
        if period == '24h':
            for i in range(points):
                time_diff = pd.Timedelta(hours=points - i - 1)
                times.append((now - time_diff).strftime('%H:%M'))
        else:
            for i in range(points):
                time_diff = pd.Timedelta(hours=points - i - 1)
                times.append((now - time_diff).strftime('%m-%d %H:%M'))
        
        return {
            'times': times,
            'prices': prices,
            'symbol': symbol,
            'period': period
        }
    
    def execute_trade(self, symbol, side, amount, price=None):
        """执行交易"""
        if price is None:
            price = self.prices[symbol]['current']
        
        trade_id = len(self.trades) + 1
        trade = {
            'id': trade_id,
            'symbol': symbol,
            'side': side,
            'price': price,
            'amount': amount,
            'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'fee': amount * price * 0.001,
            'total': amount * price
        }
        
        self.trades.append(trade)
        
        # 更新持仓
        if side == 'BUY':
            if symbol in self.positions:
                pos = self.positions[symbol]
                total_amount = pos['amount'] + amount
                total_cost = pos['amount'] * pos['avg_price'] + amount * price
                pos['avg_price'] = total_cost / total_amount
                pos['amount'] = total_amount
            else:
                self.positions[symbol] = {
                    'amount': amount,
                    'avg_price': price,
                    'current_value': amount * price,
                    'pnl': 0,
                    'pnl_percent': 0
                }
            self.balance -= amount * price
        else:  # SELL
            if symbol in self.positions:
                pos = self.positions[symbol]
                if pos['amount'] >= amount:
                    pos['amount'] -= amount
                    self.balance += amount * price
                    if pos['amount'] == 0:
                        del self.positions[symbol]
        
        return trade

# 创建模拟器实例
simulator = TradingSystemSimulator()

# 后台线程定期更新数据
def background_thread():
    """后台线程定期更新数据并广播到WebSocket"""
    while True:
        time.sleep(5)  # 每5秒更新一次
        simulator.update_prices()
        
        # 广播更新
        socketio.emit('price_update', {
            'prices': simulator.prices,
            'timestamp': datetime.now().isoformat()
        })
        
        socketio.emit('dashboard_update', {
            'dashboard': simulator.get_dashboard_data()
        })

# 启动后台线程
threading.Thread(target=background_thread, daemon=True).start()

# 路由定义
@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """仪表板数据API"""
    return jsonify(simulator.get_dashboard_data())

@app.route('/prices')
def prices():
    """价格数据API"""
    return jsonify(simulator.prices)

@app.route('/positions')
def positions():
    """持仓数据API"""
    return jsonify(simulator.positions)

@app.route('/trades')
def trades():
    """交易历史API"""
    return jsonify(simulator.trades)

@app.route('/signals')
def signals():
    """交易信号API"""
    return jsonify(simulator.signals)

@app.route('/price_chart/<symbol>')
def price_chart(symbol):
    """价格图表数据API"""
    period = request.args.get('period', '24h')
    return jsonify(simulator.get_price_chart_data(symbol, period))

@app.route('/execute_trade', methods=['POST'])
def execute_trade():
    """执行交易API"""
    data = request.json
    symbol = data.get('symbol')
    side = data.get('side')
    amount = float(data.get('amount', 0))
    price = data.get('price')
    
    if not symbol or not side or amount <= 0:
        return jsonify({'error': '无效的交易参数'}), 400
    
    try:
        trade = simulator.execute_trade(symbol, side, amount, price)
        return jsonify({'success': True, 'trade': trade})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/system_status')
def system_status():
    """系统状态API"""
    return jsonify({
        'status': simulator.system_status,
        'last_update': simulator.last_update.strftime('%Y-%m-%d %H:%M:%S'),
        'uptime': '24小时',
        'version': '1.0.0'
    })

# WebSocket事件
@socketio.on('connect')
def handle_connect():
    """客户端连接事件"""
    print('客户端已连接')
    emit('connected', {'message': '已连接到交易系统'})

@socketio.on('disconnect')
def handle_disconnect():
    """客户端断开事件"""
    print('客户端已断开')

# 创建模板目录和静态文件目录
def create_directories():
    """创建必要的目录"""
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/images', exist_ok=True)

if __name__ == '__main__':
    create_directories()
    print("🚀 币安交易系统可视化界面启动中...")
    print("📊 访问地址: http://localhost:5000")
    print("📈 实时数据更新: WebSocket已启用")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)