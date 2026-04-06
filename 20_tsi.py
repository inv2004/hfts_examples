# TSI Zero-Line Cross (True Strength Index)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import TSI

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # TSI double-smooths price momentum, oscillates between -100 and +100
        self.tsi = TSI(fast_period=13 * 60, slow_period=25 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.tsi.add_input_value(mid)

        if self.tsi[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('tsi', self.tsi[-1])

        last_order = self.last_order()

        # TSI above zero → positive momentum
        if self.tsi[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
