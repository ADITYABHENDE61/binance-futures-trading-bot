# Detailed Setup Instructions

## System Requirements

- **Python**: 3.8 or higher
- **OS**: Windows, macOS, or Linux
- **Internet**: Required for API connections
- **Binance Account**: Free Futures Testnet account

## Step-by-Step Installation Guide

### 1. Download/Clone the Project

**Option A: Git Clone**
```bash
git clone https://github.com/yourusername/binance-trading-bot.git
cd binance-trading-bot
```

**Option B: From ZIP**
```bash
# Extract the ZIP file
# Navigate to the extracted folder
cd trading_bot
```

### 2. Create Python Virtual Environment

This isolates your project dependencies from system Python.

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### 3. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- `requests` - HTTP library for API calls
- `python-binance` - Binance API wrapper (optional, using raw requests)
- `rich` - Beautiful terminal formatting

### 4. Get Binance Testnet Credentials

1. **Open Browser** and go to: https://testnet.binancefuture.com

2. **Create Account** (if needed):
   - Click "Register"
   - Enter email and password
   - Verify email

3. **Generate API Key**:
   - Click your profile icon (top right)
   - Click "API Management"
   - Set a label: "Trading Bot"
   - Click "Create API"

4. **Set Permissions**:
   - Check: "Futures Account Read"
   - Check: "Futures Trading"
   - Click "Generate"

5. **Save Credentials** (IMPORTANT):
   - Copy your "API Key" (long string)
   - Copy your "Secret Key" (even longer string)
   - **Keep these safe - never share them!**

### 5. Configure Credentials

#### Method A: Environment Variables (RECOMMENDED)

**Windows PowerShell:**
```powershell
$env:BINANCE_API_KEY = "your_api_key_here"
$env:BINANCE_API_SECRET = "your_secret_key_here"
```

**Windows Command Prompt:**
```cmd
set BINANCE_API_KEY=your_api_key_here
set BINANCE_API_SECRET=your_secret_key_here
```

**macOS/Linux (Bash):**
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_secret_key_here"
```

**macOS/Linux (Permanent - add to ~/.bashrc or ~/.zshrc):**
```bash
echo 'export BINANCE_API_KEY="your_api_key_here"' >> ~/.bashrc
echo 'export BINANCE_API_SECRET="your_secret_key_here"' >> ~/.bashrc
source ~/.bashrc
```

#### Method B: Interactive Prompt

Simply run the app and enter credentials when prompted (less secure for automation).

### 6. Verify Installation

```bash
python -c "import rich; import requests; print('✓ All dependencies installed!')"
```

You should see: `✓ All dependencies installed!`

### 7. Test the Connection

```bash
python main.py
```

You should see:
```
╔════════════════════════════════════════════════════════════════╗
║          BINANCE FUTURES TRADING BOT                          ║
║             Testnet - Advanced Trading Interface              ║
╚════════════════════════════════════════════════════════════════╝
```

## File Structure

```
binance-trading-bot/
│
├── main.py                 # Entry point - Run this!
├── requirements.txt        # Python dependencies
├── pyproject.toml         # Project metadata
├── README.md              # Full documentation
├── QUICKSTART.md          # Quick setup guide
├── SETUP.md               # This file
├── examples.py            # Code examples
│
├── trading_bot/           # Main package
│   ├── __init__.py
│   ├── cli.py             # Beautiful CLI interface
│   │
│   └── bot/               # Core bot logic
│       ├── __init__.py
│       ├── client.py      # Binance API wrapper
│       ├── orders.py      # Order management
│       ├── validators.py  # Input validation
│       └── logging_config.py  # Logging setup
│
├── logs/                  # Generated log files
│   ├── sample_trading_bot.log
│   └── TEST_RESULTS.md
│
└── .gitignore            # Git ignore file
```

## Troubleshooting

### Problem: "Module not found: rich"

**Solution:**
```bash
pip install rich
# Or reinstall all:
pip install -r requirements.txt
```

### Problem: "Invalid API Key"

**Check:**
1. Copy the full API Key (no spaces)
2. Verify it's from Futures Testnet (not Spot)
3. Confirm API key is enabled
4. Try regenerating the key

**Verify in PowerShell:**
```powershell
echo $env:BINANCE_API_KEY  # Should show your key
```

### Problem: "Connection timeout"

**Check:**
1. Internet connection is active
2. Firewall isn't blocking binancefuture.com
3. Try: https://testnet.binancefuture.com in browser

### Problem: "No module named 'trading_bot'"

**Solution:**
```bash
# Make sure you're in the project root
cd /path/to/trading-bot
python main.py
```

### Problem: Virtual environment not activating

**Windows:**
```powershell
# If you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then try again:
.\venv\Scripts\Activate.ps1
```

### Problem: "Python: command not found" (macOS/Linux)

```bash
# Try python3 instead:
python3 -m venv venv
source venv/bin/activate
python3 main.py
```

## Running the Bot

### Start the Application

```bash
python main.py
```

### Menu Options

```
[1] Place MARKET Order      - Execute immediately
[2] Place LIMIT Order       - Set price target
[3] Place STOP-LIMIT Order  - Risk management
[4] View Account Info       - Check balance
[5] Manual Order Input      - Full control
[6] Exit                    - Close app
```

### Example Workflow

1. **Check Account** (Option 4)
   - Verify you have balance
   - Check unrealized P&L

2. **Place Test Order** (Option 1)
   - Symbol: BTCUSDT
   - Side: BUY
   - Quantity: 0.01

3. **Review Result**
   - Check success/failure message
   - Note order ID

4. **Check Logs**
   - Open `logs/` folder
   - Review the generated log file

## Using the Bot Programmatically

See `examples.py` for code examples:

```bash
python examples.py
```

Then uncomment an example function to run it.

## Security Best Practices

✓ **DO:**
- Use environment variables for credentials
- Regenerate API keys periodically
- Restrict API key IP whitelist (if available)
- Review logs regularly
- Use testnet before mainnet
- Keep Python updated

✗ **DON'T:**
- Hardcode API keys in Python files
- Share your Secret Key
- Commit .env files to git
- Use mainnet credentials for testing
- Leave bot unattended on mainnet
- Give bot permissions it doesn't need

## Adding to Crontab (Linux/macOS)

Run trades automatically:

```bash
# Edit crontab
crontab -e

# Add line to run daily at 9 AM
0 9 * * * cd /path/to/trading-bot && /path/to/trading-bot/venv/bin/python main.py
```

## Upgrading Python

```bash
# Check current version
python --version

# If needed, upgrade:
# macOS:
brew install python@3.11

# Windows: Download from python.org
# Linux: Use package manager
```

## Getting Help

1. **Check Logs**: `logs/` folder has detailed information
2. **Read README.md**: Full API and feature documentation
3. **View Examples**: `examples.py` shows code patterns
4. **Check Binance Status**: https://testnet.binancefuture.com (is service up?)

## Next Steps

1. ✓ Installation complete
2. → Place first test order
3. → Review logs and results
4. → Read full README.md
5. → Explore code in `trading_bot/bot/`
6. → Try different order types
7. → Automate if desired

---

**Installation successful? You're ready to trade!** 🎉

For detailed API documentation, see [README.md](README.md)
