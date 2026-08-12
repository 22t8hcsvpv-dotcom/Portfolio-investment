import config

class ValueInvestingStrategy:
    def __init__(self, max_pe=config.MAX_PE_RATIO, max_debt_equity=config.MAX_DEBT_TO_EQUITY, min_roe=config.MIN_ROE):
        self.max_pe = max_pe
        self.max_debt_equity = max_debt_equity
        self.min_roe = min_roe

    def filter_stocks(self, fundamental_data):
        """
        Screens stocks based on value investing criteria.
        Returns a list of tickers that pass the screen.
        """
        selected_stocks = []
        for ticker, data in fundamental_data.items():
            # Get the trailing PE, fallback to forward PE
            pe = data.get('trailingPE')
            if pe == float('inf'):
                pe = data.get('forwardPE')
                
            debt_equity = data.get('debtToEquity')
            roe = data.get('returnOnEquity')
            
            # Print screening info for debugging
            print(f"{ticker}: PE={pe}, D/E={debt_equity}, ROE={roe}")
            
            # Apply criteria
            if (pe is not None and pe > 0 and pe < self.max_pe and
                debt_equity is not None and debt_equity < self.max_debt_equity and
                roe is not None and roe > self.min_roe):
                selected_stocks.append(ticker)
                
        return selected_stocks
