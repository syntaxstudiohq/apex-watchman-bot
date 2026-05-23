# risk_manager.py
import MetaTrader5 as mt5
import config
import math

class RiskManager:
    def __init__(self):
        self.symbol = config.SYMBOL
        # --- UPGRADE: RISK PER TRADE ---
        # Was 10.0, Now 100.0 (1% of 10,000 account)
        self.risk_per_trade = 100.0  

    def get_symbol_properties(self):
        """ Get critical contract details to calculate math correctly """
        symbol_info = mt5.symbol_info(self.symbol)
        if symbol_info is None:
            return None, None
        return symbol_info.trade_contract_size, symbol_info.volume_min

    def calculate_lot_size(self, entry_price, stop_loss_price):
        """
        Calculates the correct Lot Size based on fixed Risk Amount ($).
        Formula: Lots = Risk ($) / (Distance * Contract_Size)
        """
        contract_size, min_volume = self.get_symbol_properties()
        
        if contract_size is None:
            print("ERROR: Could not fetch symbol info.")
            return min_volume

        # 1. Calculate Distance
        distance = abs(entry_price - stop_loss_price)
        
        # Safety Check
        if distance == 0:
            return min_volume

        # 2. The Math (Now using $100 risk)
        # Example: Risk $100 / ($2.00 distance * 100 contract) = 0.50 Lots
        raw_lot = self.risk_per_trade / (distance * contract_size)

        # 3. Rounding
        final_lot = round(raw_lot, 2)

        # 4. Respect Minimums
        if final_lot < min_volume:
            final_lot = min_volume

        return final_lot