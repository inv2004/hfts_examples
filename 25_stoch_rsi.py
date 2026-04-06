# StochRSI K/D Cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import StochRSI

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # StochRSI applies Stochastic to RSI values for sharper overbought/oversold signals
        self.stoch_rsi = StochRSI(
            rsi_period=14 * 60,
            stoch_period=14 * 60,
            k_smoothing_period=3 * 60,
            d_smoothing_period=3 * 60,
        )

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        self.stoch_rsi.add_input_value(mid)

        v = self.stoch_rsi[-1]
        if v is None or v.k is None or v.d is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('k', v.k)
            self.report_value('d', v.d)

        last_order = self.last_order()

        # K crossed above D in oversold territory → long
        if v.k > v.d and v.k < 20:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        # K crossed below D in overbought territory → exit
        elif v.k < v.d and v.k > 80:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
