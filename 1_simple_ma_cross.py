# Simple MA cross
# crypto/BTCUSD
# 2026-03-31

import hfts
from talipp.indicators import EMA, SMA

class Calc(hfts.Base):
    def __init__(self):
        super().__init__()
        # Short EMA reacts faster to recent price changes
        self.ema_short = EMA(8*60)
        # Long EMA captures the broader trend
        self.ema_long = EMA(55*60)

    def on_tick(self, tick):
        # Don't send new orders while one is still pending/open
        if self.has_active_orders():
            return

        # Feed bid into short EMA, ask into long EMA
        self.ema_short.add_input_value(tick.bid)
        self.ema_long.add_input_value(tick.ask)

        # Wait until both EMAs have enough data to produce a value
        if self.ema_short[-1] is None or self.ema_long[-1] is None:
            return

        # Report EMA values every 20 ticks to stay within log line limit
        if tick.sequence % 10 == 0:
            self.report_value('ema_short', self.ema_short[-1])
            self.report_value('ema_long', self.ema_long[-1])

        last_order = self.last_order()

        if self.ema_short[-1] > self.ema_long[-1]:
            # Short EMA crossed above long EMA — bullish signal, go long
            if last_order is None or last_order.side == 'sell':
                # Place a limit buy just below ask to get maker fee
                self.buy_limit(tick.ask - 0.01, None, post_only = False)
        elif last_order is not None and last_order.side == 'buy':
            # Short EMA crossed below long EMA — exit long position
            # Place a limit sell just above bid, post-only for maker fee
            self.sell_limit(tick.bid + 0.01, None, post_only = True)
