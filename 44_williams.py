# Williams %R Overbought/Oversold
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import Williams
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Williams %R: -80 to -100 = oversold, 0 to -20 = overbought
        self.wpr = Williams(14 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.wpr.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.wpr[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('wpr', self.wpr[-1])

        last_order = self.last_order()

        # Emerging from oversold (< -80) → long
        if self.wpr[-1] > -80:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Entering overbought (> -20) → exit
        elif self.wpr[-1] > -20:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
