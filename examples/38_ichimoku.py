# Ichimoku Cloud Trend
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import Ichimoku
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Ichimoku: price above cloud (Senkou A > B) = strong uptrend
        # Scaled to tick timeframe (standard: 9/26/52/26/26 periods)
        self.ichi = Ichimoku(
            kijun_period=26 * 60,
            tenkan_period=9 * 60,
            chikou_lag_period=26 * 60,
            senkou_slow_period=52 * 60,
            senkou_lookup_period=26 * 60,
        )

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.ichi.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.ichi[-1]
        if v is None or v.conversion_line is None or v.base_line is None:
            return
        if v.cloud_leading_fast_line is None or v.cloud_leading_slow_line is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('tenkan', v.conversion_line)
            self.report_value('kijun', v.base_line)

        last_order = self.last_order()
        cloud_top = max(v.cloud_leading_fast_line, v.cloud_leading_slow_line)
        cloud_bot = min(v.cloud_leading_fast_line, v.cloud_leading_slow_line)

        # Tenkan above Kijun, price above cloud → strong uptrend
        if v.conversion_line > v.base_line and mid > cloud_top:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Price dropped below cloud → exit
        elif mid < cloud_bot:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
