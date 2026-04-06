# Coppock Curve Zero-Line Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import CoppockCurve

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Coppock: WMA of two ROCs — originally monthly, adapted to tick scale
        self.coppock = CoppockCurve(
            fast_roc_period=11 * 60,
            slow_roc_period=14 * 60,
            wma_period=10 * 60,
        )

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.coppock.add_input_value(mid)

        if self.coppock[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('coppock', self.coppock[-1])

        last_order = self.last_order()

        # Coppock rising above zero → buy signal
        if self.coppock[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
