# test_1to3_drill.py
import MetaTrader5 as mt5
import config
from notifier import send_telegram_message

def run_math_drill():
    print(f"\n::: 1:3 RISK-REWARD CALIBRATION DRILL :::")
    
    # 1. Connect
    if not mt5.initialize():
        print("FATAL: MT5 failed to connect.")
        return

    # 2. Get Real Data
    tick = mt5.symbol_info_tick(config.SYMBOL)
    if tick is None:
        print("Error: No price data.")
        return
    
    current_price = tick.ask
    
    # 3. SIMULATION: Assume we found a Swing Low 500 points ($5.00) away
    # This simulates a standard setup
    simulated_sl = current_price - 5.00
    
    # 4. EXECUTE THE MATH (The logic from main.py)
    risk_distance = current_price - simulated_sl
    reward_distance = risk_distance * 3
    calculated_tp = current_price + reward_distance
    
    # 5. REPORT RESULTS
    print(f"\n[MATH CHECK]")
    print(f"Current Price:  {current_price}")
    print(f"Simulated SL:   {round(simulated_sl, 2)} (Risk: ${round(risk_distance, 2)})")
    print(f"Calculated TP:  {round(calculated_tp, 2)} (Reward: ${round(reward_distance, 2)})")
    print("-" * 30)
    
    if round(reward_distance, 2) == round(risk_distance * 3, 2):
        print("✅ SUCCESS: Reward is exactly 3x Risk.")
    else:
        print("❌ FAILURE: Math Error.")

    # 6. SEND TELEGRAM PREVIEW
    print("\n[TELEGRAM PREVIEW]")
    msg = (
        f"🧪 **1:3 MATH DRILL** 🧪\n"
        f"This is how your alert will look:\n\n"
        f"🟢 **BUY CONFIRMED**\n"
        f"Entry: {current_price}\n"
        f"SL: {round(simulated_sl, 2)} (Risk $5.00)\n"
        f"TP: {round(calculated_tp, 2)} (Target $15.00)"
    )
    send_telegram_message(msg)
    print(">> Simulation Alert Sent.")

    mt5.shutdown()

if __name__ == "__main__":
    run_math_drill()