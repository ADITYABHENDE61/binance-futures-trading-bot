"""
Main entry point for Trading Bot application.
Run this file to start the trading bot.

Usage:
    python main.py
"""

import sys
from pathlib import Path

# Add the project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from trading_bot.cli import main

if __name__ == "__main__":
    main()
