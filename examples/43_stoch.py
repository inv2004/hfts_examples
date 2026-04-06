# Stochastic K/D Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import Stoch
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Classic Stochastic: K = %fast, D = smoothed K
        self.stoch = Stoch(period=14 * 60, smoothing_period=3 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.stoch.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.stoch[-1]
        if v is None or v.k is None or v.d is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('k', v.k)
            self.report_value('d', v.d)

        last_order = self.last_order()

        # K crossed above D in oversold zone → long
        if v.k > v.d and v.k < 20:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # K crossed below D in overbought zone → exit
        elif v.k < v.d and v.k > 80:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
