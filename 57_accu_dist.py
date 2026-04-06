# AccuDist Trend (Accumulation/Distribution)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import AccuDist, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # AccuDist: cumulative money flow multiplier * volume; rising = accumulation
        self.ad = AccuDist()
        self.ad_ema = EMA(20 * 60)
        self.price_ema = EMA(20 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.ad.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.price_ema.add_input_value(mid)

        if self.ad[-1] is None:
            return

        self.ad_ema.add_input_value(self.ad[-1])

        if self.ad_ema[-1] is None or self.price_ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('ad_ema', self.ad_ema[-1])

        last_order = self.last_order()

        # AccuDist trending up (above EMA) + price above EMA → accumulation phase
        if self.ad[-1] > self.ad_ema[-1] and mid > self.price_ema[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
