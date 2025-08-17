"""
Simplified Crypto Trading Bot
============================

A beginner-friendly crypto trading bot that supports:
- Binance Spot Testnet trading (real API calls)
- Mock Futures trading (simulated for demonstration)
- Interactive CLI interface with input validation
- Secure API key management via .env file
- Comprehensive logging to bot.log
- Market, Limit, Stop-Limit, and OCO orders
- Easy switching between Spot and mock Futures

Author: Affan
"""

import os
import sys
import time
import random
from datetime import datetime
from decimal import Decimal, ROUND_DOWN
from typing import Dict, Any, Optional

# Third-party imports
try:
    from binance.client import Client
    from binance.exceptions import BinanceAPIException, BinanceOrderException
    import requests
    from dotenv import load_dotenv
except ImportError as e:
    print(f"Error importing required packages: {e}")
    print("Please install required packages:")
    print("pip install python-binance python-dotenv requests")
    sys.exit(1)

# Local imports
from logger import setup_logger, log_order_summary, log_session_end

# Load environment variables from .env file
load_dotenv()

class BasicBot:
    """
    A simplified crypto trading bot for educational and testing purposes.
    
    Features:
    - Binance Spot Testnet integration (real orders)
    - Mock Futures trading (simulated orders)
    - Market, Limit, Stop-Limit, and OCO order types
    - Comprehensive logging and error handling
    - Secure API key management
    """
    
    def __init__(self):
        """Initialize the trading bot with API credentials and logger."""
        self.logger = setup_logger("BasicBot")
        self.logger.info("Initializing BasicBot...")
        
        # Load API credentials from environment variables
        self.api_key = os.getenv('API_KEY')
        self.api_secret = os.getenv('API_SECRET')
        
        if not self.api_key or not self.api_secret:
            self.logger.error("API credentials not found in .env file")
            raise ValueError(
                "Please create a .env file with API_KEY and API_SECRET. "
                "See .env.example for the required format."
            )
        
        # Initialize Binance Spot Testnet client
        try:
            self.spot_client = Client(
                api_key=self.api_key,
                api_secret=self.api_secret,
                testnet=True  # Use Spot Testnet
            )
            
            # Test connection by getting account info
            account_info = self.spot_client.get_account()
            self.logger.info("Successfully connected to Binance Spot Testnet")
            self.logger.info(f"Account status: {account_info.get('accountType', 'UNKNOWN')}")
            
        except Exception as e:
            self.logger.error(f"Failed to connect to Binance Spot Testnet: {e}")
            raise ConnectionError(
                f"Could not connect to Binance Spot Testnet. "
                f"Please check your API credentials and network connection. Error: {e}"
            )
        
        # Mock Futures client setup (simulation only)
        # Note: We simulate Futures because USDT-M Futures Testnet requires different API keys
        self.futures_client = None  # This remains None - we simulate all Futures orders
        self.mock_futures_balance = {
            'USDT': 10000.0,  # Starting balance for simulation
            'BTC': 0.0,
            'ETH': 0.0,
            'BNB': 0.0,
            'ADA': 0.0,
            'SOL': 0.0
        }
        self.mock_futures_positions = {}
        
        self.logger.info("Mock Futures environment initialized")
        self.logger.info(f"Mock Futures starting balance: {self.mock_futures_balance}")
        self.logger.info("Bot initialization complete")
    
    def get_account_info(self, market_type: str = 'spot') -> Dict[str, Any]:
        """
        Get account information for specified market type.
        
        Args:
            market_type (str): 'spot' or 'futures'
            
        Returns:
            Dict containing account information
        """
        try:
            if market_type.lower() == 'spot':
                # Real Spot Testnet account info
                info = self.spot_client.get_account()
                self.logger.info("Retrieved Spot Testnet account information")
                return info
            
            elif market_type.lower() == 'futures':
                # Mock Futures account info
                mock_info = {
                    'feeTier': 0,
                    'canTrade': True,
                    'canDeposit': True,
                    'canWithdraw': True,
                    'updateTime': int(time.time() * 1000),
                    'totalWalletBalance': str(self.mock_futures_balance['USDT']),
                    'totalUnrealizedProfit': '0.00000000',
                    'totalMarginBalance': str(self.mock_futures_balance['USDT']),
                    'totalPositionInitialMargin': '0.00000000',
                    'totalOpenOrderInitialMargin': '0.00000000',
                    'totalCrossWalletBalance': str(self.mock_futures_balance['USDT']),
                    'assets': [
                        {
                            'asset': asset,
                            'walletBalance': str(balance),
                            'unrealizedProfit': '0.00000000',
                            'marginBalance': str(balance),
                            'maintMargin': '0.00000000',
                            'initialMargin': '0.00000000',
                            'positionInitialMargin': '0.00000000',
                            'openOrderInitialMargin': '0.00000000',
                            'crossWalletBalance': str(balance),
                            'crossUnPnl': '0.00000000',
                            'availableBalance': str(balance),
                            'maxWithdrawAmount': str(balance)
                        }
                        for asset, balance in self.mock_futures_balance.items()
                        if balance > 0
                    ]
                }
                self.logger.info("Retrieved Mock Futures account information")
                return mock_info
            
            else:
                raise ValueError("Market type must be 'spot' or 'futures'")
                
        except Exception as e:
            self.logger.error(f"Error getting account info for {market_type}: {e}")
            raise
    
    def get_current_price(self, symbol: str, market_type: str = 'spot') -> float:
        """
        Get current price for a trading pair.
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            market_type (str): 'spot' or 'futures'
            
        Returns:
            float: Current price
        """
        try:
            if market_type.lower() == 'spot':
                # Real Spot Testnet price
                ticker = self.spot_client.get_symbol_ticker(symbol=symbol)
                price = float(ticker['price'])
                self.logger.info(f"Retrieved real {symbol} Spot price: ${price:.4f}")
                return price
            
            elif market_type.lower() == 'futures':
                # Mock Futures price with realistic fluctuations
                base_prices = {
                    'BTCUSDT': 45000.0,
                    'ETHUSDT': 2800.0,
                    'BNBUSDT': 320.0,
                    'ADAUSDT': 0.45,
                    'SOLUSDT': 98.5,
                    'DOTUSDT': 6.5,
                    'LINKUSDT': 14.2,
                    'AVAXUSDT': 25.8
                }
                
                base_price = base_prices.get(symbol.upper(), 100.0)
                
                # Add random fluctuation ±2% to simulate real market movements
                fluctuation = random.uniform(-0.02, 0.02)
                mock_price = base_price * (1 + fluctuation)
                
                self.logger.info(f"Generated mock {symbol} Futures price: ${mock_price:.4f} (base: ${base_price:.4f})")
                return mock_price
            
            else:
                raise ValueError("Market type must be 'spot' or 'futures'")
                
        except Exception as e:
            self.logger.error(f"Error getting price for {symbol} on {market_type}: {e}")
            raise
    
    def place_market_order(self, symbol: str, side: str, quantity: float, market_type: str = 'spot') -> Dict[str, Any]:
        """
        Place a market order.
        
        Args:
            symbol (str): Trading pair
            side (str): 'BUY' or 'SELL'
            quantity (float): Order quantity
            market_type (str): 'spot' or 'futures'
            
        Returns:
            Dict containing order information
        """
        try:
            log_order_summary(
                self.logger, "MARKET", symbol, side, quantity, 
                is_mock=(market_type.lower() == 'futures')
            )
            
            if market_type.lower() == 'spot':
                # Real Spot Testnet market order
                order = self.spot_client.order_market(
                    symbol=symbol,
                    side=side,
                    quantity=quantity
                )
                self.logger.info(f"REAL Spot Market {side} order executed successfully")
                self.logger.info(f"Order details: {order}")
                return order
            
            elif market_type.lower() == 'futures':
                # Mock Futures market order
                price = self.get_current_price(symbol, 'futures')
                order_id = random.randint(100000, 999999)
                
                mock_order = {
                    'orderId': order_id,
                    'symbol': symbol,
                    'status': 'FILLED',
                    'clientOrderId': f'mock_market_{order_id}',
                    'price': f'{price:.4f}',
                    'avgPrice': f'{price:.4f}',
                    'origQty': f'{quantity:.6f}',
                    'executedQty': f'{quantity:.6f}',
                    'cumQty': f'{quantity:.6f}',
                    'cumQuote': f'{price * quantity:.4f}',
                    'timeInForce': 'GTC',
                    'type': 'MARKET',
                    'reduceOnly': False,
                    'closePosition': False,
                    'side': side,
                    'positionSide': 'BOTH',
                    'stopPrice': '0.0000',
                    'workingType': 'CONTRACT_PRICE',
                    'priceProtect': False,
                    'origType': 'MARKET',
                    'time': int(time.time() * 1000),
                    'updateTime': int(time.time() * 1000)
                }
                
                # Update mock balances
                self._update_mock_balance(symbol, side, quantity, price)
                
                self.logger.info(f"MOCK Futures Market {side} order simulated successfully")
                self.logger.info(f"Simulated execution at ${price:.4f}")
                return mock_order
            
            else:
                raise ValueError("Market type must be 'spot' or 'futures'")
                
        except Exception as e:
            self.logger.error(f"Error placing market order: {e}")
            raise
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float, market_type: str = 'spot') -> Dict[str, Any]:
        """
        Place a limit order.
        
        Args:
            symbol (str): Trading pair
            side (str): 'BUY' or 'SELL'
            quantity (float): Order quantity
            price (float): Order price
            market_type (str): 'spot' or 'futures'
            
        Returns:
            Dict containing order information
        """
        try:
            log_order_summary(
                self.logger, "LIMIT", symbol, side, quantity, price,
                is_mock=(market_type.lower() == 'futures')
            )
            
            if market_type.lower() == 'spot':
                # Real Spot Testnet limit order
                order = self.spot_client.order_limit(
                    symbol=symbol,
                    side=side,
                    quantity=quantity,
                    price=str(price)
                )
                self.logger.info(f"REAL Spot Limit {side} order placed successfully")
                self.logger.info(f"Order details: {order}")
                return order
            
            elif market_type.lower() == 'futures':
                # Mock Futures limit order
                order_id = random.randint(100000, 999999)
                current_price = self.get_current_price(symbol, 'futures')
                
                # Determine if order would be filled immediately
                immediate_fill = (
                    (side == 'BUY' and price >= current_price) or 
                    (side == 'SELL' and price <= current_price)
                )
                
                status = 'FILLED' if immediate_fill else 'NEW'
                executed_qty = quantity if immediate_fill else 0
                
                mock_order = {
                    'orderId': order_id,
                    'symbol': symbol,
                    'status': status,
                    'clientOrderId': f'mock_limit_{order_id}',
                    'price': f'{price:.4f}',
                    'avgPrice': f'{price:.4f}' if immediate_fill else '0.0000',
                    'origQty': f'{quantity:.6f}',
                    'executedQty': f'{executed_qty:.6f}',
                    'cumQty': f'{executed_qty:.6f}',
                    'cumQuote': f'{price * executed_qty:.4f}',
                    'timeInForce': 'GTC',
                    'type': 'LIMIT',
                    'reduceOnly': False,
                    'closePosition': False,
                    'side': side,
                    'positionSide': 'BOTH',
                    'stopPrice': '0.0000',
                    'workingType': 'CONTRACT_PRICE',
                    'priceProtect': False,
                    'origType': 'LIMIT',
                    'time': int(time.time() * 1000),
                    'updateTime': int(time.time() * 1000)
                }
                
                if immediate_fill:
                    self._update_mock_balance(symbol, side, quantity, price)
                    self.logger.info(f"MOCK Futures Limit {side} order filled immediately at ${price:.4f}")
                else:
                    self.logger.info(f"MOCK Futures Limit {side} order placed at ${price:.4f} (waiting for fill)")
                
                return mock_order
            
            else:
                raise ValueError("Market type must be 'spot' or 'futures'")
                
        except Exception as e:
            self.logger.error(f"Error placing limit order: {e}")
            raise
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float, market_type: str = 'spot') -> Dict[str, Any]:
        """
        Place a stop-limit order (bonus feature).
        
        Args:
            symbol (str): Trading pair
            side (str): 'BUY' or 'SELL'
            quantity (float): Order quantity
            price (float): Limit price
            stop_price (float): Stop price
            market_type (str): 'spot' or 'futures'
            
        Returns:
            Dict containing order information
        """
        try:
            log_order_summary(
                self.logger, "STOP_LIMIT", symbol, side, quantity, price, stop_price,
                is_mock=(market_type.lower() == 'futures')
            )
            
            if market_type.lower() == 'spot':
                # Real Spot Testnet stop-limit order
                order = self.spot_client.create_order(
                    symbol=symbol,
                    side=side,
                    type='STOP_LOSS_LIMIT',
                    timeInForce='GTC',
                    quantity=quantity,
                    price=str(price),
                    stopPrice=str(stop_price)
                )
                self.logger.info(f"REAL Spot Stop-Limit {side} order placed successfully")
                self.logger.info(f"Order details: {order}")
                return order
            
            elif market_type.lower() == 'futures':
                # Mock Futures stop-limit order
                order_id = random.randint(100000, 999999)
                current_price = self.get_current_price(symbol, 'futures')
                
                # Check if stop is triggered
                stop_triggered = (
                    (side == 'BUY' and current_price >= stop_price) or 
                    (side == 'SELL' and current_price <= stop_price)
                )
                
                if stop_triggered:
                    # Stop triggered, check if limit would fill
                    limit_filled = (
                        (side == 'BUY' and price >= current_price) or 
                        (side == 'SELL' and price <= current_price)
                    )
                    status = 'FILLED' if limit_filled else 'NEW'
                    executed_qty = quantity if limit_filled else 0
                else:
                    status = 'NEW'
                    executed_qty = 0
                
                mock_order = {
                    'orderId': order_id,
                    'symbol': symbol,
                    'status': status,
                    'clientOrderId': f'mock_stop_limit_{order_id}',
                    'price': f'{price:.4f}',
                    'avgPrice': f'{price:.4f}' if executed_qty > 0 else '0.0000',
                    'origQty': f'{quantity:.6f}',
                    'executedQty': f'{executed_qty:.6f}',
                    'cumQty': f'{executed_qty:.6f}',
                    'cumQuote': f'{price * executed_qty:.4f}',
                    'timeInForce': 'GTC',
                    'type': 'STOP_MARKET',
                    'reduceOnly': False,
                    'closePosition': False,
                    'side': side,
                    'positionSide': 'BOTH',
                    'stopPrice': f'{stop_price:.4f}',
                    'workingType': 'CONTRACT_PRICE',
                    'priceProtect': False,
                    'origType': 'STOP_MARKET',
                    'time': int(time.time() * 1000),
                    'updateTime': int(time.time() * 1000)
                }
                
                if executed_qty > 0:
                    self._update_mock_balance(symbol, side, quantity, price)
                    self.logger.info(f"MOCK Futures Stop-Limit {side} order triggered and filled")
                else:
                    self.logger.info(f"MOCK Futures Stop-Limit {side} order placed (waiting for trigger)")
                
                return mock_order
            
            else:
                raise ValueError("Market type must be 'spot' or 'futures'")
                
        except Exception as e:
            self.logger.error(f"Error placing stop-limit order: {e}")
            raise
    
    def place_oco_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float, stop_limit_price: float, market_type: str = 'spot') -> Dict[str, Any]:
        """
        Place an OCO (One-Cancels-Other) order (bonus feature).
        
        Args:
            symbol (str): Trading pair
            side (str): 'BUY' or 'SELL'
            quantity (float): Order quantity
            price (float): Limit price
            stop_price (float): Stop price
            stop_limit_price (float): Stop limit price
            market_type (str): 'spot' or 'futures'
            
        Returns:
            Dict containing order information
        """
        try:
            self.logger.info("-" * 50)
            self.logger.info(f"{'MOCK ' if market_type.lower() == 'futures' else 'REAL '}OCO ORDER PLACED")
            self.logger.info(f"Symbol: {symbol}")
            self.logger.info(f"Side: {side}")
            self.logger.info(f"Quantity: {quantity}")
            self.logger.info(f"Limit Price: {price}")
            self.logger.info(f"Stop Price: {stop_price}")
            self.logger.info(f"Stop Limit Price: {stop_limit_price}")
            self.logger.info("-" * 50)
            
            if market_type.lower() == 'spot':
                # Real Spot Testnet OCO order
                order = self.spot_client.create_oco_order(
                    symbol=symbol,
                    side=side,
                    quantity=quantity,
                    price=str(price),
                    stopPrice=str(stop_price),
                    stopLimitPrice=str(stop_limit_price),
                    stopLimitTimeInForce='GTC'
                )
                self.logger.info(f"REAL Spot OCO {side} order placed successfully")
                self.logger.info(f"Order details: {order}")
                return order
            
            elif market_type.lower() == 'futures':
                # Mock Futures OCO order
                order_list_id = random.randint(100000, 999999)
                limit_order_id = random.randint(100000, 999999)
                stop_order_id = random.randint(100000, 999999)
                
                mock_order = {
                    'orderListId': order_list_id,
                    'contingencyType': 'OCO',
                    'listStatusType': 'EXEC_STARTED',
                    'listOrderStatus': 'EXECUTING',
                    'listClientOrderId': f'mock_oco_{order_list_id}',
                    'transactionTime': int(time.time() * 1000),
                    'symbol': symbol,
                    'orders': [
                        {
                            'symbol': symbol,
                            'orderId': limit_order_id,
                            'clientOrderId': f'mock_oco_limit_{limit_order_id}'
                        },
                        {
                            'symbol': symbol,
                            'orderId': stop_order_id,
                            'clientOrderId': f'mock_oco_stop_{stop_order_id}'
                        }
                    ],
                    'orderReports': [
                        {
                            'symbol': symbol,
                            'orderId': limit_order_id,
                            'orderListId': order_list_id,
                            'clientOrderId': f'mock_oco_limit_{limit_order_id}',
                            'transactTime': int(time.time() * 1000),
                            'price': f'{price:.4f}',
                            'origQty': f'{quantity:.6f}',
                            'executedQty': '0.00000000',
                            'cummulativeQuoteQty': '0.00000000',
                            'status': 'NEW',
                            'timeInForce': 'GTC',
                            'type': 'LIMIT_MAKER',
                            'side': side,
                            'stopPrice': '0.00000000'
                        },
                        {
                            'symbol': symbol,
                            'orderId': stop_order_id,
                            'orderListId': order_list_id,
                            'clientOrderId': f'mock_oco_stop_{stop_order_id}',
                            'transactTime': int(time.time() * 1000),
                            'price': f'{stop_limit_price:.4f}',
                            'origQty': f'{quantity:.6f}',
                            'executedQty': '0.00000000',
                            'cummulativeQuoteQty': '0.00000000',
                            'status': 'NEW',
                            'timeInForce': 'GTC',
                            'type': 'STOP_LOSS_LIMIT',
                            'side': side,
                            'stopPrice': f'{stop_price:.4f}'
                        }
                    ]
                }
                
                self.logger.info(f"MOCK Futures OCO {side} order simulated successfully")
                self.logger.info(f"Created limit order at ${price:.4f} and stop-limit at ${stop_price:.4f}/${stop_limit_price:.4f}")
                return mock_order
            
            else:
                raise ValueError("Market type must be 'spot' or 'futures'")
                
        except Exception as e:
            self.logger.error(f"Error placing OCO order: {e}")
            raise
    
    def _update_mock_balance(self, symbol: str, side: str, quantity: float, price: float):
        """
        Update mock futures balance after order execution.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            price: Execution price
        """
        base_asset = symbol[:-4]  # Remove USDT suffix
        quote_asset = symbol[-4:]  # USDT
        
        if side == 'BUY':
            cost = quantity * price
            if self.mock_futures_balance.get(quote_asset, 0) >= cost:
                self.mock_futures_balance[quote_asset] -= cost
                self.mock_futures_balance[base_asset] = self.mock_futures_balance.get(base_asset, 0) + quantity
                self.logger.info(f"Mock balance updated: -{cost:.4f} {quote_asset}, +{quantity:.6f} {base_asset}")
            else:
                self.logger.warning(f"Insufficient mock {quote_asset} balance for {side} order")
        else:  # SELL
            if self.mock_futures_balance.get(base_asset, 0) >= quantity:
                self.mock_futures_balance[base_asset] -= quantity
                self.mock_futures_balance[quote_asset] = self.mock_futures_balance.get(quote_asset, 0) + (quantity * price)
                self.logger.info(f"Mock balance updated: -{quantity:.6f} {base_asset}, +{quantity * price:.4f} {quote_asset}")
            else:
                self.logger.warning(f"Insufficient mock {base_asset} balance for {side} order")

