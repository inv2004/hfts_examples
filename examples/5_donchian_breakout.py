# Donchian Breakout
# crypto/BTCUSD
# 2026-03-31

import hfts

class Calc(hfts.Base):
    """
    Donchian channel breakout:
    - Track rolling high/low over N ticks.
    - Buy when price breaks above the channel high.
    - Arm a stop-loss at the channel low to exit if the breakout fails.
    """

    def __init__(self):
        super().__init__()
        self.window = 720   # ~12 minutes at 1 tick/sec
        self._highs = []
        self._lows  = []

    def on_tick(self, tick):
        if self.has_active_orders() or self.has_stop_orders():
            return

        self._highs.append(tick.ask)
        self._lows.append(tick.bid)

        if len(self._highs) < self.window:
            return

        chan_high = max(self._highs[-self.window:-1])
        chan_low  = min(self._lows[-self.window:-1])

        last_order = self.last_order()

        # Breakout above channel → momentum long, stop at channel low
        if tick.ask > chan_high:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
                self.sell_stop_loss(chan_low)
