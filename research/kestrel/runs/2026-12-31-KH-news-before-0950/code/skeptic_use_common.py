# Educational only — not financial advice
"""KH-10 skeptic USE (usability / costs): shared helpers. Own loading, own top-k and own statistics; the matcher
(analyst_b_match.match) and the LR8 formulas (KH-04 costs skeptic, written from mcf/costs.py) are imported.
Source of every number: bar study on Live session bars + live-ingested news stamps (NOT Live trades).
Everything here is POST-HOC (the HOLDOUT was already scored once) and cannot pass anything. No simulator: the only
cost numbers are a round-trip LR8 / LR8-strict cost LINE set beside a direction-free move size."""
from __future__ import annotations

import importlib.util
import os
import sys

import numpy as np
import pandas as pd

S = "/home/user/kh10-scratch"
SK = f"{S}/sk_use"
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
OUT = f"{RUN}/skeptic_use"
REPO_ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
HEAD = "Educational only — not financial advice"
for p in (HERE, REPO_ROOT):
    if p not in sys.path:
        sys.path.insert(0, p)
os.makedirs(SK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

_spec = importlib.util.spec_from_file_location(
    "k4c", os.path.join(REPO_ROOT, "research", "kestrel", "runs", "2026-12-30-KH-repeat-movers", "code", "skeptic_costs_common.py"))
K4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K4)
lr8_vec, strict_vec = K4.lr8_vec, K4.strict_vec


def nw_t(v, L: int = 3) -> float:
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    n = len(v)
    if n < 3:
        return np.nan
    e = v - v.mean()
    s = (e * e).sum() / n
    for k in range(1, min(L, n - 1) + 1):
        s += 2 * (1 - k / (L + 1)) * (e[k:] * e[:-k]).sum() / n
    return float(v.mean() / np.sqrt(s / n)) if s > 0 else np.nan


def ser_stats(g: pd.Series, n=None) -> dict:
    g = g.dropna().sort_index()
    k = len(g)
    if k < 3:
        return {"n": int(n or k), "sessions": int(k)}
    carry = nw_t(g.to_numpy())
    v = np.sort(g.to_numpy())
    sd = v.std(ddof=1)
    tot = v.sum()
    return {"n": int(n if n is not None else k), "sessions": int(k), "avg": float(v.mean()), "wo_best": float(v[:-1].mean()),
            "wo_top2": float(v[:-2].mean()), "best_share": float(v[-1] / tot) if tot > 0 else None,
            "day_t": float(v.mean() / (sd / np.sqrt(k))) if sd > 0 else np.nan, "carry_t": carry,
            "pos": int((v > 0).sum())}


def fmt(st: dict, dec: int = 2) -> str:
    if "avg" not in st:
        return f"n {st.get('n', 0)} / {st.get('sessions', 0)} s (thin)"
    bs = "n/a" if st["best_share"] is None else f"{100 * st['best_share']:.0f}%"
    return (f"n {st['n']:,} / {st['sessions']} s | avg {st['avg']:+.{dec}f} | w/o best {st['wo_best']:+.{dec}f} | w/o top2 "
            f"{st['wo_top2']:+.{dec}f} | best-day share {bs} | day t {st['day_t']:+.2f} | carry t {st['carry_t']:+.2f} | + days {st['pos']}/{st['sessions']}")


def topk(df: pd.DataFrame, score, k: int) -> np.ndarray:
    """Own top-k: score descending, ties A-Z, per session. Returns a bool mask in df's row order."""
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "s": np.asarray(score, float)})
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    r = t.groupby("session").cumcount()
    return (r.reindex(range(len(df))) < k).to_numpy()


def recall(df, mask, ycol="y") -> pd.Series:
    y = df[ycol].to_numpy(float)
    return 100 * pd.Series(y * mask).groupby(df.session.values).sum() / pd.Series(y).groupby(df.session.values).sum()


def load(block: str) -> pd.DataFrame:
    f = f"{S}/locked/universe10_holdout.parquet" if block == "holdout" else f"{S}/universe10_dev.parquet"
    u = pd.read_parquet(f)
    u["session"] = u.session.astype(str)
    u["symbol"] = u.symbol.astype(str)
    assert u.session.min() >= "2026-10-20" and u.session.max() <= "2026-12-23"      # no locked block, no forward block
    u = u.sort_values(["session", "symbol"]).reset_index(drop=True)
    d = []
    for s in sorted(u.session.unique()):
        x = pd.read_parquet(f"{S}/daily/{s}.parquet", columns=["symbol", "high", "low", "close", "m_e", "p_e", "px90", "mx90", "pxcl", "mxcl"])
        x["session"] = s
        d.append(x)
    d = pd.concat(d, ignore_index=True)
    d["symbol"] = d.symbol.astype(str)
    u = u.merge(d, on=["session", "symbol"], how="left", validate="1:1")
    u["valid_e"] = (u.m_e == 21) & u.p_e.notna() & u.pxcl.notna() & u.px90.notna()
    u["one_r"] = 0.25 * u.atr14
    # direction-free readings (NOT known at 09:50; sizes only, no side, no trade)
    u["rx_atr"] = (np.maximum(u.high - u.hi20, 0) + np.maximum(u.lo20 - u.low, 0)) / u.atr14      # range expansion beyond the 09:30-09:50 range
    u["abs_cl_bp"] = 1e4 * (u.pxcl - u.p_e).abs() / u.p_e                                           # |09:51 open -> 15:54|
    u["abs_90_bp"] = 1e4 * (u.px90 - u.p_e).abs() / u.p_e                                           # |09:51 open -> 11:21|
    u["abs_cl_R"] = (u.pxcl - u.p_e).abs() / u.one_r
    u["abs_90_R"] = (u.px90 - u.p_e).abs() / u.one_r
    u["best_atr"] = np.maximum(u.a950_mv_u_atr, u.a950_mv_d_atr)                                     # catalogue move, best decision point (hindsight)
    # round-trip cost line per share (time exit, no stop): mean of the long and the short side
    cl = np.zeros(len(u)); cs = np.zeros(len(u))
    for s, ix in u.groupby("session").indices.items():
        e, x = u.p_e.to_numpy(float)[ix], u.pxcl.to_numpy(float)[ix]
        st = np.zeros(len(ix), bool)
        cl[ix] = 0.5 * (lr8_vec(np.ones(len(ix)), e, x, st, s) + lr8_vec(-np.ones(len(ix)), e, x, st, s))
        cs[ix] = strict_vec(e, x, st)
    u["lr8_bp"] = 1e4 * cl / u.p_e
    u["strict_bp"] = 1e4 * cs / u.p_e
    u["lr8_R"] = cl / u.one_r
    u["strict_R"] = cs / u.one_r
    u["shortable"] = u.class_known & u.common & u.etb & ~u.lev_inv
    return u
