# T3 Cross (Tillson T3)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import T3, EMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # T3 is a 6-EMA composite: very smooth with minimal lag
        self.t3_fast = T3(5 * 60)
        self.ema_slow = EMA(55 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.t3_fast.add_input_value(mid)
        self.ema_slow.add_input_value(mid)

        if self.t3_fast[-1] is None or self.ema_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('t3_fast', self.t3_fast[-1])
            self.report_value('ema_slow', self.ema_slow[-1])

        last_order = self.last_order()

        if self.t3_fast[-1] > self.ema_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
