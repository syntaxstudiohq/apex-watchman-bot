# technician.py
import MetaTrader5 as mt5
import pandas as pd
import ta 
import config

class Technician:
    def __init__(self):
        self.symbol = config.SYMBOL
        self.timeframe = config.TIMEFRAME # Recommended: H1

    def get_market_data(self, n_candles=200):
        rates = mt5.copy_rates_from_pos(self.symbol, self.timeframe, 0, n_candles)
        if rates is None or len(rates) == 0: return None
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        return df

    def identify_rejection_candle(self, row):
        """
        Detects if a candle is a 'Pinbar' (Rejection).
        """
        body_size = abs(row['open'] - row['close'])
        total_size = row['high'] - row['low']
        upper_wick = row['high'] - max(row['open'], row['close'])
        lower_wick = min(row['open'], row['close']) - row['low']
        
        # Avoid division by zero
        if total_size == 0: return "NONE"

        # Bullish Pinbar (Long Lower Wick)
        if (lower_wick > body_size * 2) and (lower_wick > upper_wick * 2):
            return "BULLISH_PINBAR"
        
        # Bearish Pinbar (Long Upper Wick)
        if (upper_wick > body_size * 2) and (upper_wick > lower_wick * 2):
            return "BEARISH_PINBAR"
            
        return "NONE"

    def analyze_market(self):
        df = self.get_market_data()
        if df is None: return "WAIT", 0, 0, 0

        # 1. Indicators
        df['EMA_200'] = ta.trend.ema_indicator(df['close'], window=200)
        
        # 2. Identify MAJOR Levels (Fractals of last 50 candles)
        # We only care about the absolute highest/lowest points
        recent_high = df['high'].iloc[-50:-1].max()
        recent_low = df['low'].iloc[-50:-1].min()
        
        curr = df.iloc[-1]
        close_price = curr['close']
        
        # 3. Check for Rejection Pattern on CURRENT closed candle
        # Note: We look at iloc[-2] because iloc[-1] is currently forming
        last_closed_candle = df.iloc[-2]
        pattern = self.identify_rejection_candle(last_closed_candle)
        
        signal = "WAIT"
        stop_loss = 0.0
        probability = 0
        
        # --- LOGIC: LEVEL + REJECTION ---
        
        # SELL SCENARIO
        # Price is near Major Resistance AND we see a Bearish Pinbar
        dist_to_res = abs(recent_high - close_price)
        if dist_to_res < 3.00: # Within $3 of major high
            if pattern == "BEARISH_PINBAR":
                signal = "SELL"
                stop_loss = recent_high + 2.0 # SL just above the wick
                probability = 95 # Very high confidence
            elif close_price < df.iloc[-2]['low']: # Engulfing check
                 signal = "SELL"
                 stop_loss = recent_high + 2.0
                 probability = 85

        # BUY SCENARIO
        # Price is near Major Support AND we see a Bullish Pinbar
        dist_to_supp = abs(recent_low - close_price)
        if dist_to_supp < 3.00: # Within $3 of major low
            if pattern == "BULLISH_PINBAR":
                signal = "BUY"
                stop_loss = recent_low - 2.0 # SL just below the wick
                probability = 95
            elif close_price > df.iloc[-2]['high']: # Engulfing check
                signal = "BUY"
                stop_loss = recent_low - 2.0
                probability = 85
                
        # Trend Filter (Only take trades with the 200 EMA trend for extra safety)
        # If Trend is Bullish, ignore Sell signals (and vice versa) to be safer
        is_bullish = curr['close'] > curr['EMA_200']
        if signal == "BUY" and not is_bullish: probability -= 20
        if signal == "SELL" and is_bullish: probability -= 20

        return signal, close_price, stop_loss, probability