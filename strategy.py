import config
import pandas as pd

class AdvancedMultiFactorStrategy:
    def __init__(self):
        # We will use cross-sectional ranking, but still keep some absolute sanity filters
        self.max_pe = config.MAX_PE_RATIO
        self.max_debt_equity = config.MAX_DEBT_TO_EQUITY
        self.min_roe = config.MIN_ROE

    def score_and_filter_stocks(self, fundamental_data):
        """
        Applies a multi-factor scoring model combining Value and Quality.
        Returns a dictionary of {ticker: composite_score} for stocks passing basic filters.
        """
        # Step 1: Filter out absolute garbage / incomplete data
        filtered_data = {}
        for ticker, data in fundamental_data.items():
            pe = data.get('trailingPE') if data.get('trailingPE') != float('inf') else data.get('forwardPE')
            de = data.get('debtToEquity')
            roe = data.get('returnOnEquity')
            
            if pe is None or de is None or roe is None:
                continue
                
            if 0 < pe < self.max_pe and de < self.max_debt_equity and roe > self.min_roe:
                filtered_data[ticker] = data

        if not filtered_data:
            return {}

        # Step 2: Convert to DataFrame for cross-sectional ranking
        df = pd.DataFrame.from_dict(filtered_data, orient='index')

        # We need to handle missing values by filling them with universe medians
        df.fillna(df.median(numeric_only=True), inplace=True)

        # Step 3: Calculate Factor Scores (Percentile Rankings 0 to 1)

        # Adjust PEG: Negative PEG implies negative growth, which is bad. Assign an artificially high number so it ranks poorly.
        df['adj_pegRatio'] = df['pegRatio'].apply(lambda x: 999.0 if x < 0 else x)

        # VALUE FACTORS (Lower is better, so we invert the rank)
        df['pe_score'] = 1.0 - df['trailingPE'].rank(pct=True)
        df['pb_score'] = 1.0 - df['priceToBook'].rank(pct=True)
        df['peg_score'] = 1.0 - df['adj_pegRatio'].rank(pct=True)

        # QUALITY FACTORS (Higher is better)
        df['roe_score'] = df['returnOnEquity'].rank(pct=True)
        df['margin_score'] = df['profitMargins'].rank(pct=True)
        df['cr_score'] = df['currentRatio'].rank(pct=True)
        # Debt to Equity (Lower is better)
        df['de_score'] = 1.0 - df['debtToEquity'].rank(pct=True)

        # Step 4: Calculate Composite Score (0 to 100)
        # Weighting: 50% Value, 50% Quality
        df['value_composite'] = (df['pe_score'] * 0.4) + (df['pb_score'] * 0.3) + (df['peg_score'] * 0.3)
        df['quality_composite'] = (df['roe_score'] * 0.3) + (df['margin_score'] * 0.3) + (df['cr_score'] * 0.2) + (df['de_score'] * 0.2)

        df['composite_score'] = (df['value_composite'] * 0.5 + df['quality_composite'] * 0.5) * 100

        # Print rankings for debugging
        print("\n--- Advanced Multi-Factor Scores ---")
        for ticker, row in df.sort_values('composite_score', ascending=False).iterrows():
            print(f"{ticker}: Score={row['composite_score']:.1f} | Val={row['value_composite']:.2f}, Qual={row['quality_composite']:.2f}")

        # Return dict of ticker to score
        return df['composite_score'].to_dict()
