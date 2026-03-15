#!/usr/bin/env python3
"""
交易执行模块
支持：实盘交易、模拟交易、订单管理、执行监控
"""

import asyncio
import time
import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import json
import hashlib

from binance import AsyncClient, BinanceSocketManager
from binance.enums import *
from binance.exceptions import BinanceAPIException, BinanceOrderException

logger = logging.getLogger(__name__)

class TradeMode(Enum):
    """交易模式"""
    PAPER = "PAPER"      # 模拟交易
    LIVE = "LIVE"        # 实盘交易
    BACKTEST = "BACKTEST" # 回测模式

class OrderStatus(Enum):
    """订单状态"""
    NEW = "NEW"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELED = "CANCELED"
    PENDING_CANCEL = "PENDING_CANCEL"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"

@dataclass
class Order:
    """订单信息"""
    order_id: str
    symbol: str
    side: str  # BUY, SELL
    order_type: str  # MARKET, LIMIT, STOP_LOSS, TAKE_PROFIT
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None
    status: OrderStatus = OrderStatus.NEW
    filled_quantity: float = 0.0
    avg_price: float = 0.0
    commission: float = 0.0
    commission_asset: str = ""
    created_time: datetime = field(default_factory=datetime.now)
    updated_time: datetime = field(default_factory=datetime.now)
    client_order_id: str = ""
    
    def is_completed(self) -> bool:
        """订单是否完成"""
        return self.status in [OrderStatus.FILLED, OrderStatus.CANCELED, 
                              OrderStatus.REJECTED, OrderStatus.EXPIRED]
    
    def fill_ratio(self) -> float:
        """成交比例"""
        if self.quantity == 0:
            return 0.0
        return self.filled_quantity / self.quantity

@dataclass
class ExecutionConfig:
    """执行配置"""
    mode: TradeMode = TradeMode.PAPER
    api_key: str = ""
    api_secret: str = ""
    testnet: bool = True
    fee_rate: float = 0.001  # 手续费率
    slippage: float = 0.001  # 滑点
    max_retries: int = 3
    retry_delay: float = 1.0
    order_timeout: int = 30  # 订单超时时间(秒)
    
    # 模拟交易配置
    paper_balance: Dict[str, float] = field(default_factory=lambda: {"USDT": 10000.0})
    paper_positions: Dict[str, float] = field(default_factory=dict)

