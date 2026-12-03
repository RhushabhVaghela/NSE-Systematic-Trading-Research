# Systematic Trading Research on Indian Equities (NSE)

End-to-end quantitative research on NSE stocks and ETFs, from raw broker data to a combined, monitored portfolio. Each strategy has its own notebook and is taken through the same pipeline a systematic fund uses: hypothesis, point-in-time data, signal testing (IC, t-statistics), backtest with the full Zerodha cost schedule, robustness checks, an untouched holdout and a buy-side performance review.

Twelve Jupyter notebooks, each with charts, formulas, plain-language explanations of *why* every step is done, and an interpretation written from the actual outputs. Failed ideas are kept and explained, because knowing why an idea fails is part of the research.

---

## Results at a glance

| # | Notebook | Strategy | Data | Key result | Verdict |
|---|---|---|---|---|---|
| 01 | [Data preparation](notebooks/01_data_preparation.ipynb) | Data audit and universe | 7 datasets | Survivorship, penny-stock and intraday-session issues found and handled | Foundation |
| 02 | [Pairs trading](notebooks/02_pairs_trading_cointegration.ipynb) | Cointegration statistical arbitrage | 50 stocks, daily, 5 yrs | 2.3 pairs per quarter pass vs 4.7 expected by chance; gross Sharpe 0.09, t = 0.15 | Rejected |
| 03 | [RSI: one stock](notebooks/03_rsi_single_stock.ipynb) | RSI(14) 30/70 on RELIANCE | 5-min, 1 yr | −9 bps per trade before costs; 55% win rate but net profit factor 0.28 | Rejected |
| 04 | [RSI: 48 stocks × 3 bar sizes](notebooks/04_rsi_multi_stock_multi_timeframe.ipynb) | Scanning for the best stock and bar size | 5/15/30-min, 1 yr | Pooled edge negative (t = −4.8); best of 144 failed validation; rank correlation dev → validation −0.09 | Rejected |
| 05 | [RSI: small account](notebooks/05_rsi_capital_aware_small_account.ipynb) | ₹15k–₹30k account, ATR stops, risk sizing | 15/30-min, 4 yrs | Gross ≈ 0; ₹20,800 of charges on a ₹15,000 account; profit factor 0.55 | Rejected |
| 06 | [GOLDBEES momentum](notebooks/06_goldbees_intraday_momentum.ipynb) | Intraday continuation after large moves | Gold ETF, 5-min | Beats random entries (p = 0.003); holdout t = 2.4; break-even after costs | Watch list |
| 07 | [Intraday residual reversal](notebooks/07_intraday_residual_reversal.ipynb) | Buy 5-min laggards, sell leaders | 16 stocks, 5-min | IC −0.04 (t = −15.7), gross Sharpe 4.8, but only +0.15 bps tradable per round trip | Rejected |
| 08 | [Intraday return prediction](notebooks/08_intraday_return_prediction.ipynb) | Features → OLS / Ridge → portfolio | 16 stocks, 5-min | Prediction passed protected validation (IC 0.096, t = 8.2); edge not tradable | Rejected |
| 09 | [Daily factor research](notebooks/09_daily_cross_sectional_factors.ipynb) | Reversal, momentum, low volatility | NIFTY 500, daily | Reversal IC holds out of sample (t = 2.8) but turnover kills it; momentum break-even cost 26 bps | Inputs to 10 |
| 10 | [ML vs simple baseline](notebooks/10_daily_ml_return_prediction.ipynb) | Ridge and gradient boosting vs composite | NIFTY 500, daily | Composite IC 0.045 (t = 5.6); **net Sharpe 1.87, max drawdown −3.0%, beta 0.01**; ML models fail after costs | **Candidate** |
| 11 | [Trend following](notebooks/11_trend_following_vol_targeting.ipynb) | Time-series momentum, volatility targeting | 50 stocks, daily, 5 yrs | Holdout: Sharpe 1.37 vs 1.05 and **drawdown −6.9% vs −12.7%** against buy-and-hold, beta 0.56 | **Candidate** |
| 12 | [Portfolio and monitoring](notebooks/12_portfolio_combination_and_monitoring.ipynb) | Combining the candidates | Strategy returns | Correlation 0.14; inverse-volatility mix Sharpe 2.14, drawdown −3.1% | Candidate portfolio |

![Combining the two candidate strategies](images/portfolio_combination.png)

### Short reading path

