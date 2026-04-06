# ZLEMA Cross (Zero-Lag EMA)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ZLEMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # ZLEMA corrects for EMA lag by using de-lagged input data
        self.zlema_fast = ZLEMA(8 * 60)
        self.zlema_slow = ZLEMA(34 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.zlema_fast.add_input_value(mid)
        self.zlema_slow.add_input_value(mid)

        if self.zlema_fast[-1] is None or self.zlema_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('zlema_fast', self.zlema_fast[-1])
            self.report_value('zlema_slow', self.zlema_slow[-1])

        last_order = self.last_order()

        if self.zlema_fast[-1] > self.zlema_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
