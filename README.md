# ICT Trading Bot

Python ICT / Smart Money Concepts trading bot with a Streamlit dashboard, Kraken/CCXT data fetching, candle-by-candle backtesting, paper trading, guarded live trading, SQLite persistence, and Plotly chart analysis.

Live trading is risky. This project defaults to paper mode and blocks real orders unless `LIVE_TRADING_ENABLED=true` is set in `.env`.

The strategy engine has been rebuilt around the supplied ICT PDFs. See `ICT_RULEBOOK.md` for the detailed concept-to-code mapping.

## Features

- Kraken OHLCV fetching through CCXT.
- Local CSV candle cache to avoid repeated API calls.
- Deterministic demo data fallback when CCXT/network access is unavailable.
- Data cleaning, duplicate removal, UTC indexing, and missing candle filling.
- ICT concepts:
  - Confirmed 3-bar swings and HH/HL/LH/LL visual pivots.
  - BOS, CHOCH, and displacement-backed MSS.
  - Buy-side and sell-side liquidity sweeps with one-candle validity confirmation.
  - Equal highs and equal lows.
  - BISI/SIBI fair value gaps with consequent encroachment.
  - Inverse fair value gaps.
  - Bullish and bearish order blocks with mean threshold and quality score.
  - Breaker blocks and mitigation blocks.
  - Balanced price ranges.
  - NDOG/NWOG gap high, low, 25%, 50%, and 75% levels.
  - Active dealing range, internal/external liquidity, premium and discount.
  - OTE retracement window.
  - New York midnight open and Power of Three phase.
  - Exact New York time windows: Asia 06:00 PM, London Open 03:00 AM, NY Open 08:00 AM.
  - London Kill Zone 03:00-05:00 AM and NY Kill Zone 08:00-11:00 AM.
  - 08:30 news-volatility block and 09:30 real-move confirmation context.
  - 1H/4H liquidity-based daily bias.
- Trade setup logic:
  - Higher timeframe daily bias.
  - Liquidity sweep.
  - MSS or CHOCH-as-MSS.
  - FVG, IFVG, breaker, or order-block retest.
  - Confirmation candle.
  - Stop loss beyond sweep/swing.
  - Target at next liquidity or Fibonacci extension with minimum RR.
- Backtesting:
  - Next-candle entries.
  - Stop/target candle simulation.
  - Conservative same-candle stop-first execution.
  - Risk-based position sizing.
  - Fees and slippage.
  - Daily loss limit.
  - Max trades per day.
  - Stop-after-losses rule.
  - Optional breakeven after 1R.
  - Sharpe ratio and expectancy metrics.
  - Strategy optimization grid search.
- Dashboard pages:
  - Overview.
  - Backtest.
  - Chart Analysis.
  - Live / Paper Trading.
  - Settings.

## Project Structure

```text
ict_trading_bot/
|-- app.py
|-- requirements.txt
|-- .env.example
|-- README.md
|-- config/
|   `-- settings.py
|-- data/
|   |-- data_fetcher.py
|   |-- data_storage.py
|   `-- data_cleaner.py
|-- strategy/
|   |-- ict_engine.py
|   |-- daily_bias.py
|   |-- displacement.py
|   |-- market_structure.py
|   |-- liquidity.py
|   |-- fair_value_gap.py
|   |-- gaps.py
|   |-- multi_timeframe.py
|   |-- order_blocks.py
|   |-- sessions.py
|   `-- signals.py
|-- backtesting/
|   |-- backtester.py
|   |-- optimizer.py
|   |-- performance.py
|   `-- trade_simulator.py
|-- execution/
|   |-- paper_trader.py
|   |-- live_trader.py
|   `-- risk_manager.py
|-- dashboard/
|   |-- overview.py
|   |-- backtest_page.py
|   |-- chart_page.py
|   |-- live_page.py
|   `-- settings_page.py
|-- database/
|   |-- db.py
|   `-- models.py
`-- utils/
    |-- logger.py
    `-- helpers.py
```

## Setup

```bash
cd ict_trading_bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

On macOS/Linux:

```bash
cd ict_trading_bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## Environment

The bot uses public Kraken data without API keys. Private balance checks and live orders require keys:

```env
EXCHANGE_ID=kraken
KRAKEN_API_KEY=your_key
KRAKEN_API_SECRET=your_secret
LIVE_TRADING_ENABLED=false
```

Keep `LIVE_TRADING_ENABLED=false` until you have reviewed the code, tested with paper mode, and understand the risk.

## Run A Backtest

1. Start the dashboard.
2. Open `Backtest`.
3. Select `BTC/USD`, `15m`, a start date, an end date, risk, fee, slippage, and RR.
4. Click `Run Backtest`.
5. Review the equity curve, profit chart, monthly returns, best/worst trades, and trade log.

If Kraken or CCXT is unavailable, the data fetcher uses deterministic demo candles so the dashboard still runs.

## Example Backtest Result

An example smoke-test run using the built-in demo data fallback:

```text
Pair: BTC/USD
Timeframe: 15m
Initial balance: $10,000
Risk per trade: 1.00%
RR target: 3.0
Fees: 0.26%
Slippage: 0.05%
Candle count: 900
Signals: 1
Completed trades: 1
Net profit: $157.83
Final balance: $10,157.83

Additional metrics shown by the dashboard:
- Net profit
- Win rate
- Profit factor
- Max drawdown
- Sharpe ratio
- Average win/loss
- Total trades
- Long vs short performance
- Monthly performance
```

The exact result depends on date range and whether live Kraken data or demo fallback data is used.

## Notes On Lookahead Bias

The signal generator uses shifted rolling structure levels and only forms entries after prior events have already occurred. The simulator enters on the next candle after a signal candle closes. Visual pivot labels on the chart use centered pivots for readability and are not used by the signal generator.

## Upgrade Paths

- Add PostgreSQL by replacing `database/db.py`.
- Add FastAPI for long-running bot processes and webhook execution.
- Add multi-strategy routing by creating a strategy interface and registry.
- Add optimization by sweeping risk, RR, session filters, and structure windows.
- Add ML/AI prediction as a separate confirmation module instead of mixing it into ICT rules.
- Add exchange-specific order precision and minimum order validation before enabling live trading.
