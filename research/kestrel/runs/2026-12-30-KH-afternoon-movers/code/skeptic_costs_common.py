# Educational only — not financial advice
"""KH-05 costs skeptic: shared helpers. Own ranking / statistics code; the LR8 / LR8-strict formulas are the ones the
KH-04 costs skeptic wrote from mcf/costs.py (imported, not re-written: ENG1-A, no new simulator family).
Sources: 2-year history bars / Live session bars (a bar study, NOT Live trades). Engine label of every R number:
"KH-04 bar-return event study with costs", 12:01 entry."""
from __future__ import annotations

import importlib.util
import json
import os
import sys

import numpy as np
import pandas as pd

S = "/home/user/kh05-scratch"
SK = f"{S}/sk_costs"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{RUN}/skeptic_costs"
REPO_ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
K4CODE = os.path.join(REPO_ROOT, "research", "kestrel", "runs", "2026-12-30-KH-repeat-movers", "code")
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
HEAD = "Educational only — not financial advice"
os.makedirs(SK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

_spec = importlib.util.spec_from_file_location("k4_skeptic_costs_common", os.path.join(K4CODE, "skeptic_costs_common.py"))
K4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K4)
lr8_vec, strict_vec, lr8_dollars, cost_model = K4.lr8_vec, K4.strict_vec, K4.lr8_dollars, K4.cost_model

F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F12 = ["rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist"]
PR = [c + "_pr" for c in F9 + F12]


def nw_t(v: np.ndarray, L: int = 5) -> float:
    """Carry t: Newey-West (Bartlett), 5 session lags, sessions in date order."""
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


def day_stats(df: pd.DataFrame, col: str, by: str = "session") -> dict:
    """One mean a session, then over sessions. 'w/o best' drops the HIGHEST session mean(s); best-day share = best
    session / sum (None when the sum is not positive); day t = t of session means; carry t = Newey-West 5 lags."""
    d = df[[by, col]].dropna()
    g = d.groupby(by)[col].mean()
    n, k = len(d), len(g)
    if k == 0:
        return {"n": 0, "sessions": 0}
    carry = nw_t(g.sort_index().to_numpy())
    v = np.sort(g.to_numpy())
    sd = v.std(ddof=1) if k > 1 else np.nan
    tot = v.sum()
    return {"n": int(n), "sessions": int(k), "avg": float(v.mean()),
            "wo_best": float(v[:-1].mean()) if k > 1 else np.nan,
            "wo_top2": float(v[:-2].mean()) if k > 2 else np.nan,
            "best_share": float(v[-1] / tot) if tot > 0 else None,
            "day_t": float(v.mean() / (sd / np.sqrt(k))) if sd and sd > 0 else np.nan,
            "carry_t": carry, "per_trade": float(d[col].mean())}


def ser_stats(s: pd.Series) -> dict:
    """Same statistics for a per-session series (index = session)."""
    return day_stats(s.dropna().rename("v").rename_axis("session").reset_index(), "v")


def fmt(st: dict, unit: str = "", dec: int = 3) -> str:
    if not st.get("n"):
        return "n 0"
    bs = "n/m" if st["best_share"] is None else f"{100 * st['best_share']:.0f}%"
    return (f"n {st['n']:,} / {st['sessions']} s | avg {st['avg']:+.{dec}f}{unit} | w/o best {st['wo_best']:+.{dec}f} | "
            f"w/o top2 {st['wo_top2']:+.{dec}f} | best-day share {bs} | day t {st['day_t']:+.2f} | carry t {st['carry_t']:+.2f} | "
            f"per-row {st['per_trade']:+.{dec}f}")


def rank_in_session(df: pd.DataFrame, score) -> pd.Series:
    """0-based rank within the session, highest score first, ties A-Z (the registered rule)."""
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "s": np.asarray(score, float)}, index=df.index)
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    return t.groupby("session").cumcount().reindex(df.index)


def load_block(block: str, extra: list[str] | None = None) -> pd.DataFrame:
    """The builder's table for one block with the frozen R1200 / R950 ranks and the morning-range rank.
    holdout -> the 'holdout' weights (fitted on all DEV); dev -> DEV-score sessions only, 'dev_fit' weights."""
    import pyarrow.parquet as pq
    f = f"{S}/universe12_{block}.parquet"
    names = set(pq.ParquetFile(f).schema_arrow.names)
    base = ["session", "symbol", "split", "dev_part", "tier", "gidx", "atr14", "adv20", "prev_close", "one_r", "side12",
            "m_e", "p_e", "pxcl", "mxcl", "validcl", "adjcl", "rawcl", "y", "y_up", "y_dn", "fresh", "carried", "am_y",
            "lev", "lev_inv", "fomc", "etb", "class_known", "ssr_prev", "ssr_am", "ssr12", "kind", "rng_am", "mv_950",
            "rng_am_q5", "atr_t3", "px_bucket", "adv_t", "hs_x_bp",
            "cost_lr8_bp", "cost_strict_bp", "cost_quote_bp", "cost_lr8_R", "cost_strict_R", "cost_quote_R",
            "tl_valid", "tl_stopped", "tl_gross_R", "tl_R_lr8", "tl_R_strict", "tl_R_quote", "tl_fill", "tl_stop_min",
            "ts_valid", "ts_stopped", "ts_gross_R", "ts_R_lr8", "ts_R_strict", "ts_R_quote", "ts_fill", "ts_stop_min",
            "aft_mv_u_atr", "aft_mv_d_atr", "aft_mdec_u", "aft_mdec_d", "aft_mext_u", "aft_mext_d",
            "aft_extpx_u", "aft_extpx_d", "aft_decpx_u", "aft_decpx_d", "aft_rank_u", "aft_rank_d",
            "c1159", "hi30", "lo30", "hi60", "lo60", "hi_am", "lo_am", "today_open", "c950"] + PR
    cols = [c for c in dict.fromkeys(base + (extra or [])) if c in names]
    u = pd.read_parquet(f, columns=cols)
    u["session"] = u.session.astype(str)
    if block == "dev":
        u = u[u.dev_part == "score"]
    else:
        assert u.session.min() >= "2026-06-01" and u.session.max() <= "2026-12-23"
    assert u.session.min() >= "2025-04-07"                                      # nothing near the locked block
    for c in ("y", "y_up", "y_dn", "fresh", "carried", "am_y", "lev", "etb", "ssr12", "ssr_am", "ssr_prev", "validcl", "fomc"):
        if c in u:
            u[c] = u[c].fillna(False).astype(bool)
    u = u.sort_values(["session", "symbol"]).reset_index(drop=True)
    Z = json.load(open(f"{RUN}/frozen/ranker_coefs.json"))["holdout" if block == "holdout" else "dev_fit"]["main"]
    for nm in ("R1200", "R950"):
        cf = Z[nm]
        cc = list(cf["coef"].keys())
        u["rk_" + nm] = rank_in_session(u, u[cc].values.astype(float) @ np.array([cf["coef"][c] for c in cc]) + cf["intercept"])
    u["rk_BMOV"] = rank_in_session(u, u.rng_am_pr.values)
    u["top"] = u.rk_R1200 < 50
    return u
