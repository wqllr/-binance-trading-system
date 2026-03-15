#!/usr/bin/env python3
"""
交易风险管理模块
包含：仓位管理、止损止盈、风险控制、资金管理
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import logging
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class RiskLevel(Enum):
    """风险等级"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    EXTREME = "EXTREME"

class PositionStatus(Enum):
    """仓位状态"""
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    PENDING = "PENDING"

@dataclass
class Position:
    """仓位信息"""
    symbol: str
    entry_price: float
    current_price: float
    quantity: float
    side: str  # BUY, SELL
    entry_time: datetime
    status: PositionStatus = PositionStatus.OPEN
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    pnl: float = 0.0
    pnl_percentage: float = 0.0
    position_id: str = ""
    
    def update_pnl(self, current_price: float):
        """更新盈亏"""
        self.current_price = current_price
        if self.side == "BUY":
            self.pnl = (current_price - self.entry_price) * self.quantity
        else:  # SELL
            self.pnl = (self.entry_price - current_price) * self.quantity
            
        self.pnl_percentage = (self.pnl / (self.entry_price * self.quantity)) * 100
        
        return self.pnl, self.pnl_percentage
    
    def check_stop_loss(self) -> bool:
        """检查是否触发止损"""
        if self.stop_loss is None:
            return False
            
        if self.side == "BUY":
            return self.current_price <= self.stop_loss
        else:  # SELL
            return self.current_price >= self.stop_loss
    
    def check_take_profit(self) -> bool:
        """检查是否触发止盈"""
        if self.take_profit is None:
            return False
            
        if self.side == "BUY":
            return self.current_price >= self.take_profit
        else:  # SELL
            return self.current_price <= self.take_profit

@dataclass
class RiskConfig:
    """风险配置"""
    # 仓位管理
    max_position_size: float = 0.1  # 最大仓位比例
    max_total_exposure: float = 0.3  # 最大总敞口比例
    max_open_positions: int = 5  # 最大同时开仓数
    
    # 止损止盈
    default_stop_loss: float = 0.02  # 默认止损比例
    default_take_profit: float = 0.03  # 默认止盈比例
    trailing_stop: bool = True  # 是否启用追踪止损
    trailing_stop_distance: float = 0.01  # 追踪止损距离
    
    # 风险控制
    max_daily_loss: float = 0.05  # 最大日亏损比例
    max_consecutive_losses: int = 3  # 最大连续亏损次数
    risk_per_trade: float = 0.01  # 每笔交易风险比例
    
    # 资金管理
    initial_capital: float = 10000.0
    risk_free_rate: float = 0.02  # 无风险利率
    
    # 波动率调整
    volatility_adjustment: bool = True
    volatility_period: int = 20  # 波动率计算周期

