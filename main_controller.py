#!/usr/bin/env python3
"""
币安交易系统主控制器
集成：数据采集、策略引擎、风险管理、交易执行
"""

import asyncio
import logging
import signal
import sys
from typing import Dict, List, Optional
import yaml
import json
from datetime import datetime
import pandas as pd

from data_collector import BinanceDataCollector, DataCollectorConfig
from strategies.strategy_engine import StrategyEngine, create_strategy_from_config, Signal, SignalType
from risk_manager import RiskManager, RiskConfig, Position
from trade_executor import TradeExecutor, ExecutionConfig, TradeMode, Order

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/trading_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TradingSystemController:
    """交易系统控制器"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        
        # 初始化组件
        self.data_collector = None
        self.strategy_engine = None
        self.risk_manager = None
        self.trade_executor = None
        
        self.running = False
        self.symbols = []
        
        logger.info("交易系统控制器已初始化")
    
    def _load_config(self) -> Dict:
        """加载配置文件"""
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"配置文件已加载: {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            return {}
    
    async def initialize(self):
        """初始化所有组件"""
        logger.info("开始初始化交易系统...")
        
        # 1. 初始化数据采集器
        collector_config = DataCollectorConfig(
            api_key=self.config['binance']['api_key'],
            api_secret=self.config['binance']['api_secret'],
            symbols=self.config['binance']['symbols'],
            storage_type="redis"
        )
        self.data_collector = BinanceDataCollector(collector_config)
        await self.data_collector.initialize()
        
        # 2. 初始化策略引擎
        self.strategy_engine = StrategyEngine()
        
        # 注册策略
        for strategy_config in self.config['strategies'].values():
            if strategy_config.get('enabled', True):
                strategy = create_strategy_from_config(strategy_config)
                self.strategy_engine.register_strategy(strategy)
                logger.info(f"策略已注册: {strategy.name}")
        
        # 注册信号处理器
        self.strategy_engine.register_signal_handler(self._handle_trading_signal)
        
        # 3. 初始化风险管理器
        risk_config = RiskConfig(
            max_position_size=self.config['risk_management']['max_position_size'],
            max_total_exposure=self.config['risk_management']['max_total_exposure'],
            max_open_positions=self.config['risk_management']['max_open_orders'],
            default_stop_loss=self.config['risk_management']['stop_loss'],
            default_take_profit=self.config['risk_management']['take_profit'],
            max_daily_loss=self.config['risk_management']['max_daily_loss'],
            risk_per_trade=0.01,
            initial_capital=self.config['trading']['paper_balance']
        )
        self.risk_manager = RiskManager(risk_config)
        
        # 4. 初始化交易执行器
        exec_config = ExecutionConfig(
            mode=TradeMode.PAPER if self.config['trading']['mode'] == "paper" else TradeMode.LIVE,
            api_key=self.config['binance']['api_key'],
            api_secret=self.config['binance']['api_secret'],
            testnet=True,  # 默认使用测试网
            fee_rate=self.config['trading']['fee_rate'],
            paper_balance={"USDT": self.config['trading']['paper_balance']}
        )
        self.trade_executor = TradeExecutor(exec_config)
        await self.trade_executor.connect()
        
        logger.info("交易系统初始化完成")
    
    async def start(self):
        """启动交易系统"""
        if self.running:
            logger.warning("交易系统已在运行中")
            return
        
        self.running = True
        logger.info("启动交易系统...")
        
        try:
            # 启动数据采集
            data_task = asyncio.create_task(self._start_data_collection())
            
            # 启动策略引擎
            strategy_task = asyncio.create_task(self._run_strategy_engine())
            
            # 启动风险监控
            risk_task = asyncio.create_task(self._monitor_risk())
            
            # 等待所有任务
            await asyncio.gather(data_task, strategy_task, risk_task)
            
        except KeyboardInterrupt:
            logger.info("接收到停止信号")
        except Exception as e:
            logger.error(f"交易系统运行错误: {e}")
        finally:
            await self.stop()
    
    async def _start_data_collection(self):
        """启动数据采集"""
        logger.info("启动数据采集...")
        
        # 这里可以启动WebSocket数据流
        # 为了简化，我们使用轮询方式
        while self.running:
            try:
                # 获取市场数据
                market_data = await self._get_market_data()
                
                # 更新策略引擎
                for symbol, data in market_data.items():
                    if isinstance(data, pd.DataFrame):
                        self.strategy_engine.update_market_data(symbol, data)
                
                # 更新风险管理器
                price_data = {symbol: data['close'].iloc[-1] if isinstance(data, pd.DataFrame) else data 
                             for symbol, data in market_data.items()}
                alerts = self.risk_manager.update_positions(price_data)
                
                # 处理警报
                for alert in alerts:
                    await self._handle_risk_alert(alert)
                
                await asyncio.sleep(1)  # 1秒间隔
                
            except Exception as e:
                logger.error(f"数据采集错误: {e}")
                await asyncio.sleep(5)
    
    async def _get_market_data(self) -> Dict[str, pd.DataFrame]:
        """获取市场数据"""
        market_data = {}
        
        for symbol in self.config['binance']['symbols']:
            try:
                # 获取历史K线数据
                df = await self.data_collector.get_historical_data(
                    symbol=symbol,
                    interval="1m",
                    limit=100
                )
                market_data[symbol] = df
            except Exception as e:
                logger.error(f"获取 {symbol} 数据失败: {e}")
        
        return market_data
    
    async def _run_strategy_engine(self):
        """运行策略引擎"""
        logger.info("启动策略引擎...")
        
        while self.running:
            try:
                # 运行策略
                signals = self.strategy_engine.run_strategies()
                
                # 记录信号
                if signals:
                    logger.info(f"生成 {len(signals)} 个交易信号")
                
                await asyncio.sleep(5)  # 5秒间隔
                
            except Exception as e:
                logger.error(f"策略引擎运行错误: {e}")
                await asyncio.sleep(10)
    
    async def _handle_trading_signal(self, signal: Signal):
        """处理交易信号"""
        logger.info(f"处理交易信号: {signal.symbol} - {signal.signal_type.value} - 强度: {signal.strength:.2f}")
        
        # 检查风险限制
        violations = self.risk_manager.check_risk_limits()
        if violations:
            logger.warning(f"风险限制违规，跳过交易: {violations}")
            return
        
        # 获取当前价格
        current_price = signal.price
        
        if signal.signal_type == SignalType.BUY:
            await self._execute_buy_order(signal.symbol, current_price, signal.strength)
        elif signal.signal_type == SignalType.SELL:
            await self._execute_sell_order(signal.symbol, current_price, signal.strength)
    
    async def _execute_buy_order(self, symbol: str, price: float, strength: float):
        """执行买单"""
        try:
            # 计算仓位大小
            stop_loss_price = price * (1 - self.config['risk_management']['stop_loss'])
            risk_percentage = 0.01 * strength  # 根据信号强度调整风险
            
            position_size = self.risk_manager.calculate_position_size(
                symbol=symbol,
                entry_price=price,
                stop_loss_price=stop_loss_price,
                risk_percentage=risk_percentage
            )
            
            if position_size <= 0:
                logger.warning(f"仓位大小为0，跳过交易: {symbol}")
                return
            
            # 计算止盈价格
            take_profit_price = price * (1 + self.config['risk_management']['take_profit'])
            
            # 下单
            order = await self.trade_executor.place_order(
                symbol=symbol,
                side="BUY",
                order_type="MARKET",
                quantity=position_size
            )
            
            if order and order.filled_quantity > 0:
                # 开仓
                position_id = self.risk_manager.open_position(
                    symbol=symbol,
                    entry_price=order.avg_price,
                    quantity=order.filled_quantity,
                    side="BUY",
                    stop_loss=stop_loss_price,
                    take_profit=take_profit_price
                )
                
                if position_id:
                    logger.info(f"买单执行成功: {symbol} - 仓位ID: {position_id}")
                else:
                    logger.error(f"开仓失败: {symbol}")
            
        except Exception as e:
            logger.error(f"执行买单失败: {e}")
    
    async def _execute_sell_order(self, symbol: str, price: float, strength: float):
        """执行卖单"""
        try:
            # 检查是否有持仓
            open_positions = [p for p in self.risk_manager.positions.values() 
                            if p.symbol == symbol and p.status.name == "OPEN" and p.side == "BUY"]
            
            if not open_positions:
                logger.warning(f"没有 {symbol} 的多头持仓，跳过卖单")
                return
            
            # 平掉所有持仓
            for position in open_positions:
                # 下单
                order = await self.trade_executor.place_order(
                    symbol=symbol,
                    side="SELL",
                    order_type="MARKET",
                    quantity=position.quantity
                )
                
                if order and order.filled_quantity > 0:
                    # 平仓
                    pnl, pnl_percentage = self.risk_manager.close_position(
                        position.position_id,
                        order.avg_price
                    )
                    
                    logger.info(f"卖单执行成功: {symbol} - PNL: {pnl:.2f} ({pnl_percentage:.2f}%)")
            
        except Exception as e:
            logger.error(f"执行卖单失败: {e}")
    
    async def _monitor_risk(self):
        """监控风险"""
        logger.info("启动风险监控...")
        
        while self.running:
            try:
                # 检查风险限制
                violations = self.risk_manager.check_risk_limits()
                
                if violations:
                    logger.warning(f"风险限制违规: {violations}")
                    
                    # 如果日亏损超限，停止交易
                    for violation in violations:
                        if violation['type'] == 'DAILY_LOSS_LIMIT':
                            logger.error("日亏损超限，停止所有交易")
                            # 这里可以添加停止交易的逻辑
                
                # 获取投资组合指标
                metrics = self.risk_manager.get_portfolio_metrics()
                
                # 记录关键指标
                if metrics['open_positions'] > 0:
                    logger.info(
                        f"投资组合状态 - 持仓: {metrics['open_positions']}, "
                        f"总PNL: {metrics['total_pnl']:.2f}, "
                        f"总敞口: {metrics['exposure_percentage']:.1f}%"
                    )
                
                await asyncio.sleep(10)  # 10秒间隔
                
            except Exception as e:
                logger.error(f"风险监控错误: {e}")
                await asyncio.sleep(30)
    
    async def _handle_risk_alert(self, alert: Dict):
        """处理风险警报"""
        alert_type = alert['type']
        position_id = alert['position_id']
        
        if alert_type == 'STOP_LOSS':
            logger.warning(f"止损触发: {position_id}")
            # 执行止损
            position = self.risk_manager.positions.get(position_id)
            if position:
                await self._execute_sell_order(position.symbol, alert['price'], 1.0)
        
        elif alert_type == 'TAKE_PROFIT':
            logger.info(f"止盈触发: {position_id}")
            # 执行止盈
            position = self.risk_manager.positions.get(position_id)
            if position:
                await self._execute_sell_order(position.symbol, alert['price'], 1.0)
    
    async def stop(self):
        """停止交易系统"""
        if not self.running:
            return
        
        self.running = False
        logger.info("停止交易系统...")
        
        try:
            # 停止数据采集
            if self.data_collector:
                await self.data_collector.stop()
            
            # 断开交易连接
            if self.trade_executor:
                await self.trade_executor.disconnect()
            
            # 保存状态
            self._save_system_state()
            
            logger.info("交易系统已停止")
            
        except Exception as e:
            logger.error(f"停止交易系统时发生错误: {e}")
    
    def _save_system_state(self):
        """保存系统状态"""
        try:
            state = {
                'timestamp': datetime.now().isoformat(),
                'portfolio_metrics': self.risk_manager.get_portfolio_metrics() if self.risk_manager else {},
                'account_summary': self.trade_executor.get_account_summary() if self.trade_executor else {},
                'open_positions': len([p for p in self.risk_manager.positions.values() 
                                      if p.status.name == "OPEN"]) if self.risk_manager else 0
            }
            
            with open('logs/system_state.json', 'w') as f:
                json.dump(state, f, indent=2, default=str)
            
            logger.info("系统状态已保存")
            
        except Exception as e:
            logger.error(f"保存系统状态失败: {e}")
    
    def get_system_status(self) -> Dict:
        """获取系统状态"""
        return {
            'running': self.running,
            'symbols': self.config['binance']['symbols'],
            'strategies': list(self.strategy_engine.strategies.keys()) if self.strategy_engine else [],
            'portfolio_metrics': self.risk_manager.get_portfolio_metrics() if self.risk_manager else {},
            'account_summary': self.trade_executor.get_account_summary() if self.trade_executor else {}
        }

def signal_handler(signum, frame):
    """信号处理器"""
    logger.info(f"接收到信号 {signum}，准备停止系统...")
    sys.exit(0)

async def main():
    """主函数"""
    # 注册信号处理器
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 创建控制器
    controller = TradingSystemController()
    
    try:
        # 初始化
        await controller.initialize()
        
        # 启动
        await controller.start()
        
    except KeyboardInterrupt:
        logger.info("用户中断")
    except Exception as e:
        logger.error(f"系统运行失败: {e}")
    finally:
        # 确保系统正确停止
        await controller.stop()

if __name__ == "__main__":
    asyncio.run(main())