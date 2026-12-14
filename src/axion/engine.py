import pandas as pd
import numpy as np
from axion.data import fetch_data
from axion.strategies import sma_crossover, buy_hold, bollinger_mean_reversion

def run_backtest( df: pd.DataFrame, fee_rate: float = 0.001, initial_capital: float = 100_000.0) -> pd.DataFrame:
    if "signal" not in df.columns or "Close" not in df.columns:
        raise ValueError("DataFrame must contain 'Close' and 'signal' columns.")
    result = df.copy()
    result["position"] = result["signal"].shift(1).fillna(0)
    result["market_return"] = result["Close"].pct_change().fillna(0)
    result["trades"] = result["position"].diff().abs().fillna(0) # 1 on buy/sell days and 0 on hold days
    result["strategy_return"] = (result["position"] * result["market_return"] - result["trades"] * fee_rate)
    result["equity"] = initial_capital * (1 + result["strategy_return"]).cumprod()
    return result

def calculate_metrics(df: pd.DataFrame, trading_days: int = 252) -> dict:
    initial_equity = df["equity"].iloc[0]
    final_equity = df["equity"].iloc[-1]
    num_days = len(df)
    total_return = (final_equity / initial_equity) - 1
    cagr = (final_equity / initial_equity) ** (trading_days / num_days) - 1

    daily_returns = df["strategy_return"]
    std_return = daily_returns.std()

    if std_return == 0 or np.isnan(std_return):
        sharpe_ratio = 0.0
    else:
        sharpe_ratio = (daily_returns.mean() / std_return) * np.sqrt(trading_days)

    rolling_peak = df["equity"].cummax()
    drawdown = (df["equity"] - rolling_peak) / rolling_peak
    max_drawdown = drawdown.min()
    exposure_pct = df["position"].mean() * 100

    return {
        "total_return_pct": round(total_return * 100, 2),
        "cagr_pct": round(cagr * 100, 2),
        "sharpe_ratio": round(sharpe_ratio, 2),
        "max_drawdown_pct": round(max_drawdown * 100, 2),
        "total_trades": int(df["trades"].sum()),
        "exposure_pct": round(exposure_pct, 2)
    }

if __name__ == "__main__":
    markets = {
        "RELIANCE.NS": 252,
        "BTC-USD": 365,
    }

    results = []

    for ticker, trading_days in markets.items():
        df = fetch_data(ticker, start="2020-01-01", end="2025-12-31")

        strategies = {
            "Buy & Hold": buy_hold(df),
            "SMA Crossover (20/50)": sma_crossover(df, 20, 50),
            "Bollinger Mean-Rev": bollinger_mean_reversion(df),
        }

        for strat_name, strat_df in strategies.items():
            bt = run_backtest(strat_df)
            metrics = calculate_metrics(bt, trading_days=trading_days)
            results.append({
                "Ticker": ticker,
                "Strategy": strat_name,
                **metrics,
            })

    summary_df = pd.DataFrame(results)
    print(summary_df.to_string(index=False))