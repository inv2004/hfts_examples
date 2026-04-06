# PivotsHL Support/Resistance Breakout
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import PivotsHL
from talipp.indicators.PivotsHL import PivotType
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # PivotsHL identifies local swing highs/lows over a lookback window
        self.pivots = PivotsHL(high_period=10 * 60, low_period=10 * 60)
        self._last_pivot_type = None

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.pivots.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        # Read the most recent confirmed pivot
        if len(self.pivots.output_values) > 0:
            last = self.pivots.output_values[-1]
            if last is not None:
                self._last_pivot_type = last.type

        if self._last_pivot_type is None:
            return

        last_order = self.last_order()

        # Last confirmed pivot was a swing LOW → price bouncing up → long
        if self._last_pivot_type == PivotType.LOW:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Last confirmed pivot was a swing HIGH → price topping → exit
        elif self._last_pivot_type == PivotType.HIGH:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
