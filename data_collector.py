#!/usr/bin/env python3
"""
币安实时数据采集器
支持：交易数据、K线数据、深度数据、24小时统计
"""

import asyncio
import json
import time
import logging
from typing import Dict, List, Callable, Optional
from dataclasses import dataclass, field
import websockets
from binance import AsyncClient, BinanceSocketManager
import pandas as pd
import redis
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import yaml

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()

# 数据库模型
class TradeData(Base):
    __tablename__ = 'trade_data'
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20))
    price = Column(Float)
    quantity = Column(Float)
    trade_time = Column(DateTime)
    is_buyer_maker = Column(Integer)
    created_at = Column(DateTime, default=pd.Timestamp.now)

class KlineData(Base):
    __tablename__ = 'kline_data'
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20))
    interval = Column(String(10))
    open_time = Column(DateTime)
    open_price = Column(Float)
    high_price = Column(Float)
    low_price = Column(Float)
    close_price = Column(Float)
    volume = Column(Float)
    close_time = Column(DateTime)
    quote_volume = Column(Float)
    trades = Column(Integer)
    taker_buy_base = Column(Float)
    taker_buy_quote = Column(Float)
    created_at = Column(DateTime, default=pd.Timestamp.now)

@dataclass
class DataCollectorConfig:
    """数据采集配置"""
    api_key: str = ""
    api_secret: str = ""
    symbols: List[str] = field(default_factory=lambda: ["BTCUSDT", "ETHUSDT"])
    kline_intervals: List[str] = field(default_factory=lambda: ["1m", "5m", "15m", "1h", "4h", "1d"])
    storage_type: str = "redis"  # redis, sqlite, mysql
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    sqlite_path: str = "data/trading.db"
    
