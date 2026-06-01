# Quick Start Guide - Trading Bot Setup

## Step 1: Prerequisites
- Python 3.8 or higher installed
- Binance Testnet account (free to create)

## Step 2: Install Dependencies

```bash
# Navigate to project directory
cd trading_bot

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

## Step 3: Get API Credentials

1. Go to **https://testnet.binancefuture.com**
2. Click on your profile → **API Management**
3. Click **Create API Key**
4. Set permissions:
   - ✓ Futures Account Read
   - ✓ Futures Trading
5. Save your API Key and Secret Key safely

## Step 4: Configure Credentials

### Option A: Environment Variables (Recommended)

**Windows PowerShell:**
```powershell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
python main.py
```

**Windows Command Prompt:**
```cmd
set BINANCE_API_KEY=your_api_key_here
set BINANCE_API_SECRET=your_api_secret_here
python main.py
```

**macOS/Linux:**
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
python main.py
```

### Option B: Interactive Input

Simply run:
```bash
python main.py
```

The app will prompt you to enter credentials.

## Step 5: Run the Application

```bash
python main.py
```

You should see the beautiful trading bot UI!

## Step 6: Place Your First Order

1. Select **[1] Place MARKET Order**
2. Enter Symbol: `BTCUSDT`
3. Select Side: `BUY`
4. Enter Quantity: `0.01`
5. Review the summary and confirm

## Verify Success

- Look for **✓ ORDER PLACED SUCCESSFULLY** message
- Check `logs/` folder for detailed logs
- View order ID in the success panel

## Common Issues

**"Invalid API Key"**
- Verify you copied the key correctly
- Check API key is for Futures (not Spot)
- Try regenerating the API key

**"Module not found: rich"**
- Run: `pip install -r requirements.txt`

**"Connection timeout"**
- Check internet connection
- Verify testnet is accessible

## Next Steps

1. Try different order types
2. Check account balance (option 4)
3. Review logs for better understanding
4. Explore the code structure

## Tips

- Always test on testnet first
- Start with small quantities (0.01)
- Keep API keys safe - never share them
- Check logs for all activity details

## Documentation

See **README.md** for full API reference and detailed documentation.

---

**Questions?** Check the logs folder for detailed error messages!
