# NATR Volatility Filter (Normalized ATR)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import NATR, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # NATR = 100 * ATR / close — comparable across different price levels
        self.natr = NATR(14 * 60)
        self.ema = EMA(20 * 60)
        # Only trade when volatility is moderate (not too quiet, not too wild)
        self.MIN_NATR = 0.05
        self.MAX_NATR = 0.5

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.natr.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.ema.add_input_value(mid)

        if self.natr[-1] is None or self.ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('natr', self.natr[-1])
            self.report_value('ema', self.ema[-1])

        # Skip if volatility is outside the acceptable range
        if not (self.MIN_NATR < self.natr[-1] < self.MAX_NATR):
            return

        last_order = self.last_order()

        if mid > self.ema[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