class RiskManager:
    """风险管理器"""
    
    def __init__(self, config: RiskConfig):
        self.config = config
        self.positions: Dict[str, Position] = {}
        self.trade_history: List[Dict] = []
        self.daily_pnl: float = 0.0
        self.current_capital = config.initial_capital
        self.consecutive_losses = 0
        self.volatility_cache: Dict[str, float] = {}
        
        logger.info("风险管理器已初始化")
    
    def calculate_position_size(self, symbol: str, entry_price: float, 
                               stop_loss_price: float, risk_percentage: float = None) -> float:
        """
        计算仓位大小
        公式：仓位大小 = (风险金额) / (入场价 - 止损价)
        """
        if risk_percentage is None:
            risk_percentage = self.config.risk_per_trade
            
        risk_amount = self.current_capital * risk_percentage
        price_distance = abs(entry_price - stop_loss_price)
        
        if price_distance == 0:
            logger.warning("价格距离为0，无法计算仓位大小")
            return 0.0
            
        position_size = risk_amount / price_distance
        
        # 检查是否超过最大仓位限制
        max_position_value = self.current_capital * self.config.max_position_size
        max_position_size = max_position_value / entry_price
        
        position_size = min(position_size, max_position_size)
        
        logger.info(f"计算仓位: {symbol} - 大小: {position_size:.6f}, 价值: {position_size * entry_price:.2f} USDT")
        return position_size
    
    def open_position(self, symbol: str, entry_price: float, quantity: float, 
                     side: str, stop_loss: Optional[float] = None, 
                     take_profit: Optional[float] = None) -> Optional[str]:
        """开仓"""
        # 检查最大开仓数
        if len([p for p in self.positions.values() if p.status == PositionStatus.OPEN]) >= self.config.max_open_positions:
            logger.warning(f"已达到最大开仓数: {self.config.max_open_positions}")
            return None
        
        # 检查总敞口
        total_exposure = sum(p.quantity * p.current_price for p in self.positions.values() 
                           if p.status == PositionStatus.OPEN)
        new_exposure = quantity * entry_price
        
        if (total_exposure + new_exposure) / self.current_capital > self.config.max_total_exposure:
            logger.warning(f"超过最大总敞口限制: {self.config.max_total_exposure}")
            return None
        
        # 设置默认止损止盈
        if stop_loss is None:
            if side == "BUY":
                stop_loss = entry_price * (1 - self.config.default_stop_loss)
            else:  # SELL
                stop_loss = entry_price * (1 + self.config.default_stop_loss)
                
        if take_profit is None:
            if side == "BUY":
                take_profit = entry_price * (1 + self.config.default_take_profit)
            else:  # SELL
                take_profit = entry_price * (1 - self.config.default_take_profit)
        
        # 创建仓位
        position_id = f"{symbol}_{side}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        position = Position(
            symbol=symbol,
            entry_price=entry_price,
            current_price=entry_price,
            quantity=quantity,
            side=side,
            entry_time=datetime.now(),
            stop_loss=stop_loss,
            take_profit=take_profit,
            position_id=position_id
        )
        
        self.positions[position_id] = position
        
        logger.info(f"开仓成功: {position_id} - {symbol} {side} {quantity:.6f} @ {entry_price:.2f}")
        logger.info(f"止损: {stop_loss:.2f}, 止盈: {take_profit:.2f}")
        
        return position_id
    
    def close_position(self, position_id: str, exit_price: float) -> Tuple[float, float]:
        """平仓"""
        if position_id not in self.positions:
            logger.error(f"仓位不存在: {position_id}")
            return 0.0, 0.0
        
        position = self.positions[position_id]
        
        # 更新盈亏
        pnl, pnl_percentage = position.update_pnl(exit_price)
        position.status = PositionStatus.CLOSED
        
        # 更新资金
        self.current_capital += pnl
        self.daily_pnl += pnl
        
        # 更新连续亏损计数
        if pnl < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0
        
        # 记录交易历史
        trade_record = {
            'position_id': position_id,
            'symbol': position.symbol,
            'side': position.side,
            'entry_price': position.entry_price,
            'exit_price': exit_price,
            'quantity': position.quantity,
            'pnl': pnl,
            'pnl_percentage': pnl_percentage,
            'entry_time': position.entry_time,
            'exit_time': datetime.now(),
            'duration': (datetime.now() - position.entry_time).total_seconds() / 60  # 分钟
        }
        
        self.trade_history.append(trade_record)
        
        logger.info(f"平仓: {position_id} - PNL: {pnl:.2f} USDT ({pnl_percentage:.2f}%)")
        
        return pnl, pnl_percentage
    
    def update_positions(self, market_data: Dict[str, float]):
        """更新所有仓位价格"""
        alerts = []
        
        for position_id, position in self.positions.items():
            if position.status != PositionStatus.OPEN:
                continue
                
            if position.symbol in market_data:
                current_price = market_data[position.symbol]
                pnl, pnl_percentage = position.update_pnl(current_price)
                
                # 检查止损
                if position.check_stop_loss():
                    alerts.append({
                        'type': 'STOP_LOSS',
                        'position_id': position_id,
                        'symbol': position.symbol,
                        'price': current_price,
                        'pnl': pnl
                    })
                    logger.warning(f"止损触发: {position_id} @ {current_price:.2f}")
                
                # 检查止盈
                elif position.check_take_profit():
                    alerts.append({
                        'type': 'TAKE_PROFIT',
                        'position_id': position_id,
                        'symbol': position.symbol,
                        'price': current_price,
                        'pnl': pnl
                    })
                    logger.info(f"止盈触发: {position_id} @ {current_price:.2f}")
                
                # 更新追踪止损
                if self.config.trailing_stop and position.side == "BUY":
                    new_stop_loss = current_price * (1 - self.config.trailing_stop_distance)
                    if new_stop_loss > position.stop_loss:
                        position.stop_loss = new_stop_loss
                        logger.debug(f"更新追踪止损: {position_id} -> {new_stop_loss:.2f}")
        
        return alerts
    
    def check_risk_limits(self) -> List[Dict]:
        """检查风险限制"""
        violations = []
        
        # 检查日亏损
        daily_loss_percentage = abs(self.daily_pnl) / self.config.initial_capital
        if daily_loss_percentage > self.config.max_daily_loss:
            violations.append({
                'type': 'DAILY_LOSS_LIMIT',
                'current': daily_loss_percentage,
                'limit': self.config.max_daily_loss
            })
            logger.warning(f"日亏损超限: {daily_loss_percentage:.2%} > {self.config.max_daily_loss:.2%}")
        
        # 检查连续亏损
        if self.consecutive_losses >= self.config.max_consecutive_losses:
            violations.append({
                'type': 'CONSECUTIVE_LOSSES',
                'current': self.consecutive_losses,
                'limit': self.config.max_consecutive_losses
            })
            logger.warning(f"连续亏损超限: {self.consecutive_losses} > {self.config.max_consecutive_losses}")
        
        # 检查总敞口
        total_exposure = sum(p.quantity * p.current_price for p in self.positions.values() 
                           if p.status == PositionStatus.OPEN)
        exposure_percentage = total_exposure / self.current_capital
        
        if exposure_percentage > self.config.max_total_exposure:
            violations.append({
                'type': 'TOTAL_EXPOSURE',
                'current': exposure_percentage,
                'limit': self.config.max_total_exposure
            })
            logger.warning(f"总敞口超限: {exposure_percentage:.2%} > {self.config.max_total_exposure:.2%}")
        
        return violations
    
    def calculate_volatility(self, prices: pd.Series, period: int = None) -> float:
        """计算波动率"""
        if period is None:
            period = self.config.volatility_period
            
        if len(prices) < period:
            return 0.0
        
        returns = prices.pct_change().dropna()
        if len(returns) < period:
            return 0.0
        
        volatility = returns.tail(period).std() * np.sqrt(365)  # 年化波动率
        return volatility
    
    def adjust_risk_by_volatility(self, symbol: str, volatility: float, 
                                 base_risk: float = 0.01) -> float:
        """根据波动率调整风险"""
        if not self.config.volatility_adjustment:
            return base_risk
        
        # 波动率越高，风险越小
        # 基准波动率假设为30%
        base_volatility = 0.3
        adjusted_risk = base_risk * (base_volatility / max(volatility, 0.05))
        
        # 限制风险范围
        adjusted_risk = max(0.005, min(0.03, adjusted_risk))
        
        logger.debug(f"波动率调整: {symbol} - 波动率: {volatility:.2%}, 风险: {adjusted_risk:.2%}")
        return adjusted_risk
    
    def get_portfolio_metrics(self) -> Dict:
        """获取投资组合指标"""
        open_positions = [p for p in self.positions.values() if p.status == PositionStatus.OPEN]
        
        if not open_positions:
            return {
                'total_pnl': 0.0,
                'total_pnl_percentage': 0.0,
                'open_positions': 0,
                'total_exposure': 0.0,
                'exposure_percentage': 0.0
            }
        
        total_pnl = sum(p.pnl for p in open_positions)
        total_exposure = sum(p.quantity * p.current_price for p in open_positions)
        total_invested = sum(p.quantity * p.entry_price for p in open_positions)
        
        total_pnl_percentage = (total_pnl / total_invested * 100) if total_invested > 0 else 0.0
        exposure_percentage = (total_exposure / self.current_capital) * 100
        
        return {
            'total_pnl': total_pnl,
            'total_pnl_percentage': total_pnl_percentage,
            'open_positions': len(open_positions),
            'total_exposure': total_exposure,
            'exposure_percentage': exposure_percentage,
            'current_capital': self.current_capital,
            'daily_pnl': self.daily_pnl
        }
    
    def reset_daily_stats(self):
        """重置日统计"""
        self.daily_pnl = 0.0
        logger.info("日统计已重置")

