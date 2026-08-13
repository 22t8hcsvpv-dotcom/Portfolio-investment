import os

# Simulator configurations
PORTFOLIO_FILE = 'portfolio.json'
HISTORY_FILE = 'portfolio_history.csv'

# Trading Parameters
INITIAL_CAPITAL = 100000.0
MAX_ALLOCATION_PER_STOCK = 0.20  # Max 20% of portfolio per stock
MAX_STOCKS_IN_PORTFOLIO = 10

# Value Investing Screening Criteria
MAX_PE_RATIO = 20.0
MAX_DEBT_TO_EQUITY = 2.0
MIN_ROE = 0.10  # 10% Return on Equity
