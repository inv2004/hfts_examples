# VWAP Reversion
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import EMA

class Calc(hfts.Base):
    """
    Rolling VWAP: mean-revert toward volume-weighted average price.
    - Uses bid_size + ask_size as a proxy for volume at each tick.
    - Goes long when price is sufficiently below VWAP, sells when it recovers.
    """

    def __init__(self):
        super().__init__()
        self.window = 600       # rolling window length (ticks)
        self.threshold = 0.002  # 0.2% deviation to trigger

        self._prices  = []
        self._volumes = []

    def _rolling_vwap(self):
        prices  = self._prices[-self.window:]
        volumes = self._volumes[-self.window:]
        total_vol = sum(volumes)
        if total_vol == 0:
            return None
        return sum(p * v for p, v in zip(prices, volumes)) / total_vol

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size

        self._prices.append(mid)
        self._volumes.append(vol)

        if len(self._prices) < self.window:
            return

        vwap = self._rolling_vwap()
        if vwap is None:
            return

        deviation = (mid - vwap) / vwap
        last_order = self.last_order()

        # Price well below VWAP — mean revert up, go long
        if deviation < -self.threshold:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)

        # Price recovered above VWAP — close long
        elif deviation > 0.0:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
