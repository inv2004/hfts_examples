# KAMA Cross (Kaufman Adaptive Moving Average)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import KAMA, EMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # KAMA adapts its speed: fast in trends, slow in noise
        self.kama = KAMA(10 * 60, fast_ema_constant_period=2, slow_ema_constant_period=30)
        # Slow EMA as reference trend
        self.ema_slow = EMA(55 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.kama.add_input_value(mid)
        self.ema_slow.add_input_value(mid)

        if self.kama[-1] is None or self.ema_slow[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('kama', self.kama[-1])
            self.report_value('ema_slow', self.ema_slow[-1])

        last_order = self.last_order()

        if self.kama[-1] > self.ema_slow[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
