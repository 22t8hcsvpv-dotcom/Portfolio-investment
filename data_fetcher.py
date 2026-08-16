import yfinance as yf
import pandas as pd

def get_fundamental_data(tickers):
    """
    Fetches fundamental data for a list of tickers.
    Returns a dictionary of ticker -> fundamental data dictionary.
    """
    data = {}
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Extract relevant fundamental metrics for advanced multi-factor analysis
            fundamentals = {
                'forwardPE': info.get('forwardPE', float('inf')),
                'trailingPE': info.get('trailingPE', float('inf')),
                'pegRatio': info.get('pegRatio', float('inf')),
                'priceToBook': info.get('priceToBook', float('inf')),
                'debtToEquity': info.get('debtToEquity') / 100.0 if info.get('debtToEquity') is not None else float('inf'), # usually in percentage
                'currentRatio': info.get('currentRatio', 0.0),
                'returnOnEquity': info.get('returnOnEquity', -float('inf')),
                'profitMargins': info.get('profitMargins', -float('inf')),
                'operatingMargins': info.get('operatingMargins', -float('inf')),
                'beta': info.get('beta', 1.0),
                'marketCap': info.get('marketCap', 0),
                'currentPrice': info.get('currentPrice', info.get('regularMarketPrice', 0))
            }
            data[ticker] = fundamentals
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            
    return data

def get_historical_prices(tickers, period="1y", interval="1d"):
    """
    Fetches historical closing prices for a list of tickers.
    Returns a pandas DataFrame.
    """
    try:
        data = yf.download(tickers, period=period, interval=interval, progress=False)
        if isinstance(data.columns, pd.MultiIndex):
            return data['Close']
        elif 'Close' in data.columns:
            return pd.DataFrame(data['Close'])
        return data
    except Exception as e:
        print(f"Error fetching historical data: {e}")
        return pd.DataFrame()
