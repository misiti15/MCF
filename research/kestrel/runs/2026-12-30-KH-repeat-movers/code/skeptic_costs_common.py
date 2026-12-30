# Educational only — not financial advice
"""KH-04 costs skeptic: shared helpers (own code; nothing imported from the builder or the analysts).
Sources: 2-year history bars / Live session bars (a bar study, NOT Live trades). Engine label of every R number:
"KH-04 bar-return event study with costs"."""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

S = "/home/user/kh04-scratch"
SK = f"{S}/sk_costs"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{RUN}/skeptic_costs"
REPO_ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

HEAD = "Educational only — not financial advice"


def day_stats(df: pd.DataFrame, col: str, by: str = "session") -> dict:
    """The registered statistics: one mean a session, then over sessions. 'w/o best' drops the HIGHEST session
    value(s); best-day share = best session / sum (None when the sum is not positive); day t = t of session means."""
    d = df[[by, col]].dropna()
    g = d.groupby(by)[col].mean().sort_values()
    n, k = len(d), len(g)
    if k == 0:
        return {"n": 0, "sessions": 0}
    v = g.to_numpy()
    sd = v.std(ddof=1) if k > 1 else np.nan
    tot = v.sum()
    return {"n": int(n), "sessions": int(k), "avg": float(v.mean()),
            "wo_best": float(v[:-1].mean()) if k > 1 else np.nan,
            "wo_top2": float(v[:-2].mean()) if k > 2 else np.nan,
            "best_share": float(v[-1] / tot) if tot > 0 else None,
            "day_t": float(v.mean() / (sd / np.sqrt(k))) if sd and sd > 0 else np.nan,
            "per_trade": float(d[col].mean())}


def fmt(st: dict, unit: str = "", dec: int = 3) -> str:
    if not st.get("n"):
        return "n 0"
    bs = "n/m" if st["best_share"] is None else f"{100 * st['best_share']:.1f}%"
    return (f"n {st['n']:,} / {st['sessions']} s | avg {st['avg']:+.{dec}f}{unit} | w/o best {st['wo_best']:+.{dec}f} | "
            f"w/o top2 {st['wo_top2']:+.{dec}f} | best-day share {bs} | day t {st['day_t']:+.2f} | per-trade {st['per_trade']:+.{dec}f}")


# ---------------------------------------------------------------------------------------------------- costs
_MODEL = {}


def cost_model() -> dict:
    if "m" not in _MODEL:
        import yaml
        cfg = yaml.safe_load(open(os.path.join(REPO_ROOT, "config", "default.yaml")))
        _MODEL["m"] = cfg["costs"]["live_model"]
        _MODEL["shadow"] = cfg.get("shadow") or {}
    return _MODEL["m"]


def lr8_dollars(side: int, entry: float, exit_px: float, stopped: bool, day: str, qty: float = 100.0) -> float:
    """LR8 $ per share straight from mcf.costs.lot_costs (the reference; slow, used on samples)."""
    from mcf.costs import lot_costs
    parts = [(qty, exit_px, "stop" if stopped else "timestop")]
    return lot_costs(side, entry, qty, parts, None, day, cost_model())["total"] / qty


def lr8_vec(side: np.ndarray, entry: np.ndarray, exit_px: np.ndarray, stopped: np.ndarray, day: str) -> np.ndarray:
    """LR8 per share, vectorised, written from the mcf/costs.py docstring + lot_costs: entry 1 bp of the entry price;
    exit = stop: max($0.02, 4 bp x exit price) / market: max($0.01, 1 bp x exit price); SEC on the SELL notional (a
    long sells at the exit, a short sells at the entry); TAF per share sold; CAT per share per side (two sides).
    Differences from the builder: exit-slip and SEC use the real exit price, not the entry price."""
    from mcf.costs import rate_on
    m = cost_model()
    f = m["fees"]
    sec = rate_on(f["sec_per_million"], day).get("rate", 0.0) / 1e6
    taf = float(rate_on(f["taf"], day).get("per_share", 0.0))
    cat = float(rate_on(f["cat"], day).get("per_share_side", 0.0))
    ent = m["entry_bps"] * entry / 1e4
    ex = np.where(stopped, np.maximum(m["stop_min_per_share"], m["stop_bps"] * exit_px / 1e4),
                  np.maximum(m["market_exit_min_per_share"], m["market_exit_bps"] * exit_px / 1e4))
    sell_px = np.where(side > 0, exit_px, entry)
    return ent + ex + sec * sell_px + taf + 2 * cat


def strict_vec(entry: np.ndarray, exit_px: np.ndarray, stopped: np.ndarray) -> np.ndarray:
    """LR8-strict as registered: 2 x ($0.01 + 1 bp) + 1.4 bp of the entry price; a stop pays max($0.02, 4 bp of the
    fill) on top."""
    return 2 * (0.01 + 1e-4 * entry) + 1.4e-4 * entry + np.where(stopped, np.maximum(0.02, 4e-4 * exit_px), 0.0)
