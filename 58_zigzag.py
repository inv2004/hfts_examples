# ZigZag Pivot Support/Resistance
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ZigZag
from talipp.indicators.ZigZag import PivotType
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # ZigZag identifies swing highs/lows; trade in direction of last pivot
        self.zz = ZigZag(sensitivity=0.005, min_trend_length=10)  # 0.5% swing, min 10 ticks between pivots
        self._last_pivot_type = None
        self._last_pivot_price = None

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.zz.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        # ZigZag output is updated in-place; read the last known pivot
        if len(self.zz.output_values) > 0:
            last = self.zz.output_values[-1]
            if last is not None and last.ohlcv is not None:
                self._last_pivot_type = last.type
                self._last_pivot_price = last.ohlcv.close

        if self._last_pivot_type is None or self._last_pivot_price is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('pivot_price', self._last_pivot_price)

        last_order = self.last_order()

        # Last pivot was a LOW → trend is now up
        if self._last_pivot_type == PivotType.LOW:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Last pivot was a HIGH → trend reversed down → exit long
        elif self._last_pivot_type == PivotType.HIGH:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
