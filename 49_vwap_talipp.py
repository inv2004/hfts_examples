# VWAP Reversion (talipp VWAP)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import VWAP
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # talipp VWAP: cumulative volume-weighted average of typical price
        self.vwap = VWAP()
        self.THRESHOLD = 0.002  # 0.2% deviation to trigger

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.vwap.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.vwap[-1] is None:
            return

        deviation = (mid - self.vwap[-1]) / self.vwap[-1]

        if tick.sequence % 10 == 0:
            self.report_value('vwap', self.vwap[-1])
            self.report_value('deviation', deviation)

        last_order = self.last_order()

        # Price well below VWAP → mean revert up, long
        if deviation < -self.THRESHOLD:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Price recovered above VWAP → exit
        elif deviation > 0.0:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
