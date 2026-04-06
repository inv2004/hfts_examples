# CHOP + EMA (Choppiness Index)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import CHOP, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # CHOP near 100 → choppy/ranging; near 38.2 → strongly trending
        self.chop = CHOP(14 * 60)
        self.ema = EMA(20 * 60)
        self.TRENDING_THRESHOLD = 50.0

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.chop.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.ema.add_input_value(mid)

        if self.chop[-1] is None or self.ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('chop', self.chop[-1])
            self.report_value('ema', self.ema[-1])

        # Only trade in trending conditions (low CHOP)
        if self.chop[-1] > self.TRENDING_THRESHOLD:
            return

        last_order = self.last_order()

        if mid > self.ema[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
