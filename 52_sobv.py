# SOBV Momentum (Smoothed On-Balance Volume)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import SOBV, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # SOBV = simple moving average of OBV — cleaner signal than raw OBV
        self.sobv = SOBV(20 * 60)
        self.ema = EMA(20 * 60)
        self._prev_sobv = None

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.sobv.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.ema.add_input_value(mid)

        if self.sobv[-1] is None or self.ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('sobv', self.sobv[-1])
            self.report_value('ema', self.ema[-1])

        prev = self._prev_sobv
        self._prev_sobv = self.sobv[-1]

        if prev is None:
            return

        last_order = self.last_order()

        # SOBV rising + price above EMA → volume-backed uptrend
        if self.sobv[-1] > prev and mid > self.ema[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif self.sobv[-1] < prev:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
