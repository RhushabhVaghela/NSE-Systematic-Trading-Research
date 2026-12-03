"""Download historical candles from Zerodha Kite Connect into data/raw/.

Usage examples:
    python scripts/download_kite_data.py --symbols HDFCBANK ICICIBANK --interval day --start 2021-10-14 --end 2026-10-13 --out nse50_daily_5y.csv
    python scripts/download_kite_data.py --symbols-file data/raw/nse50_liquidity_universe.csv --interval 15minute --start 2022-10-17 --end 2026-10-13 --out nse50_15min_4y.csv

Credentials are read from a .env file (see .env.example). Generating the daily access token
follows Kite Connect's login flow and is not part of this script.
"""
import argparse
import os
import time
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from kiteconnect import KiteConnect

# Kite limits how many days one historical request can cover, depending on the interval.
MAX_DAYS_PER_REQUEST = {"minute": 60, "5minute": 100, "15minute": 200, "30minute": 200, "60minute": 400, "day": 2000}
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def connect():
    load_dotenv()
    kite = KiteConnect(api_key=os.environ["KITE_API_KEY"])
    kite.set_access_token(os.environ["KITE_ACCESS_TOKEN"])
    return kite


def instrument_tokens(kite, symbols):
    instruments = pd.DataFrame(kite.instruments("NSE"))
    instruments = instruments[instruments["tradingsymbol"].isin(symbols)]
    return dict(zip(instruments["tradingsymbol"], instruments["instrument_token"]))


def download(kite, token, start, end, interval, pause=0.4):
    step = timedelta(days=MAX_DAYS_PER_REQUEST[interval])
    frames, chunk_start = [], start
    while chunk_start <= end:
        chunk_end = min(chunk_start + step, end)
        candles = kite.historical_data(token, chunk_start, chunk_end, interval)
        if candles:
            frames.append(pd.DataFrame(candles))
        chunk_start = chunk_end + timedelta(days=1)
        time.sleep(pause)                       # stay under the API rate limit
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames).drop_duplicates("date").rename(columns={"date": "timestamp"})
    return df[["timestamp", "open", "high", "low", "close", "volume"]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbols", nargs="*", default=[])
    parser.add_argument("--symbols-file", help="CSV with a 'symbol' column")
    parser.add_argument("--interval", default="day", choices=list(MAX_DAYS_PER_REQUEST))
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--out", required=True, help="file name inside data/raw/")
    args = parser.parse_args()

    symbols = list(args.symbols)
    if args.symbols_file:
        symbols += pd.read_csv(args.symbols_file)["symbol"].astype(str).tolist()
    symbols = sorted(set(symbols))

    kite = connect()
    tokens = instrument_tokens(kite, symbols)
    missing = sorted(set(symbols) - set(tokens))
    if missing:
        print("Not found on NSE:", ", ".join(missing))

    start = datetime.strptime(args.start, "%Y-%m-%d")
    end = datetime.strptime(args.end, "%Y-%m-%d")
    all_data = []
    for i, (symbol, token) in enumerate(tokens.items(), 1):
        df = download(kite, token, start, end, args.interval)
        df.insert(0, "symbol", symbol)
        all_data.append(df)
        print(f"[{i}/{len(tokens)}] {symbol}: {len(df):,} rows")

    RAW.mkdir(parents=True, exist_ok=True)
    out = pd.concat(all_data, ignore_index=True)
    out.to_csv(RAW / args.out, index=False)
    print(f"Saved {len(out):,} rows to {RAW / args.out}")


if __name__ == "__main__":
    main()
