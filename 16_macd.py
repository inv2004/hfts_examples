# MACD Signal Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import MACD

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Classic MACD: 12/26/9 scaled to tick timeframe
        self.macd = MACD(12 * 60, 26 * 60, 9 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.macd.add_input_value(mid)

        v = self.macd[-1]
        if v is None or v.macd is None or v.signal is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('macd', v.macd)
            self.report_value('signal', v.signal)
            self.report_value('histogram', v.histogram)

        last_order = self.last_order()

        # MACD crossed above signal → bullish momentum
        if v.macd > v.signal:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # MACD crossed below signal → bearish momentum
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
