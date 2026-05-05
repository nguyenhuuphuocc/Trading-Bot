# ICT Rulebook Implemented In This Bot

This document converts the supplied ICT PDFs into explicit bot logic. It is an engineering translation, not financial advice.

## PDF Concepts Mapped To Code

### Liquidity

Implemented in `strategy/liquidity.py`.

- Buy-side liquidity is tracked above prior confirmed swing highs and rolling highs.
- Sell-side liquidity is tracked below prior confirmed swing lows and rolling lows.
- Equal highs and equal lows are marked with a configurable tolerance.
- Inducement is approximated as near-liquidity inside the active range before a larger sweep.
- A valid single-candle sweep is confirmed one candle later:
  - Bullish context: one candle runs sell-side liquidity, and the next candle does not continue lower and closes back upward.
  - Bearish context: one candle runs buy-side liquidity, and the next candle does not continue higher and closes back downward.

### Daily Bias And Multi-Timeframe Context

Implemented in `strategy/daily_bias.py` and `strategy/multi_timeframe.py`.

- The 1H or 4H chart is annotated with the same liquidity and structure engine.
- Bias is scored from previous HTF highs/lows, liquidity sweeps, BOS, CHOCH, MSS, and dealing-range position.
- Bullish bias means the model only looks for longs in discount.
- Bearish bias means the model only looks for shorts in premium.
- Execution candles receive HTF context with `merge_asof`, so only already-closed HTF candles can influence lower-timeframe decisions.

### Three-Bar Swings

Implemented in `strategy/market_structure.py`.

- Swing high: the middle candle has a higher high than the candle to its left and right.
- Swing low: the middle candle has a lower low than the candle to its left and right.
- The bot stamps the swing on the confirmation candle, one candle after the middle candle, to avoid lookahead.

### Market Structure, BOS, CHOCH, MSS

Implemented in `strategy/market_structure.py` and refined in `strategy/ict_engine.py`.

- BOS is a close beyond the prior confirmed swing high or low.
- CHOCH is an opposite-side structure break after the previous trend direction.
- MSS is a CHOCH with same-direction displacement.
- Structure labels are preserved for charting and signal evidence.

### Displacement

Implemented in `strategy/displacement.py`.

- A candle is treated as displacement when body size expands relative to ATR or recent average body size.
- The candle also needs an efficient body-to-range ratio, meaning the move is not mostly wick.
- Bullish and bearish displacement are separated.

### Fair Value Gaps

Implemented in `strategy/fair_value_gap.py`.

- BISI: bullish fair value gap where the current low is above the high two candles earlier.
- SIBI: bearish fair value gap where the current high is below the low two candles earlier.
- Consequent encroachment is the midpoint of the FVG.
- The bot tracks whether price later touches the FVG or its consequent encroachment.

### Inverse Fair Value Gaps

Implemented in `strategy/fair_value_gap.py`.

- A failed BISI that closes below its low becomes a bearish IFVG.
- A failed SIBI that closes above its high becomes a bullish IFVG.
- IFVGs are valid PD arrays for retracement entries.

### Balanced Price Range

Implemented in `strategy/fair_value_gap.py`.

- A BPR is detected when opposing FVGs appear close together and overlap.
- The overlap becomes a tracked PD array that can be used as a retest zone.

### Order Blocks

Implemented in `strategy/order_blocks.py`.

- Bullish order block: a down-close candle, preferably one that ran sell-side liquidity, before a bullish structure shift.
- Bearish order block: an up-close candle, preferably one that ran buy-side liquidity, before a bearish structure shift.
- The mean threshold is tracked as the 50% level of the block.
- OB quality increases when it forms after a sweep, around displacement/FVG, and in the correct premium/discount area.

### Breaker Blocks

Implemented in `strategy/order_blocks.py`.

- A bullish order block that fails by closing below its low becomes a bearish breaker.
- A bearish order block that fails by closing above its high becomes a bullish breaker.
- Breakers are available as PD arrays for retests.

### Mitigation Blocks

Implemented in `strategy/order_blocks.py`.

