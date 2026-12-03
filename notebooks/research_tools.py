"""Small helper functions shared by the strategy notebooks.

Three groups of tools:
1. Trading costs on Zerodha (Indian equity intraday orders).
2. Performance metrics for a daily return series, the way a buy-side
   allocator would look at a strategy.
3. Statistics for prediction signals (information coefficient) and trades.

Every function works on plain pandas objects so the notebooks stay easy to read.
"""

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# 1. Trading costs
# ---------------------------------------------------------------------------

def intraday_order_charges(value, side):
    """Zerodha charges in rupees for one intraday equity order of `value` rupees.

    Brokerage    : 0.03% of the order, capped at Rs 20
    STT          : 0.025% on the sell side only
    Exchange fee : 0.00307% (NSE)
    SEBI fee     : Rs 10 per crore
    GST          : 18% on brokerage, exchange and SEBI fees
    Stamp duty   : 0.003% on the buy side only
    """
    brokerage = np.minimum(20.0, 0.0003 * value)
    exchange = 0.0000307 * value
    sebi = 10 / 1e7 * value
    gst = 0.18 * (brokerage + exchange + sebi)
    stt = 0.00025 * value if side == "sell" else 0.0
    stamp = 0.00003 * value if side == "buy" else 0.0
    return brokerage + exchange + sebi + gst + stt + stamp


def round_trip_cost_bps(value):
    """Charges for buying and then selling `value` rupees, in basis points of the order."""
    return (intraday_order_charges(value, "buy") + intraday_order_charges(value, "sell")) / value * 1e4


# ---------------------------------------------------------------------------
# 2. Performance metrics
# ---------------------------------------------------------------------------

def drawdown(returns):
    """Fall of the equity curve from its previous peak (0 = at a new high, -0.10 = 10% below it)."""
    equity = (1 + returns.fillna(0)).cumprod()
    return equity / equity.cummax() - 1


def longest_drawdown(returns):
    """Longest stretch of periods spent below a previous equity peak."""
    underwater = drawdown(returns) < 0
    run_id = (~underwater).cumsum()
    return int(underwater.groupby(run_id).sum().max()) if underwater.any() else 0


def performance_summary(returns, benchmark=None, periods=252):
    """Buy-side performance table for a series of periodic (usually daily) returns.

    Return     : total return, CAGR, average annual return
    Risk       : annual volatility, max drawdown, longest drawdown, VaR and CVaR (95%)
    Risk-adjusted : Sharpe, Sortino, Calmar
    Shape      : hit rate, skewness, excess kurtosis, best and worst period
    Significance  : t-statistic of the mean return
    Versus a benchmark (optional): beta, alpha, correlation, tracking error,
                                   information ratio
    The risk-free rate is taken as zero, so Sharpe is mean / volatility.
    """
    r = returns.dropna()
    equity = (1 + r).cumprod()
    years = len(r) / periods
    cagr = equity.iloc[-1] ** (1 / years) - 1 if equity.iloc[-1] > 0 else -1.0
    vol = r.std() * np.sqrt(periods)
    downside_dev = np.sqrt((np.minimum(r, 0) ** 2).mean()) * np.sqrt(periods)
    max_dd = drawdown(r).min()
    var_95 = r.quantile(0.05)
    active = r[r != 0]

    out = {
        "Total return": equity.iloc[-1] - 1,
        "CAGR": cagr,
        "Annual return": r.mean() * periods,
        "Annual volatility": vol,
        "Sharpe ratio": r.mean() / r.std() * np.sqrt(periods) if r.std() > 0 else np.nan,
        "Sortino ratio": r.mean() * periods / downside_dev if downside_dev > 0 else np.nan,
        "Calmar ratio": cagr / abs(max_dd) if max_dd < 0 else np.nan,
        "Max drawdown": max_dd,
        "Longest drawdown (periods)": longest_drawdown(r),
        "VaR 95% (one period)": var_95,
        "CVaR 95% (one period)": r[r <= var_95].mean(),
        "Hit rate": (active > 0).mean() if len(active) else np.nan,
        "Best period": r.max(),
        "Worst period": r.min(),
        "Skewness": r.skew(),
        "Excess kurtosis": r.kurt(),
        "t-statistic": r.mean() / r.std() * np.sqrt(len(r)) if r.std() > 0 else np.nan,
        "Periods": len(r),
    }

    if benchmark is not None:
        both = pd.concat([r, benchmark], axis=1, join="inner").dropna()
        s, b = both.iloc[:, 0], both.iloc[:, 1]
        beta = s.cov(b) / b.var()
        active_return = s - b
        tracking_error = active_return.std() * np.sqrt(periods)
        out.update({
            "Beta": beta,
            "Alpha (annual)": (s.mean() - beta * b.mean()) * periods,
            "Correlation": s.corr(b),
            "Tracking error": tracking_error,
            "Information ratio": active_return.mean() * periods / tracking_error if tracking_error > 0 else np.nan,
        })
    return pd.Series(out)


def summary_table(series_dict, benchmark=None, periods=252):
    """performance_summary for several strategies side by side."""
    return pd.DataFrame({name: performance_summary(r, benchmark, periods) for name, r in series_dict.items()})


# ---------------------------------------------------------------------------
# 3. Signal and trade statistics
# ---------------------------------------------------------------------------

def ic_summary(ic, step=1, periods=252):
    """Summary of an information coefficient series (one IC per date).

    `step` keeps every `step`-th value for the t-statistic, which removes the
    overlap when the forecast horizon is longer than one period.
    """
    ic = ic.dropna()
    sample = ic.iloc[::step]
    return pd.Series({
        "Mean IC": ic.mean(),
        "IC std": ic.std(),
        "ICIR (annualised)": ic.mean() / ic.std() * np.sqrt(periods / step),
        "t-statistic": sample.mean() / sample.std() * np.sqrt(len(sample)),
        "Share of positive IC": (ic > 0).mean(),
        "Observations": len(ic),
    })


def trade_analytics(trade_returns):
    """Trade-level statistics from a series of per-trade returns (any unit)."""
    t = trade_returns.dropna()
    wins, losses = t[t > 0], t[t <= 0]
    gross_loss = -losses.sum()
    return pd.Series({
        "Trades": len(t),
        "Win rate": len(wins) / len(t) if len(t) else np.nan,
        "Average win": wins.mean(),
        "Average loss": losses.mean(),
        "Payoff ratio": wins.mean() / -losses.mean() if len(losses) and losses.mean() < 0 else np.nan,
        "Profit factor": wins.sum() / gross_loss if gross_loss > 0 else np.nan,
        "Expectancy per trade": t.mean(),
    })
