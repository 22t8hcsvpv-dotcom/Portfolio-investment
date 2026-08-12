import os

# Alpaca API credentials (set these in your environment variables)
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY", "your_api_key_here")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY", "your_secret_key_here")
ALPACA_BASE_URL = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets")

# Trading Parameters
INITIAL_CAPITAL = 100000.0
MAX_ALLOCATION_PER_STOCK = 0.20  # Max 20% of portfolio per stock
MAX_STOCKS_IN_PORTFOLIO = 10

# Value Investing Screening Criteria
MAX_PE_RATIO = 20.0
MAX_DEBT_TO_EQUITY = 2.0
MIN_ROE = 0.10  # 10% Return on Equity
