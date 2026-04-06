# StdDev Volatility Breakout
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import StdDev, EMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        self.period = 20 * 60
        self.std_dev = StdDev(self.period)
        self.ema = EMA(self.period)
        # Threshold: enter only when volatility is low (tight market)
        self.LOW_VOL_MULT = 0.5

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.std_dev.add_input_value(mid)
        self.ema.add_input_value(mid)

        if self.std_dev[-1] is None or self.ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('std_dev', self.std_dev[-1])
            self.report_value('ema', self.ema[-1])

        last_order = self.last_order()

        upper_band = self.ema[-1] + self.LOW_VOL_MULT * self.std_dev[-1]
        lower_band = self.ema[-1] - self.LOW_VOL_MULT * self.std_dev[-1]

        # Price breaking above upper band → momentum long
        if mid > upper_band:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Price below EMA → exit
        elif mid < self.ema[-1]:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
