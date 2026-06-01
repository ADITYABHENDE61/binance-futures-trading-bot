# Testing & Validation Guide

## Pre-Launch Testing Checklist

### 1. Environment Setup ✓
- [ ] Python 3.8+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Binance Testnet account created
- [ ] API credentials generated
- [ ] Environment variables set

### 2. Code Quality ✓
- [ ] No syntax errors
- [ ] All imports available
- [ ] Logging configured
- [ ] Error handling present

### 3. Functional Testing

#### Test 1: Application Startup
```bash
python main.py
```
**Expected**: Beautiful header displays, menu appears
**Pass/Fail**: ___

#### Test 2: Market Order
1. Select [1] Place MARKET Order
2. Symbol: BTCUSDT
3. Side: BUY
4. Quantity: 0.01
5. Confirm order

**Expected**: Order placed successfully, order ID shown
**Pass/Fail**: ___

#### Test 3: Limit Order
1. Select [2] Place LIMIT Order
2. Symbol: ETHUSDT
3. Side: BUY
4. Quantity: 0.5
5. Price: 2000.00
6. Confirm order

**Expected**: Limit order placed, status shows NEW
**Pass/Fail**: ___

#### Test 4: Stop-Limit Order
1. Select [3] Place STOP-LIMIT Order
2. Symbol: BNBUSDT
3. Side: SELL
4. Quantity: 1.0
5. Stop Price: 650.00
6. Limit Price: 649.00
7. Confirm order

**Expected**: Stop-limit order placed successfully
**Pass/Fail**: ___

#### Test 5: Account Information
1. Select [4] View Account Info
2. Check displayed data

**Expected**: Balance, P&L, and other info displayed
**Pass/Fail**: ___

#### Test 6: Manual Input
1. Select [5] Manual Order Input
2. Enter all parameters manually
3. Confirm order

**Expected**: Order placed with correct parameters
**Pass/Fail**: ___

#### Test 7: Input Validation
1. Try invalid symbol (e.g., INVALID)
2. Try negative quantity
3. Try missing price for LIMIT order

**Expected**: Validation error messages shown
**Pass/Fail**: ___

#### Test 8: Logging
1. Check `logs/` folder
2. Review latest log file

**Expected**: Log file exists with all operations recorded
**Pass/Fail**: ___

### 4. Error Handling Tests

#### Test Invalid API Credentials
1. Set wrong API key
2. Try to place order

**Expected**: Clear error message, no crash
**Pass/Fail**: ___

#### Test Network Error Simulation
*(Can skip if network stable)*

**Expected**: Graceful error handling
**Pass/Fail**: ___

#### Test Insufficient Balance
1. Try to place very large order
2. System should prevent or show error

**Expected**: Error or rejection from API
**Pass/Fail**: ___

## Automated Test Script

Create file `test_bot.py`:

```python
"""Automated tests for trading bot"""

from trading_bot.bot.validators import InputValidator
from trading_bot.bot.client import BinanceClient, BinanceClientException

def test_validators():
    """Test input validation"""
    validator = InputValidator()
    
    # Valid inputs
    assert validator.validate_symbol("BTCUSDT")[0] == True
    assert validator.validate_quantity(0.01)[0] == True
    assert validator.validate_price(43500)[0] == True
    
    # Invalid inputs
    assert validator.validate_symbol("INVALID")[0] == False
    assert validator.validate_quantity(-1)[0] == False
    assert validator.validate_price(0)[0] == False
    
    print("✓ Validator tests passed")

def test_client_initialization():
    """Test client initialization"""
    try:
        client = BinanceClient("test_key", "test_secret")
        print("✓ Client initialization passed")
    except BinanceClientException as e:
        print(f"✗ Client initialization failed: {e}")

def test_order_validation():
    """Test complete order validation"""
    validator = InputValidator()
    
    # Valid market order
    is_valid, error = validator.validate_order_params(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.01
    )
    assert is_valid == True
    
    # Invalid: missing price for limit order
    is_valid, error = validator.validate_order_params(
        symbol="BTCUSDT",
        side="BUY",
        order_type="LIMIT",
        quantity=0.01,
        price=None
    )
    assert is_valid == False
    assert "required" in error.lower()
    
    print("✓ Order validation tests passed")

if __name__ == "__main__":
    print("Running automated tests...\n")
    
    test_validators()
    test_client_initialization()
    test_order_validation()
    
    print("\n✓ All tests completed!")
```

Run tests:
```bash
python test_bot.py
```

## Performance Testing

### Response Time Test
```python
import time
from trading_bot.bot.orders import OrderManager

start = time.time()
result = order_manager.place_order(...)
elapsed = time.time() - start

print(f"Order placement took {elapsed:.2f} seconds")
```

**Expected**: < 2 seconds per order

