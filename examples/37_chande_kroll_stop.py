# Chande Kroll Stop
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ChandeKrollStop
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # ChandeKrollStop: two stop lines — price above long_stop = uptrend
        self.cks = ChandeKrollStop(atr_period=10 * 60, period=9 * 60, atr_mult=1.0)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.cks.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.cks[-1]
        if v is None or v.short_stop is None or v.long_stop is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('short_stop', v.short_stop)
            self.report_value('long_stop', v.long_stop)

        last_order = self.last_order()

        # Price above short_stop (bear stop) and short_stop > long_stop → uptrend
        if mid > v.short_stop and v.short_stop > v.long_stop:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Price falls below long_stop → exit
        elif mid < v.long_stop:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
