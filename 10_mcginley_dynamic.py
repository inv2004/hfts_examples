# McGinley Dynamic Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import McGinleyDynamic, EMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # McGinley Dynamic auto-adjusts speed based on market velocity
        self.mg_fast = McGinleyDynamic(12 * 60)
        self.mg_slow = McGinleyDynamic(50 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.mg_fast.add_input_value(mid)
        self.mg_slow.add_input_value(mid)

        if self.mg_fast[-1] is None or self.mg_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('mg_fast', self.mg_fast[-1])
            self.report_value('mg_slow', self.mg_slow[-1])

        last_order = self.last_order()

        if self.mg_fast[-1] > self.mg_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
