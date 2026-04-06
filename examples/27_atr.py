# ATR Trailing Stop (Average True Range)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import ATR, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        self.atr = ATR(14 * 60)
        self.ema = EMA(20 * 60)
        self.ATR_MULT = 2.0

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.atr.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.ema.add_input_value(mid)

        if self.atr[-1] is None or self.ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('atr', self.atr[-1])
            self.report_value('ema', self.ema[-1])

        last_order = self.last_order()
        stop_dist = self.ATR_MULT * self.atr[-1]

        if last_order is not None and last_order.side == 'buy':
            # Trailing stop: re-arm on every tick to follow price up
            self.cancel_all_stops()
            self.sell_stop_loss(mid - stop_dist)
        elif last_order is None or last_order.side == 'sell':
            # Price above EMA by more than 1 ATR → trend is strong, go long
            if mid > self.ema[-1] + stop_dist:
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
