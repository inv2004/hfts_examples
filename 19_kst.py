# KST Signal Cross (Know Sure Thing)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import KST

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # KST smooths four ROCs with increasing lookback to capture trend momentum
        self.kst = KST(
            roc1_period=10 * 60, roc1_ma_period=10 * 60,
            roc2_period=13 * 60, roc2_ma_period=13 * 60,
            roc3_period=14 * 60, roc3_ma_period=14 * 60,
            roc4_period=15 * 60, roc4_ma_period=9 * 60,
            signal_period=9 * 60,
        )

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.kst.add_input_value(mid)

        v = self.kst[-1]
        if v is None or v.kst is None or v.signal is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('kst', v.kst)
            self.report_value('signal', v.signal)

        last_order = self.last_order()

        # KST crossed above signal → bullish
        if v.kst > v.signal:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
