import config

class Portfolio:
    def __init__(self, current_holdings=None, cash=config.INITIAL_CAPITAL):
        # current_holdings is a dict of ticker -> quantity
        self.current_holdings = current_holdings if current_holdings is not None else {}
        self.cash = cash

    def manage_state(self, current_holdings, cash):
        """
        Updates the current state of the portfolio.
        """
        self.current_holdings = current_holdings
        self.cash = cash

    def calculate_allocations(self, filtered_stocks, prices):
        """
        Calculates target equal-weighted allocations for the given stocks.
        Returns a dict of ticker -> target quantity.
        """
        target_allocations = {}
        
        # Limit to max stocks
        selected = filtered_stocks[:config.MAX_STOCKS_IN_PORTFOLIO]
        
        if not selected:
            return target_allocations
            
        # Calculate total portfolio value
        total_portfolio_value = self.cash
        for ticker, qty in self.current_holdings.items():
            if ticker in prices:
                total_portfolio_value += qty * prices[ticker]
                
        # Equal weight allocation
        num_stocks = len(selected)
        weight_per_stock = 1.0 / num_stocks
        
        # Ensure we don't exceed max allocation
        weight_per_stock = min(weight_per_stock, config.MAX_ALLOCATION_PER_STOCK)
        
        target_value_per_stock = total_portfolio_value * weight_per_stock
        
        for ticker in selected:
            if ticker in prices and prices[ticker] > 0:
                target_qty = int(target_value_per_stock / prices[ticker])
                target_allocations[ticker] = target_qty
                
        return target_allocations