class BotCLI:
    """Command Line Interface for the trading bot."""
    
    def __init__(self):
        """Initialize the CLI with a bot instance."""
        print("🚀 Initializing Simplified Crypto Trading Bot...")
        print("📝 Loading configuration...")
        
        try:
            self.bot = BasicBot()
            self.logger = self.bot.logger
            print("✅ Bot initialized successfully!")
        except Exception as e:
            print(f"❌ Failed to initialize bot: {e}")
            print("\n💡 Troubleshooting:")
            print("   1. Make sure you have a .env file with API_KEY and API_SECRET")
            print("   2. Check your internet connection")
            print("   3. Verify your API credentials are valid")
            print("   4. See README.md for detailed setup instructions")
            sys.exit(1)
    
    def display_main_menu(self):
        """Display the main menu options."""
        print("\n" + "="*60)
        print("          🔸 SIMPLIFIED CRYPTO TRADING BOT 🔸")
        print("="*60)
        print("1. 📊 View Account Information")
        print("2. 💰 Check Current Prices")
        print("3. 🛒 Place Market Order")
        print("4. 📈 Place Limit Order")
        print("5. 🎯 Place Stop-Limit Order (Bonus)")
        print("6. ⚡ Place OCO Order (Bonus)")
        print("7. 🔄 Switch Market Type")
        print("8. 🚪 Exit")
        print("="*60)
    
    def get_user_choice(self) -> str:
        """Get and validate user menu choice."""
        while True:
            choice = input("Enter your choice (1-8): ").strip()
            if choice in ['1', '2', '3', '4', '5', '6', '7', '8']:
                return choice
            print("❌ Invalid choice. Please enter a number between 1 and 8.")
    
    def get_market_type(self) -> str:
        """Get market type from user."""
        print("\n🔸 Select Market Type:")
        print("1. 🟢 Spot (Real Testnet - Live Orders)")
        print("2. 🟡 Futures (Mock/Simulation - For Demo)")
        
        while True:
            choice = input("Enter choice (1-2): ").strip()
            if choice == '1':
                return 'spot'
            elif choice == '2':
                return 'futures'
            print("❌ Invalid choice. Please enter 1 or 2.")
    
    def get_trading_symbol(self) -> str:
        """Get trading symbol from user."""
        common_symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'SOLUSDT']
        
        print(f"\n📈 Common symbols: {', '.join(common_symbols)}")
        while True:
            symbol = input("Enter trading symbol (e.g., BTCUSDT): ").strip().upper()
            if symbol:
                return symbol
            print("❌ Symbol cannot be empty.")
    
    def get_order_side(self) -> str:
        """Get order side from user."""
        print("\n🔸 Order Side:")
        print("1. 🟢 BUY")
        print("2. 🔴 SELL")
        
        while True:
            choice = input("Enter choice (1-2): ").strip()
            if choice == '1':
                return 'BUY'
            elif choice == '2':
                return 'SELL'
            print("❌ Invalid choice. Please enter 1 or 2.")
    
    def get_quantity(self) -> float:
        """Get order quantity from user."""
        while True:
            try:
                quantity = float(input("Enter quantity: ").strip())
                if quantity > 0:
                    return quantity
                print("❌ Quantity must be greater than 0.")
            except ValueError:
                print("❌ Invalid quantity. Please enter a valid number.")
    
    def get_price(self) -> float:
        """Get price from user."""
        while True:
            try:
                price = float(input("Enter price: ").strip())
                if price > 0:
                    return price
                print("❌ Price must be greater than 0.")
            except ValueError:
                print("❌ Invalid price. Please enter a valid number.")
    
    def view_account_info(self, market_type: str):
        """Display account information."""
        try:
            print(f"\n📊 Fetching {market_type.upper()} account information...")
            account_info = self.bot.get_account_info(market_type)
            
            if market_type == 'spot':
                print(f"\n✅ {market_type.upper()} Account Information (REAL TESTNET):")
                print("-" * 50)
                balances = account_info.get('balances', [])
                displayed_count = 0
                for balance in balances:
                    free = float(balance['free'])
                    locked = float(balance['locked'])
                    if free > 0 or locked > 0:
                        print(f"💰 {balance['asset']}: Free={free:.6f}, Locked={locked:.6f}")
                        displayed_count += 1
                
                if displayed_count == 0:
                    print("💡 No balances found. This is normal for a new testnet account.")
                    
            else:  # futures
                print(f"\n🟡 {market_type.upper()} Account Information (MOCK SIMULATION):")
                print("-" * 50)
                assets = account_info.get('assets', [])
                for asset in assets:
                    balance = float(asset['walletBalance'])
                    print(f"💰 {asset['asset']}: Balance={balance:.6f}")
                        
        except Exception as e:
            print(f"❌ Error retrieving account information: {e}")
            self.logger.error(f"Error in view_account_info: {e}")
    
    def check_current_prices(self, market_type: str):
        """Display current prices for common symbols."""
        symbols = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'SOLUSDT']
        
        status_emoji = "🟢" if market_type == 'spot' else "🟡"
        status_text = "REAL TESTNET" if market_type == 'spot' else "MOCK SIMULATION"
        
        print(f"\n{status_emoji} Current {market_type.upper()} Prices ({status_text}):")
        print("-" * 50)
        
        for symbol in symbols:
            try:
                price = self.bot.get_current_price(symbol, market_type)
                print(f"💲 {symbol}: ${price:.4f}")
            except Exception as e:
                print(f"❌ {symbol}: Error - {e}")
    
    def place_market_order_cli(self, market_type: str):
        """CLI for placing market orders."""
        try:
            symbol = self.get_trading_symbol()
            side = self.get_order_side()
            quantity = self.get_quantity()
            
            status_text = "REAL TESTNET" if market_type == 'spot' else "MOCK SIMULATION"
            print(f"\n🛒 Placing {market_type.upper()} Market {side} order ({status_text})...")
            print(f"📈 Symbol: {symbol}")
            print(f"📊 Quantity: {quantity}")
            
            confirm = input("❓ Confirm order? (y/n): ").strip().lower()
            if confirm != 'y':
                print("❌ Order cancelled.")
                return
            
            print("⏳ Processing order...")
            order = self.bot.place_market_order(symbol, side, quantity, market_type)
            
            status_emoji = "✅" if market_type == 'spot' else "🟡"
            print(f"\n{status_emoji} Order executed successfully!")
            print(f"📋 Order ID: {order.get('orderId', 'N/A')}")
            print(f"📊 Status: {order.get('status', 'N/A')}")
            if 'price' in order:
                print(f"💰 Price: ${float(order['price']):.4f}")
            
        except Exception as e:
            print(f"❌ Error placing market order: {e}")
            self.logger.error(f"Error in place_market_order_cli: {e}")
    
    def place_limit_order_cli(self, market_type: str):
        """CLI for placing limit orders."""
        try:
            symbol = self.get_trading_symbol()
            
            # Show current price for reference
            try:
                current_price = self.bot.get_current_price(symbol, market_type)
                print(f"💡 Current {symbol} price: ${current_price:.4f}")
            except:
                pass
            
            side = self.get_order_side()
            quantity = self.get_quantity()
            price = self.get_price()
            
            status_text = "REAL TESTNET" if market_type == 'spot' else "MOCK SIMULATION"
            print(f"\n📈 Placing {market_type.upper()} Limit {side} order ({status_text})...")
            print(f"📈 Symbol: {symbol}")
            print(f"📊 Quantity: {quantity}")
            print(f"💰 Price: ${price:.4f}")
            
            confirm = input("❓ Confirm order? (y/n): ").strip().lower()
            if confirm != 'y':
                print("❌ Order cancelled.")
                return
            
            print("⏳ Processing order...")
            order = self.bot.place_limit_order(symbol, side, quantity, price, market_type)
            
            status_emoji = "✅" if market_type == 'spot' else "🟡"
            print(f"\n{status_emoji} Order placed successfully!")
            print(f"📋 Order ID: {order.get('orderId', 'N/A')}")
            print(f"📊 Status: {order.get('status', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Error placing limit order: {e}")
            self.logger.error(f"Error in place_limit_order_cli: {e}")
    
    def place_stop_limit_order_cli(self, market_type: str):
        """CLI for placing stop-limit orders."""
        try:
            symbol = self.get_trading_symbol()
            
            # Show current price for reference
            try:
                current_price = self.bot.get_current_price(symbol, market_type)
                print(f"💡 Current {symbol} price: ${current_price:.4f}")
            except:
                pass
            
            side = self.get_order_side()
            quantity = self.get_quantity()
            price = self.get_price()
            
            print("💡 Stop price is the trigger price")
            stop_price = float(input("Enter stop price: ").strip())
            
            status_text = "REAL TESTNET" if market_type == 'spot' else "MOCK SIMULATION"
            print(f"\n🎯 Placing {market_type.upper()} Stop-Limit {side} order ({status_text})...")
            print(f"📈 Symbol: {symbol}")
            print(f"📊 Quantity: {quantity}")
            print(f"💰 Limit Price: ${price:.4f}")
            print(f"🛑 Stop Price: ${stop_price:.4f}")
            
            confirm = input("❓ Confirm order? (y/n): ").strip().lower()
            if confirm != 'y':
                print("❌ Order cancelled.")
                return
            
            print("⏳ Processing order...")
            order = self.bot.place_stop_limit_order(symbol, side, quantity, price, stop_price, market_type)
            
            status_emoji = "✅" if market_type == 'spot' else "🟡"
            print(f"\n{status_emoji} Stop-Limit order placed successfully!")
            print(f"📋 Order ID: {order.get('orderId', 'N/A')}")
            print(f"📊 Status: {order.get('status', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Error placing stop-limit order: {e}")
            self.logger.error(f"Error in place_stop_limit_order_cli: {e}")
    
    def place_oco_order_cli(self, market_type: str):
        """CLI for placing OCO orders."""
        try:
            symbol = self.get_trading_symbol()
            
            # Show current price for reference
            try:
                current_price = self.bot.get_current_price(symbol, market_type)
                print(f"💡 Current {symbol} price: ${current_price:.4f}")
            except:
                pass
            
            side = self.get_order_side()
            quantity = self.get_quantity()
            price = self.get_price()
            
            print("💡 Stop price is the trigger price")
            stop_price = float(input("Enter stop price: ").strip())
            
            print("💡 Stop limit price is the limit price when stop is triggered")
            stop_limit_price = float(input("Enter stop limit price: ").strip())
            
            status_text = "REAL TESTNET" if market_type == 'spot' else "MOCK SIMULATION"
            print(f"\n⚡ Placing {market_type.upper()} OCO {side} order ({status_text})...")
            print(f"📈 Symbol: {symbol}")
            print(f"📊 Quantity: {quantity}")
            print(f"💰 Limit Price: ${price:.4f}")
            print(f"🛑 Stop Price: ${stop_price:.4f}")
            print(f"⚠️ Stop Limit Price: ${stop_limit_price:.4f}")
            
            confirm = input("❓ Confirm order? (y/n): ").strip().lower()
            if confirm != 'y':
                print("❌ Order cancelled.")
                return
            
            print("⏳ Processing order...")
            order = self.bot.place_oco_order(symbol, side, quantity, price, stop_price, stop_limit_price, market_type)
            
            status_emoji = "✅" if market_type == 'spot' else "🟡"
            print(f"\n{status_emoji} OCO order placed successfully!")
            
            if market_type == 'spot':
                print(f"📋 Order List ID: {order.get('orderListId', 'N/A')}")
                print(f"📊 Status: {order.get('listStatusType', 'N/A')}")
            else:
                print(f"📋 Order List ID: {order.get('orderListId', 'N/A')}")
                print(f"📊 Status: {order.get('listStatusType', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Error placing OCO order: {e}")
            self.logger.error(f"Error in place_oco_order_cli: {e}")
    
    def run(self):
        """Main CLI loop."""
        current_market = 'spot'
        
        print("\n🎉 Welcome to the Simplified Crypto Trading Bot!")
        print(f"🔸 Current market: {current_market.upper()}")
        
        if current_market == 'futures':
            print("🟡 FUTURES MODE: All orders are MOCK/SIMULATED")
        else:
            print("🟢 SPOT MODE: Connected to Binance Spot Testnet")
        
        while True:
            try:
                self.display_main_menu()
                choice = self.get_user_choice()
                
                if choice == '1':
                    self.view_account_info(current_market)
                elif choice == '2':
                    self.check_current_prices(current_market)
                elif choice == '3':
                    self.place_market_order_cli(current_market)
                elif choice == '4':
                    self.place_limit_order_cli(current_market)
                elif choice == '5':
                    self.place_stop_limit_order_cli(current_market)
                elif choice == '6':
                    self.place_oco_order_cli(current_market)
                elif choice == '7':
                    current_market = self.get_market_type()
                    print(f"\n🔄 Switched to {current_market.upper()} market")
                    if current_market == 'futures':
                        print("🟡 FUTURES MODE: All orders are MOCK/SIMULATED")
                    else:
                        print("🟢 SPOT MODE: Connected to Binance Spot Testnet")
                elif choice == '8':
                    print("\n🎉 Thank you for using the Simplified Crypto Trading Bot!")
                    print("👋 Goodbye!")
                    log_session_end(self.logger)
                    break
                
                input("\n⏸️ Press Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n\n🛑 Bot interrupted by user. Goodbye!")
                log_session_end(self.logger)
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")
                self.logger.error(f"Unexpected error in main loop: {e}")
                input("⏸️ Press Enter to continue...")

def main():
    """Main function to start the bot."""
    try:
        cli = BotCLI()
        cli.run()
    except Exception as e:
        print(f"❌ Failed to start bot: {e}")
        print("💡 Please check your configuration and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()
