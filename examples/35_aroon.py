# Aroon Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import Aroon
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Aroon Up/Down measure how recently the N-period high/low occurred (0-100)
        self.aroon = Aroon(25 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.aroon.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.aroon[-1]
        if v is None or v.up is None or v.down is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('aroon_up', v.up)
            self.report_value('aroon_down', v.down)

        last_order = self.last_order()

        # Aroon Up above Down → new highs forming, bullish trend
        if v.up > v.down and v.up > 70:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif v.down > v.up:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
