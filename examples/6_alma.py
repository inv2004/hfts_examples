# ALMA Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ALMA, EMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Fast ALMA tracks recent price action with Gaussian-weighted smoothing
        self.alma_fast = ALMA(8 * 60)
        # Slow EMA captures the broader trend
        self.ema_slow = EMA(55 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.alma_fast.add_input_value(mid)
        self.ema_slow.add_input_value(mid)

        if self.alma_fast[-1] is None or self.ema_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('alma_fast', self.alma_fast[-1])
            self.report_value('ema_slow', self.ema_slow[-1])

        last_order = self.last_order()

        if self.alma_fast[-1] > self.ema_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
