# AO Zero-Line Cross (Awesome Oscillator)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import AO
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # AO = SMA(midpoint, 5) - SMA(midpoint, 34); zero cross = momentum shift
        self.ao = AO(fast_period=5 * 60, slow_period=34 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.ao.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.ao[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('ao', self.ao[-1])

        last_order = self.last_order()

        # AO above zero → bullish momentum
        if self.ao[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
