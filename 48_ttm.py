# TTM Squeeze Momentum
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import TTM
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # TTM Squeeze: squeeze=True → BB inside KC (low volatility coiling)
        # histogram > 0 and rising → bullish breakout of squeeze
        self.ttm = TTM(20 * 60)
        self._prev_hist = None

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.ttm.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.ttm[-1]
        if v is None or v.histogram is None or v.squeeze is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('ttm_hist', v.histogram)
            self.report_value('ttm_squeeze', 1.0 if v.squeeze else 0.0)

        last_order = self.last_order()
        prev_hist = self._prev_hist
        self._prev_hist = v.histogram

        if prev_hist is None:
            return

        # Squeeze just fired (was on, now off) with histogram rising positive → long
        if not v.squeeze and v.histogram > 0 and v.histogram > prev_hist:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Histogram turns negative → exit
        elif v.histogram < 0:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
