# Axion — Quantitative Backtesting Engine

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://axion-backtester.streamlit.app/)

**Axion** is a modular, vectorized Python backtesting engine built to test how different trading strategies perform across fundamentally different market regimes: **Indian NSE Large-Cap Equities** (252 trading days/year) vs. **24/7 Crypto Markets** (365 trading days/year).

👉 **Live Interactive Dashboard:** [axion-backtester.streamlit.app](https://axion-backtester.streamlit.app/)

---

## Key Research Findings (2020–2025)

Backtests include strict **1-bar execution lag (`.shift(1)`)** to prevent lookahead bias and a **0.1% transaction fee per trade**:

| Ticker | Strategy | Total Return | CAGR | Sharpe Ratio | Max Drawdown | Trades | Market Exposure |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **RELIANCE.NS** | Buy & Hold | 127.78% | 14.98% | 0.63 | -44.08% | 1 | 99.93% |
| **RELIANCE.NS** | SMA Crossover (20/50) | 38.95% | 5.74% | 0.41 | -43.04% | 39 | 51.62% |
| **RELIANCE.NS** | **Bollinger Mean-Rev** | **43.23%** | **6.28%** | **0.65** | **-13.30%** | 44 | **17.56%** |
| **BTC-USD** | Buy & Hold | 1126.90% | 51.84% | 1.00 | -76.63% | 1 | 99.95% |
| **BTC-USD** | **SMA Crossover (20/50)** | **624.56%** | **39.09%** | **0.99** | **-58.61%** | 48 | **53.40%** |
| **BTC-USD** | Bollinger Mean-Rev | 58.97% | 8.03% | 0.41 | -55.29% | 63 | 19.58% |

**Takeaway:** There is no universal "best" strategy. Volatility-filtered **Mean-Reversion** excels on range-bound large-cap equities (`RELIANCE.NS`), matching Buy & Hold's Sharpe Ratio while cutting max drawdown from `-44%` to `-13.3%`. Conversely, **Trend-Following (SMA Crossover)** dominates momentum-driven 24/7 crypto (`BTC-USD`).

---

## Core Engineering & Quant Design

* **Zero Lookahead Bias:** Signals generated on day $t$'s close are shifted forward via `.shift(1)` so trades execute on day $t+1$. *(Removing `.shift(1)` on `BTC-USD` artificially inflates SMA returns from `624%` to `848%`.)*
* **Transaction Cost Modeling:** Trade events are detected via position transitions (`.diff().abs()`) and charged configurable fees per trade.
* **Volatility Regime Filter:** The Bollinger Bands mean-reversion strategy filters out high-volatility crash regimes (`short_vol < long_vol * 1.2`) to avoid catching falling knives.
* **Market-Aware Annualization:** Automatically scales Sharpe Ratio and CAGR using `252` trading days for equities and `365` days for 24/7 crypto pairs.
* **Local Data Caching:** Downloads OHLCV data via `yfinance` with local CSV caching and Streamlit `@st.cache_data` for instant slider updates.

---

## Project Structure

```text
axion/
├── app.py                   # Interactive Streamlit web dashboard
├── pyproject.toml           # Package configuration (src/ layout)
├── requirements.txt         # Deployment dependencies
└── src/
    └── axion/
        ├── data.py          # Market data fetching & local CSV caching
        ├── strategies.py    # Buy & Hold, SMA Crossover, Volatility-Filtered Bollinger
        ├── engine.py        # Vectorized PnL simulation & risk metrics
        └── plotting.py      # Matplotlib equity curve & underwater drawdown charts