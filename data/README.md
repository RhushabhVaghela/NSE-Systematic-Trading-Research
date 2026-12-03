# Data

The raw files used for the saved run are in `data/raw/`. Notebook 01 cleans them and writes `data/processed/`, which is not stored in the repository.

| File | Content | Period | Source |
|---|---|---|---|
| `nse50_daily_5y.csv` | Daily OHLCV, 50 liquid NSE stocks | 2021-10-14 to 2026-10-13 | Kite Connect historical API |
| `nifty500_daily.csv` | Daily OHLCV, 494 NIFTY 500 stocks | 2025-04-11 to 2026-10-13 | Kite Connect historical API |
| `nse50_15min_4y.csv` | 15-minute OHLCV, same 50 stocks | 2022-10-17 to 2026-10-13 | Kite Connect historical API |
| `nse50_30min_4y.csv` | 30-minute OHLCV, same 50 stocks | 2022-10-17 to 2026-10-13 | Kite Connect historical API |
| `nse_u1_5min_1y.csv` | 5-minute OHLCV, 48 liquid NSE stocks | 2025-09-18 to 2026-09-17 | Kite Connect historical API |
| `xs_universe_5min_1y.csv` | 5-minute OHLCV, 16 large caps + NIFTYBEES, BANKBEES, ITBEES, GOLDBEES | 2025-09-18 to 2026-09-17 | Kite Connect historical API |
| `goldbees_5min.csv` | 5-minute OHLCV, GOLDBEES ETF | 2025-01-01 to 2026-08-31 | Kite Connect historical API |
| `nifty500_constituents.csv` | NIFTY 500 members with industry labels | snapshot 2026-10-14 | niftyindices.com |
| `nse50_liquidity_universe.csv` | 50 most liquid NIFTY 500 stocks (median traded value, 60 sessions to 2026-10-13) | snapshot | Built from Kite daily data |

All price files share the columns `symbol, timestamp, open, high, low, close, volume` (GOLDBEES has no `symbol` column). Timestamps are in Indian time with a `+05:30` offset.

## Rebuilding the files

```bash
# daily, 50 stocks
python scripts/download_kite_data.py --symbols-file data/raw/nse50_liquidity_universe.csv \
    --interval day --start 2021-10-14 --end 2026-10-13 --out nse50_daily_5y.csv

# 15-minute, 50 stocks
python scripts/download_kite_data.py --symbols-file data/raw/nse50_liquidity_universe.csv \
    --interval 15minute --start 2022-10-17 --end 2026-10-13 --out nse50_15min_4y.csv
```

The NIFTY 500 constituent list can be downloaded from niftyindices.com (`ind_nifty500list.csv`) and renamed to `nifty500_constituents.csv`.

## Known data properties

- Prices are adjusted for splits and bonuses by the broker, **not** for dividends.
- Recent intraday sessions end one bar earlier than older ones; notebook 01 cuts every session at a fixed time (15:00 for 15-minute, 14:45 for 30-minute and 15:10 for 5-minute bars).
- Diwali Muhurat sessions (evening bars) are removed in notebook 01.
- The stock lists are current constituents, so all studies carry survivorship bias (see notebook 01, Section 3).
