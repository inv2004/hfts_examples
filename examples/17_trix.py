# TRIX Zero-Line Cross (Triple EMA Rate of Change)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import TRIX

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # TRIX filters out cycles shorter than the period, zero cross = trend signal
        self.trix = TRIX(15 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.trix.add_input_value(mid)

        if self.trix[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('trix', self.trix[-1])

        last_order = self.last_order()

        # TRIX above zero → upward trend in triple-smoothed price
        if self.trix[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
