import pandas as pd
import numpy as np
import json
import os
import yfinance as yf
from datetime import datetime

import config

def generate_historical_report():
    print("Generating Live Performance Report...")

    # We use LIVE_HISTORY_FILE to track the actual ongoing day-to-day performance.
    # If the user wants to analyze a backtest, they can temporarily swap this variable.
    target_file = config.LIVE_HISTORY_FILE

    if not os.path.exists(target_file):
        print(f"{target_file} not found. Ensure the simulator has run at least once.")
        return

    df = pd.read_csv(target_file, parse_dates=['date'])
    df.set_index('date', inplace=True)

    # Check for sufficient data
    if len(df) < 2:
        print("Not enough data to generate a historical report. Waiting for more simulation days.")
        return

    # Calculate returns
    df['returns'] = df['total_value'].pct_change()

    initial_value = df['total_value'].iloc[0]
    final_value = df['total_value'].iloc[-1]
    total_return = (final_value - initial_value) / initial_value

    # Determine frequency dynamically for correct annualization
    # Average days between data points
    mean_diff = df.index.to_series().diff().mean()
    avg_days_diff = mean_diff.days if pd.notna(mean_diff) else 1

    if avg_days_diff > 15: # Monthly data
        ann_factor = 12
    else: # Daily data
        ann_factor = 252

    cagr = total_return # Assume 1 year of data based on backtest.py configuration

    # Annualized Volatility
    volatility = df['returns'].std() * np.sqrt(ann_factor)

    # Risk-free rate assumption: 4%
    risk_free_rate = 0.04
    sharpe_ratio = (cagr - risk_free_rate) / volatility if volatility != 0 else 0

    # Maximum Drawdown
    cumulative_max = df['total_value'].cummax()
    drawdown = (df['total_value'] - cumulative_max) / cumulative_max
    max_drawdown = drawdown.min()

    report = f"""# Live Performance Report (Ongoing Simulation)
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 1. Top-Line Metrics
* **Initial Capital:** ${initial_value:,.2f}
* **Final Value:** ${final_value:,.2f}
* **Total Return (CAGR):** {total_return * 100:.2f}%
* **Annualized Volatility:** {volatility * 100:.2f}%
* **Sharpe Ratio (Rf=4%):** {sharpe_ratio:.2f}
* **Maximum Drawdown:** {max_drawdown * 100:.2f}%

## 2. Deep Analysis
The strategy utilized an Advanced Multi-Factor model prioritizing High Quality and Deep Value across a diversified universe of 25 equities.
- **Risk-Adjusted Performance:** A Sharpe Ratio of {sharpe_ratio:.2f} indicates the excess return generated per unit of risk.
- **Capital Preservation:** The Maximum Drawdown of {max_drawdown * 100:.2f}% highlights the worst-case peak-to-trough drop experienced during the backtest period.

## 3. Period-over-Period Extremes
* **Best Month:** {df['returns'].max() * 100:.2f}%
* **Worst Month:** {df['returns'].min() * 100:.2f}%
"""

    with open('historical_performance_report.md', 'w') as f:
        f.write(report)
    print("Historical report saved to historical_performance_report.md")


