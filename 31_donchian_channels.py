# Donchian Channel Breakout (talipp)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import DonchianChannels
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Donchian: rolling max high / min low over N periods
        self.dc = DonchianChannels(20 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.dc.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.dc[-1]
        if v is None or v.lb is None or v.ub is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('dc_upper', v.ub)
            self.report_value('dc_lower', v.lb)

        last_order = self.last_order()

        # Price breaking above channel high → momentum long
        if tick.ask > v.ub:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Price breaking below channel low → exit long
        elif tick.bid < v.lb:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
