# Fibonacci Retracement Levels
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import DonchianChannels
from talipp.indicators import FibonacciRetracement
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Use Donchian to anchor the swing high/low, then compute Fib retracement levels
        self.dc = DonchianChannels(20 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.dc.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.dc[-1]
        if v is None or v.lb is None or v.ub is None:
            return

        swing_range = v.ub - v.lb

        # Compute Fibonacci retracement levels from swing low (v.lb)
        fib_382 = v.lb + FibonacciRetracement.get_retracement_value(
            FibonacciRetracement.R0_382, swing_range)
        fib_618 = v.lb + FibonacciRetracement.get_retracement_value(
            FibonacciRetracement.R0_618, swing_range)

        if tick.sequence % 10 == 0:
            self.report_value('fib_382', fib_382)
            self.report_value('fib_618', fib_618)

        last_order = self.last_order()

        # Price bouncing off the 38.2% retracement level → long
        if mid < fib_382:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Price reached 61.8% retracement → take profit
        elif mid > fib_618:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
