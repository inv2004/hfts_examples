# Chaikin Oscillator Zero-Line Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ChaikinOsc
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # ChaikinOsc = fast EMA(AccuDist) - slow EMA(AccuDist); zero cross = buying/selling pressure shift
        self.chaikin = ChaikinOsc(fast_period=3 * 60, slow_period=10 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self._prev_mid = mid
        self.chaikin.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.chaikin[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('chaikin_osc', self.chaikin[-1])

        last_order = self.last_order()

        # Chaikin above zero → accumulation outpacing distribution
        if self.chaikin[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
