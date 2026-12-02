"""Round 5 book construction and pass-bar statistics. Educational only - not financial advice.

book(): the union of kept trades, 1R each, walked in time order (date, entry bar, setup, symbol). A trade is skipped when
the same symbol already has a kept trade still open at its entry bar (exit bar >= entry bar): one position per symbol.
Balanced variant: a trade is also skipped when it would take the day's |sum of kept sides| above CAP (causal: only
trades already taken that day count; nothing is dropped after the fact)."""
import math

import numba
import numpy as np
import pandas as pd
from scipy.stats import norm

SPY_FLAT = 0.25     # SPY open-to-close %: up > +0.25, down < -0.25, flat otherwise


@numba.njit(cache=False)
def _book(keep, dcode, scode, tod, xt, side, balanced, cap, nsym):
    took = np.zeros(keep.shape[0], np.bool_)
    openx = np.full(nsym, -1, np.int64)
    stamp = np.full(nsym, -1, np.int64)
    cur = -1
    net = 0
    for i in range(keep.shape[0]):
        if not keep[i]:
            continue
        if dcode[i] != cur:
            cur = dcode[i]
            net = 0
        s = scode[i]
        if stamp[s] == cur and openx[s] >= tod[i]:
            continue
        if balanced and abs(net + side[i]) > cap:
            continue
        took[i] = True
        openx[s] = xt[i]
        stamp[s] = cur
        net += side[i]
    return took


_CODES = {}


def book(df: pd.DataFrame, keep: np.ndarray, balanced: bool = False, cap: int = 2) -> np.ndarray:
    """Boolean mask (aligned with df, which must be sorted by date, tod, setup, symbol) of trades the book takes."""
    k = id(df)
    if k not in _CODES or _CODES[k][0] is not df:
        dc = pd.factorize(df.date)[0].astype(np.int64)
        sc, u = pd.factorize(df.symbol)
        _CODES[k] = (df, dc, sc.astype(np.int64), df.tod.to_numpy(np.int64), df.xtod.to_numpy(np.int64),
                     df.side.to_numpy(np.int64), len(u))
    _, dc, sc, tod, xt, side, ns = _CODES[k]
    return _book(np.asarray(keep, np.bool_), dc, sc, tod, xt, side, balanced, cap, ns)


def summary(t: pd.DataFrame, all_days=None) -> dict:
    """t: trades taken (date, net, spy_oc). Day statistics over days with >= 1 trade."""
    if not len(t):
        return dict(n=0)
    r = t.net.to_numpy(float)
    day = t.groupby("date").agg(S=("net", "sum"), n=("net", "size"), spy=("spy_oc", "first"))
    mu = r.mean()
    se = math.sqrt(((day.S - day.n * mu) ** 2).sum()) / len(r)
    dts = pd.to_datetime(pd.Series(day.index))
    wk = day.S.groupby(dts.dt.strftime("%G-%V").values).sum()
    mo = day.S.groupby(dts.dt.strftime("%Y-%m").values).sum()
    tot = day.S.sum()
    up = day[day.spy > SPY_FLAT].S.sum(); dn = day[day.spy < -SPY_FLAT].S.sum(); fl = day[day.spy.abs() <= SPY_FLAT].S.sum()
    sr = day.S.mean() / day.S.std(ddof=1) if len(day) > 2 and day.S.std() > 0 else np.nan
    return dict(n=len(r), days=len(day), per_day=len(r) / len(day), r=mu, t=mu / se if se > 0 else np.nan,
                gross=t.gross.mean(), cost=t.cost.mean(), total=tot,
                green_d=(day.S > 0).mean(), green_w=(wk > 0).mean(), pos_m=(mo > 0).mean(),
                up=up, down=dn, flat=fl, best_share=(day.S.max() / tot) if tot > 0 else np.nan,
                sr_d=sr, sr_ann=sr * math.sqrt(252) if sr == sr else np.nan,
                skew=day.S.skew(), kurt=day.S.kurt() + 3, long_share=(t.side > 0).mean())


def dsr(sr, T, skew, kurt, n_trials):
    """Deflated Sharpe ratio (Bailey & Lopez de Prado), daily SR, null SR variance 1/T."""
    if not (sr == sr) or T < 3:
        return np.nan
    g = 0.5772156649
    v = 1.0 / T
    sr0 = math.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n_trials) + g * norm.ppf(1 - 1 / (n_trials * math.e)))
    den = math.sqrt(max(1e-12, 1 - skew * sr + (kurt - 1) / 4 * sr * sr))
    return float(norm.cdf((sr - sr0) * math.sqrt(T - 1) / den))


def strict_misses(s: dict, beat_random: bool) -> list:
    m = []
    if not s.get("n"):
        return ["no trades"]
    if not (s["t"] >= 2.5): m.append(f"t {s['t']:.2f}<2.5")
    if not (s["green_d"] >= 0.60): m.append(f"green days {s['green_d']:.0%}<60%")
    if not (s["green_w"] >= 0.70): m.append(f"green weeks {s['green_w']:.0%}<70%")
    if not (s["pos_m"] >= 0.75): m.append(f"pos months {s['pos_m']:.0%}<75%")
    for k in ("up", "down", "flat"):
        if not (s[k] > 0): m.append(f"SPY {k} {s[k]:+.1f}R")
    if not (s["best_share"] < 0.20): m.append("best day share " + ("n/a (total<=0)" if s["best_share"] != s["best_share"] else f"{s['best_share']:.0%}"))
    if not beat_random: m.append("does not beat random gate p95")
    return m


def solid(s: dict) -> bool:
    return bool(s.get("n")) and s["r"] > 0 and s["t"] >= 2 and s["green_d"] >= 0.55 and s["green_w"] >= 0.60
