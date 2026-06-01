"""Input validation utilities for trading bot."""

from decimal import Decimal, InvalidOperation
from typing import Dict, Any, Tuple
from enum import Enum


class OrderSide(str, Enum):
    """Order side enumeration."""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Order type enumeration."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LIMIT = "STOP_LIMIT"


class InputValidator:
    """Validates user input for trading operations."""
    
    # Minimum and maximum values
    MIN_QUANTITY = 0.001
    MAX_QUANTITY = 1000000
    MIN_PRICE = 0.01
    MAX_PRICE = 1000000
    
    @staticmethod
    def validate_symbol(symbol: str) -> Tuple[bool, str]:
        """
        Validate trading symbol format.
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not symbol:
            return False, "Symbol cannot be empty"
        
        symbol = symbol.strip().upper()
        
        if not symbol.endswith("USDT"):
            return False, "Symbol must be USDT trading pair (e.g., BTCUSDT)"
        
        if len(symbol) < 5:
            return False, "Invalid symbol format"
        
        return True, ""
    
    @staticmethod
    def validate_side(side: str) -> Tuple[bool, str]:
        """
        Validate order side.
        
        Args:
            side: Order side (BUY or SELL)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not side:
            return False, "Side cannot be empty"
        
        side_upper = side.strip().upper()
        
        if side_upper not in [OrderSide.BUY.value, OrderSide.SELL.value]:
            return False, f"Side must be either {OrderSide.BUY.value} or {OrderSide.SELL.value}"
        
        return True, ""
    
    @staticmethod
    def validate_order_type(order_type: str) -> Tuple[bool, str]:
        """
        Validate order type.
        
        Args:
            order_type: Order type (MARKET, LIMIT, or STOP_LIMIT)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not order_type:
            return False, "Order type cannot be empty"
        
        order_type_upper = order_type.strip().upper()
        
        valid_types = [t.value for t in OrderType]
        if order_type_upper not in valid_types:
            return False, f"Order type must be one of: {', '.join(valid_types)}"
        
        return True, ""
    
    @staticmethod
    def validate_quantity(quantity: Any) -> Tuple[bool, str]:
        """
        Validate order quantity.
        
        Args:
            quantity: Order quantity
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            qty = float(quantity)
        except (ValueError, TypeError):
            return False, "Quantity must be a valid number"
        
        if qty < InputValidator.MIN_QUANTITY:
            return False, f"Quantity must be at least {InputValidator.MIN_QUANTITY}"
        
        if qty > InputValidator.MAX_QUANTITY:
            return False, f"Quantity cannot exceed {InputValidator.MAX_QUANTITY}"
        
        return True, ""
    
    @staticmethod
    def validate_price(price: Any) -> Tuple[bool, str]:
        """
        Validate order price.
        
        Args:
            price: Order price
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            p = float(price)
        except (ValueError, TypeError):
            return False, "Price must be a valid number"
        
        if p < InputValidator.MIN_PRICE:
            return False, f"Price must be at least {InputValidator.MIN_PRICE}"
        
        if p > InputValidator.MAX_PRICE:
            return False, f"Price cannot exceed {InputValidator.MAX_PRICE}"
        
        return True, ""

    @staticmethod
    def _to_decimal(value: Any) -> Decimal:
        return Decimal(str(value))

    @staticmethod
    def _is_multiple_of(value: Decimal, step: Decimal) -> bool:
        if step == 0:
            return False
        quotient = value / step
        return quotient == quotient.quantize(Decimal("1"))

    @staticmethod
    def validate_symbol_filters(
        symbol_info: Dict[str, Any],
        quantity: Any,
        price: Any,
        order_type: str
    ) -> Tuple[bool, str]:
        """
        Validate order parameters against Binance symbol-specific filters.
        """
        try:
            qty = InputValidator._to_decimal(quantity)
        except (ValueError, TypeError, InvalidOperation):
            return False, "Quantity must be a valid number"

        if price is not None:
            try:
                p = InputValidator._to_decimal(price)
            except (ValueError, TypeError, InvalidOperation):
                return False, "Price must be a valid number"
        else:
            p = None

        filters = {f["filterType"]: f for f in symbol_info.get("filters", [])}

        lot_size = filters.get("LOT_SIZE")
        if lot_size:
            min_qty = InputValidator._to_decimal(lot_size.get("minQty", "0"))
            max_qty = InputValidator._to_decimal(lot_size.get("maxQty", "0"))
            step_size = InputValidator._to_decimal(lot_size.get("stepSize", "0"))

            if qty < min_qty:
                return False, f"Quantity must be at least {min_qty} for this symbol"
            if qty > max_qty:
                return False, f"Quantity cannot exceed {max_qty} for this symbol"
            if step_size > 0 and not InputValidator._is_multiple_of(qty, step_size):
                return False, f"Quantity must be a multiple of {step_size}"

        price_filter = filters.get("PRICE_FILTER")
        if p is not None and price_filter:
            min_price = InputValidator._to_decimal(price_filter.get("minPrice", "0"))
            max_price = InputValidator._to_decimal(price_filter.get("maxPrice", "0"))
            tick_size = InputValidator._to_decimal(price_filter.get("tickSize", "0"))

            if p < min_price:
                return False, f"Price must be at least {min_price}"
            if p > max_price:
                return False, f"Price cannot exceed {max_price}"
            if tick_size > 0 and not InputValidator._is_multiple_of(p, tick_size):
                return False, f"Price must increment in steps of {tick_size}"

        min_notional = filters.get("MIN_NOTIONAL")
        if min_notional and p is not None:
            min_notional_value = InputValidator._to_decimal(
                min_notional.get("notional") or min_notional.get("minNotional", "0")
            )
            notional = qty * p
            if notional < min_notional_value:
                return False, f"Order notional must be at least {min_notional_value}"

        return True, ""
    
    @staticmethod
    def validate_order_params(
        symbol: str,
        side: str,
        order_type: str,
        quantity: Any,
        price: Any = None,
        stop_price: Any = None
    ) -> Tuple[bool, str]:
        """
        Validate all order parameters together.
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET/LIMIT/STOP_LIMIT)
            quantity: Order quantity
            price: Order price (required for LIMIT and STOP_LIMIT)
            stop_price: Stop price (required for STOP_LIMIT)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Validate symbol
        is_valid, error = InputValidator.validate_symbol(symbol)
        if not is_valid:
            return False, error
        
        # Validate side
        is_valid, error = InputValidator.validate_side(side)
        if not is_valid:
            return False, error
        
        # Validate order type
        is_valid, error = InputValidator.validate_order_type(order_type)
        if not is_valid:
            return False, error
        
        # Validate quantity
        is_valid, error = InputValidator.validate_quantity(quantity)
        if not is_valid:
            return False, error
        
        # Validate price requirements
        order_type_upper = order_type.strip().upper()
        
        if order_type_upper in [OrderType.LIMIT.value, OrderType.STOP_LIMIT.value]:
            if price is None:
                return False, f"Price is required for {order_type_upper} orders"
            
            is_valid, error = InputValidator.validate_price(price)
            if not is_valid:
                return False, error
        
        # Validate stop price for STOP_LIMIT
        if order_type_upper == OrderType.STOP_LIMIT.value:
            if stop_price is None:
                return False, "Stop price is required for STOP_LIMIT orders"
            
            is_valid, error = InputValidator.validate_price(stop_price)
            if not is_valid:
                return False, f"Stop price: {error}"
        
        return True, ""
