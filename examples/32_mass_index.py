# Mass Index Reversal Bulge
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import MassIndex, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Mass Index detects trend reversals via a "reversal bulge" (crosses 27, then drops below 26.5)
        self.mass = MassIndex(ma_period=9 * 60, ma_ma_period=9 * 60, ma_ratio_period=25 * 60)
        self.ema = EMA(20 * 60)
        self._bulge_triggered = False

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.mass.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.ema.add_input_value(mid)

        if self.mass[-1] is None or self.ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('mass_index', self.mass[-1])

        # Track the reversal bulge pattern: rises above 27, then falls below 26.5
        if self.mass[-1] > 27:
            self._bulge_triggered = True

        last_order = self.last_order()

        if self._bulge_triggered and self.mass[-1] < 26.5:
            self._bulge_triggered = False
            # Reversal signal — direction determined by EMA trend
            if mid > self.ema[-1]:
                if last_order is None or last_order.side == 'sell':
                    self.buy_limit(tick.ask - 0.01, None, post_only=False)
            else:
                if last_order is not None and last_order.side == 'buy':
                    self.sell_limit(tick.bid + 0.01, None, post_only=True)