For a quick review, four notebooks cover the main ideas: **01** (data), **04** (the winner's curse), **10** (simple model vs machine learning) and **12** (portfolio and monitoring).

---

## How the notebooks connect

```
01 Data ──┬── 02 Pairs trading
          ├── 03 RSI one stock ──► 04 RSI many stocks / bar sizes ──► 05 RSI small account
          ├── 06 GOLDBEES intraday momentum
          ├── 07 Intraday residual reversal ──► 08 Intraday return prediction
          ├── 09 Daily factors ──► 10 Daily ML vs baseline
          └── 11 Trend following
                         └──► 12 Scorecard, combination, monitoring (uses 02-11)
```

Notebooks 07 and 08 test reversal and prediction at the **5-minute** horizon; 09 and 10 test related ideas at a **daily and weekly** horizon. Read side by side, they show the central finding of the project: a signal that is statistically strong but untradable at 5 minutes can become profitable once the holding period is long enough to pay for trading.

---

## Research process

```
Economic hypothesis → Prediction target → Point-in-time data → Cleaning and validation
→ Features → Simple baseline → Statistical tests → Out-of-sample validation
→ Neutralisation (industry, market beta) → Costs, turnover and capacity → Stress tests
→ Combination with other strategies → Paper trading → Monitoring
```

This project covers every stage up to the combination. Paper trading and live monitoring are the stages a fund would run before committing capital; notebook 12 sets out how the candidates would be monitored and the alarm thresholds, fixed in advance.

| Principle | How it is applied |
|---|---|
| Hypothesis first | Every signal starts with an economic reason it should exist and a reason it might fail |
| No look-ahead | Signals use only past data; trades fill at the next bar or the next close; filters use trailing data |
| Chronological splits only | Development / validation / holdout by date, fixed in advance; walk-forward re-estimation; embargo for overlapping targets |
| Holdouts opened once | Only for a frozen candidate; 07 and 08 keep theirs unopened because nothing passed validation |
| Realistic costs | Full Zerodha schedule (brokerage, STT, exchange, SEBI, GST, stamp duty) plus explicit slippage, with sensitivity tables |
| Multiple testing | Chance-level comparisons, Bonferroni bar, winner's-curse check on a 144-candidate scan |
| Neutralisation | Industry-neutral signals; market beta measured for every long-short portfolio |
| Baselines | Random-entry baseline for event signals; simple composite before machine learning |
| Tradability | Close-to-close predictability is separated from what a trade can actually capture |

## Buy-side metrics

Every strategy is measured with the same function (`notebooks/research_tools.py`), so results are directly comparable:

| Group | Metrics |
|---|---|
| Return | Total return, CAGR, average annual return |
| Risk | Annual volatility, maximum drawdown, longest drawdown, 95% VaR and CVaR, worst month |
| Risk-adjusted | Sharpe, Sortino, Calmar |
| Shape | Hit rate, skewness, excess kurtosis, best and worst day |
| Significance | t-statistic of the mean return; IC, ICIR and non-overlapping IC t-statistics for signals |
| Versus the market | Beta, alpha, correlation, tracking error, information ratio, upside / downside capture |
| Trading | Win rate, payoff ratio, profit factor, expectancy, holding period, turnover, cost drag, break-even cost |

---

## Highlights

**The winner's curse (04):** the 10 best of 144 stock and bar-size combinations in development did *worse* than average in validation.

![Winner's curse](images/rsi_winners_curse.png)

**Statistically strong, economically worthless (07):** a gross Sharpe ratio of 4.8 disappears at 2 bps of cost, because the portfolio trades 70 times a day.

![Intraday reversal and costs](images/intraday_reversal_costs.png)

**Small-account economics (05):** with no edge before costs, about two round trips a day consume the account in two years.

![Small account balance](images/small_account_balance.png)

**ML vs a simple baseline (10):** a transparent two-signal composite beats Ridge regression and gradient-boosted trees out of sample.

![Cumulative out-of-sample IC](images/ml_cumulative_ic.png)

**Trend following (11):** similar risk-adjusted return to buy-and-hold with much smaller drawdowns.

![Trend following drawdowns](images/trend_following_drawdowns.png)

---

## Repository structure

```
├── notebooks/
│   ├── 01-12 *.ipynb          # run 01 first
│   └── research_tools.py      # shared metrics, cost model and trade statistics
├── data/
│   ├── README.md              # data sources and how to rebuild them
│   ├── raw/                   # raw candles used for the saved run
│   └── processed/             # cleaned files written by notebook 01 (not committed)
├── results/                   # daily net returns of each strategy (read by notebook 12)
├── scripts/
│   └── download_kite_data.py  # downloads the raw candles from Kite Connect
├── images/                    # charts used in this README
└── requirements.txt
```

## Running the notebooks

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  (source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
jupyter lab
```

1. The raw files are already in `data/raw/` (see [data/README.md](data/README.md)). `scripts/download_kite_data.py` can download them again or extend them with a Kite Connect API key.
2. Run `01_data_preparation.ipynb` first; it writes the cleaned files to `data/processed/`.
3. Notebooks 02-11 are independent of each other. Notebook 12 reads the return series they save to `results/`.

All random draws use the seed 100, so every number in the notebooks can be reproduced.

## Limitations

- **Survivorship bias:** the stock lists are recent constituents. Long-only absolute returns are inflated; comparisons against benchmarks built from the same stocks are fair.
- **Short samples:** the 5-minute data covers one year and the NIFTY 500 data about 18 months, so those conclusions are directional. The best result (notebook 10) has a net t-statistic of 1.8.
- **OHLCV only:** no bid-ask quotes, so slippage is an assumption tested with sensitivity tables, and intraday reversal effects may partly be bid-ask bounce.
- **Prices are split-adjusted but not dividend-adjusted.**

## Tools

Python, pandas, NumPy, matplotlib, scikit-learn. Market data from the Zerodha Kite Connect historical API.

*This repository is research, not investment advice.*
