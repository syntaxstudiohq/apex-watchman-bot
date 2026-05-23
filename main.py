# main.py
import MetaTrader5 as mt5
import time
import config
from technician import Technician
from manager import Manager
from notifier import send_telegram_message

def system_startup():
    if not mt5.initialize(): return False
    mt5.login(config.MT5_LOGIN, password=config.MT5_PASSWORD, server=config.MT5_SERVER)
    send_telegram_message(f"🔓 **UNRESTRICTED SNIPER ACTIVE**\nCooldown: REMOVED\nMode: 24/7 Continuous Hunting")
    return True

def run_silent_loop():
    tech = Technician()
    mgr = Manager()
    
    print(f"::: SILENT WATCHMAN ACTIVE (NO COOLDOWN) :::")
    
    while True:
        try:
            # 1. Manage Active Trades (Trailing Stops/Breakeven)
            mgr.manage_positions()

            # 2. Scan Logic
            # We check if we have NO open positions (One trade at a time)
            open_positions = mt5.positions_get(symbol=config.SYMBOL)
            
            if open_positions is None or len(open_positions) == 0:
                
                # Analyze Market immediately
                signal, price, sl_level, probability = tech.analyze_market()
                
                # STRICT TRIGGER: 80% Probability Only
                # Since we removed the time cooldown, this 80% rule is your only safety.
                if signal != "WAIT" and probability >= 80:
                    
                    # Risk Calculation (1:2 RR)
                    risk = abs(price - sl_level)
                    if signal == "BUY": tp = price + (risk * 2)
                    else: tp = price - (risk * 2)
                    
                    # EXECUTE
                    if signal == "BUY": 
                        result = mgr.place_buy_order(sl_level, tp)
                        if result.retcode == mt5.TRADE_RETCODE_DONE:
                            send_telegram_message(f"🔫 **SNIPER SHOT FIRED (BUY)**\nPrice: {price}\nSL: {sl_level}\nTP: {tp}\nProb: {probability}%")

                    if signal == "SELL": 
                        result = mgr.place_sell_order(sl_level, tp)
                        if result.retcode == mt5.TRADE_RETCODE_DONE:
                            send_telegram_message(f"🔫 **SNIPER SHOT FIRED (SELL)**\nPrice: {price}\nSL: {sl_level}\nTP: {tp}\nProb: {probability}%")
                            
                    # Wait 10 seconds to ensure order is processed before next scan
                    time.sleep(10)

            # Sleep 10 seconds between scans to save CPU
            time.sleep(10)

        except Exception as e:
            print(f"Error: {e}")
            time.sleep(10)

if __name__ == "__main__":
    if system_startup():
        run_silent_loop()