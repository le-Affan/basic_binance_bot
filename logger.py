"""
Logger Configuration Module
===========================

Provides comprehensive logging functionality for the trading bot.
Logs both to console and to file with proper formatting.

Author: Affan
"""

import logging
import os
from datetime import datetime


def setup_logger(name: str = "TradingBot") -> logging.Logger:
    """
    Set up and configure a logger for the trading bot.
    
    Args:
        name (str): Logger name (default: "TradingBot")
        
    Returns:
        logging.Logger: Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if logger already exists
    if logger.handlers:
        return logger
    
    logger.setLevel(logging.INFO)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_formatter = logging.Formatter(
        '%(levelname)s: %(message)s'
    )
    
    # File handler - logs to bot.log
    file_handler = logging.FileHandler('bot.log', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(detailed_formatter)
    
    # Console handler - logs to console (only warnings and errors)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(console_formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    # Log the initialization
    logger.info(f"Logger '{name}' initialized successfully")
    logger.info("="*60)
    logger.info(f"SESSION STARTED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("="*60)
    
    return logger


def log_order_summary(logger: logging.Logger, order_type: str, symbol: str, 
                     side: str, quantity: float, price: float = None, 
                     stop_price: float = None, is_mock: bool = False):
    """
    Log a formatted order summary.
    
    Args:
        logger: Logger instance
        order_type: Type of order (MARKET, LIMIT, STOP_LIMIT, OCO)
        symbol: Trading symbol
        side: BUY or SELL
        quantity: Order quantity
        price: Order price (optional)
        stop_price: Stop price (optional)
        is_mock: Whether this is a mock order
    """
    mock_prefix = "MOCK " if is_mock else "REAL "
    
    logger.info("-" * 50)
    logger.info(f"{mock_prefix}{order_type} ORDER PLACED")
    logger.info(f"Symbol: {symbol}")
    logger.info(f"Side: {side}")
    logger.info(f"Quantity: {quantity}")
    
    if price is not None:
        logger.info(f"Price: {price}")
    if stop_price is not None:
        logger.info(f"Stop Price: {stop_price}")
    
    logger.info("-" * 50)


def log_session_end(logger: logging.Logger):
    """Log session end information."""
    logger.info("="*60)
    logger.info(f"SESSION ENDED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("="*60)
