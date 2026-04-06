# VTX Cross (Vortex Indicator)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import VTX
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # VTX: +VI/-VI cross indicates trend direction; values above 1.0 signal trend
        self.vtx = VTX(14 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.vtx.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.vtx[-1]
        if v is None or v.plus_vtx is None or v.minus_vtx is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('plus_vtx', v.plus_vtx)
            self.report_value('minus_vtx', v.minus_vtx)

        last_order = self.last_order()

        # +VI crossed above -VI → upward vortex
        if v.plus_vtx > v.minus_vtx:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif last_order is not None and last_order.side == 'buy':
            self.sell_limit(tick.bid + 0.01, None, post_only=True)
