"""Advanced CLI interface with beautiful UI."""

import sys
import os
from typing import Optional
from pathlib import Path

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.prompt import Prompt, Confirm
    from rich.align import Align
    from rich.text import Text
except ImportError:
    print("Error: 'rich' library not found. Please install it with: pip install rich")
    sys.exit(1)

from trading_bot.bot.client import BinanceClient, BinanceClientException
from trading_bot.bot.orders import OrderManager
from trading_bot.bot.validators import InputValidator, OrderType, OrderSide
from trading_bot.bot.logging_config import logger

# Rich console for beautiful output
console = Console()


class TradingBotCLI:
    """Advanced CLI interface for trading bot."""
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize CLI.
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
        """
        try:
            self.client = BinanceClient(api_key, api_secret)
            self.order_manager = OrderManager(self.client)
            self.validator = InputValidator()
            self.logged_in = True
            logger.info("Trading Bot CLI initialized successfully")
        except BinanceClientException as e:
            console.print(f"[red]Error initializing client: {e}[/red]")
            self.logged_in = False
            logger.error(f"Failed to initialize CLI: {e}")
    
    def print_header(self):
        """Print application header."""
        header = Text()
        header.append("╔════════════════════════════════════════════════════════════════╗\n", style="cyan")
        header.append("║          ", style="cyan")
        header.append("BINANCE FUTURES TRADING BOT", style="cyan bold")
        header.append("          ║\n", style="cyan")
        header.append("║", style="cyan")
        header.append("             Testnet - Advanced Trading Interface              ", style="cyan")
        header.append("║\n", style="cyan")
        header.append("╚════════════════════════════════════════════════════════════════╝", style="cyan")
        
        console.print(header)
        console.print()
    
    def print_menu(self):
        """Print main menu."""
        menu_text = """
[bold cyan]═══════════════════════════════════════════════════════════════[/bold cyan]
[bold yellow]MAIN MENU[/bold yellow]
[bold cyan]═══════════════════════════════════════════════════════════════[/bold cyan]

[1] Place [bold green]MARKET[/bold green] Order
[2] Place [bold yellow]LIMIT[/bold yellow] Order
[3] Place [bold magenta]STOP-LIMIT[/bold magenta] Order
[4] View Account Info
[5] Manual Order Input
[6] Exit

