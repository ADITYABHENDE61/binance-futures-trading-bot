"""
Trading Bot - Binance Futures Testnet
A professional trading bot application with advanced UI and order management.
"""

__version__ = "1.0.0"
__author__ = "Trading Bot Team"

from .bot.client import BinanceClient
from .bot.orders import OrderManager

__all__ = ["BinanceClient", "OrderManager"]
