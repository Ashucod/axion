import pandas as pd
import numpy as np
from axion.data import fetch_data 

def buy_hold(df: pd.DataFrame) -> pd.DataFrame :
    result = df.copy()
    result["signal"] = 1
    return result

def sma_crossover(df: pd.DataFrame, fast_window: int, slow_window: int) -> pd.DataFrame :
    if fast_window >= slow_window:
        raise ValueError("fast_window should be smaller than slow_window")

    result = df.copy()
    result["sma_fast"] = result["Close"].rolling(window=fast_window).mean()
    result["sma_slow"] = result["Close"].rolling(window=slow_window).mean()

    result["signal"] = (result["sma_fast"] > result["sma_slow"]).astype(int)
    return result

def bollinger_mean_reversion(
    df: pd.DataFrame, window: int = 20, num_std: float = 2.0, vol_window: int = 20
) -> pd.DataFrame:
    result = df.copy()
    result["bb_mid"] = result["Close"].rolling(window).mean()
    rolling_std = result["Close"].rolling(window).std()
    result["bb_upper"] = result["bb_mid"] + num_std*rolling_std
    result["bb_lower"] = result["bb_mid"] - num_std*rolling_std

    daily_returns = result["Close"].pct_change()
    short_vol = daily_returns.rolling(window=vol_window).std()
    long_vol = daily_returns.rolling(window=vol_window * 5).std()
    is_calm_regime = short_vol < (long_vol * 1.2)

    raw_signal = pd.Series(np.nan, index=result.index)
    raw_signal[(result["Close"] < result["bb_lower"]) & is_calm_regime] = 1
    raw_signal[result["Close"] >= result["bb_mid"]] = 0
    result["signal"] = raw_signal.ffill().fillna(0).astype(int)
    return result



if __name__ == "__main__":
    watchlist = ["RELIANCE.NS", "BTC-USD"]
    for ticker in watchlist:
        res = fetch_data(ticker, start="2020-01-01", end="2025-12-31")

        print(f"{ticker} : SMA strategy")
        res = buy_hold(res)
        res = sma_crossover(res, 20, 50)
        print(res["signal"].value_counts())

        print('-'*100)

        print(f"{ticker} : Mean-reversion strategy")
        res = buy_hold(res)
        res = bollinger_mean_reversion(res)
        print(res["signal"].value_counts())

        print('#'*100)