[bold cyan]───────────────────────────────────────────────────────────────[/bold cyan]
        """
        console.print(menu_text)
    
    def get_account_info(self):
        """Display account information."""
        console.print("\n[bold cyan]Fetching account information...[/bold cyan]")
        
        try:
            account = self.client.get_account_info()
            
            # Create table for account info
            table = Table(title="Account Information", show_header=True, header_style="bold cyan")
            table.add_column("Property", style="green")
            table.add_column("Value", style="yellow")
            
            table.add_row("Total Wallet Balance", f"${account.get('totalWalletBalance', 'N/A')}")
            table.add_row("Total Unrealized Profit", f"${account.get('totalUnrealizedProfit', 'N/A')}")
            table.add_row("Total Margin Balance", f"${account.get('totalMarginBalance', 'N/A')}")
            table.add_row("Available Balance", f"${account.get('availableBalance', 'N/A')}")
            
            console.print(table)
            
            logger.info("Account info retrieved successfully")
            
        except BinanceClientException as e:
            console.print(f"[red]✗ Error fetching account info: {e}[/red]")
            logger.error(f"Failed to fetch account info: {e}")
    
    def place_market_order(self):
        """Place a market order."""
        console.print("\n[bold magenta]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold magenta]")
        console.print("[bold yellow]PLACE MARKET ORDER[/bold yellow]")
        console.print("[bold magenta]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold magenta]\n")
        
        symbol = Prompt.ask("[bold cyan]Trading Symbol[/bold cyan]", default="BTCUSDT")
        
        side = Prompt.ask(
            "[bold cyan]Order Side[/bold cyan] (BUY/SELL)",
            choices=["BUY", "SELL"],
            default="BUY"
        ).upper()
        
        quantity = Prompt.ask("[bold cyan]Quantity[/bold cyan]")
        
        self._place_order_internal(symbol, side, "MARKET", quantity)
    
    def _show_symbol_filters(self, symbol: str):
        """Show Binance symbol filters and return the symbol info."""
        symbol_info = self.client.get_symbol_info(symbol.strip().upper())
        if not symbol_info:
            console.print(f"[red]✗ Symbol '{symbol}' is not supported on Binance Futures Testnet.[/red]")
            logger.error(f"Unsupported symbol: {symbol}")
            return None

        filters = {f["filterType"]: f for f in symbol_info.get("filters", [])}
        price_filter = filters.get("PRICE_FILTER")
        lot_size = filters.get("LOT_SIZE")
        min_notional = filters.get("MIN_NOTIONAL")

        table = Table(title=f"Symbol Filter Guide: {symbol_info.get('symbol')}", show_header=False, box=None)
        if lot_size:
            table.add_row("Min Qty", lot_size.get("minQty", "N/A"))
            table.add_row("Max Qty", lot_size.get("maxQty", "N/A"))
            table.add_row("Qty Step", lot_size.get("stepSize", "N/A"))
        if price_filter:
            table.add_row("Min Price", price_filter.get("minPrice", "N/A"))
            table.add_row("Max Price", price_filter.get("maxPrice", "N/A"))
            table.add_row("Price Step", price_filter.get("tickSize", "N/A"))
        if min_notional:
            table.add_row(
                "Min Notional",
                min_notional.get("notional") or min_notional.get("minNotional", "N/A")
            )

        console.print(table)
        console.print("[dim]Use a price and quantity that meet these symbol filters to avoid Binance rejections.[/dim]\n")
        return symbol_info

    def place_limit_order(self):
        """Place a limit order."""
        console.print("\n[bold magenta]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold magenta]")
        console.print("[bold yellow]PLACE LIMIT ORDER[/bold yellow]")
        console.print("[bold magenta]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold magenta]\n")
        
        symbol = Prompt.ask("[bold cyan]Trading Symbol[/bold cyan]", default="BTCUSDT")
        symbol_info = self._show_symbol_filters(symbol)
        if symbol_info is None:
            return
        
        side = Prompt.ask(
            "[bold cyan]Order Side[/bold cyan] (BUY/SELL)",
            choices=["BUY", "SELL"],
            default="BUY"
        ).upper()
        
        quantity = Prompt.ask("[bold cyan]Quantity[/bold cyan]")
        price = Prompt.ask("[bold cyan]Price[/bold cyan]")
        
        self._place_order_internal(symbol, side, "LIMIT", quantity, price)
    
    def place_stop_limit_order(self):
        """Place a stop-limit order."""
        console.print("\n[bold magenta]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold magenta]")
        console.print("[bold yellow]PLACE STOP-LIMIT ORDER[/bold yellow]")
        console.print("[bold magenta]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold magenta]\n")
        
        symbol = Prompt.ask("[bold cyan]Trading Symbol[/bold cyan]", default="BTCUSDT")
        symbol_info = self._show_symbol_filters(symbol)
        if symbol_info is None:
            return
        
        side = Prompt.ask(
            "[bold cyan]Order Side[/bold cyan] (BUY/SELL)",
            choices=["BUY", "SELL"],
            default="BUY"
        ).upper()
        
        quantity = Prompt.ask("[bold cyan]Quantity[/bold cyan]")
        stop_price = Prompt.ask("[bold cyan]Stop Price[/bold cyan]")
        price = Prompt.ask("[bold cyan]Limit Price[/bold cyan]")
        
        self._place_order_internal(symbol, side, "STOP_LIMIT", quantity, price, stop_price)
    
    def manual_order_input(self):
        """Manual order input with custom parameters."""
        console.print("\n[bold magenta]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold magenta]")
        console.print("[bold yellow]MANUAL ORDER INPUT[/bold yellow]")
        console.print("[bold magenta]━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━[/bold magenta]\n")
        
        symbol = Prompt.ask("[bold cyan]Trading Symbol[/bold cyan]")
        
        side = Prompt.ask(
            "[bold cyan]Order Side[/bold cyan] (BUY/SELL)",
            choices=["BUY", "SELL"]
        ).upper()
        
        order_type = Prompt.ask(
            "[bold cyan]Order Type[/bold cyan] (MARKET/LIMIT/STOP_LIMIT)",
            choices=["MARKET", "LIMIT", "STOP_LIMIT"]
        ).upper()
        
        symbol_info = None
        if order_type in ["LIMIT", "STOP_LIMIT"]:
            symbol_info = self._show_symbol_filters(symbol)
            if symbol_info is None:
                return
        
        quantity = Prompt.ask("[bold cyan]Quantity[/bold cyan]")
        
        price = None
        stop_price = None
        
        if order_type in ["LIMIT", "STOP_LIMIT"]:
            price = Prompt.ask("[bold cyan]Price[/bold cyan]")
        
        if order_type == "STOP_LIMIT":
            stop_price = Prompt.ask("[bold cyan]Stop Price[/bold cyan]")
        
        self._place_order_internal(symbol, side, order_type, quantity, price, stop_price)
    
    def _place_order_internal(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None
    ):
        """Internal method to place order with validation."""
        try:
            # Convert to numeric types
            qty_float = float(quantity)
            price_float = float(price) if price else None
            stop_price_float = float(stop_price) if stop_price else None
            
        except ValueError as e:
            console.print(f"[red]✗ Invalid input format: {e}[/red]")
            logger.error(f"Input conversion failed: {e}")
            return
        
        # Show summary
        self._show_order_summary(symbol, side, order_type, qty_float, price_float, stop_price_float)
        
        # Confirm order
        if not Confirm.ask("\n[bold yellow]Proceed with order placement?[/bold yellow]"):
            console.print("[cyan]Order cancelled[/cyan]")
            logger.info("Order cancelled by user")
            return
        
        # Place order
        console.print("\n[bold cyan]Placing order...[/bold cyan]")
        
        result = self.order_manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=qty_float,
            price=price_float,
            stop_price=stop_price_float
        )
        
        # Display result
        self._show_order_result(result)
    
    def _show_order_summary(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ):
        """Show order summary table."""
        table = Table(title="Order Summary", show_header=False, box=None)
        
        side_color = "green" if side == "BUY" else "red"
        type_color = "cyan" if order_type == "MARKET" else "yellow" if order_type == "LIMIT" else "magenta"
        
        table.add_row("[bold]Symbol[/bold]", symbol)
        table.add_row("[bold]Side[/bold]", f"[bold {side_color}]{side}[/bold {side_color}]")
        table.add_row("[bold]Type[/bold]", f"[bold {type_color}]{order_type}[/bold {type_color}]")
        table.add_row("[bold]Quantity[/bold]", str(quantity))
        
        if price:
            table.add_row("[bold]Price[/bold]", f"${price:.2f}")
        
        if stop_price:
            table.add_row("[bold]Stop Price[/bold]", f"${stop_price:.2f}")
        
        console.print(table)
    
    def _show_order_result(self, result):
        """Display order result."""
        console.print()
        
        if result.success:
            result_panel = Panel(
                f"[bold green]✓ ORDER PLACED SUCCESSFULLY[/bold green]\n\n"
                f"Order ID: [bold yellow]{result.order_id}[/bold yellow]\n"
                f"Status: [bold cyan]{result.status}[/bold cyan]\n"
                f"Executed: [yellow]{result.executed_qty}[/yellow] / {result.quantity}",
                title="[bold green]SUCCESS[/bold green]",
                border_style="green",
                expand=False
            )
        else:
            result_panel = Panel(
                f"[bold red]✗ ORDER FAILED[/bold red]\n\n"
                f"Error: [yellow]{result.error_message}[/yellow]",
                title="[bold red]FAILURE[/bold red]",
                border_style="red",
                expand=False
            )
        
        console.print(result_panel)
        
        # Log the result
        if result.success:
            logger.info(f"Order result: SUCCESS - ID {result.order_id}")
        else:
            logger.error(f"Order result: FAILED - {result.error_message}")
    
    def run(self):
        """Run the CLI application."""
        if not self.logged_in:
            console.print("[red]Failed to initialize trading bot. Check your API credentials.[/red]")
            return
        
        while True:
            self.print_header()
            self.print_menu()
            
            choice = Prompt.ask("[bold yellow]Select option[/bold yellow]", choices=["1", "2", "3", "4", "5", "6"])
            
            if choice == "1":
                self.place_market_order()
            elif choice == "2":
                self.place_limit_order()
            elif choice == "3":
                self.place_stop_limit_order()
            elif choice == "4":
                self.get_account_info()
            elif choice == "5":
                self.manual_order_input()
            elif choice == "6":
                console.print("\n[bold cyan]Thank you for using Trading Bot![/bold cyan] [yellow]Goodbye![/yellow]\n")
                logger.info("Trading Bot CLI closed")
                break
            
            Prompt.ask("\n[dim]Press Enter to continue[/dim]")


def main():
    """Main entry point."""
    console.clear()
    
    # Get credentials from user or environment
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        console.print(
            "\n[bold cyan]Welcome to Binance Futures Trading Bot![/bold cyan]\n"
            "[yellow]Please provide your API credentials[/yellow]\n"
        )
        
        api_key = Prompt.ask("[bold cyan]Enter API Key[/bold cyan]")
        api_secret = Prompt.ask("[bold cyan]Enter API Secret[/bold cyan]", password=True)
    
    # Initialize and run CLI
    cli = TradingBotCLI(api_key, api_secret)
    cli.run()


if __name__ == "__main__":
    main()
