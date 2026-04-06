# VWMA Cross (Volume-Weighted Moving Average)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import VWMA, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # VWMA weights price by volume — divergence from EMA signals volume-backed moves
        self.vwma = VWMA(20 * 60)
        self.ema = EMA(20 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.vwma.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.ema.add_input_value(mid)

        if self.vwma[-1] is None or self.ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('vwma', self.vwma[-1])
            self.report_value('ema', self.ema[-1])

        last_order = self.last_order()

        # VWMA above EMA → volume-weighted price leads → bullish
        if self.vwma[-1] > self.ema[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
