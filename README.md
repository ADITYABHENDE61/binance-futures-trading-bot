# Binance Futures Trading Bot 🤖

A professional, production-ready Python trading bot for Binance Futures Testnet with an advanced CLI interface and comprehensive error handling.

## Features ✨

- **Market Orders**: Place market orders instantly
- **Limit Orders**: Set custom price targets
- **Stop-Limit Orders**: Advanced risk management (bonus feature)
- **Beautiful CLI UI**: Rich-formatted interface with tables and prompts
- **Complete Logging**: All requests, responses, and errors logged to file
- **Input Validation**: Comprehensive validation for all parameters
- **Error Handling**: Robust error handling for API failures and network issues
- **Account Info**: View account balance and unrealized profits
- **Testnet Ready**: Pre-configured for Binance Futures Testnet

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance API client wrapper
│   ├── orders.py          # Order placement logic & validation
│   ├── validators.py      # Input validation utilities
│   └── logging_config.py  # Logging setup
├── cli.py                 # Advanced CLI interface
├── README.md              # This file
└── requirements.txt       # Python dependencies

logs/
└── trading_bot_*.log      # Generated log files
```

## Installation

### 1. Clone/Download the Repository

```bash
# If from git
git clone https://github.com/ADITYABHENDE61/binance-futures-trading-bot
cd trading_bot

# Or unzip the provided folder
```

### 2. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### 3. Get Binance Testnet Credentials

1. Go to https://testnet.binancefuture.com
2. Register/Login with your account
3. Navigate to Account → API Management
4. Create an API key with the following permissions:
   - ✓ Futures Account Read
   - ✓ Futures Trading (Enable Futures Trading option)
5. Copy your API Key and Secret Key

## Configuration

### Environment Variables (Recommended)

Set your API credentials as environment variables:

```bash
# On Windows (PowerShell):
$env:BINANCE_API_KEY="your_api_key"
$env:BINANCE_API_SECRET="your_api_secret"

# On Windows (Command Prompt):
set BINANCE_API_KEY=your_api_key
set BINANCE_API_SECRET=your_api_secret

# On macOS/Linux:
export BINANCE_API_KEY="your_api_key"
export BINANCE_API_SECRET="your_api_secret"
```

### Running the Application

```bash
python -m trading_bot.cli
```

When running without environment variables, the application will prompt you to enter your credentials.

## Usage Guide

### Main Menu

The application presents an interactive menu with the following options:

```
[1] Place MARKET Order      - Execute immediate orders at current price
[2] Place LIMIT Order       - Place orders at specific prices
[3] Place STOP-LIMIT Order  - Advanced risk management orders
[4] View Account Info       - Check balance and portfolio
[5] Manual Order Input      - Full control over all parameters
[6] Exit                    - Close the application
```

### Example: Placing a Market Order

```
1. Select option [1] from main menu
2. Enter Symbol: BTCUSDT (or press Enter for default)
3. Select Side: BUY or SELL
4. Enter Quantity: 0.01
5. Review Order Summary
6. Confirm with "Proceed with order placement?"
7. Order placed! Check the result panel
```

### Example: Placing a Limit Order

```
1. Select option [2] from main menu
2. Enter Symbol: ETHUSDT
3. Select Side: BUY
4. Enter Quantity: 0.01
5. Enter Price: 2050.00
6. Review and confirm
7. Done!
```

> Tip: For `ETHUSDT`, the price must be at least `41.10`, the tick size is `0.01`, and the order notional must be at least `20` USDT. A valid example is `quantity=0.01` and `price=2050.00`.

### Example: Stop-Limit Order

```
1. Select option [3] for Stop-Limit
2. Enter trading parameters
3. Set Stop Price (trigger price)
4. Set Limit Price (order price when triggered)
5. Confirm and place
```

## API Reference

### BinanceClient

```python
from trading_bot.bot.client import BinanceClient

client = BinanceClient(api_key="...", api_secret="...")

# Place an order
order = client.place_order(
    symbol="BTCUSDT",
    side="BUY",
    order_type="MARKET",
    quantity=0.01
)

# Get account info
account = client.get_account_info()
```

### OrderManager

```python
from trading_bot.bot.orders import OrderManager

manager = OrderManager(client)

result = manager.place_order(
    symbol="BTCUSDT",
    side="BUY",
    order_type="LIMIT",
    quantity=0.01,
    price=43500.00
)

if result.success:
    print(f"Order {result.order_id} placed!")
else:
    print(f"Error: {result.error_message}")
```

### Input Validation

```python
from trading_bot.bot.validators import InputValidator

validator = InputValidator()

# Validate individual parameters
is_valid, error = validator.validate_symbol("BTCUSDT")
is_valid, error = validator.validate_quantity(0.01)

