# ROC Zero-Line Cross (Rate of Change)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ROC

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # ROC measures percent change vs N periods ago
        self.roc = ROC(14 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.roc.add_input_value(mid)

        if self.roc[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('roc', self.roc[-1])

        last_order = self.last_order()

        # Positive ROC → price accelerating upward
        if self.roc[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