### Concurrent Order Test
```python
import threading

orders = [
    {"symbol": "BTCUSDT", "quantity": 0.01},
    {"symbol": "ETHUSDT", "quantity": 0.1},
]

for order in orders:
    thread = threading.Thread(target=place_order, args=(order,))
    thread.start()
```

**Expected**: No race conditions, correct results

## Logging Verification

### Check Log File Format
```bash
cat logs/trading_bot_*.log | head -20
```

**Expected Output**:
```
2024-06-01 14:23:45,123 - trading_bot - INFO - [...] - Message
```

### Log Level Distribution
```bash
grep "ERROR\|WARNING\|INFO\|DEBUG" logs/trading_bot_*.log | sort | uniq -c
```

**Expected**:
- DEBUG: Many entries
- INFO: Moderate entries
- WARNING: Few or none
- ERROR: Only on failures

## Integration Tests

### Full Order Lifecycle

1. **Validate Input**
   ```python
   validator.validate_order_params(...)
   ```
   Expected: `True, ""`

2. **Initialize Client**
   ```python
   client = BinanceClient(api_key, api_secret)
   ```
   Expected: No exception

3. **Create OrderManager**
   ```python
   manager = OrderManager(client)
   ```
   Expected: Manager initialized

4. **Place Order**
   ```python
   result = manager.place_order(...)
   ```
   Expected: `result.success == True`

5. **Verify Log**
   ```bash
   tail -f logs/trading_bot_*.log
   ```
   Expected: Order activity logged

## Security Testing

### API Key Protection
- [ ] API key not in code
- [ ] API key not in logs
- [ ] API key in env variables only
- [ ] Secret not printed anywhere

### Input Sanitization
- [ ] Symbols validated
- [ ] Quantities bounded
- [ ] Prices validated
- [ ] No SQL injection possible (N/A - no DB)
- [ ] No code injection possible

### Network Security
- [ ] HTTPS used for API
- [ ] Signature verified
- [ ] No credentials in URLs
- [ ] Request timeout set (10s)

## Deployment Testing

### Package Installation
```bash
pip install -e .
python -m trading_bot.cli
```

**Expected**: App starts with pyproject.toml config

### Entry Point
```bash
python main.py
```

**Expected**: Application launches correctly

### Multi-Platform Test
- [ ] Windows 10/11
- [ ] macOS (Intel/ARM)
- [ ] Linux (Ubuntu/CentOS)

## User Acceptance Test (UAT)

### Scenario 1: New User Flow
- [ ] User creates account
- [ ] Gets API credentials
- [ ] Sets environment variables
- [ ] Runs `python main.py`
- [ ] Places first order
- [ ] Sees result in UI
- [ ] Finds log file

**Expected**: Smooth experience, clear UI, working order

### Scenario 2: Power User Flow
- [ ] Advanced CLI options
- [ ] Manual parameter entry
- [ ] Account info viewing
- [ ] Multiple order types
- [ ] Error recovery

**Expected**: All features work as documented

### Scenario 3: Error Recovery
- [ ] Invalid credentials
- [ ] Network timeout
- [ ] Invalid order
- [ ] API error

**Expected**: Clear error messages, graceful recovery

## Checklist Before Submission

- [ ] All code files present
- [ ] README.md complete
- [ ] QUICKSTART.md clear
- [ ] SETUP.md detailed
- [ ] requirements.txt accurate
- [ ] Sample logs present
- [ ] Examples working
- [ ] No hardcoded credentials
- [ ] .gitignore configured
- [ ] pyproject.toml valid
- [ ] 2+ order types working
- [ ] Logging to file confirmed
- [ ] Error handling comprehensive
- [ ] CLI UI beautiful (Rich formatted)
- [ ] Input validation thorough
- [ ] Documentation complete

## Sample Test Results

```
Test: Market Order
Symbol: BTCUSDT
Side: BUY
Quantity: 0.01
Result: ✓ SUCCESS
Order ID: 8389765432
Status: FILLED
Time: 2024-06-01 14:23:50
Log: ✓ Recorded

Test: Limit Order
Symbol: ETHUSDT
Side: BUY
Quantity: 1.5
Price: 2500.50
Result: ✓ SUCCESS
Order ID: 8389765433
Status: NEW
Time: 2024-06-01 14:24:11
Log: ✓ Recorded

Test: Account Info
Result: ✓ SUCCESS
Balance: $10,000.00
Time: 2024-06-01 14:25:31
Log: ✓ Recorded

Overall: ✓ ALL TESTS PASSED
```

## Continuous Testing

For ongoing validation:

```bash
# Run validators every day
0 0 * * * python test_bot.py

# Check logs weekly
0 0 * * 0 cat logs/trading_bot_*.log > weekly_report.txt
```

## Reporting

Create `TEST_REPORT.md` with:
- Date of testing
- Test results
- Any issues found
- Resolutions applied
- Sign-off

---

**Ready for deployment when all tests pass!** ✓
