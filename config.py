import os

# Simulator configurations - Split environments
LIVE_PORTFOLIO_FILE = 'live_portfolio.json'
LIVE_HISTORY_FILE = 'live_portfolio_history.csv'
BACKTEST_PORTFOLIO_FILE = 'backtest_portfolio.json'
BACKTEST_HISTORY_FILE = 'backtest_portfolio_history.csv'

# Trading Parameters
INITIAL_CAPITAL = 100000.0
MAX_ALLOCATION_PER_STOCK = 0.20  # Max 20% of portfolio per stock
MAX_STOCKS_IN_PORTFOLIO = 10
COMMISSION_RATE = 0.001 # 0.1% fee/slippage per trade

# Value Investing Screening Criteria
MAX_PE_RATIO = 30.0 # Relaxed PE to allow better diversification
MAX_DEBT_TO_EQUITY = 3.0 # Relaxed D/E
MIN_ROE = 0.10  # 10% Return on Equity
