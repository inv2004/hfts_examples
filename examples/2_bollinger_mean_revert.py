# Bollinger Band Mean Reversion
# crypto/BTCUSDT
# 2026-03-31

import hfts
from talipp.indicators import BB, SMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        self.period = 480       # ~4 min of ticks
        self.num_std = 2.0
        self.bb = BB(self.period, self.num_std)
        self.in_position = None  # 'buy' or 'sell'

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.bb.add_input_value(mid)

        if self.bb[-1] is None:
            return

        upper = self.bb[-1].ub
        lower = self.bb[-1].lb

        if upper is None or lower is None:
            return

        last_order = self.last_order()

        # Price below lower band — expect reversion up, go long
        if mid < lower:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)

        # Price above upper band — expect reversion down, go short (sell)
        elif mid > upper:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)

    def on_complete(self, order):
        self.in_position = order.side
