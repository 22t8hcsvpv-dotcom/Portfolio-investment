import json
import os
import csv
from datetime import datetime
import config

class LocalSimulatorExecutor:
    def __init__(self, mode="live"):
        if mode == "backtest":
            self.portfolio_file = config.BACKTEST_PORTFOLIO_FILE
            self.history_file = config.BACKTEST_HISTORY_FILE
        else:
            self.portfolio_file = config.LIVE_PORTFOLIO_FILE
            self.history_file = config.LIVE_HISTORY_FILE

        print(f"Running in local simulator mode ({mode}).")
            
    def get_portfolio_state(self):
        """
        Fetches current cash and holdings from local file.
        Returns a tuple of (current_holdings, cash).
        """
        if os.path.exists(self.portfolio_file):
            try:
                with open(self.portfolio_file, 'r') as f:
                    data = json.load(f)
                    return data.get('holdings', {}), data.get('cash', config.INITIAL_CAPITAL)
            except Exception as e:
                print(f"Error reading portfolio state: {e}")

        # Default state
        return {}, config.INITIAL_CAPITAL

    def execute_orders(self, target_allocations, current_holdings, current_prices, current_date=None):
        """
        Determines the delta between target and current holdings, and executes trades locally.
        Updates the portfolio state and logs the history.
        """
        if current_date is None:
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        orders_to_execute = {}
        cash = self.get_portfolio_state()[1]
        new_holdings = dict(current_holdings)
        
        # Determine sells
        for symbol, qty in current_holdings.items():
            target_qty = target_allocations.get(symbol, 0)
            if qty > target_qty:
                orders_to_execute[symbol] = target_qty - qty # Negative for sell
                
        # Determine buys
        for symbol, target_qty in target_allocations.items():
            current_qty = current_holdings.get(symbol, 0)
            if target_qty > current_qty:
                orders_to_execute[symbol] = target_qty - current_qty # Positive for buy
                
        print("\n--- Orders to Execute ---")
        for symbol, qty_diff in orders_to_execute.items():
            if qty_diff == 0:
                continue
                
            side = "BUY" if qty_diff > 0 else "SELL"
            qty = abs(qty_diff)
            price = current_prices.get(symbol)

            if price is None:
                print(f"Cannot {side} {qty} shares of {symbol} - no price available.")
                continue
            
            print(f"{side} {qty} shares of {symbol} at ${price:.2f}")

            # Execute trade
            if qty_diff > 0: # BUY
                cost = qty * price
                fee = cost * config.COMMISSION_RATE
                total_cost = cost + fee
                if cash >= total_cost:
                    cash -= total_cost
                    new_holdings[symbol] = new_holdings.get(symbol, 0) + qty
                    print(f"  Paid fee: ${fee:.2f}")
                else:
                    print(f"Insufficient cash to buy {qty} of {symbol}. Needed: {total_cost}, Available: {cash}")
            else: # SELL
                revenue = qty * price
                fee = revenue * config.COMMISSION_RATE
                net_revenue = revenue - fee
                cash += net_revenue
                new_holdings[symbol] = new_holdings.get(symbol, 0) - qty
                print(f"  Paid fee: ${fee:.2f}")
                if new_holdings[symbol] <= 0:
                    del new_holdings[symbol]

        # Save portfolio state
        self._save_portfolio_state(new_holdings, cash)

        # Calculate total value and log history
        total_value = cash
        for symbol, qty in new_holdings.items():
            total_value += qty * current_prices.get(symbol, 0)
            
        self._log_history(current_date, cash, new_holdings, total_value)

    def _save_portfolio_state(self, holdings, cash):
        try:
            with open(self.portfolio_file, 'w') as f:
                json.dump({'holdings': holdings, 'cash': cash}, f, indent=4)
            print(f"Portfolio saved to {self.portfolio_file}")
        except Exception as e:
            print(f"Error saving portfolio state: {e}")

    def _log_history(self, date, cash, holdings, total_value):
        file_exists = os.path.isfile(self.history_file)
        try:
            with open(self.history_file, 'a', newline='') as csvfile:
                fieldnames = ['date', 'cash', 'total_value', 'holdings']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                if not file_exists:
                    writer.writeheader()

                writer.writerow({
                    'date': date,
                    'cash': f"{cash:.2f}",
                    'total_value': f"{total_value:.2f}",
                    'holdings': json.dumps(holdings)
                })
        except Exception as e:
            print(f"Error logging history: {e}")
