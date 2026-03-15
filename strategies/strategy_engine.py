#!/usr/bin/env python3
"""
交易策略引擎
支持：技术指标策略、机器学习策略、量化策略
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass, field
from enum import Enum
import talib
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

class SignalType(Enum):
    """信号类型"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    CLOSE = "CLOSE"

class OrderType(Enum):
    """订单类型"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    TAKE_PROFIT = "TAKE_PROFIT"

@dataclass
class Signal:
    """交易信号"""
    symbol: str
    signal_type: SignalType
    strength: float  # 信号强度 0-1
    price: float
    timestamp: pd.Timestamp
    strategy_name: str
    metadata: Dict = field(default_factory=dict)

@dataclass
class StrategyConfig:
    """策略配置"""
    name: str
    enabled: bool = True
    symbols: List[str] = field(default_factory=list)
    params: Dict = field(default_factory=dict)

class BaseStrategy(ABC):
    """策略基类"""
    
    def __init__(self, config: StrategyConfig):
        self.config = config
        self.name = config.name
        self.enabled = config.enabled
        self.symbols = config.symbols
        self.params = config.params
        self.data_cache = {}
        
    @abstractmethod
    def calculate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """计算交易信号"""
        pass
    
    def update_data(self, symbol: str, data: pd.DataFrame):
        """更新数据"""
        if symbol not in self.data_cache:
            self.data_cache[symbol] = pd.DataFrame()
        
        self.data_cache[symbol] = pd.concat([self.data_cache[symbol], data]).tail(1000)
    
    def get_data(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取数据"""
        return self.data_cache.get(symbol)

class MACrossoverStrategy(BaseStrategy):
    """MA交叉策略"""
    
    def __init__(self, config: StrategyConfig):
        super().__init__(config)
        self.short_window = self.params.get('short_window', 10)
        self.long_window = self.params.get('long_window', 30)
        
    def calculate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """计算MA交叉信号"""
        if len(data) < self.long_window:
            return []
        
        signals = []
        
        # 计算MA
        data['short_ma'] = talib.SMA(data['close'], timeperiod=self.short_window)
        data['long_ma'] = talib.SMA(data['close'], timeperiod=self.long_window)
        
        # 生成信号
        latest_data = data.iloc[-1]
        prev_data = data.iloc[-2] if len(data) > 1 else latest_data
        
        # 金叉：短期MA上穿长期MA
        if (prev_data['short_ma'] <= prev_data['long_ma'] and 
            latest_data['short_ma'] > latest_data['long_ma']):
            signal = Signal(
                symbol=self.symbols[0] if self.symbols else "BTCUSDT",
                signal_type=SignalType.BUY,
                strength=0.8,
                price=latest_data['close'],
                timestamp=pd.Timestamp.now(),
                strategy_name=self.name,
                metadata={
                    'short_ma': latest_data['short_ma'],
                    'long_ma': latest_data['long_ma'],
                    'price': latest_data['close']
                }
            )
            signals.append(signal)
            
        # 死叉：短期MA下穿长期MA
        elif (prev_data['short_ma'] >= prev_data['long_ma'] and 
              latest_data['short_ma'] < latest_data['long_ma']):
            signal = Signal(
                symbol=self.symbols[0] if self.symbols else "BTCUSDT",
                signal_type=SignalType.SELL,
                strength=0.8,
                price=latest_data['close'],
                timestamp=pd.Timestamp.now(),
                strategy_name=self.name,
                metadata={
                    'short_ma': latest_data['short_ma'],
                    'long_ma': latest_data['long_ma'],
                    'price': latest_data['close']
                }
            )
            signals.append(signal)
        
        return signals

