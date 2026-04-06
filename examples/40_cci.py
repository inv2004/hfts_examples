# CCI Overbought/Oversold (Commodity Channel Index)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import CCI
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # CCI: +100 = overbought, -100 = oversold; zero cross = trend signal
        self.cci = CCI(20 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.cci.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        if self.cci[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('cci', self.cci[-1])

        last_order = self.last_order()

        # CCI crossing above -100 from oversold → long entry
        if self.cci[-1] > -100:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # CCI crossing above +100 → overbought, exit long
        elif self.cci[-1] > 100:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
