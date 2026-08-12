from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
import config

class AlpacaExecutor:
    def __init__(self, is_paper=True):
        self.api_key = config.ALPACA_API_KEY
        self.secret_key = config.ALPACA_SECRET_KEY
        
        # Don't try to connect if keys are dummy/default
        self.connected = False
        if self.api_key != "your_api_key_here" and self.secret_key != "your_secret_key_here":
            try:
                self.trading_client = TradingClient(self.api_key, self.secret_key, paper=is_paper)
                self.connected = True
                print("Connected to Alpaca.")
            except Exception as e:
                print(f"Failed to connect to Alpaca: {e}")
        else:
            print("Running in dummy/dry-run mode: Real API keys not provided.")
            
    def get_portfolio_state(self):
        """
        Fetches current cash and holdings from Alpaca.
        Returns a tuple of (current_holdings, cash).
        """
        current_holdings = {}
        cash = config.INITIAL_CAPITAL
        
        if self.connected:
            try:
                account = self.trading_client.get_account()
                cash = float(account.cash)
                
                positions = self.trading_client.get_all_positions()
                for position in positions:
                    current_holdings[position.symbol] = float(position.qty)
            except Exception as e:
                print(f"Error getting portfolio state: {e}")
                
        return current_holdings, cash

    def execute_orders(self, target_allocations, current_holdings):
        """
        Determines the delta between target and current holdings, and executes trades.
        """
        orders_to_execute = {}
        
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
                
            side = OrderSide.BUY if qty_diff > 0 else OrderSide.SELL
            qty = abs(qty_diff)
            
            print(f"{side.name} {qty} shares of {symbol}")
            
            if self.connected:
                try:
                    order_data = MarketOrderRequest(
                        symbol=symbol,
                        qty=qty,
                        side=side,
                        time_in_force=TimeInForce.DAY
                    )
                    order = self.trading_client.submit_order(order_data=order_data)
                    print(f"Order submitted: {order.id}")
                except Exception as e:
                    print(f"Failed to submit order for {symbol}: {e}")