class RSIStrategy(BaseStrategy):
    """RSI策略"""
    
    def __init__(self, config: StrategyConfig):
        super().__init__(config)
        self.period = self.params.get('period', 14)
        self.oversold = self.params.get('oversold', 30)
        self.overbought = self.params.get('overbought', 70)
        
    def calculate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """计算RSI信号"""
        if len(data) < self.period:
            return []
        
        signals = []
        
        # 计算RSI
        data['rsi'] = talib.RSI(data['close'], timeperiod=self.period)
        
        latest_data = data.iloc[-1]
        prev_data = data.iloc[-2] if len(data) > 1 else latest_data
        
        # RSI超卖：买入信号
        if (prev_data['rsi'] > self.oversold and 
            latest_data['rsi'] <= self.oversold):
            signal = Signal(
                symbol=self.symbols[0] if self.symbols else "BTCUSDT",
                signal_type=SignalType.BUY,
                strength=min(1.0, (self.oversold - latest_data['rsi']) / self.oversold),
                price=latest_data['close'],
                timestamp=pd.Timestamp.now(),
                strategy_name=self.name,
                metadata={
                    'rsi': latest_data['rsi'],
                    'price': latest_data['close']
                }
            )
            signals.append(signal)
            
        # RSI超买：卖出信号
        elif (prev_data['rsi'] < self.overbought and 
              latest_data['rsi'] >= self.overbought):
            signal = Signal(
                symbol=self.symbols[0] if self.symbols else "BTCUSDT",
                signal_type=SignalType.SELL,
                strength=min(1.0, (latest_data['rsi'] - self.overbought) / (100 - self.overbought)),
                price=latest_data['close'],
                timestamp=pd.Timestamp.now(),
                strategy_name=self.name,
                metadata={
                    'rsi': latest_data['rsi'],
                    'price': latest_data['close']
                }
            )
            signals.append(signal)
        
        return signals

class BollingerBandsStrategy(BaseStrategy):
    """布林带策略"""
    
    def __init__(self, config: StrategyConfig):
        super().__init__(config)
        self.period = self.params.get('period', 20)
        self.std_dev = self.params.get('std_dev', 2)
        
    def calculate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """计算布林带信号"""
        if len(data) < self.period:
            return []
        
        signals = []
        
        # 计算布林带
        upper, middle, lower = talib.BBANDS(
            data['close'],
            timeperiod=self.period,
            nbdevup=self.std_dev,
            nbdevdn=self.std_dev
        )
        
        data['bb_upper'] = upper
        data['bb_middle'] = middle
        data['bb_lower'] = lower
        
        latest_data = data.iloc[-1]
        
        # 价格触及下轨：买入信号
        if latest_data['close'] <= latest_data['bb_lower']:
            signal = Signal(
                symbol=self.symbols[0] if self.symbols else "BTCUSDT",
                signal_type=SignalType.BUY,
                strength=0.7,
                price=latest_data['close'],
                timestamp=pd.Timestamp.now(),
                strategy_name=self.name,
                metadata={
                    'bb_upper': latest_data['bb_upper'],
                    'bb_middle': latest_data['bb_middle'],
                    'bb_lower': latest_data['bb_lower'],
                    'price': latest_data['close']
                }
            )
            signals.append(signal)
            
        # 价格触及上轨：卖出信号
        elif latest_data['close'] >= latest_data['bb_upper']:
            signal = Signal(
                symbol=self.symbols[0] if self.symbols else "BTCUSDT",
                signal_type=SignalType.SELL,
                strength=0.7,
                price=latest_data['close'],
                timestamp=pd.Timestamp.now(),
                strategy_name=self.name,
                metadata={
                    'bb_upper': latest_data['bb_upper'],
                    'bb_middle': latest_data['bb_middle'],
                    'bb_lower': latest_data['bb_lower'],
                    'price': latest_data['close']
                }
            )
            signals.append(signal)
        
        return signals

class MLStrategy(BaseStrategy):
    """机器学习策略（示例）"""
    
    def __init__(self, config: StrategyConfig):
        super().__init__(config)
        self.model = None
        self.feature_columns = ['open', 'high', 'low', 'close', 'volume']
        
    def train_model(self, data: pd.DataFrame):
        """训练模型（简化示例）"""
        # 这里可以集成实际的机器学习模型
        # 例如：LSTM, XGBoost, RandomForest等
        pass
    
    def calculate_signals(self, data: pd.DataFrame) -> List[Signal]:
        """计算机器学习信号"""
        # 这里实现实际的预测逻辑
        return []

