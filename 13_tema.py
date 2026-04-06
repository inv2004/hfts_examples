# TEMA Cross (Triple EMA)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import TEMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # TEMA = 3*EMA - 3*EMA(EMA) + EMA(EMA(EMA)), reducing lag vs plain EMA
        self.tema_fast = TEMA(8 * 60)
        self.tema_slow = TEMA(34 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.tema_fast.add_input_value(mid)
        self.tema_slow.add_input_value(mid)

        if self.tema_fast[-1] is None or self.tema_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('tema_fast', self.tema_fast[-1])
            self.report_value('tema_slow', self.tema_slow[-1])

        last_order = self.last_order()

        if self.tema_fast[-1] > self.tema_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
