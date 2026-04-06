# ADX DI Cross (Average Directional Index)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ADX
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # ADX measures trend strength; +DI/-DI cross indicates direction
        self.adx = ADX(di_period=14 * 60, adx_period=14 * 60)
        self.ADX_THRESHOLD = 25.0  # above 25 = trending market

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.adx.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.adx[-1]
        if v is None or v.adx is None or v.plus_di is None or v.minus_di is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('adx', v.adx)
            self.report_value('plus_di', v.plus_di)
            self.report_value('minus_di', v.minus_di)

        # Only trade in trending conditions
        if v.adx < self.ADX_THRESHOLD:
            return

        last_order = self.last_order()

        # +DI above -DI → bullish trend
        if v.plus_di > v.minus_di:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
