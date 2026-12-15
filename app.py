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

trading_days = 365 if ticker.endswith("-USD") else 252
df = fetch_data(ticker, start="2020-01-01", end="2025-12-31")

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
st.dataframe(summary_df, hide_index=True)

#Interactive Charts
st.subheader("Equity Curves (Portfolio Value)")
st.line_chart(pd.DataFrame(equity_curves))

st.subheader("Drawdowns (%)")
st.line_chart(pd.DataFrame(drawdowns))