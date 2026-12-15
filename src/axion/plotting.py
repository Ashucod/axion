from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def plot_strategy_comparison(
    ticker: str,
    backtests: dict[str, pd.DataFrame],
    output_dir: str = "outputs",
) -> Path:
    """Plot equity curves and drawdowns for multiple strategies on one asset."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    fig, (ax_eq, ax_dd) = plt.subplots(
        2, 1, figsize=(12, 8), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
    )

    for strat_name, df in backtests.items():
        # Top panel: Equity Curve
        ax_eq.plot(df.index, df["equity"], label=strat_name, linewidth=1.8)

        # Bottom panel: Drawdown (%)
        rolling_peak = df["equity"].cummax()
        drawdown_pct = ((df["equity"] - rolling_peak) / rolling_peak) * 100
        ax_dd.plot(df.index, drawdown_pct, label=strat_name, linewidth=1.4)

    # Formatting top panel
    ax_eq.set_title(f"{ticker} — Strategy Equity Curves vs. Drawdowns", fontsize=14, fontweight="bold")
    ax_eq.set_ylabel("Portfolio Value")
    ax_eq.legend(loc="upper left")
    ax_eq.grid(True, alpha=0.3)

    # Formatting bottom panel
    ax_dd.set_ylabel("Drawdown (%)")
    ax_dd.set_xlabel("Date")
    ax_dd.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax_dd.grid(True, alpha=0.3)

    plt.tight_layout()

    file_path = out_path / f"{ticker}_comparison.png"
    plt.savefig(file_path, dpi=150)
    plt.close(fig)
    return file_path

if __name__ == "__main__":
    from axion.data import fetch_data
    from axion.strategies import buy_hold, sma_crossover, bollinger_mean_reversion
    from axion.engine import run_backtest

    for ticker in ["RELIANCE.NS", "BTC-USD"]:
        df = fetch_data(ticker, start="2020-01-01", end="2025-12-31")

        backtests = {
            "Buy & Hold": run_backtest(buy_hold(df)),
            "SMA Crossover (20/50)": run_backtest(sma_crossover(df, 20, 50)),
            "Bollinger Mean-Rev": run_backtest(bollinger_mean_reversion(df)),
        }

        saved_to = plot_strategy_comparison(ticker, backtests)
        print(f"Saved chart -> {saved_to}")