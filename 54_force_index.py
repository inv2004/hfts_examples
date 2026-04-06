# Force Index Zero-Line Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ForceIndex
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Force Index = EMA((close - prev_close) * volume); positive = buyers in control
        self.fi = ForceIndex(13 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.fi.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.fi[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('force_index', self.fi[-1])

        last_order = self.last_order()

        # Force Index above zero → net buying pressure
        if self.fi[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
