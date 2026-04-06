# DPO Zero-Line Cross (Detrended Price Oscillator)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import DPO

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # DPO removes long-term trend to isolate shorter price cycles
        self.dpo = DPO(20 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.dpo.add_input_value(mid)

        if self.dpo[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('dpo', self.dpo[-1])

        last_order = self.last_order()

        # DPO above zero → recent price above its historical displaced MA
        if self.dpo[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