# 示例使用
if __name__ == "__main__":
    # 创建风险配置
    risk_config = RiskConfig(
        max_position_size=0.1,
        max_total_exposure=0.3,
        max_open_positions=5,
        default_stop_loss=0.02,
        default_take_profit=0.03,
        max_daily_loss=0.05,
        risk_per_trade=0.01,
        initial_capital=10000.0
    )
    
    # 创建风险管理器
    risk_manager = RiskManager(risk_config)
    
    # 计算仓位大小
    entry_price = 40000.0
    stop_loss = 39200.0  # 2%止损
    position_size = risk_manager.calculate_position_size(
        symbol="BTCUSDT",
        entry_price=entry_price,
        stop_loss_price=stop_loss
    )
    
    print(f"建议仓位大小: {position_size:.6f} BTC")
    
    # 开仓
    position_id = risk_manager.open_position(
        symbol="BTCUSDT",
        entry_price=entry_price,
        quantity=position_size,
        side="BUY",
        stop_loss=stop_loss,
        take_profit=entry_price * 1.03  # 3%止盈
    )
    
    if position_id:
        # 模拟市场数据更新
        market_data = {"BTCUSDT": 41000.0}
        alerts = risk_manager.update_positions(market_data)
        
        if alerts:
            print(f"触发警报: {alerts}")
        
        # 获取投资组合指标
        metrics = risk_manager.get_portfolio_metrics()
        print(f"投资组合指标: {metrics}")
        
        # 检查风险限制
        violations = risk_manager.check_risk_limits()
        if violations:
            print(f"风险违规: {violations}")
        
        # 平仓
        pnl, pnl_percentage = risk_manager.close_position(position_id, 41500.0)
        print(f"平仓盈亏: {pnl:.2f} USDT ({pnl_percentage:.2f}%)")