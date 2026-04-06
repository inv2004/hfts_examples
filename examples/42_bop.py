# BOP Zero-Line Cross (Balance of Power)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import BOP, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # BOP = (close - open) / (high - low), smoothed; +1 = full bull, -1 = full bear
        self.bop = BOP()
        self.ema_bop = EMA(14 * 60)   # smooth the raw BOP
        self._prev_mid = None

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size

        open_price = self._prev_mid if self._prev_mid is not None else mid
        self._prev_mid = mid

        self.bop.add_input_value(OHLCV(open_price, tick.ask, tick.bid, mid, vol))

        if self.bop[-1] is None:
            return

        self.ema_bop.add_input_value(self.bop[-1])

        if self.ema_bop[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('bop_smooth', self.ema_bop[-1])

        last_order = self.last_order()

        # Smoothed BOP above zero → buyers in control
        if self.ema_bop[-1] > 0:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
