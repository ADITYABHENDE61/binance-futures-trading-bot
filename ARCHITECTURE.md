# Architecture & Code Structure

## High-Level Architecture

```
┌─────────────────────────────────────────────────────┐
│              User Interface (CLI)                    │
│  ├─ Beautiful Rich-formatted menus                  │
│  ├─ Input prompts with validation                   │
│  └─ Order results display                           │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│           Order Management Layer                     │
│  ├─ OrderManager (orchestration)                    │
│  ├─ InputValidator (validation)                     │
│  └─ OrderResult (data class)                        │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│         Binance API Client Layer                     │
│  ├─ BinanceClient (HTTP wrapper)                    │
│  ├─ HMAC-SHA256 signature generation                │
│  ├─ Request/response handling                       │
│  └─ Error handling                                  │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│        Binance Futures Testnet API                   │
│  ├─ /fapi/v1/order (place orders)                   │
│  ├─ /fapi/v2/account (account info)                 │
│  └─ /fapi/v1/exchangeInfo (symbol data)             │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│         Logging & Monitoring                         │
│  ├─ File logging (logs/*.log)                       │
│  ├─ Console logging (INFO+)                         │
│  └─ Debug logging (file only)                       │
└─────────────────────────────────────────────────────┘
```

## Module Details

### 1. CLI Module (`cli.py`)

**Purpose**: User interface and interaction

**Key Classes**:
- `TradingBotCLI`: Main interface

**Key Methods**:
- `print_header()`: Display app title
- `print_menu()`: Show menu options
- `place_market_order()`: Market order flow
- `place_limit_order()`: Limit order flow
- `place_stop_limit_order()`: Stop-limit order flow
- `get_account_info()`: Display account data
- `_place_order_internal()`: Common order logic
- `_show_order_summary()`: Display order details
- `_show_order_result()`: Display result panel

**Dependencies**:
- `rich` - Terminal formatting
- `bot.client` - API interaction
- `bot.orders` - Order management

### 2. Client Module (`client.py`)

**Purpose**: Binance API communication

**Key Classes**:
- `BinanceClientException`: Custom exception
- `BinanceClient`: API wrapper

**Key Methods**:
- `__init__()`: Initialize with credentials
- `_generate_signature()`: HMAC-SHA256 signing
- `_get_headers()`: API key headers
- `_make_request()`: HTTP request handler
- `place_order()`: Create new order
- `get_account_info()`: Fetch account data
- `get_symbol_info()`: Get trading pair info

**API Endpoints Used**:
- `POST /fapi/v1/order` - Place order
- `GET /fapi/v2/account` - Account info
- `GET /fapi/v1/exchangeInfo` - Exchange data

### 3. Orders Module (`orders.py`)

**Purpose**: Order management and orchestration

**Key Classes**:
- `OrderResult`: Data class for order results
- `OrderManager`: Order placement with validation

**Key Methods**:
- `__init__()`: Initialize with client
- `place_order()`: Place order with validation

**Returns**: `OrderResult` object with success status

### 4. Validators Module (`validators.py`)

**Purpose**: Input validation

**Key Classes**:
- `OrderSide`: Enum for BUY/SELL
- `OrderType`: Enum for order types
- `InputValidator`: Validation logic

**Key Methods**:
- `validate_symbol()`: Check symbol format
- `validate_side()`: Check BUY/SELL
- `validate_order_type()`: Check order type
- `validate_quantity()`: Check quantity range
- `validate_price()`: Check price range
- `validate_order_params()`: Complete validation

### 5. Logging Module (`logging_config.py`)

**Purpose**: Centralized logging setup

**Key Functions**:
- `setup_logging()`: Initialize logging
- Returns global `logger` instance

**Log Levels**:
- DEBUG: Detailed API communication (file only)
- INFO: Important events (file + console)
- ERROR: Failures and exceptions (file + console)

## Data Flow

### Placing an Order

```
User Input (CLI)
    ↓
InputValidator.validate_order_params()
    ↓
OrderManager.place_order()
    ↓
BinanceClient.place_order()
    ↓
_make_request(POST /fapi/v1/order)
    ↓
Binance API (Testnet)
    ↓
API Response (JSON)
    ↓
OrderResult object
    ↓
Display in UI
    ↓
Log to file
```

## Error Handling Strategy

```
User Input
    ↓
Try:
  ├─ Validation
  ├─ API Call
  └─ Response Parsing
    ↓
Catch:
  ├─ BinanceClientException
  ├─ Network Errors
  ├─ JSON Errors
  └─ Unexpected Errors
    ↓
Log Error
    ↓
Return OrderResult(success=False, error_message="...")
    ↓
Display Error to User
```

## API Security

### HMAC-SHA256 Signature

1. Create query string from parameters
2. Sign with API secret using SHA256
3. Add signature to request

**Example**:
```python
# Parameters: symbol=BTCUSDT&side=BUY&quantity=0.01&timestamp=1717238629789
# Secret: myapisecret
# Signature: hash(parameters, secret) → "a1b2c3d4e5f6..."
```

## Logging Structure

```
logs/
├── trading_bot_20240601_142345.log  (Date/time stamped)
│
├── Contents:
│   ├─ 2024-06-01 14:23:45,123 - INFO - Order placed
│   ├─ 2024-06-01 14:23:45,234 - DEBUG - API Request
│   └─ 2024-06-01 14:23:45,345 - DEBUG - API Response
│
└── Multiple files for multiple runs
```

## Validation Rules Reference

### Symbol
- Pattern: `[A-Z]+USDT`
- Examples: `BTCUSDT`, `ETHUSDT`
- Min length: 5 characters

### Quantity
- Min: 0.001
- Max: 1,000,000
- Type: Float

### Price
- Min: 0.01
- Max: 1,000,000
- Type: Float

### Side
- Values: `BUY`, `SELL`
- Case: Insensitive

### Order Type
- Values: `MARKET`, `LIMIT`, `STOP_LIMIT`
- Case: Insensitive

## Performance Considerations

- **Single Order**: < 1 second
- **Multiple Orders**: Sequential (respect rate limits)
- **Account Query**: ~1 second
- **API Rate Limit**: 1200 requests/minute

## Thread Safety

- `BinanceClient`: Thread-safe for multiple requests
- `OrderManager`: Stateless, thread-safe
- `logging`: Python logging is thread-safe
- `InputValidator`: Stateless, thread-safe

## Extension Points

### Adding New Order Type

1. Add to `OrderType` enum in `validators.py`
2. Add validation in `InputValidator`
3. Add to `BinanceClient.place_order()`
4. Add UI in `cli.py`

### Adding New Validation

1. Create method in `InputValidator`
2. Call from `validate_order_params()`
3. Handle error in `OrderManager.place_order()`

### Custom API Endpoints

1. Add to `BinanceClient.ENDPOINTS`
2. Create wrapper method
3. Use `_make_request()` for HTTP

## Code Metrics

- **Total Lines**: ~1500
- **Classes**: 8
- **Methods**: 45+
- **Docstrings**: 100% coverage
- **Error Handling**: Comprehensive

## Dependencies

### Core
- **requests** ≥2.31.0: HTTP library
- **rich** ≥13.7.0: Terminal formatting

### Optional
- **python-binance** ≥1.0.17: (for future use)

### Development
- **pytest**: Testing
- **black**: Code formatting
- **flake8**: Linting
- **mypy**: Type checking

---

**Architecture designed for clarity, maintainability, and extensibility.**
