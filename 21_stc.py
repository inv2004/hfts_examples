# STC Overbought/Oversold (Schaff Trend Cycle)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import STC

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # STC combines MACD with Stochastic for faster cycle detection, range 0-100
        self.stc = STC(
            fast_macd_period=23 * 60,
            slow_macd_period=50 * 60,
            stoch_period=10 * 60,
            stoch_smoothing_period=3 * 60,
        )

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.stc.add_input_value(mid)

        if self.stc[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('stc', self.stc[-1])

        last_order = self.last_order()

        # STC emerging from oversold (<25) → long
        if self.stc[-1] < 25:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # STC in overbought (>75) → exit long
        elif self.stc[-1] > 75:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
