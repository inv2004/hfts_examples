# RSI Momentum
# fx/USDCHF
# 2026-03-31

import hfts
from talipp.indicators import RSI, EMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        self.rsi = RSI(14 * 60)     # 14-period RSI, ~1 tick/sec
        self.trend = EMA(2 * 240)   # trend filter

        self.OVERSOLD   = 70.0
        self.OVERBOUGHT = 30.0
        self.STOP_PCT   = 0.005     # 0.5% stop-loss below entry

    def on_tick(self, tick):
        if self.has_active_orders() or self.has_stop_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.rsi.add_input_value(mid)
        self.trend.add_input_value(mid)

        if self.rsi[-1] is None or self.trend[-1] is None:
            return

        rsi_val = self.rsi[-1]
        trend_val = self.trend[-1]

        if tick.sequence % 10 == 0:
            self.report_value('rsi_val', rsi_val)
            self.report_value('trend_val', trend_val)

        last_order = self.last_order()

        # RSI oversold + price above trend → buy, protect with stop-loss
        if rsi_val < self.OVERSOLD and mid > trend_val:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.0001, None, post_only=False)
                self.sell_stop_loss(mid * (1.0 - self.STOP_PCT))

        # RSI overbought → take profit with limit sell
        elif rsi_val > self.OVERBOUGHT:
            if last_order is not None and last_order.side == 'buy':
                self.cancel_all_stops()
                self.sell_limit(tick.bid + 0.0001, None, post_only=True)
