# WMA Cross (Weighted Moving Average)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import WMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # WMA linearly weights recent prices more heavily than older ones
        self.wma_fast = WMA(8 * 60)
        self.wma_slow = WMA(34 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.wma_fast.add_input_value(mid)
        self.wma_slow.add_input_value(mid)

        if self.wma_fast[-1] is None or self.wma_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('wma_fast', self.wma_fast[-1])
            self.report_value('wma_slow', self.wma_slow[-1])

        last_order = self.last_order()

        if self.wma_fast[-1] > self.wma_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
