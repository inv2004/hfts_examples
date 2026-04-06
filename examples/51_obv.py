# OBV Momentum (On-Balance Volume)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import OBV, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # OBV: cumulative volume, adds on up-days, subtracts on down-days
        self.obv = OBV()
        # Smooth OBV with EMA to detect its trend
        self.obv_ema = EMA(20 * 60)
        self.price_ema = EMA(20 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.obv.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.price_ema.add_input_value(mid)

        if self.obv[-1] is None:
            return

        self.obv_ema.add_input_value(self.obv[-1])

        if self.obv_ema[-1] is None or self.price_ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('obv_ema', self.obv_ema[-1])

        last_order = self.last_order()

        # OBV trending up (above its own EMA) + price above price EMA → confirmed bull
        if self.obv[-1] > self.obv_ema[-1] and mid > self.price_ema[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
