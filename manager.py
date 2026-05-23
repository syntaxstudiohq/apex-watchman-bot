# manager.py
import MetaTrader5 as mt5
import config
from risk_manager import RiskManager

class Manager:
    def __init__(self):
        self.symbol = config.SYMBOL
        self.magic = config.MAGIC_NUMBER
        self.risk_manager = RiskManager()

    def place_buy_order(self, stop_loss_price, take_profit_price):
        """ Place Buy Order with FIXED SL and TP """
        tick = mt5.symbol_info_tick(self.symbol)
        if tick is None: return None
        entry_price = tick.ask

        # Calculate Lot Size based on SL distance
        lot_size = self.risk_manager.calculate_lot_size(entry_price, stop_loss_price)
        if lot_size == 0: 
            print("Error: Invalid Lot Size")
            return None

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": lot_size,
            "type": mt5.ORDER_TYPE_BUY,
            "price": entry_price,
            "sl": stop_loss_price,
            "tp": take_profit_price,  # <--- NEW: HARD TP SENT TO BROKER
            "deviation": 20,
            "magic": self.magic,
            "comment": "APEX 1:3 Setup",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(request)
        self._verify_execution(result, "BUY")
        return result

    def place_sell_order(self, stop_loss_price, take_profit_price):
        """ Place Sell Order with FIXED SL and TP """
        tick = mt5.symbol_info_tick(self.symbol)
        if tick is None: return None
        entry_price = tick.bid

        lot_size = self.risk_manager.calculate_lot_size(entry_price, stop_loss_price)
        if lot_size == 0: return None

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": lot_size,
            "type": mt5.ORDER_TYPE_SELL,
            "price": entry_price,
            "sl": stop_loss_price,
            "tp": take_profit_price, # <--- NEW: HARD TP SENT TO BROKER
            "deviation": 20,
            "magic": self.magic,
            "comment": "APEX 1:3 Setup",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = mt5.order_send(request)
        self._verify_execution(result, "SELL")
        return result

    def _verify_execution(self, result, order_type):
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"FAILED: {order_type} Error: {result.retcode}")
        else:
            print(f"SUCCESS: {order_type} Executed. Ticket: {result.order}")

    def manage_positions(self):
        """ Watchdog: Trails SL to Breakeven after +3.00 profit """
        positions = mt5.positions_get(symbol=self.symbol)
        if positions is None or len(positions) == 0: return

        for pos in positions:
            if pos.magic != self.magic: continue

            # Get current market price
            tick = mt5.symbol_info_tick(self.symbol)
            if pos.type == mt5.ORDER_TYPE_BUY:
                current_price = tick.bid
                profit_move = current_price - pos.price_open
                # If price moved $3.00 in favor, Move SL to Entry
                if profit_move >= 3.00 and pos.sl < pos.price_open:
                    self._modify_sl(pos.ticket, pos.price_open)
                    print(f"🔒 RISK FREE: Moved BUY {pos.ticket} to Breakeven")

            elif pos.type == mt5.ORDER_TYPE_SELL:
                current_price = tick.ask
                profit_move = pos.price_open - current_price
                # If price moved $3.00 in favor, Move SL to Entry
                if profit_move >= 3.00 and pos.sl > pos.price_open:
                    self._modify_sl(pos.ticket, pos.price_open)
                    print(f"🔒 RISK FREE: Moved SELL {pos.ticket} to Breakeven")

    def _modify_sl(self, ticket, new_sl):
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "position": ticket,
            "sl": new_sl,
            "magic": self.magic,
        }
        mt5.order_send(request)