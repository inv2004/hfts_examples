# SFX Trend (Stochastic Full Cross / ATR vs StdDev)
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import SFX, EMA
from talipp.ohlcv import OHLCV

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # SFX: when ATR > smoothed StdDev, the market is breaking out
        self.sfx = SFX(atr_period=14 * 60, std_dev_period=14 * 60, std_dev_smoothing_period=3 * 60)
        self.ema = EMA(20 * 60)

    def on_tick(self, tick):
        if self.has_active_orders():
            return

        mid = (tick.bid + tick.ask) / 2.0
        vol = tick.bid_size + tick.ask_size
        self.sfx.add_input_value(OHLCV(mid, tick.ask, tick.bid, mid, vol))
        self.ema.add_input_value(mid)

        v = self.sfx[-1]
        if v is None or v.atr is None or v.ma_std_dev is None or self.ema[-1] is None:
            return

        if tick.sequence % 10 == 0:
            self.report_value('sfx_atr', v.atr)
            self.report_value('sfx_ma_std', v.ma_std_dev)

        last_order = self.last_order()

        # ATR > smoothed StdDev → breakout detected; direction via EMA
        if v.atr > v.ma_std_dev and mid > self.ema[-1]:
            if last_order is None or last_order.side == 'sell':
                self.buy_limit(tick.ask - 0.01, None, post_only=False)
        elif mid < self.ema[-1]:
            if last_order is not None and last_order.side == 'buy':
                self.sell_limit(tick.bid + 0.01, None, post_only=True)
