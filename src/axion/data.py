import pandas as pd
import yfinance as yf
from pathlib import Path

def fetch_data(ticker:str, start:str, end:str, cache_dir="data_cache", force_refresh=False) :
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    safe_ticker = ticker.replace("^", "IDX_").replace(".", "_").replace("-", "_")
    filename = f"{safe_ticker}_{start}_{end}.csv"
    cache_path = cache_dir / filename
    if cache_path.exists() and not force_refresh:
        return pd.read_csv(cache_path, index_col="Date", parse_dates=True)

    df = yf.Ticker(ticker).history(start=start, end=end, auto_adjust=True)
    df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
    df = df.dropna(subset=["Close"])

    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)

    df.index.name = "Date"
    df.to_csv(cache_path)

    return df

if __name__ == "__main__":
    df = fetch_data("RELIANCE.NS", "2020-01-01", "2025-12-31")
    print(df.head())