class TradeExecutor:
    """交易执行器"""
    
    def __init__(self, config: ExecutionConfig):
        self.config = config
        self.client: Optional[AsyncClient] = None
        self.bm: Optional[BinanceSocketManager] = None
        self.orders: Dict[str, Order] = {}
        self.order_history: List[Order] = []
        self.paper_balance = config.paper_balance.copy()
        self.paper_positions = config.paper_positions.copy()
        self.is_connected = False
        
        logger.info(f"交易执行器已初始化 - 模式: {config.mode.value}")
    
    async def connect(self):
        """连接交易所"""
        if self.config.mode == TradeMode.LIVE:
            try:
                self.client = await AsyncClient.create(
                    api_key=self.config.api_key,
                    api_secret=self.config.api_secret,
                    testnet=self.config.testnet
                )
                self.bm = BinanceSocketManager(self.client)
                self.is_connected = True
                logger.info("已连接到币安交易所")
            except Exception as e:
                logger.error(f"连接币安失败: {e}")
                raise
        else:
            logger.info("模拟交易模式 - 无需连接交易所")
            self.is_connected = True
    
    async def disconnect(self):
        """断开连接"""
        if self.client:
            await self.client.close_connection()
            self.is_connected = False
            logger.info("已断开交易所连接")
    
    async def place_order(self, symbol: str, side: str, order_type: str, 
                         quantity: float, price: Optional[float] = None,
                         stop_price: Optional[float] = None) -> Optional[Order]:
        """下单"""
        order_id = f"{symbol}_{side}_{int(time.time() * 1000)}"
        
        if self.config.mode == TradeMode.PAPER:
            return await self._place_paper_order(
                symbol, side, order_type, quantity, price, stop_price, order_id
            )
        else:
            return await self._place_live_order(
                symbol, side, order_type, quantity, price, stop_price, order_id
            )
    
    async def _place_paper_order(self, symbol: str, side: str, order_type: str,
                                quantity: float, price: Optional[float],
                                stop_price: Optional[float], order_id: str) -> Optional[Order]:
        """模拟下单"""
        try:
            # 获取当前价格
            current_price = await self._get_current_price(symbol)
            if current_price is None:
                logger.error(f"无法获取 {symbol} 的当前价格")
                return None
            
            # 对于市价单，使用当前价格
            if order_type == "MARKET":
                price = current_price
            
            # 检查资金/仓位
            if not self._check_paper_balance(symbol, side, quantity, price):
                logger.error(f"模拟账户资金不足: {symbol} {side} {quantity}")
                return None
            
            # 创建订单
            order = Order(
                order_id=order_id,
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
                status=OrderStatus.NEW,
                client_order_id=f"paper_{order_id}"
            )
            
            # 模拟订单执行
            await asyncio.sleep(0.1)  # 模拟网络延迟
            
            # 完全成交
            order.filled_quantity = quantity
            order.avg_price = price
            order.status = OrderStatus.FILLED
            order.updated_time = datetime.now()
            
            # 计算手续费
            base_asset = symbol.replace("USDT", "")
            if side == "BUY":
                order.commission = quantity * price * self.config.fee_rate
                order.commission_asset = base_asset
            else:
                order.commission = quantity * self.config.fee_rate
                order.commission_asset = base_asset
            
            # 更新模拟账户
            self._update_paper_account(order)
            
            self.orders[order_id] = order
            self.order_history.append(order)
            
            logger.info(f"模拟订单成交: {order_id} - {symbol} {side} {quantity:.6f} @ {price:.2f}")
            logger.info(f"手续费: {order.commission:.6f} {order.commission_asset}")
            
            return order
            
        except Exception as e:
            logger.error(f"模拟下单失败: {e}")
            return None
    
    async def _place_live_order(self, symbol: str, side: str, order_type: str,
                               quantity: float, price: Optional[float],
                               stop_price: Optional[float], order_id: str) -> Optional[Order]:
        """实盘下单"""
        if not self.is_connected:
            logger.error("未连接到交易所")
            return None
        
        try:
            # 转换订单类型
            binance_side = SIDE_BUY if side == "BUY" else SIDE_SELL
            
            if order_type == "MARKET":
                binance_order_type = ORDER_TYPE_MARKET
            elif order_type == "LIMIT":
                binance_order_type = ORDER_TYPE_LIMIT
            elif order_type == "STOP_LOSS":
                binance_order_type = ORDER_TYPE_STOP_LOSS
            elif order_type == "TAKE_PROFIT":
                binance_order_type = ORDER_TYPE_TAKE_PROFIT
            else:
                logger.error(f"不支持的订单类型: {order_type}")
                return None
            
            # 下单参数
            order_params = {
                'symbol': symbol,
                'side': binance_side,
                'type': binance_order_type,
                'quantity': quantity,
                'newClientOrderId': order_id
            }
            
            if price is not None:
                order_params['price'] = f"{price:.8f}"
            
            if stop_price is not None:
                order_params['stopPrice'] = f"{stop_price:.8f}"
            
            if order_type == "LIMIT":
                order_params['timeInForce'] = TIME_IN_FORCE_GTC
            
            # 下单
            for attempt in range(self.config.max_retries):
                try:
                    response = await self.client.create_order(**order_params)
                    break
                except (BinanceAPIException, BinanceOrderException) as e:
                    if attempt == self.config.max_retries - 1:
                        logger.error(f"下单失败: {e}")
                        return None
                    await asyncio.sleep(self.config.retry_delay)
            
            # 创建订单对象
            order = Order(
                order_id=response['orderId'],
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=float(response['origQty']),
                price=float(response['price']) if 'price' in response else None,
                status=OrderStatus[response['status']],
                filled_quantity=float(response['executedQty']),
                avg_price=float(response['cummulativeQuoteQty']) / float(response['executedQty']) 
                          if float(response['executedQty']) > 0 else 0.0,
                commission=float(response['commission']),
                commission_asset=response['commissionAsset'],
                client_order_id=response['clientOrderId']
            )
            
            self.orders[order_id] = order
            self.order_history.append(order)
            
            logger.info(f"实盘订单已提交: {response['orderId']} - {symbol} {side} {quantity:.6f}")
            
            # 监控订单状态
            asyncio.create_task(self._monitor_order(order.order_id))
            
            return order
            
        except Exception as e:
            logger.error(f"实盘下单异常: {e}")
            return None
    
    async def _monitor_order(self, order_id: str):
        """监控订单状态"""
        if not self.client:
            return
        
        try:
            start_time = time.time()
            
            while time.time() - start_time < self.config.order_timeout:
                # 查询订单状态
                order_info = await self.client.get_order(
                    symbol=self.orders[order_id].symbol,
                    orderId=order_id
                )
                
                order = self.orders[order_id]
                order.status = OrderStatus[order_info['status']]
                order.filled_quantity = float(order_info['executedQty'])
                
                # 计算平均价格
                executed_qty = float(order_info['executedQty'])
                cummulative_quote_qty = float(order_info['cummulativeQuoteQty'])
                order.avg_price = cummulative_quote_qty / executed_qty if executed_qty > 0 else 0.0
                
                order.updated_time = datetime.now()
                
                logger.debug(f"订单状态更新: {order_id} - {order.status.value} - 成交: {order.filled_quantity:.6f}")
                
                if order.is_completed():
                    logger.info(f"订单完成: {order_id} - {order.status.value}")
                    break
                
                await asyncio.sleep(1)
            
            if not order.is_completed():
                logger.warning(f"订单超时: {order_id}")
                
        except Exception as e:
            logger.error(f"订单监控错误: {e}")
    
    async def cancel_order(self, order_id: str) -> bool:
        """取消订单"""
        if order_id not in self.orders:
            logger.error(f"订单不存在: {order_id}")
            return False
        
        order = self.orders[order_id]
        
        if order.is_completed():
            logger.warning(f"订单已完成，无法取消: {order_id}")
            return False
        
        if self.config.mode == TradeMode.PAPER:
            # 模拟取消
            order.status = OrderStatus.CANCELED
            order.updated_time = datetime.now()
            logger.info(f"模拟订单已取消: {order_id}")
            return True
        else:
            # 实盘取消
            try:
                await self.client.cancel_order(
                    symbol=order.symbol,
                    orderId=order.order_id
                )
                order.status = OrderStatus.CANCELED
                order.updated_time = datetime.now()
                logger.info(f"实盘订单已取消: {order_id}")
                return True
            except Exception as e:
                logger.error(f"取消订单失败: {e}")
                return False
    
    async def get_order_status(self, order_id: str) -> Optional[Order]:
        """获取订单状态"""
        return self.orders.get(order_id)
    
    def _check_paper_balance(self, symbol: str, side: str, quantity: float, price: float) -> bool:
        """检查模拟账户资金"""
        base_asset = symbol.replace("USDT", "")
        
        if side == "BUY":
            # 检查USDT余额
            cost = quantity * price
            fee = cost * self.config.fee_rate
            total_cost = cost + fee
            
            if self.paper_balance.get("USDT", 0) < total_cost:
                return False
                
        else:  # SELL
            # 检查币种余额
            fee = quantity * self.config.fee_rate
            
            if self.paper_positions.get(base_asset, 0) < quantity + fee:
                return False
        
        return True
    
    def _update_paper_account(self, order: Order):
        """更新模拟账户"""
        base_asset = order.symbol.replace("USDT", "")
        
        if order.side == "BUY":
            # 买入：减少USDT，增加币种
            cost = order.filled_quantity * order.avg_price
            self.paper_balance["USDT"] -= cost
            
            # 扣除手续费
            self.paper_balance[order.commission_asset] = self.paper_balance.get(order.commission_asset, 0) - order.commission
            
            # 增加持仓
            self.paper_positions[base_asset] = self.paper_positions.get(base_asset, 0) + order.filled_quantity
            
        else:  # SELL
            # 卖出：减少币种，增加USDT
            revenue = order.filled_quantity * order.avg_price
            self.paper_balance["USDT"] += revenue
            
            # 扣除手续费
            self.paper_positions[order.commission_asset] = self.paper_positions.get(order.commission_asset, 0) - order.commission
            
            # 减少持仓
            self.paper_positions[base_asset] = self.paper_positions.get(base_asset, 0) - order.filled_quantity
        
        logger.debug(f"模拟账户更新 - USDT: {self.paper_balance.get('USDT', 0):.2f}, "
                    f"{base_asset}: {self.paper_positions.get(base_asset, 0):.6f}")
    
    async def _get_current_price(self, symbol: str) -> Optional[float]:
        """获取当前价格"""
        if self.config.mode == TradeMode.PAPER:
            # 模拟价格（这里可以集成真实价格API）
            # 为了简单，返回固定价格
            prices = {
                "BTCUSDT": 40000.0,
                "ETHUSDT": 2000.0,
                "BNBUSDT": 300.0,
                "SOLUSDT": 100.0,
                "ADAUSDT": 0.5
            }
            return prices.get(symbol, 1.0)
        else:
            # 从交易所获取实时价格
            try:
                ticker = await self.client.get_symbol_ticker(symbol=symbol)
                return float(ticker['price'])
            except Exception as e:
                logger.error(f"获取价格失败: {e}")
                return None
    
    def get_account_summary(self) -> Dict:
        """获取账户摘要"""
        if self.config.mode == TradeMode.PAPER:
            # 计算总资产
            total_value = self.paper_balance.get("USDT", 0.0)
            
            for asset, quantity in self.paper_positions.items():
                if quantity > 0:
                    # 这里需要获取当前价格
                    # 为了简单，使用固定价格
                    price_map = {
                        "BTC": 40000.0,
                        "ETH": 2000.0,
                        "BNB": 300.0,
                        "SOL": 100.0,
                        "ADA": 0.5
                    }
                    price = price_map.get(asset, 1.0)
                    total_value += quantity * price
            
            return {
                'mode': 'PAPER',
                'total_value': total_value,
                'balance': self.paper_balance,
                'positions': self.paper_positions,
                'total_orders': len(self.order_history),
                'completed_orders': len([o for o in self.order_history if o.is_completed()])
            }
        else:
            # 实盘账户信息
            # 这里需要实现从交易所获取账户信息
            return {
                'mode': 'LIVE',
                'total_orders': len(self.order_history),
                'completed_orders': len([o for o in self.order_history if o.is_completed()])
            }
    
    def get_performance_metrics(self) -> Dict:
        """获取性能指标"""
        completed_orders = [o for o in self.order_history if o.is_completed()]
        
        if not completed_orders:
            return {
                'total_trades': 0,
                'win_rate': 0.0,
                'avg_profit': 0.0,
                'total_profit': 0.0
            }
        
        # 计算盈亏
        profits = []
        for order in completed_orders:
            # 这里需要根据订单计算实际盈亏
            # 简化处理
            pass
        
        return {
            'total_trades': len(completed_orders),
            'win_rate': 0.0,
            'avg_profit': 0.0,
            'total_profit': 0.0
        }

# 示例使用
async def main():
    """主函数"""
    # 创建执行配置
    config = ExecutionConfig(
        mode=TradeMode.PAPER,
        paper_balance={"USDT": 10000.0},
        fee_rate=0.001,
        slippage=0.001
    )
    
    # 创建执行器
    executor = TradeExecutor(config)
    
    try:
        # 连接
        await executor.connect()
        
        # 下买单
        buy_order = await executor.place_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.01
        )
        
        if buy_order:
            print(f"买单成交: {buy_order.order_id}")
            print(f"成交价格: {buy_order.avg_price:.2f}")
            print(f"成交数量: {buy_order.filled_quantity:.6f}")
        
        # 等待一段时间
        await asyncio.sleep(2)
        
        # 下卖单
        sell_order = await executor.place_order(
            symbol="BTCUSDT",
            side="SELL",
            order_type="MARKET",
            quantity=0.01
        )
        
        if sell_order:
            print(f"卖单成交: {sell_order.order_id}")
            print(f"成交价格: {sell_order.avg_price:.2f}")
        
        # 获取账户摘要
        summary = executor.get_account_summary()
        print(f"账户摘要: {summary}")
        
    finally:
        await executor.disconnect()

if __name__ == "__main__":
    asyncio.run(main())