class BinanceDataCollector:
    """币安数据采集器"""
    
    def __init__(self, config: DataCollectorConfig):
        self.config = config
        self.client = None
        self.bm = None
        self.redis_client = None
        self.db_engine = None
        self.db_session = None
        self.sockets = []
        self.running = False
        
        # 初始化存储
        self._init_storage()
        
    def _init_storage(self):
        """初始化数据存储"""
        if self.config.storage_type == "redis":
            self.redis_client = redis.Redis(
                host=self.config.redis_host,
                port=self.config.redis_port,
                db=self.config.redis_db,
                decode_responses=True
            )
            logger.info("Redis存储已初始化")
            
        elif self.config.storage_type in ["sqlite", "mysql"]:
            if self.config.storage_type == "sqlite":
                db_url = f"sqlite:///{self.config.sqlite_path}"
            else:
                # 这里可以添加MySQL配置
                pass
                
            self.db_engine = create_engine(db_url)
            Base.metadata.create_all(self.db_engine)
            Session = sessionmaker(bind=self.db_engine)
            self.db_session = Session()
            logger.info(f"{self.config.storage_type}数据库已初始化")
    
    async def initialize(self):
        """初始化币安客户端"""
        self.client = await AsyncClient.create(
            api_key=self.config.api_key,
            api_secret=self.config.api_secret
        )
        self.bm = BinanceSocketManager(self.client)
        logger.info("币安客户端已初始化")
    
    async def start_trade_stream(self, symbol: str, callback: Optional[Callable] = None):
        """启动交易数据流"""
        ts = self.bm.trade_socket(symbol)
        
        async with ts as stream:
            while self.running:
                try:
                    msg = await stream.recv()
                    data = self._process_trade_data(msg)
                    
                    # 存储数据
                    self._store_trade_data(data)
                    
                    # 回调处理
                    if callback:
                        await callback(data)
                        
                    # 实时打印
                    logger.debug(f"交易数据: {symbol} - 价格: {data['price']}, 数量: {data['quantity']}")
                    
                except Exception as e:
                    logger.error(f"交易数据流错误: {e}")
                    await asyncio.sleep(1)
    
    async def start_kline_stream(self, symbol: str, interval: str, callback: Optional[Callable] = None):
        """启动K线数据流"""
        ks = self.bm.kline_socket(symbol, interval)
        
        async with ks as stream:
            while self.running:
                try:
                    msg = await stream.recv()
                    data = self._process_kline_data(msg)
                    
                    # 存储数据
                    self._store_kline_data(data)
                    
                    # 回调处理
                    if callback:
                        await callback(data)
                        
                    # K线关闭时打印
                    if data['kline_closed']:
                        logger.info(f"K线数据: {symbol} {interval} - 收盘: {data['close']}, 成交量: {data['volume']}")
                    
                except Exception as e:
                    logger.error(f"K线数据流错误: {e}")
                    await asyncio.sleep(1)
    
    async def start_depth_stream(self, symbol: str, callback: Optional[Callable] = None):
        """启动深度数据流"""
        ds = self.bm.depth_socket(symbol)
        
        async with ds as stream:
            while self.running:
                try:
                    msg = await stream.recv()
                    data = self._process_depth_data(msg)
                    
                    # 存储数据
                    self._store_depth_data(data)
                    
                    # 回调处理
                    if callback:
                        await callback(data)
                        
                except Exception as e:
                    logger.error(f"深度数据流错误: {e}")
                    await asyncio.sleep(1)
    
    def _process_trade_data(self, msg: Dict) -> Dict:
        """处理交易数据"""
        return {
            'symbol': msg['s'],
            'price': float(msg['p']),
            'quantity': float(msg['q']),
            'trade_time': pd.to_datetime(msg['T'], unit='ms'),
            'is_buyer_maker': msg['m'],
            'event_time': pd.to_datetime(msg['E'], unit='ms')
        }
    
    def _process_kline_data(self, msg: Dict) -> Dict:
        """处理K线数据"""
        kline = msg['k']
        return {
            'symbol': kline['s'],
            'interval': kline['i'],
            'open_time': pd.to_datetime(kline['t'], unit='ms'),
            'open': float(kline['o']),
            'high': float(kline['h']),
            'low': float(kline['l']),
            'close': float(kline['c']),
            'volume': float(kline['v']),
            'close_time': pd.to_datetime(kline['T'], unit='ms'),
            'quote_volume': float(kline['q']),
            'trades': kline['n'],
            'taker_buy_base': float(kline['V']),
            'taker_buy_quote': float(kline['Q']),
            'kline_closed': kline['x'],
            'event_time': pd.to_datetime(msg['E'], unit='ms')
        }
    
    def _process_depth_data(self, msg: Dict) -> Dict:
        """处理深度数据"""
        return {
            'symbol': msg['s'],
            'event_time': pd.to_datetime(msg['E'], unit='ms'),
            'first_update_id': msg['U'],
            'final_update_id': msg['u'],
            'bids': [[float(price), float(quantity)] for price, quantity in msg['b']],
            'asks': [[float(price), float(quantity)] for price, quantity in msg['a']]
        }
    
    def _store_trade_data(self, data: Dict):
        """存储交易数据"""
        if self.redis_client:
            key = f"trade:{data['symbol']}:{int(data['trade_time'].timestamp())}"
            self.redis_client.setex(key, 3600, json.dumps(data))
            
        if self.db_session:
            trade = TradeData(
                symbol=data['symbol'],
                price=data['price'],
                quantity=data['quantity'],
                trade_time=data['trade_time'],
                is_buyer_maker=data['is_buyer_maker']
            )
            self.db_session.add(trade)
            self.db_session.commit()
    
    def _store_kline_data(self, data: Dict):
        """存储K线数据"""
        if self.redis_client:
            key = f"kline:{data['symbol']}:{data['interval']}:{int(data['open_time'].timestamp())}"
            self.redis_client.setex(key, 86400, json.dumps(data))
            
        if self.db_session and data['kline_closed']:
            kline = KlineData(
                symbol=data['symbol'],
                interval=data['interval'],
                open_time=data['open_time'],
                open_price=data['open'],
                high_price=data['high'],
                low_price=data['low'],
                close_price=data['close'],
                volume=data['volume'],
                close_time=data['close_time'],
                quote_volume=data['quote_volume'],
                trades=data['trades'],
                taker_buy_base=data['taker_buy_base'],
                taker_buy_quote=data['taker_buy_quote']
            )
            self.db_session.add(kline)
            self.db_session.commit()
    
    def _store_depth_data(self, data: Dict):
        """存储深度数据"""
        if self.redis_client:
            key = f"depth:{data['symbol']}:{int(data['event_time'].timestamp())}"
            self.redis_client.setex(key, 300, json.dumps(data))
    
    async def start_all_streams(self):
        """启动所有数据流"""
        self.running = True
        
        tasks = []
        
        # 为每个交易对启动交易流
        for symbol in self.config.symbols:
            tasks.append(self.start_trade_stream(symbol))
            
            # 为每个时间间隔启动K线流
            for interval in self.config.kline_intervals:
                tasks.append(self.start_kline_stream(symbol, interval))
            
            # 启动深度流
            tasks.append(self.start_depth_stream(symbol))
        
        # 并行运行所有任务
        await asyncio.gather(*tasks)
    
    async def stop(self):
        """停止数据采集"""
        self.running = False
        if self.client:
            await self.client.close_connection()
        logger.info("数据采集已停止")
    
    async def get_historical_data(self, symbol: str, interval: str, limit: int = 1000):
        """获取历史数据"""
        if not self.client:
            await self.initialize()
            
        klines = await self.client.get_klines(
            symbol=symbol,
            interval=interval,
            limit=limit
        )
        
        df = pd.DataFrame(klines, columns=[
            'open_time', 'open', 'high', 'low', 'close', 'volume',
            'close_time', 'quote_volume', 'trades', 'taker_buy_base',
            'taker_buy_quote', 'ignore'
        ])
        
        # 转换数据类型
        numeric_columns = ['open', 'high', 'low', 'close', 'volume', 'quote_volume', 'taker_buy_base', 'taker_buy_quote']
        df[numeric_columns] = df[numeric_columns].astype(float)
        df[['trades']] = df[['trades']].astype(int)
        
        # 转换时间
        df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
        df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
        
        return df

async def main():
    """主函数"""
    # 加载配置
    with open("config/config.yaml", "r") as f:
        config_data = yaml.safe_load(f)
    
    config = DataCollectorConfig(
        api_key=config_data['binance']['api_key'],
        api_secret=config_data['binance']['api_secret'],
        symbols=config_data['binance']['symbols'],
        storage_type="redis"
    )
    
    # 创建采集器
    collector = BinanceDataCollector(config)
    
    try:
        await collector.initialize()
        logger.info("开始数据采集...")
        await collector.start_all_streams()
    except KeyboardInterrupt:
        logger.info("接收到停止信号")
    finally:
        await collector.stop()

if __name__ == "__main__":
    asyncio.run(main())