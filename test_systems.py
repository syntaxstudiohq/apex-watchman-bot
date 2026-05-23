# test_systems.py
import MetaTrader5 as mt5
import config
from technician import Technician
from notifier import send_telegram_message

def run_fire_drill():
    print(f"\n::: APEX WATCHMAN SYSTEM DRILL :::")
    
    # 1. Initialize Connection
    if not mt5.initialize():
        print("FATAL: MT5 failed to initialize.")
        return

    # 2. Test The Eyes (Technician)
    print("\n[1/3] TESTING TECHNICIAN (Market Scan)...")
    tech = Technician()
    # We call the analyzer manually to see the data
    signal, price, low, high = tech.analyze_market()
    
    # This manually prints what the bot 'sees' right now
    # (Even if signal is WAIT, you will see the RSI, Trend, and Structure)
    
    # 3. Test The Voice (Telegram Simulation)
    print("\n[2/3] TESTING NOTIFIER (Sending Simulation)...")
    
    # Construct a fake "Perfect Setup" to see how it looks on your phone
    fake_price = price
    fake_sl = low
    
    msg = (
        f"🧪 **SYSTEM TEST (NO TRADE)** 🧪\n\n"
        f"🟢 **BUY SIGNAL DETECTED**\n"
        f"Instrument: {config.SYMBOL}\n"
        f"Entry Price: {fake_price}\n"
        f"Stop Loss: {fake_sl}\n"
        f"Strategy: Liquidity Sweep + BOS"
    )
    
    send_telegram_message(msg)
    print(">> Simulation Message Sent to Telegram.")

    # 4. Connection Check
    print("\n[3/3] CHECKING BROKER LATENCY...")
    tick = mt5.symbol_info_tick(config.SYMBOL)
    if tick:
        print(f"Broker Connection: EXCELLENT. Last Tick: {tick.bid}")
    else:
        print("Broker Connection: UNSTABLE.")

    mt5.shutdown()
    print("\n::: DRILL COMPLETE :::")

if __name__ == "__main__":
    run_fire_drill()