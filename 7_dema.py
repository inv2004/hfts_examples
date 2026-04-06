# DEMA Cross (Double EMA)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import DEMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # DEMA reduces lag by doubling EMA and subtracting EMA-of-EMA
        self.dema_fast = DEMA(8 * 60)
        self.dema_slow = DEMA(34 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.dema_fast.add_input_value(mid)
        self.dema_slow.add_input_value(mid)

        if self.dema_fast[-1] is None or self.dema_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('dema_fast', self.dema_fast[-1])
            self.report_value('dema_slow', self.dema_slow[-1])

        last_order = self.last_order()

        if self.dema_fast[-1] > self.dema_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