def generate_expected_performance_report():
    print("\nGenerating Expected Performance Report (Monte Carlo Simulation)...")
    if not os.path.exists(config.LIVE_PORTFOLIO_FILE):
        print(f"{config.LIVE_PORTFOLIO_FILE} not found. Run main.py first.")
        return

    with open(config.LIVE_PORTFOLIO_FILE, 'r') as f:
        data = json.load(f)

    holdings = data.get('holdings', {})
    if not holdings:
        print("Portfolio is empty. Cannot run simulation.")
        return

    tickers = list(holdings.keys())
    print(f"Fetching 2-year historical data for covariance calculation for {len(tickers)} assets...")

    try:
        prices = yf.download(tickers, period="2y", interval="1d", progress=False)['Close']
        if isinstance(prices, pd.Series): # If only one ticker
            prices = prices.to_frame()
    except Exception as e:
        print(f"Error fetching data: {e}")
        return

    # Calculate daily returns and drop NaNs
    returns = prices.pct_change().dropna()

    # Calculate Mean Daily Returns and Covariance Matrix
    mean_returns = returns.mean()
    cov_matrix = returns.cov()

    # Calculate portfolio weights using pandas alignment
    current_prices = prices.iloc[-1]
    portfolio_value = 0
    weights = {}
    for ticker, qty in holdings.items():
        if ticker in current_prices:
            val = qty * current_prices[ticker]
            portfolio_value += val
            weights[ticker] = val

    # Normalize weights as a Pandas Series
    weights_series = pd.Series(weights) / portfolio_value

    # Align weights, means, and covariance matrices perfectly by index
    aligned_weights = weights_series.reindex(mean_returns.index).fillna(0)

    # Portfolio historical parameters
    port_mean_daily_return = (mean_returns * aligned_weights).sum()
    port_variance = aligned_weights.T.dot(cov_matrix).dot(aligned_weights)
    port_std_dev = np.sqrt(port_variance)

    # Monte Carlo Simulation (10,000 simulations for 252 days)
    simulations = 10000
    days = 252

    print(f"Running {simulations} Monte Carlo paths for 1 year (252 days)...")
    np.random.seed(42)
    # Simulate daily returns assuming a normal distribution based on historical mean/std
    sim_returns = np.random.normal(loc=port_mean_daily_return, scale=port_std_dev, size=(days, simulations))

    # Calculate price paths starting at 1.0
    price_paths = np.vstack([np.ones(simulations), np.cumprod(1 + sim_returns, axis=0)])

    # Final expected values
    final_multipliers = price_paths[-1, :]
    expected_values = portfolio_value * final_multipliers

    mean_expected = np.mean(expected_values)
    median_expected = np.median(expected_values)
    percentile_5 = np.percentile(expected_values, 5) # 95% VaR threshold
    percentile_95 = np.percentile(expected_values, 95) # Bull case

    expected_cagr = (median_expected / portfolio_value) - 1

    report = f"""# Expected Performance Report (1-Year Forward Projection)
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 1. Simulation Setup
* **Current Portfolio Value (Equities):** ${portfolio_value:,.2f}
* **Simulation Methodology:** Monte Carlo (10,000 paths over 252 trading days)
* **Underlying Statistics:** Extrapolated from a 2-year daily covariance matrix of current holdings.
* **Annualized Portfolio Drift (Mean Return):** {port_mean_daily_return * 252 * 100:.2f}%
* **Annualized Portfolio Volatility:** {port_std_dev * np.sqrt(252) * 100:.2f}%

## 2. Projected Outcomes (1-Year Horizon)
Based on historical variances and current allocations, the statistical distribution of the portfolio's value in one year is:

* **Base Case (Median Outcome):** ${median_expected:,.2f} (Expected Return: {expected_cagr * 100:.2f}%)
* **Mean Outcome:** ${mean_expected:,.2f}
* **Bull Case (95th Percentile):** ${percentile_95:,.2f}
* **Bear Case (5th Percentile / 95% VaR):** ${percentile_5:,.2f}

## 3. Deep Analysis and Risk (VaR)
* **Value at Risk (95% Confidence):** Over the next year, there is a 5% probability that the portfolio value drops below ${percentile_5:,.2f}. This implies a maximum acceptable loss threshold of ${portfolio_value - percentile_5:,.2f} for conservative risk management.
* **Diversification Impact:** The calculated portfolio volatility of {port_std_dev * np.sqrt(252) * 100:.2f}% incorporates cross-asset correlations. A lower volatility relative to individual asset volatilities indicates that the Multi-Factor scoring model successfully selected assets that do not move entirely in tandem, providing a diversification benefit.
"""
    with open('expected_performance_report.md', 'w') as f:
        f.write(report)
    print("Expected report saved to expected_performance_report.md")

if __name__ == "__main__":
    generate_historical_report()
    generate_expected_performance_report()
