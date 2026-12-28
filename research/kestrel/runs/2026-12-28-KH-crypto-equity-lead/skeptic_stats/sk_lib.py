"""KH-03 stats skeptic - shared helpers. Educational only - not financial advice.

Bar study on 2-year history bars / Live session bars (builder tables in the scratch folder). Not Live trades.
Everything computed here is a ROBUSTNESS CHECK made after the one holdout run; nothing here is a finalist.
Own aggregation code (does not import holdout/score_frozen.py or any analyst module).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

S = "/home/user/kh03-scratch"
GROUPS = {
    "EX": ["COIN", "HOOD", "CRCL", "GLXY", "FIGR", "BLSH"],
    "MIN": ["MARA", "RIOT", "CLSK", "HUT", "CIFR", "IREN", "WULF", "CORZ", "BTDR"],
    "TRE": ["MSTR", "BMNR", "SBET"],
    "LEV": ["BITX", "MSTU", "MSTX", "CONL"],
    "CTL": ["FBTC", "GBTC", "BITO"],
}
SETS = dict(GROUPS)
SETS["STK"] = GROUPS["EX"] + GROUPS["MIN"] + GROUPS["TRE"]
SETS["ETH"] = ["BMNR", "SBET", "ETHU", "COIN", "HOOD"]
MINF = {"STK": 3, "MIN": 3, "LEV": 2, "ETH": 2, "EX": 3, "TRE": 2, "CTL": 3}
FROZEN = {"P0": ("IBIT_1m_K3", "STK", 15), "c22": ("ETHA_1m_K3", "ETH", 5), "c7": ("IBIT_1m_K4", "STK", 5)}
GRID = [(1, "IBIT_1m_K3", "STK"), (4, "IBIT_1m_K3", "MIN"), (7, "IBIT_1m_K4", "STK"), (10, "IBIT_1m_K4", "MIN"),
        (13, "IBIT_5m_K3", "STK"), (16, "IBIT_5m_K3", "MIN"), (19, "IBIT_1m_K3", "LEV"), (22, "ETHA_1m_K3", "ETH")]


def load(name, split):
    d = pd.read_parquet(f"{S}/{name}.parquet")
    lo = d["session"].min() if "session" in d else None
    assert lo is None or lo >= "2025-03-01", lo          # locked block guard
    if split is None:
        return d
    return d[d["split"] == split].copy()


def events(rows, def_id, names, h, minf, col="H_bp", delay=2, extra=()):
    """One shock = one event: equal-weight mean over valid follower-rows; >= minf followers."""
    r = rows[(rows.def_id == def_id) & (rows.delay == delay) & rows.symbol.isin(names) & rows[f"valid_{h}"].astype(bool)]
    agg = {"session": ("session", "first"), "k": ("symbol", "size"), "side": ("side", "first"), "t": ("t", "first"),
           "v": (f"{col}_{h}", "mean")}
    for c in extra:
        agg[c] = ((f"{c}_{h}" if f"{c}_{h}" in r.columns else c), "mean")
    g = r.groupby("event_id").agg(**agg)
    return g[g.k >= minf].reset_index()


def day_t(x):
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return float("nan")
    sd = x.std(ddof=1)
    return float(x.mean() / (sd / math.sqrt(n))) if sd > 0 else float("nan")


def tp(t, df):
    """one-sided p of a t statistic"""
    from scipy import stats as st
    return float(st.t.sf(t, df)) if np.isfinite(t) else float("nan")


def reg(ev, col="v", by="session"):
    """The registered statistics row (PREREG section 6): n, sessions, avg (mean of day means), per-event avg,
    avg w/o best day, w/o top 2 (per event, sessions ranked by summed value = robust.py), best-day share, day t."""
    ev = ev[[by, col]].dropna()
    if not len(ev):
        return {"n": 0, "sessions": 0}
    g = ev.groupby(by)[col]
    dm, tot, cnt = g.mean(), g.sum(), g.count()
    order = tot.sort_values(ascending=False).index
    total = float(tot.sum())

    def wo(k):
        keep = order[k:]
        return float(tot[keep].sum() / cnt[keep].sum()) if len(order) > k else None
    return {"n": int(len(ev)), "sessions": int(len(dm)), "avg": float(dm.mean()), "per_event": float(ev[col].mean()),
            "wo_best": wo(1), "wo_top2": wo(2), "best_share": (float(tot[order[0]] / total) if total > 0 else None),
            "day_t": day_t(dm.values), "best_day": str(order[0])}


def fmt(s):
    if not s.get("n"):
        return "n 0"
    f = lambda x: "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:+.2f}"
    sh = "n/a" if s["best_share"] is None else f"{100 * s['best_share']:.0f}%"
    return (f"n {s['n']} / {s['sessions']} | avg {f(s['avg'])} | per-ev {f(s['per_event'])} | w/o best {f(s['wo_best'])} | "
            f"w/o top2 {f(s['wo_top2'])} | share {sh} | day t {f(s['day_t'])}")


def cluster_ratio_t(ev, col="v", by="session"):
    """Per-event mean with a cluster-robust (linearised ratio estimator) standard error; clusters = `by`."""
    g = ev.groupby(by)[col].agg(["sum", "count"])
    n, G = g["count"].sum(), len(g)
    m = g["sum"].sum() / n
    u = g["sum"] - m * g["count"]
    se = math.sqrt(G / (G - 1) * (u ** 2).sum()) / n
    return float(m), float(m / se), G


def boot_p(dm, B=20000, seed=7):
    """one-sided bootstrap p of mean(day means) <= 0 (resampling sessions)"""
    rng = np.random.default_rng(seed)
    x = np.asarray(dm, float)
    idx = rng.integers(0, len(x), size=(B, len(x)))
    return float((x[idx].mean(axis=1) <= 0).mean())
