# Parabolic SAR Trend Follow
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ParabolicSAR
from talipp.indicators.ParabolicSAR import SARTrend
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Parabolic SAR: dots below price = uptrend, dots above = downtrend
        self.sar = ParabolicSAR(
            init_accel_factor=0.02,
            accel_factor_inc=0.02,
            max_accel_factor=0.2,
        )

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.sar.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.sar[-1]
        if v is None or v.value is None or v.trend is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('sar', v.value)

        last_order = self.last_order()

        if v.trend == SARTrend.UP:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