class StrategyEngine:
    """策略引擎"""
    
    def __init__(self):
        self.strategies: Dict[str, BaseStrategy] = {}
        self.signal_handlers: List[Callable] = []
        
    def register_strategy(self, strategy: BaseStrategy):
        """注册策略"""
        self.strategies[strategy.name] = strategy
        logger.info(f"策略已注册: {strategy.name}")
    
    def register_signal_handler(self, handler: Callable):
        """注册信号处理器"""
        self.signal_handlers.append(handler)
    
    def update_market_data(self, symbol: str, data: pd.DataFrame):
        """更新市场数据"""
        for strategy in self.strategies.values():
            if strategy.enabled and (not strategy.symbols or symbol in strategy.symbols):
                strategy.update_data(symbol, data)
    
    def run_strategies(self):
        """运行所有策略"""
        all_signals = []
        
        for strategy_name, strategy in self.strategies.items():
            if not strategy.enabled:
                continue
                
            for symbol in strategy.symbols:
                data = strategy.get_data(symbol)
                if data is not None and len(data) > 0:
                    signals = strategy.calculate_signals(data)
                    all_signals.extend(signals)
                    
                    # 记录信号
                    for signal in signals:
                        logger.info(
                            f"策略信号: {strategy_name} - {symbol} - "
                            f"{signal.signal_type.value} - 强度: {signal.strength:.2f}"
                        )
        
        # 处理信号
        for signal in all_signals:
            for handler in self.signal_handlers:
                try:
                    handler(signal)
                except Exception as e:
                    logger.error(f"信号处理错误: {e}")
        
        return all_signals
    
    def get_strategy_performance(self, strategy_name: str) -> Dict:
        """获取策略表现"""
        # 这里可以计算策略的回测表现
        return {}

def create_strategy_from_config(config: Dict) -> BaseStrategy:
    """根据配置创建策略"""
    strategy_type = config.get('type', 'ma_crossover')
    strategy_config = StrategyConfig(
        name=config.get('name', 'unnamed'),
        enabled=config.get('enabled', True),
        symbols=config.get('symbols', []),
        params=config.get('params', {})
    )
    
    if strategy_type == 'ma_crossover':
        return MACrossoverStrategy(strategy_config)
    elif strategy_type == 'rsi':
        return RSIStrategy(strategy_config)
    elif strategy_type == 'bollinger':
        return BollingerBandsStrategy(strategy_config)
    elif strategy_type == 'ml':
        return MLStrategy(strategy_config)
    else:
        raise ValueError(f"未知策略类型: {strategy_type}")

# 示例使用
if __name__ == "__main__":
    # 创建策略引擎
    engine = StrategyEngine()
    
    # 创建策略配置
    ma_config = {
        'name': 'MA交叉策略',
        'type': 'ma_crossover',
        'enabled': True,
        'symbols': ['BTCUSDT'],
        'params': {
            'short_window': 10,
            'long_window': 30
        }
    }
    
    rsi_config = {
        'name': 'RSI策略',
        'type': 'rsi',
        'enabled': True,
        'symbols': ['ETHUSDT'],
        'params': {
            'period': 14,
            'oversold': 30,
            'overbought': 70
        }
    }
    
    # 创建并注册策略
    ma_strategy = create_strategy_from_config(ma_config)
    rsi_strategy = create_strategy_from_config(rsi_config)
    
    engine.register_strategy(ma_strategy)
    engine.register_strategy(rsi_strategy)
    
    # 模拟数据
    dates = pd.date_range('2024-01-01', periods=100, freq='H')
    btc_data = pd.DataFrame({
        'open': np.random.randn(100).cumsum() + 40000,
        'high': np.random.randn(100).cumsum() + 40100,
        'low': np.random.randn(100).cumsum() + 39900,
        'close': np.random.randn(100).cumsum() + 40050,
        'volume': np.random.rand(100) * 1000
    }, index=dates)
    
    eth_data = pd.DataFrame({
        'open': np.random.randn(100).cumsum() + 2000,
        'high': np.random.randn(100).cumsum() + 2020,
        'low': np.random.randn(100).cumsum() + 1980,
        'close': np.random.randn(100).cumsum() + 2000,
        'volume': np.random.rand(100) * 5000
    }, index=dates)
    
    # 更新数据
    engine.update_market_data('BTCUSDT', btc_data)
    engine.update_market_data('ETHUSDT', eth_data)
    
    # 运行策略
    signals = engine.run_strategies()
    print(f"生成信号数量: {len(signals)}")
    for signal in signals:
        print(f"信号: {signal.symbol} - {signal.signal_type.value} - 强度: {signal.strength:.2f}")