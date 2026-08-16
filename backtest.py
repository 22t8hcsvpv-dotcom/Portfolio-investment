import pandas as pd
from datetime import datetime
import config
import data_fetcher
from strategy import AdvancedMultiFactorStrategy
from portfolio import Portfolio
from execution import LocalSimulatorExecutor
import os

def main():
    print("Starting 1-Year Historical Backtest Simulator...")

    # Configuration - ensure it matches the expanded universe in main.py for consistency
    universe = [
        "AAPL", "MSFT", "GOOGL", "AMZN", "META",
        "JNJ", "UNH", "PFE", "ABBV", "MRK",
        "JPM", "BAC", "WFC", "V", "MA",
        "PG", "KO", "PEP", "WMT", "COST",
        "XOM", "CVX", "COP", "SLB", "EOG"
    ]

    # We will clear existing portfolio state and history for a fresh backtest
    if os.path.exists(config.BACKTEST_PORTFOLIO_FILE):
        os.remove(config.BACKTEST_PORTFOLIO_FILE)
    if os.path.exists(config.BACKTEST_HISTORY_FILE):
        os.remove(config.BACKTEST_HISTORY_FILE)

    executor = LocalSimulatorExecutor(mode="backtest")
    strategy = AdvancedMultiFactorStrategy()

    # Fetch 1 year of historical data
    print("\nFetching 1 year of historical prices...")
    historical_prices_df = data_fetcher.get_historical_prices(universe, period="1y", interval="1d")

    # For a realistic long-term strategy, we might only rebalance monthly.
    # Let's resample to month-end business days to reduce noise.
    monthly_prices_df = historical_prices_df.resample('BME').last()

    if monthly_prices_df.empty:
        print("Failed to fetch historical prices.")
        return

    # We also need fundamentals to screen.
    # In a real rigorous backtest, we need historical fundamentals (e.g., quarterly point-in-time).
    # Since Yahoo Finance only easily provides current fundamentals, we will fetch them once
    # and assume they were relatively stable over the year for demonstration purposes.
    # (A robust backtester would use a paid API for point-in-time fundamentals).
    print("\nFetching current fundamental data (proxy for historical)...")
    fundamentals = data_fetcher.get_fundamental_data(universe)

    # Initial state
    current_holdings, cash = executor.get_portfolio_state()
    initial_value = cash

    print(f"\nStarting Backtest Loop ({len(monthly_prices_df)} periods)...")

    for date, row in monthly_prices_df.iterrows():
        date_str = date.strftime("%Y-%m-%d")
        print(f"\n--- Processing Date: {date_str} ---")

        # Get prices for this date
        current_prices = row.to_dict()

        # We need to filter out NaNs from prices
        current_prices = {k: v for k, v in current_prices.items() if pd.notna(v)}

        if not current_prices:
            print("No valid prices found for this date. Skipping.")
            continue

        # For our simplistic fundamental proxy, we'll update the 'currentPrice' in the fundamentals dict
        # so that our value screening uses the price at this historical date (e.g. for P/E calculation if we were calculating it).
        # Note: The Yahoo data gives us PE already calculated. We'll just use it as is for the screen.

        # Apply multi-factor scoring
        scored_stocks = strategy.score_and_filter_stocks(fundamentals)

        # Get current state before rebalancing
        current_holdings, cash = executor.get_portfolio_state()

        # Calculate target allocations based on scores
        portfolio = Portfolio(current_holdings=current_holdings, cash=cash)
        target_allocations = portfolio.calculate_allocations(scored_stocks, current_prices)

        # Execute simulated trades for this date
        executor.execute_orders(target_allocations, current_holdings, current_prices, current_date=date_str)

    # Summary
    print("\n==============================")
    print("BACKTEST COMPLETE")
    print("==============================")
    final_holdings, final_cash = executor.get_portfolio_state()

    # Calculate final value using the last available prices
    last_prices = monthly_prices_df.iloc[-1].to_dict()
    last_prices = {k: v for k, v in last_prices.items() if pd.notna(v)}

    final_value = final_cash
    for symbol, qty in final_holdings.items():
        if symbol in last_prices:
            final_value += qty * last_prices[symbol]

    print(f"Initial Portfolio Value: ${initial_value:.2f}")
    print(f"Final Portfolio Value:   ${final_value:.2f}")

    return_pct = ((final_value - initial_value) / initial_value) * 100
    print(f"Total Return:            {return_pct:.2f}%")

if __name__ == "__main__":
    main()
