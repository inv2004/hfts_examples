# HMA Cross (Hull Moving Average)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import HMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # HMA nearly eliminates lag while maintaining smoothness
        self.hma_fast = HMA(9 * 60)
        self.hma_slow = HMA(55 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.hma_fast.add_input_value(mid)
        self.hma_slow.add_input_value(mid)

        if self.hma_fast[-1] is None or self.hma_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('hma_fast', self.hma_fast[-1])
            self.report_value('hma_slow', self.hma_slow[-1])

        last_order = self.last_order()

        if self.hma_fast[-1] > self.hma_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
