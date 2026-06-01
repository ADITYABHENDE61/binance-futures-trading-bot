"""
Usage Examples - How to use the Trading Bot programmatically
"""

from trading_bot.bot.client import BinanceClient
from trading_bot.bot.orders import OrderManager
from trading_bot.bot.validators import InputValidator

# Example 1: Place a Market Order
# ==================================

def example_market_order():
    """Example: Place a market order"""
    
    # Initialize client with your credentials
    api_key = "your_api_key"
    api_secret = "your_api_secret"
    
    client = BinanceClient(api_key, api_secret)
    order_manager = OrderManager(client)
    
    # Place a market order to BUY 0.01 BTC
    result = order_manager.place_order(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.01
    )
    
    if result.success:
        print(f"✓ Order placed! ID: {result.order_id}")
        print(f"  Status: {result.status}")
        print(f"  Executed: {result.executed_qty} / {result.quantity}")
    else:
        print(f"✗ Order failed: {result.error_message}")


# Example 2: Place a Limit Order
# ==================================

def example_limit_order():
    """Example: Place a limit order"""
    
    api_key = "your_api_key"
    api_secret = "your_api_secret"
    
    client = BinanceClient(api_key, api_secret)
    order_manager = OrderManager(client)
    
    # Place a limit order to SELL 0.5 ETH at 2500 USDT
    result = order_manager.place_order(
        symbol="ETHUSDT",
        side="SELL",
        order_type="LIMIT",
        quantity=0.5,
        price=2500.00
    )
    
    if result.success:
        print(f"✓ Limit order placed! ID: {result.order_id}")
    else:
        print(f"✗ Order failed: {result.error_message}")


# Example 3: Place a Stop-Limit Order
# ==================================

def example_stop_limit_order():
    """Example: Place a stop-limit order for risk management"""
    
    api_key = "your_api_key"
    api_secret = "your_api_secret"
    
    client = BinanceClient(api_key, api_secret)
    order_manager = OrderManager(client)
    
    # Place a stop-limit order:
    # - Triggered when price drops to 40000 USDT
    # - Sells 0.01 BTC at 39900 USDT
    result = order_manager.place_order(
        symbol="BTCUSDT",
        side="SELL",
        order_type="STOP_LIMIT",
        quantity=0.01,
        price=39900.00,
        stop_price=40000.00
    )
    
    if result.success:
        print(f"✓ Stop-limit order placed! ID: {result.order_id}")
    else:
        print(f"✗ Order failed: {result.error_message}")


# Example 4: Get Account Information
# ==================================

def example_account_info():
    """Example: Retrieve account information"""
    
    api_key = "your_api_key"
    api_secret = "your_api_secret"
    
    client = BinanceClient(api_key, api_secret)
    
    account = client.get_account_info()
    
    print("Account Information:")
    print(f"  Total Balance: ${account.get('totalWalletBalance')}")
    print(f"  Unrealized P&L: ${account.get('totalUnrealizedProfit')}")
    print(f"  Margin Balance: ${account.get('totalMarginBalance')}")
    print(f"  Available: ${account.get('availableBalance')}")


# Example 5: Input Validation
# ==================================

def example_validation():
    """Example: Validate user inputs before placing orders"""
    
    validator = InputValidator()
    
    # Validate individual inputs
    is_valid, error = validator.validate_symbol("BTCUSDT")
    print(f"Symbol validation: {is_valid} - {error if error else 'OK'}")
    
    is_valid, error = validator.validate_quantity(0.01)
    print(f"Quantity validation: {is_valid} - {error if error else 'OK'}")
    
    is_valid, error = validator.validate_price(43500.00)
    print(f"Price validation: {is_valid} - {error if error else 'OK'}")
    
    # Validate complete order
    is_valid, error = validator.validate_order_params(
        symbol="BTCUSDT",
        side="BUY",
        order_type="LIMIT",
        quantity=0.01,
        price=43500.00
    )
    print(f"\nComplete order validation: {is_valid}")
    if error:
        print(f"Error: {error}")


# Example 6: Batch Operations
# ==================================

def example_batch_orders():
    """Example: Place multiple orders in sequence"""
    
    api_key = "your_api_key"
    api_secret = "your_api_secret"
    
    client = BinanceClient(api_key, api_secret)
    order_manager = OrderManager(client)
    
    orders_to_place = [
        {"symbol": "BTCUSDT", "side": "BUY", "quantity": 0.01},
        {"symbol": "ETHUSDT", "side": "BUY", "quantity": 0.1},
        {"symbol": "BNBUSDT", "side": "BUY", "quantity": 0.5},
    ]
    
    for order in orders_to_place:
        result = order_manager.place_order(
            symbol=order["symbol"],
            side=order["side"],
            order_type="MARKET",
            quantity=order["quantity"]
        )
        
        if result.success:
            print(f"✓ {order['symbol']}: Order {result.order_id} placed")
        else:
            print(f"✗ {order['symbol']}: {result.error_message}")


# Example 7: Error Handling
# ==================================

def example_error_handling():
    """Example: Proper error handling"""
    
    api_key = "your_api_key"
    api_secret = "your_api_secret"
    
    try:
        client = BinanceClient(api_key, api_secret)
        order_manager = OrderManager(client)
        
        # This will fail with validation error
        result = order_manager.place_order(
            symbol="INVALID",  # Invalid symbol
            side="BUY",
            order_type="MARKET",
            quantity=-1  # Invalid quantity
        )
        
        if not result.success:
            print(f"Validation failed: {result.error_message}")
        
    except Exception as e:
        print(f"Unexpected error: {e}")


# Example 8: Using Environment Variables
# ==================================

def example_with_env_vars():
    """Example: Using environment variables for credentials"""
    
    import os
    
    # Get credentials from environment
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        print("Error: BINANCE_API_KEY and BINANCE_API_SECRET not set")
        return
    
    client = BinanceClient(api_key, api_secret)
    order_manager = OrderManager(client)
    
    result = order_manager.place_order(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.01
    )
    
    print(f"Order result: {result}")


if __name__ == "__main__":
    # Run examples (uncomment to run)
    
    # example_validation()
    # example_account_info()
    # example_market_order()
    # example_limit_order()
    # example_stop_limit_order()
    # example_batch_orders()
    # example_error_handling()
    
    print("Examples available in this file. Uncomment to run.")
    print("\nMake sure to:")
    print("1. Set your API credentials (BINANCE_API_KEY and BINANCE_API_SECRET)")
    print("2. Uncomment the example function you want to run")
    print("3. Run: python examples.py")