# Validate complete order
is_valid, error = validator.validate_order_params(
    symbol="BTCUSDT",
    side="BUY",
    order_type="LIMIT",
    quantity=0.01,
    price=43500.00
)
```

## Logging

All activities are logged to files in the `logs/` directory:

```
logs/
├── trading_bot_20240601_120530.log
├── trading_bot_20240601_145620.log
└── ...
```

Each log file contains:
- Timestamp
- Log level (DEBUG, INFO, WARNING, ERROR)
- Function name and line number
- Detailed message

### Log Levels

- **DEBUG**: Detailed API requests/responses (file only)
- **INFO**: Operation summaries and status updates
- **WARNING**: Non-critical issues
- **ERROR**: Failures and exceptions

## Error Handling

The bot handles various error scenarios:

### Network Errors
- Connection timeouts
- DNS resolution failures
- HTTP errors (4xx, 5xx)

### Validation Errors
- Invalid symbols
- Out-of-range quantities or prices
- Missing required parameters

### API Errors
- Insufficient balance
- Symbol not found
- Invalid order parameters

All errors are:
1. Logged with full context
2. Displayed to user in friendly format
3. Handled gracefully without crashing

## Testing (Testnet Only)

All operations are on **Binance Futures Testnet**:
- Free testing environment
- No real money required
- Full API functionality
- Useful for learning and testing

**Important**: Change to `https://fapi.binance.com` in client.py to trade on mainnet (⚠️ USE WITH CAUTION)

## Validation Rules

### Symbol
- Must end with "USDT"
- Examples: `BTCUSDT`, `ETHUSDT`, `BNBUSDT`

### Quantity
- Minimum: 0.001
- Maximum: 1,000,000

### Price
- Minimum: 0.01
- Maximum: 1,000,000

### Order Types
- **MARKET**: Execute immediately at market price
- **LIMIT**: Execute at specific price or better
- **STOP_LIMIT**: Execute at price when stop is triggered

## Assumptions & Constraints

1. **Testnet Only**: Pre-configured for testnet; mainnet requires API URL change
2. **USDT-M Futures**: Only USDT-margined futures pairs
3. **API Rate Limits**: Binance applies rate limits (typically 1200 requests/min)
4. **Time Sync**: Server time should be within 5 seconds of Binance servers
5. **Credentials**: API key must have futures trading enabled

## Bonus Features Implemented

✅ **Stop-Limit Orders**: Complete implementation with stop price support
✅ **Enhanced CLI UX**: Beautiful colored output, tables, confirmation prompts
✅ **Advanced UI**: Rich library for professional appearance

## Troubleshooting

### "API key invalid"
- Check API key spelling
- Verify API key has testnet access enabled
- Regenerate credentials if needed

### "Invalid symbol"
- Use uppercase symbols (e.g., BTCUSDT not btcusdt)
- Verify symbol is USDT-margined futures pair
- Check symbol exists on Binance Futures

### "Connection timeout"
- Check internet connection
- Verify testnet is reachable: https://testnet.binancefuture.com
- Try again in a few moments

### "Insufficient balance"
- Add funds to testnet account (free test funds available)
- Check account balance with option [4]
- Reduce order quantity

## Performance & Scalability

- **Single orders**: Immediate
- **Batch operations**: Can queue up to ~10 orders
- **Concurrent requests**: Thread-safe client

## Security Considerations

⚠️ **Important**:
- Never hardcode API keys in code
- Use environment variables
- Don't share credentials in logs
- API keys are masked in displayed output
- Use testnet for learning/testing

## Example Log File Output

```
2024-06-01 12:05:30 - trading_bot - INFO - [setup_logging:32] - Logging initialized - Log file: logs/trading_bot_20240601_120530.log
2024-06-01 12:05:35 - trading_bot - INFO - [__init__:23] - BinanceClient initialized with testnet
2024-06-01 12:05:40 - trading_bot - INFO - [place_order:142] - Placing MARKET order: BTCUSDT BUY 0.01
2024-06-01 12:05:41 - trading_bot - DEBUG - [_make_request:95] - Making POST request to /fapi/v1/order with params: ...
2024-06-01 12:05:42 - trading_bot - DEBUG - [_make_request:102] - Response status: 200
2024-06-01 12:05:42 - trading_bot - INFO - [place_order:156] - Order placed successfully - Order ID: 12345678
```

## FAQ

**Q: Can I use this on mainnet?**
A: Yes, but change the URL in `bot/client.py` line 16. ⚠️ Be very careful with real money!

**Q: How do I stop the bot?**
A: Select option [6] from the main menu or press Ctrl+C.

**Q: Are my API keys secure?**
A: They're only stored in environment variables, never hardcoded or logged.

**Q: Can I automate this?**
A: You can import the bot modules and use them in your own scripts.

## Requirements

- Python 3.8+
- Windows, macOS, or Linux
- Internet connection
- Binance Testnet account

## Support & Issues

If you encounter any issues:
1. Check the log file in `logs/`
2. Review error messages carefully
3. Verify API credentials and testnet access
4. Check network connectivity

## License

MIT License - Feel free to use and modify for your needs.

## Version

**v1.0.0** - Initial release with full features

---

**Built with ❤️ for traders** | **Tested on Binance Futures Testnet**
