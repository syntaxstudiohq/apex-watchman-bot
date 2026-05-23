# verify_risk.py
import MetaTrader5 as mt5
from risk_manager import RiskManager

def check_new_sizing():
    if not mt5.initialize():
        return

    rm = RiskManager()
    
    # SIMULATION: 
    # Current Price of Gold ~ $2030 (Example)
    # Stop Loss is $4.00 away (Standard tight stop)
    entry = 2030.00
    sl = 2026.00
    distance = entry - sl
    
    lot_size = rm.calculate_lot_size(entry, sl)
    
    print(f"\n::: ACCOUNT UPGRADE CHECK :::")
    print(f"Risk Amount:    ${rm.risk_per_trade} (Fixed)")
    print(f"Stop Distance:  ${distance} (40 points)")
    print(f"OLD Lot Size:   {0.02} (Approx for $10 risk)")
    print(f"NEW LOT SIZE:   {lot_size}")
    
    # Expected Math: 100 / (4 * 100) = 0.25 Lots
    
    if lot_size > 0.10:
        print("✅ SUCCESS: Lot size has scaled up correctly.")
    else:
        print("❌ WARNING: Lot size is still small. Check risk_manager.py")

    mt5.shutdown()

if __name__ == "__main__":
    check_new_sizing()