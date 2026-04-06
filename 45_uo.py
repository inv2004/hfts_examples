# Ultimate Oscillator Overbought/Oversold
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import UO
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # UO combines three timeframes of buying pressure; range 0-100
        self.uo = UO(fast_period=7 * 60, mid_period=14 * 60, slow_period=28 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.uo.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.uo[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('uo', self.uo[-1])

        last_order = self.last_order()

        # UO below 30 → oversold, long
        if self.uo[-1] < 30:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # UO above 70 → overbought, exit
        elif self.uo[-1] > 70:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
