"""Order management utilities."""

from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum
from .client import BinanceClient, BinanceClientException
from .validators import InputValidator
from .logging_config import logger


@dataclass
class OrderResult:
    """Data class for order results."""
    success: bool
    order_id: Optional[str] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    order_type: Optional[str] = None
    quantity: Optional[float] = None
    price: Optional[float] = None
    status: Optional[str] = None
    executed_qty: Optional[float] = None
    avg_price: Optional[float] = None
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


class OrderManager:
    """Manages order placement and validation."""
    
    def __init__(self, client: BinanceClient):
        """
        Initialize order manager.
        
        Args:
            client: Binance client instance
        """
        self.client = client
        self.validator = InputValidator()
        logger.info("OrderManager initialized")
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> OrderResult:
        """
        Place an order with validation.
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET/LIMIT/STOP_LIMIT)
            quantity: Order quantity
            price: Price (required for LIMIT/STOP_LIMIT)
            stop_price: Stop price (required for STOP_LIMIT)
            
        Returns:
            OrderResult with success status and details
        """
        # Validate input
        is_valid, error_msg = self.validator.validate_order_params(
            symbol, side, order_type, quantity, price, stop_price
        )
        
        if not is_valid:
            logger.error(f"Order validation failed: {error_msg}")
            return OrderResult(success=False, error_message=error_msg)
        
        # Normalize inputs
        symbol = symbol.strip().upper()
        side = side.strip().upper()
        order_type = order_type.strip().upper()

        # Validate symbol-specific Binance filters
        symbol_info = self.client.get_symbol_info(symbol)
        if not symbol_info:
            error_msg = f"Symbol {symbol} is not supported on Binance Futures testnet"
            logger.error(error_msg)
            return OrderResult(success=False, error_message=error_msg)

        is_valid, error_msg = self.validator.validate_symbol_filters(
            symbol_info, quantity, price, order_type
        )

        if not is_valid:
            logger.error(f"Order filter validation failed: {error_msg}")
            return OrderResult(success=False, error_message=error_msg)

        logger.info(
            f"Placing order - Symbol: {symbol}, Side: {side}, "
            f"Type: {order_type}, Qty: {quantity}"
        )
        side = side.strip().upper()
        order_type = order_type.strip().upper()
        
        logger.info(
            f"Placing order - Symbol: {symbol}, Side: {side}, "
            f"Type: {order_type}, Qty: {quantity}"
        )
        
        try:
            # Place order via API
            api_response = self.client.place_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price
            )
            
            # Log the full response for debugging
            logger.info(f"API Response: {api_response}")
            
            # Extract and prepare result
            result = OrderResult(
                success=True,
                order_id=str(api_response.get("orderId")),
                symbol=api_response.get("symbol"),
                side=api_response.get("side"),
                order_type=api_response.get("type"),
                quantity=float(api_response.get("origQty", 0)),
                price=float(api_response.get("price", 0)) if api_response.get("price") else None,
                status=api_response.get("status"),
                executed_qty=float(api_response.get("executedQty", 0)),
                avg_price=float(api_response.get("avgPrice", 0)) if api_response.get("avgPrice") else None,
            )
            
            logger.info(f"Order placed successfully - ID: {result.order_id}")
            
            return result
            
        except BinanceClientException as e:
            error_msg = str(e)
            logger.error(f"Order placement failed: {error_msg}")
            
            return OrderResult(
                success=False,
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                error_message=error_msg
            )
        
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(error_msg)
            
            return OrderResult(
                success=False,
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                error_message=error_msg
            )
