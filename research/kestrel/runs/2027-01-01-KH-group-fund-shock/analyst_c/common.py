"""KH-15 analyst C, shared helpers.  DEV files only (never *_holdout*, never locked/).  Educational only - not financial advice."""
from __future__ import annotations
import json, math, os
import numpy as np, pandas as pd

S = "/home/user/kh15-scratch"
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
KEPT = ["SEMI", "BIO", "GOLD", "ENER", "BANK", "HOME", "SOFT"]          # CHINA dropped by the builder's group floor
PR16 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20",
        "rng_sofar", "rng_30", "mv_open", "z1", "rvol_sofar", "rvol_5", "vwap_dist"]


def rd(name, cols=None):
    assert "holdout" not in name and "locked" not in name and name.endswith("_dev")
    return pd.read_parquet(f"{S}/{name}.parquet", columns=cols)


def day_t(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n <= 2: return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L=5):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n <= 2: return 0.0
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def sess_stats(v: pd.Series, n=None, label="", unit="pts"):
    """Statistics of ONE value per session (a difference or a share)."""
    v = v.dropna().astype(float).sort_index()
    s = v.sort_values(ascending=False); tot = v.sum()
    return dict(cell=label, unit=unit, n=None if n is None else int(n), sessions=int(len(v)), avg=float(v.mean()),
                wo_best=float(s.iloc[1:].mean()), wo_top2=float(s.iloc[2:].mean()), best_day=str(s.index[0]),
                best_share=float(s.iloc[0] / tot) if tot > 0 else float("nan"), day_t=day_t(v.values),
                carry_t=nw_t(v.values), sd=float(v.std(ddof=1)), pos_days=float((v > 0).mean()))


def trade_stats(df: pd.DataFrame, col: str, label=""):
    """Per-trade R statistics, house form (mcf/analytics/robust.py): avg per trade, avg without the best session
    (by total R), without the top 2, best-day share of total R, day-clustered t of the per-session means, carry t."""
    d = df[["session", col]].dropna()
    if not len(d):
        return dict(cell=label, unit="R", n=0, sessions=0)
    g = d.groupby("session")[col].agg(["size", "sum", "mean"]).sort_index()
    o = g.sort_values(["sum"], ascending=False)
    tot, n = g["sum"].sum(), g["size"].sum()
    wo = lambda k: float((tot - o["sum"].iloc[:k].sum()) / (n - o["size"].iloc[:k].sum())) if len(o) > k else float("nan")
    return dict(cell=label, unit="R", n=int(n), sessions=int(len(g)), avg=float(tot / n), wo_best=wo(1), wo_top2=wo(2),
                best_day=str(o.index[0]), best_share=float(o["sum"].iloc[0] / tot) if tot > 0 else float("nan"),
                day_t=day_t(g["mean"].values), carry_t=nw_t(g["mean"].values), sd=float(g["mean"].std(ddof=1)),
                pos_days=float((g["mean"] > 0).mean()))


def p0_units(extra=()):
    base = ["session", "t", "event_id", "group", "symbol", "tag_kind", "is_event", "y"]
    u = rd("units15_dev", list(dict.fromkeys(base + list(extra))))
    u = u[(u.tag_kind == "fund_only") & u.is_event & u.group.isin(KEPT)].reset_index(drop=True)
    return u


def save(name, obj):
    p = f"{HERE}/{name}"
    if isinstance(obj, pd.DataFrame): obj.to_csv(p, index=False)
    else: json.dump(obj, open(p, "w"), indent=1, default=str)
    return p
