# 🚀 Simplified Crypto Trading Bot

A beginner-friendly crypto trading bot for educational purposes that supports both Binance Spot Testnet trading and mock Futures trading. Built with Python for learning algorithmic trading concepts.

[![Python Version](https://img.shields.io/badge/python-3.7%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Testnet](https://img.shields.io/badge/trading-testnet%20only-orange.svg)](#)

## 🌟 Features

### ✅ **Spot Trading** (Real Testnet)
- **Market Orders**: Buy/Sell at current market price
- **Limit Orders**: Buy/Sell at specified price
- **Stop-Limit Orders**: Advanced order type with stop trigger
- **OCO Orders**: One-Cancels-Other orders for risk management
- **Real API Integration**: Connects to Binance Spot Testnet

### 🟡 **Futures Trading** (Mock Simulation)
- **Mock Implementation**: Simulates all Futures order types
- **Realistic Price Feeds**: Dynamic price fluctuations (±2%)
- **Balance Tracking**: Simulated portfolio management
- **Safe Testing**: No real money or API keys required for Futures

### 🔧 **Technical Features**
- **Interactive CLI**: User-friendly command-line interface
- **Secure API Management**: Environment variable-based key storage
- **Comprehensive Logging**: All actions logged to `bot.log`
- **Input Validation**: Robust error handling and user input validation
- **Modular Design**: Clean, beginner-friendly code structure
- **Easy Switching**: Toggle between Spot and Futures modes

## 📋 Requirements

- **Python**: 3.7 or higher
- **Operating System**: Windows, macOS, or Linux
- **Internet Connection**: Required for real Spot trading
- **Binance Testnet Account**: For Spot trading (free)

## 🛠️ Installation

### 1. Clone or Download
```bash
git clone <your-repo-url>
cd simple_bot
```

### 2. Install Dependencies
```bash
pip install python-binance python-dotenv requests
```

### 3. Set Up API Keys
1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Get your Spot Testnet API keys:
   - Visit [Binance Spot Testnet](https://testnet.binance.vision/)
   - Create an account and generate API keys
   - Enable **Spot Trading** permissions

3. Edit `.env` file with your keys:
   ```bash
   API_KEY=your_spot_testnet_api_key_here
   API_SECRET=your_spot_testnet_secret_key_here
   ```

### 4. Run the Bot
```bash
python bot.py
```

## 🎮 Usage Guide

### Starting the Bot
```bash
python bot.py
```

You'll see the main menu with these options:

```
🔸 SIMPLIFIED CRYPTO TRADING BOT 🔸
1. 📊 View Account Information
2. 💰 Check Current Prices
3. 🛒 Place Market Order
4. 📈 Place Limit Order
5. 🎯 Place Stop-Limit Order (Bonus)
6. ⚡ Place OCO Order (Bonus)
7. 🔄 Switch Market Type
8. 🚪 Exit
```

### Market Types

#### 🟢 **Spot Mode** (Default)
- **Real Trading**: Connects to Binance Spot Testnet
- **Live Prices**: Real market data
- **Actual Orders**: Orders are placed on the testnet
- **Safe Environment**: Uses testnet funds (not real money)

#### 🟡 **Futures Mode**
- **Simulation Only**: No real API calls
- **Mock Orders**: All orders are simulated
- **Learning Tool**: Safe environment to understand Futures concepts
- **No API Keys Required**: Can be used without Futures testnet access

### Order Types Explained

#### 📊 **Market Order**
- Executes immediately at current market price
- Best for: Quick entries/exits
- Risk: Price slippage in volatile markets

#### 📈 **Limit Order**
- Executes only at specified price or better
- Best for: Controlled entry/exit points
- Risk: May not execute if price doesn't reach limit

#### 🎯 **Stop-Limit Order** (Bonus Feature)
- Triggers when stop price is reached, then places limit order
- Best for: Risk management and automated trading
- Risk: Gap risk if market moves quickly past stop

#### ⚡ **OCO Order** (Bonus Feature)
- One-Cancels-Other: Two orders, when one executes, the other cancels
- Best for: Profit-taking and stop-loss simultaneously
- Risk: Complex order type requiring good understanding

## 📁 Project Structure

```
simple_bot/
├── bot.py              # Main trading bot and CLI
├── logger.py           # Logging configuration
├── .env                # API keys (not in Git)
├── .env.example        # Template for API keys
├── .gitignore          # Git ignore rules
├── README.md           # This documentation
└── bot.log             # Log file (created when running)
```

## 🔧 Configuration

### Environment Variables (`.env`)
```bash
# Spot Testnet API Keys
API_KEY=your_spot_testnet_api_key_here
API_SECRET=your_spot_testnet_secret_key_here

# Future: Futures Testnet API Keys
# FUTURES_API_KEY=your_futures_testnet_api_key_here
# FUTURES_API_SECRET=your_futures_testnet_secret_key_here
```

### Logging Configuration
- **File**: All activities logged to `bot.log`
- **Console**: Only warnings and errors shown in terminal
- **Format**: Timestamp, component, level, and message
- **Rotation**: Manual cleanup required

## ⚠️ Important Limitations

### Futures Trading Limitations
- **Mock Only**: All Futures orders are simulated
- **No Real Execution**: Orders don't affect real markets
- **Educational Purpose**: For learning concepts only
- **Switching Required**: To use real Futures, you need separate API keys

### Spot Trading Limitations
- **Testnet Only**: Uses Binance Spot Testnet
- **No Real Money**: Testnet funds have no real value
- **Rate Limits**: Subject to Binance API rate limits
- **Market Hours**: Available 24/7 like real crypto markets

## 🔄 Switching to Real Futures Trading

When you're ready to use real Futures trading:

### 1. Get Futures Testnet API Keys
- Visit [Binance Futures Testnet](https://testnet.binancefuture.com/)
- Create account and generate API keys
- Enable **Futures Trading** permissions

### 2. Update Configuration
Add to your `.env` file:
```bash
FUTURES_API_KEY=your_futures_testnet_api_key_here
FUTURES_API_SECRET=your_futures_testnet_secret_key_here
```

### 3. Modify Code
In `bot.py`, update the `__init__` method to initialize a real Futures client:
```python
# Replace the mock futures client with real client
self.futures_client = Client(
    api_key=os.getenv('FUTURES_API_KEY'),
    api_secret=os.getenv('FUTURES_API_SECRET'),
    testnet=True  # Keep True for testnet
)
```

### 4. Update Methods
Replace mock implementations with real API calls using `self.futures_client`.

## 🐛 Troubleshooting

### Common Issues

#### ❌ "API credentials not found"
- **Cause**: Missing or incorrect `.env` file
- **Solution**: Copy `.env.example` to `.env` and add your API keys

#### ❌ "Failed to connect to Binance"
- **Cause**: Invalid API keys or network issues
- **Solution**: 
  - Verify API keys on Binance Testnet
  - Check internet connection
  - Ensure API keys have correct permissions

#### ❌ "ImportError: No module named..."
- **Cause**: Missing Python dependencies
- **Solution**: Install required packages:
  ```bash
  pip install python-binance python-dotenv requests
  ```

#### ❌ "Order rejected" or "Insufficient balance"
- **Cause**: Testnet account may need funding
- **Solution**: 
  - Visit Binance Spot Testnet
  - Request testnet funds from faucet
  - Use smaller order quantities

### Getting Help

1. **Check Logs**: Review `bot.log` for detailed error information
2. **Verify Setup**: Ensure all installation steps completed
3. **Test Connection**: Try viewing account information first
4. **Start Small**: Begin with small test orders

## 🔒 Security Best Practices

### API Key Security
- ✅ **Use Testnet Only**: Never use mainnet API keys
- ✅ **Environment Variables**: Store keys in `.env` file
- ✅ **Limited Permissions**: Only enable necessary permissions
- ✅ **Regular Rotation**: Change API keys periodically
- ❌ **Never Commit**: Don't add `.env` to Git

### Code Security
- ✅ **Input Validation**: All user inputs are validated
- ✅ **Error Handling**: Comprehensive exception handling
- ✅ **Logging**: All actions are logged for audit
- ✅ **Rate Limiting**: Respects Binance API limits

## 📈 Educational Value

This bot teaches:
- **API Integration**: Working with RESTful APIs
- **Order Types**: Understanding different trading orders
- **Risk Management**: Using stop-losses and position sizing
- **Market Concepts**: Spot vs Futures trading differences
- **Programming**: Clean code, error handling, logging
- **Security**: Safe API key management

## 🤝 Contributing

This is an educational project. Feel free to:
- Report bugs or issues
- Suggest improvements
- Add new features
- Share your learning experience

## 📄 License

This project is for educational purposes. Use at your own risk.

## ⚡ Quick Start Summary

1. **Install Python packages**: `pip install python-binance python-dotenv requests`
2. **Copy environment file**: `cp .env.example .env`
3. **Get Spot Testnet API keys** from [Binance Testnet](https://testnet.binance.vision/)
4. **Add keys to `.env` file**
5. **Run the bot**: `python bot.py`
6. **Start with account info** to verify connection
7. **Try small test orders** to learn the system

## 🎯 Learning Path

### Beginner
1. View account information
2. Check current prices
3. Place small market orders
4. Understand order execution

### Intermediate
1. Use limit orders for better pricing
2. Try stop-limit orders for risk management
3. Explore mock Futures trading
4. Analyze log files

### Advanced
1. Implement real Futures trading
2. Add more order types
3. Build automated strategies
4. Add portfolio management

---

**Happy Trading & Learning! 🚀**

*Remember: This is for educational purposes using testnet funds only. Never risk real money until you fully understand trading concepts and risks.*
