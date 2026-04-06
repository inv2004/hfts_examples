# SMMA Cross (Smoothed Moving Average)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import SMMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # SMMA gives older prices more weight than SMA, less than EMA
        self.smma_fast = SMMA(8 * 60)
        self.smma_slow = SMMA(34 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.smma_fast.add_input_value(mid)
        self.smma_slow.add_input_value(mid)

        if self.smma_fast[-1] is None or self.smma_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('smma_fast', self.smma_fast[-1])
            self.report_value('smma_slow', self.smma_slow[-1])

        last_order = self.last_order()

        if self.smma_fast[-1] > self.smma_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
