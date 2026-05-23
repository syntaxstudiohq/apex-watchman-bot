# fundamentals.py
import MetaTrader5 as mt5
import pandas as pd

class Fundamentalist:
    def __init__(self, symbol):
        self.symbol = symbol

    def check_volatility_sentiment(self):
        """
        Analyzes market violence to detect News Events (NFP/CPI).
        If volatility is 3x normal, we assume News/Fundamental Chaos.
        """
        # Get last 24 hours of M15 data
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_M15, 0, 96)
        if rates is None: return "NEUTRAL", "NORMAL"
        
        df = pd.DataFrame(rates)
        
        # Calculate Candle Body Size (High - Low)
        df['body_size'] = df['high'] - df['low']
        avg_volatility = df['body_size'].mean()
        current_volatility = df['body_size'].iloc[-1]
        
        # Sentiment Logic (Simple directional bias)
        sentiment = "NEUTRAL"
        open_price = df['open'].iloc[0] # Price 24h ago
        close_price = df['close'].iloc[-1] # Price Now
        
        if close_price > open_price: sentiment = "BULLISH (Risk On)"
        else: sentiment = "BEARISH (Risk Off)"

        # News Filter Logic
        status = "NORMAL"
        if current_volatility > (avg_volatility * 3.0):
            status = "HIGH IMPACT NEWS DETECTED (Caution)"
        elif current_volatility > (avg_volatility * 1.5):
            status = "VOLATILE"
            
        return sentiment, status