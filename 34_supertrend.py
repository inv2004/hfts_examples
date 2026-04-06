# SuperTrend Trend Following
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import SuperTrend
from talipp.indicators.SuperTrend import Trend
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # SuperTrend flips between upper/lower ATR bands based on close direction
        self.st = SuperTrend(atr_period=10 * 60, mult=3.0)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.st.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.st[-1]
        if v is None or v.value is None or v.trend is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('supertrend', v.value)

        last_order = self.last_order()

        if v.trend == Trend.UP:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
