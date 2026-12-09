import pandas as pd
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

if __name__ == "__main__":
    watchlist = ["RELIANCE.NS", "BTC-USD"]
    for ticker in watchlist:
        res = fetch_data(ticker, start="2020-01-01", end="2025-12-31")
        res = buy_hold(res)
        res = sma_crossover(res, 20, 50)
        print(res["signal"].value_counts())
        print('-'*100)