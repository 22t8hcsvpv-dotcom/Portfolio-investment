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

    def calculate_allocations(self, scored_stocks, prices):
        """
        Calculates target allocations dynamically weighted by the composite score.
        scored_stocks: dict of {ticker: score}
        Returns a dict of ticker -> target quantity.
        """
        target_allocations = {}
        
        if not scored_stocks:
            return target_allocations

        # Sort by score descending and take the top MAX_STOCKS_IN_PORTFOLIO
        sorted_stocks = sorted(scored_stocks.items(), key=lambda item: item[1], reverse=True)
        selected_stocks_tuples = sorted_stocks[:config.MAX_STOCKS_IN_PORTFOLIO]
        
        if not selected_stocks_tuples:
            return target_allocations

        # Calculate total portfolio value
        total_portfolio_value = self.cash
        for ticker, qty in self.current_holdings.items():
            if ticker in prices:
                total_portfolio_value += qty * prices[ticker]
                
        # Score-weighted allocation
        total_score = sum([score for ticker, score in selected_stocks_tuples])
        
        for ticker, score in selected_stocks_tuples:
            if ticker in prices and prices[ticker] > 0:
                # Raw weight based on score proportion
                raw_weight = score / total_score if total_score > 0 else 0

                # Cap the weight to ensure diversification
                weight = min(raw_weight, config.MAX_ALLOCATION_PER_STOCK)

                # Reserve cash for commission fees so the order doesn't fail
                target_value = (total_portfolio_value * weight) * (1 - config.COMMISSION_RATE)
                target_qty = int(target_value / prices[ticker])
                target_allocations[ticker] = target_qty
                
        return target_allocations
