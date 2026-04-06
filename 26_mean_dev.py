# MeanDev Band Breakout (Mean Deviation)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import MeanDev, SMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        self.period = 20 * 60
        # MeanDev: average absolute deviation from the mean (like StdDev but uses |x-mean|)
        self.mean_dev = MeanDev(self.period)
        self.sma = SMA(self.period)
        self.MULT = 2.0

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.mean_dev.add_input_value(mid)
        self.sma.add_input_value(mid)

        if self.mean_dev[-1] is None or self.sma[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('mean_dev', self.mean_dev[-1])
            self.report_value('sma', self.sma[-1])

        last_order = self.last_order()
        upper = self.sma[-1] + self.MULT * self.mean_dev[-1]
        lower = self.sma[-1] - self.MULT * self.mean_dev[-1]

        # Price below lower band → mean reversion long
        if mid < lower:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Price recovered above SMA → exit
        elif mid > self.sma[-1]:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
