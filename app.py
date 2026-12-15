import pandas as pd
import streamlit as st

from axion.data import fetch_data
from axion.strategies import buy_hold, sma_crossover, bollinger_mean_reversion
from axion.engine import run_backtest, calculate_metrics

st.set_page_config(page_title="Axion Backtester", layout="wide")
st.title("Axion — Quantitative Becktesting Engine")
st.caption("Compare Trend-Following vs. Volatility-Filtered Mean-Reversion across NSE & Crypto.")

st.sidebar.header("Backtest Settings")
ticker = st.sidebar.selectbox(
    "Select Asset",
    ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "BTC-USD", "ETH-USD"],
)

fast_window = st.sidebar.slider("SMA Fast Window", min_value=5, max_value=50, value=20)
slow_window = st.sidebar.slider("SMA Slow Window", min_value=20, max_value=200, value=50)
fee_rate = st.sidebar.number_input("Fee Rate per Trade", value=0.001, step=0.0005, format="%.4f")

if fast_window >= slow_window:
    st.error("SMA Fast Window must be smaller than SMA Slow Window.")
    st.stop()

@st.cache_data
def load_data(ticker: str, start: str, end: str) -> pd.DataFrame:
    return fetch_data(ticker, start=start, end=end)

trading_days = 365 if ticker.endswith("-USD") else 252
df = load_data(ticker, "2020-01-01", "2025-12-31")

strategies = {
    "Buy & Hold": buy_hold(df),
    f"SMA Crossover ({fast_window}/{slow_window})": sma_crossover(df, fast_window, slow_window),
    "Bollinger Mean-Rev": bollinger_mean_reversion(df),
}

results = []
equity_curves = {}
drawdowns = {}

for name, strat_df in strategies.items():
    bt = run_backtest(strat_df, fee_rate=fee_rate)
    metrics = calculate_metrics(bt, trading_days=trading_days)
    results.append({"Strategy": name, **metrics})

    equity_curves[name] = bt["equity"]
    rolling_peak = bt["equity"].cummax()
    drawdowns[name] = ((bt["equity"] - rolling_peak) / rolling_peak) * 100

st.subheader(f"Performance Summary — {ticker}")
summary_df = pd.DataFrame(results)

best_sharpe = summary_df.loc[summary_df["sharpe_ratio"].idxmax()]
best_cagr = summary_df.loc[summary_df["cagr_pct"].idxmax()]
safest = summary_df.loc[summary_df["max_drawdown_pct"].idxmax()]  # closest to 0%

col1, col2, col3 = st.columns(3)
col1.metric("Highest Sharpe", f"{best_sharpe['sharpe_ratio']}", best_sharpe["Strategy"])
col2.metric("Highest CAGR", f"{best_cagr['cagr_pct']}%", best_cagr["Strategy"])
col3.metric("Lowest Drawdown", f"{safest['max_drawdown_pct']}%", safest["Strategy"])
st.dataframe(summary_df, hide_index=True)

#Interactive Charts
st.subheader("Equity Curves (Portfolio Value)")
st.line_chart(pd.DataFrame(equity_curves))

st.subheader("Drawdowns (%)")
st.line_chart(pd.DataFrame(drawdowns))