- A mitigation block is approximated from the last opposite-close candle before a BOS that is not already classified as a breaker.
- It is tracked separately from order blocks so it can be charted and scored.

### Dealing Range, Premium, Discount

Implemented in `strategy/market_structure.py`.

- The active dealing range is based on the latest confirmed swing high and swing low.
- The 50% midpoint is equilibrium.
- Longs are preferred in discount.
- Shorts are preferred in premium.
- Internal and external range liquidity are marked.

### Optimal Trade Entry

Implemented in `strategy/signals.py`.

- After a sweep and structure shift, the impulse leg is measured.
- The bot computes the 61.8% to 79% retracement window and the 70.5% midpoint.
- OTE overlap increases confidence and is included in signal evidence.

### Power Of Three

Implemented in `strategy/sessions.py`.

- New York midnight open is tracked per trading day.
- The bot labels accumulation, manipulation, distribution, and off-model phases.
- Longs receive context when price is below/near the midnight open during manipulation.
- Shorts receive context when price is above/near the midnight open during manipulation.

### NDOG And NWOG

Implemented in `strategy/gaps.py`.

- NDOG compares the new New York trading-day open to the prior NY day close.
- NWOG compares the new week open to the prior week close.
- For each active gap, the bot marks gap high, gap low, 25%, 50%, and 75% levels.
- Gap touch, consequent-encroachment touch, and rejection are tracked as liquidity-magnet and inefficiency confluence.

### Time And Killzones

Implemented in `strategy/sessions.py`.

- Times are interpreted in New York time.
- Asian session begins at 06:00 PM.
- London Open is 03:00 AM.
- New York Open is 08:00 AM.
- London Kill Zone is 03:00-05:00 AM.
- New York Kill Zone is 08:00-11:00 AM.
- 08:30 AM is marked as a news-volatility window and blocked for new entries.
- 09:30 AM is marked as the real-move confirmation window and adds confluence.
- The signal generator can require killzones.

## Signal Model

Implemented in `strategy/signals.py`.

### Long Setup

1. Higher-timeframe bias is bullish.
2. A valid single-candle sell-side liquidity sweep is confirmed.
3. Price forms bullish MSS, CHOCH-as-MSS, or displacement-backed BOS after the sweep.
4. Price retraces to a bullish PD array:
   - Bullish FVG/BISI.
   - Bullish IFVG.
   - Bullish order block.
   - Bullish breaker.
5. Price is in discount of the dealing range.
6. Confirmation candle closes bullish.
7. Stop is placed below the sweep or PD array with buffer.
8. Target is the next liquidity level when it satisfies minimum RR, otherwise a Fibonacci -2 or -2.5 style extension.

### Short Setup

1. Higher-timeframe bias is bearish.
2. A valid single-candle buy-side liquidity sweep is confirmed.
3. Price forms bearish MSS, CHOCH-as-MSS, or displacement-backed BOS after the sweep.
4. Price retraces to a bearish PD array:
   - Bearish FVG/SIBI.
   - Bearish IFVG.
   - Bearish order block.
   - Bearish breaker.
5. Price is in premium of the dealing range.
6. Confirmation candle closes bearish.
7. Stop is placed above the sweep or PD array with buffer.
8. Target is the next liquidity level when it satisfies minimum RR, otherwise a Fibonacci -2 or -2.5 style extension.

## Backtest Assumptions

Implemented in `backtesting/trade_simulator.py`.

- Signals are built only from closed candle data.
- The simulator enters on the next candle after the signal.
- Slippage is applied to entry and exit.
- Fees are applied to both sides.
- If stop and target are both inside the same candle, stop is assumed first.
- Position size is based on account balance, configured risk, and stop distance.
- Daily loss, max trades, and loss-streak controls are enforced.

## Optimization

Implemented in `backtesting/optimizer.py`.

- Grid search supports risk per trade, RR target, volatility threshold, killzone requirement, and NDOG/NWOG confluence requirement.
- Results are ranked by net profit, win rate, profit factor, Sharpe ratio, drawdown, and minimum trade count.
