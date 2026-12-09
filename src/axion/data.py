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
        try:
            df = pd.read_csv(cache_path, index_col="Date", parse_dates=True)
            if not df.empty:
                return df
        except Exception:
            pass

    try:
        df = yf.Ticker(ticker).history(start=start, end=end, auto_adjust=True)
    except Exception as exc:
        raise RuntimeError(f"Failed to download data for '{ticker}': {exc}") from exc

    if df is None or df.empty:
        raise ValueError(f"No data returned for '{ticker}' between {start} and {end}.")

    required = ["Open", "High", "Low", "Close", "Volume"]
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Ticker '{ticker}' is missing columns: {missing}")

    df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
    df = df.dropna(subset=["Close"])

    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)

    df.index.name = "Date"
    df = df.sort_index()
    df.to_csv(cache_path)

    return df

if __name__ == "__main__":
    watchlist = ["RELIANCE.NS", "BTC-USD"]
    for ticker in watchlist:
        df = fetch_data(ticker, "2020-01-01", "2025-12-31")
        print(df.head())
        print('_'*75)