# KVO Signal Cross (Klinger Volume Oscillator)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import KVO
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # KVO: fast EMA - slow EMA of volume force; signal line cross = entry
        self.kvo = KVO(fast_period=34 * 60, slow_period=55 * 60)
        # KVO signal line
        from talipp.indicators import EMA
        self.signal = EMA(13 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.kvo.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.kvo[-1] is None:
            return

        self.signal.add_input_value(self.kvo[-1])

        if self.signal[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('kvo', self.kvo[-1])
            self.report_value('kvo_signal', self.signal[-1])

        last_order = self.last_order()

        # KVO crossed above signal → bullish volume momentum
        if self.kvo[-1] > self.signal[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
