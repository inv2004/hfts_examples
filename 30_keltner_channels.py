# Keltner Channels Mean Reversion
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import KeltnerChannels
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Keltner: EMA ± multiplier*ATR; tighter than BB, good for mean reversion
        self.kc = KeltnerChannels(ma_period=20 * 60, atr_period=10 * 60, atr_mult_up=2.0, atr_mult_down=2.0)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.kc.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))

        v = self.kc[-1]
        if v is None or v.lb is None or v.ub is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('kc_upper', v.ub)
            self.report_value('kc_lower', v.lb)

        last_order = self.last_order()

        # Price below lower band → mean reversion long
        if mid < v.lb:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # Price recovered above center → exit
        elif mid > v.cb:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
