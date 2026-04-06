# IBS Mean Reversion (Internal Bar Strength)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import IBS
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # IBS = (close - low) / (high - low); near 0 = closed at day low, near 1 = day high
        self.ibs = IBS()

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.ibs.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.ibs[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('ibs', self.ibs[-1])

        last_order = self.last_order()

        # IBS near 0 → closed at low, expect bounce → long
        if self.ibs[-1] < 0.2:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # IBS near 1 → closed at high, expect pullback → exit
        elif self.ibs[-1] > 0.8:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
