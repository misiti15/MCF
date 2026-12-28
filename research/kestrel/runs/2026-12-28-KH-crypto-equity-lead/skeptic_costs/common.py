"""KH-03 costs skeptic - shared helpers. Educational only - not financial advice.

Bar study on the builder's tables in /home/user/kh03-scratch (2-year history bars / Live session bars). Not Live
trades, not the MCF backtest engine. Every number made with these helpers is a ROBUSTNESS CHECK on the three frozen
cells; no new cell is defined here.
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
}
SETS = dict(GROUPS)
SETS["STK"] = GROUPS["EX"] + GROUPS["MIN"] + GROUPS["TRE"]
SETS["ETH"] = ["BMNR", "SBET", "ETHU", "COIN", "HOOD"]
GROUP_OF = {s: g for g, v in GROUPS.items() for s in v}
GROUP_OF["ETHU"] = "LEV"
# frozen cells (FROZEN.md): key -> (def_id, follower set, horizon, min followers)
FROZEN = {
    "P0 (cell 2)": ("IBIT_1m_K3", "STK", 15, 3),
    "cell 22": ("ETHA_1m_K3", "ETH", 5, 2),
    "cell 7": ("IBIT_1m_K4", "STK", 5, 3),
}
NMIN = 390


def day_t(x) -> float:
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def tstats(df: pd.DataFrame, col: str) -> dict:
    """Per-trade average with the session as the cluster (Analyst B / score_frozen.py tstats): day t = t of the
    per-session means; w/o best day / top 2 = per-trade average without the sessions with the largest summed value."""
    ev = df[["session", col]].dropna()
    ev = ev[np.isfinite(ev[col].astype(float))]
    if not len(ev):
        return {"n": 0, "sessions": 0, "avg": np.nan, "wo_best": np.nan, "wo_top2": np.nan, "best_share": np.nan,
                "day_t": np.nan, "avg_day": np.nan}
    g = ev.groupby("session")[col]
    dm, tot, cnt = g.mean(), g.sum(), g.count()
    order = tot.sort_values(ascending=False).index
    total = float(tot.sum())

    def wo(k):
        if len(order) <= k:
            return np.nan
        keep = order[k:]
        return float(tot[keep].sum() / cnt[keep].sum())

    return {"n": int(len(ev)), "sessions": int(len(dm)), "avg": float(ev[col].mean()), "avg_day": float(dm.mean()),
            "wo_best": wo(1), "wo_top2": wo(2),
            "best_share": (float(tot[order[0]] / total) if total > 0 else np.nan), "day_t": day_t(dm.values)}


def fmt(s: dict, d: int = 3) -> str:
    bs = "n/a" if not np.isfinite(s["best_share"]) else f"{100 * s['best_share']:.0f}%"
    return (f"n {s['n']:>5} / {s['sessions']:>3}  avg {s['avg']:+.{d}f}  w/o best {s['wo_best']:+.{d}f}  "
            f"w/o top2 {s['wo_top2']:+.{d}f}  best-day share {bs:>4}  day t {s['day_t']:+.2f}")


def load(split: str, name: str = "rows") -> pd.DataFrame:
    d = pd.read_parquet(f"{S}/{name}_{split}.parquet")
    assert set(d["split"]) == {split}
    assert d.session.min() >= "2025-03-31", d.session.min()          # nothing before the first DEV session
    return d


def cell_rows(rows: pd.DataFrame, shocks: pd.DataFrame, def_id: str, sset: str, h: int, minf: int,
              delay: int = 2) -> pd.DataFrame:
    """Follower-rows of the cell's events exactly as holdout/score_frozen.py cell_rows."""
    ev = shocks[(shocks.def_id == def_id) & (shocks[f"n_valid_{sset}_{h}"] >= minf)].event_id
    r = rows[(rows.def_id == def_id) & (rows.delay == delay) & rows.event_id.isin(ev) & rows[f"valid_{h}"].astype(bool)]
    return r[r.symbol.isin(SETS[sset])].copy()


_BARS: dict = {}


def bars(day: str) -> dict:
    """The builder's reduced 1-minute grid for one session: dict sym -> row index, plus O/H/L/C/V [30 x 390]."""
    if day not in _BARS:
        if len(_BARS) > 40:
            _BARS.clear()
        z = np.load(f"{S}/bars/{day}.npz", allow_pickle=True)
        _BARS[day] = {"ix": {str(s): i for i, s in enumerate(z["syms"])}, "O": z["O"], "H": z["H"], "L": z["L"],
                      "C": z["C"], "V": z["V"]}
    return _BARS[day]


# ---------------------------------------------------------------------------------------------------- cost formulas
# LR8 rates copied from config/default.yaml costs.live_model on origin/claude/intraday-trading-system-witis4
# (read 2026-12-28): entry 1 bp; market exit max($0.01, 1 bp); stop exit max($0.02, 4 bp); SEC $20.60 per $1M sold
# from 2026-04-04 ($0 before); TAF $0.000166 / share sold in 2025, $0.000195 from 2026-01-01; CAT $0.00005 / share
# / side. Written out here independently of the builder's lr8_parts.
def lr8_fees(p, day: str):
    sec = 20.60e-6 if day >= "2026-04-04" else 0.0
    taf = 0.000195 if day >= "2026-01-01" else 0.000166
    return sec * p + taf + 2 * 0.00005


def lr8_entry(p):
    return 1e-4 * p


def lr8_mkt_exit(p):
    return np.maximum(0.01, 1e-4 * p)


def lr8_stop_exit(p):
    return np.maximum(0.02, 4e-4 * p)


def strict_total(p):
    return 2 * (0.01 + 1e-4 * p) + 1.4e-4 * p
