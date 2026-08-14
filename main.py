import data_fetcher
from strategy import ValueInvestingStrategy
from portfolio import Portfolio
from execution import LocalSimulatorExecutor

def main():
    print("Starting Long-Term Fundamental Analysis Trading Bot Simulator...")
    
    # 1. Initialize Executor to get current portfolio state
    executor = LocalSimulatorExecutor()
    current_holdings, cash = executor.get_portfolio_state()
    print(f"\nCurrent Cash: ${cash:.2f}")
    print(f"Current Holdings: {current_holdings}")
    
    # Define a broader universe of stocks to track across different sectors for diversification
    universe = [
        "AAPL", "MSFT", "GOOGL", "AMZN", "META",  # Tech / Communications
        "JNJ", "UNH", "PFE", "ABBV", "MRK",        # Healthcare
        "JPM", "BAC", "WFC", "V", "MA",            # Financials
        "PG", "KO", "PEP", "WMT", "COST",          # Consumer Staples
        "XOM", "CVX", "COP", "SLB", "EOG"          # Energy
    ]
    
    # 2. Fetch Fundamental Data
    print("\nFetching fundamental data...")
    fundamentals = data_fetcher.get_fundamental_data(universe)
    
    # 3. Apply Value Investing Strategy
    print("\nApplying value investing strategy...")
    strategy = ValueInvestingStrategy()
    filtered_stocks = strategy.filter_stocks(fundamentals)
    print(f"\nStocks passing the fundamental screen: {filtered_stocks}")
    
    # 4. Fetch current prices for the filtered stocks to calculate allocations
    print("\nFetching current prices...")
    all_prices = {}
    for ticker, data in fundamentals.items():
        price = data.get('currentPrice')
        if price:
            all_prices[ticker] = price
            
    # 5. Portfolio Management (calculate target allocations)
    print("\nCalculating target allocations...")
    portfolio = Portfolio(current_holdings=current_holdings, cash=cash)
    target_allocations = portfolio.calculate_allocations(filtered_stocks, all_prices)
    print(f"Target Allocations: {target_allocations}")
    
    # 6. Execute Trades
    print("\nExecuting trades...")
    executor.execute_orders(target_allocations, current_holdings, all_prices)
    
    print("\nProcess Complete.")

if __name__ == "__main__":
    main()
