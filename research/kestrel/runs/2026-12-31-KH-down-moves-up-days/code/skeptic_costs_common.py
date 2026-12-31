# Educational only — not financial advice
"""KH-06 costs skeptic: shared helpers. Own loading / ranking / statistics; LR8 formulas imported from the KH-04
costs skeptic (written from mcf/costs.py; ENG1-A: no new simulator family).
Sources: 2-year history bars / Live session bars (a bar study, NOT Live trades). Engine label of every R number:
"KH-04 bar-return event study with costs" (short at the 09:51 open, 1R = 0.25 x ATR14, 1R stop, 90-minute exit).
Everything computed here is POST-HOC (the holdout was already scored once) and cannot pass anything."""
from __future__ import annotations

import importlib.util
import json
import os
import sys

import numpy as np
import pandas as pd

S = "/home/user/kh06-scratch"
SK = f"{S}/sk_costs"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{RUN}/skeptic_costs"
REPO_ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
K4CODE = os.path.join(REPO_ROOT, "research", "kestrel", "runs", "2026-12-30-KH-repeat-movers", "code")
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
HEAD = "Educational only — not financial advice"
LOCK_LO, LOCK_HI = "2024-11-01", "2025-02-28"
os.makedirs(SK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

_spec = importlib.util.spec_from_file_location("k4_skeptic_costs_common", os.path.join(K4CODE, "skeptic_costs_common.py"))
K4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K4)
lr8_vec, strict_vec, lr8_dollars, cost_model = K4.lr8_vec, K4.strict_vec, K4.lr8_dollars, K4.cost_model


def nw_t(v, L: int = 5) -> float:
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


def ser_stats(g: pd.Series, n: int | None = None) -> dict:
    """g = one value a session (index = session). w/o best drops the HIGHEST session(s)."""
    g = g.dropna()
    k = len(g)
    if k == 0:
        return {"n": 0, "sessions": 0}
    carry = nw_t(g.sort_index().to_numpy())
    v = np.sort(g.to_numpy())
    sd = v.std(ddof=1) if k > 1 else np.nan
    tot = v.sum()
    return {"n": int(n if n is not None else k), "sessions": int(k), "avg": float(v.mean()),
            "wo_best": float(v[:-1].mean()) if k > 1 else np.nan, "wo_top2": float(v[:-2].mean()) if k > 2 else np.nan,
            "best_share": float(v[-1] / tot) if tot > 0 else None,
            "day_t": float(v.mean() / (sd / np.sqrt(k))) if sd and sd > 0 else np.nan, "carry_t": carry}


def day_stats(df: pd.DataFrame, col: str) -> dict:
    d = df[["session", col]].dropna()
    st = ser_stats(d.groupby("session")[col].mean(), n=len(d))
    if st.get("n"):
        st["per_trade"] = float(d[col].mean())
    return st


def fmt(st: dict, dec: int = 3) -> str:
    if not st.get("n"):
        return "n 0"
    bs = "n/a" if st["best_share"] is None else f"{100 * st['best_share']:.0f}%"
    return (f"n {st['n']:,} / {st['sessions']} s | avg {st['avg']:+.{dec}f} | w/o best {st['wo_best']:+.{dec}f} | "
            f"w/o top2 {st['wo_top2']:+.{dec}f} | best-day share {bs} | day t {st['day_t']:+.2f} | carry t {st['carry_t']:+.2f}")


def rank_in_session(df: pd.DataFrame, score) -> pd.Series:
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "s": np.asarray(score, float)}, index=df.index)
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    return t.groupby("session").cumcount().reindex(df.index)


BASE = ["session", "symbol", "gidx", "split", "dev_part", "tier", "common", "etb", "lev_inv", "class_known", "kind",
        "one_r", "atr14", "adv20", "atr_pct", "prev_close", "hs_x_bp", "px_bucket", "adv_t", "or20_q5", "atr_t3", "mo_s",
        "y_dn950", "y_up950", "ssr950", "ssr_prev", "ssr_today950", "ssr_f", "shortable950", "m_e", "p_e", "px90", "mx90",
        "lo_pre_e", "c950", "today_open", "ret_pc", "gap_s", "valid90", "dn950_left_atr", "a950_mv_d_atr",
        "cost_lr8_bp", "cost_strict_bp", "cost_quote_bp", "cost_lr8_R", "cost_strict_R", "cost_quote_R",
        "ts_valid", "ts_stopped", "ts_gross_R", "ts_R_lr8", "ts_R_strict", "ts_R_quote", "ts_fill", "ts_stop_min",
        "tl_valid", "tl_stopped", "tl_gross_R", "tl_R_lr8", "tl_R_strict", "tl_R_quote", "tl_fill"]


def load_block(block: str, extra: list[str] | None = None) -> pd.DataFrame:
    """holdout -> frozen/ranker_coefs.json (fitted on all DEV); dev -> DEV-score sessions, analyst C's DEV-fit weights."""
    import pyarrow.parquet as pq
    f = f"{S}/universe06_{block}.parquet"
    names = set(pq.ParquetFile(f).schema_arrow.names)
    if block == "holdout":
        R = json.load(open(f"{RUN}/frozen/ranker_coefs.json"))["rankers"]
    else:
        R = json.load(open(f"{RUN}/analyst_c/ranker_coefs_devfit.json"))
    feats = sorted(set(R["RDN950"]["features"]) | set(R["RSF950"]["features"]))
    cols = [c for c in dict.fromkeys(BASE + feats + (extra or [])) if c in names]
    u = pd.read_parquet(f, columns=cols)
    u["session"] = u.session.astype(str)
    assert not ((u.session >= LOCK_LO) & (u.session <= LOCK_HI)).any() and u.session.min() >= "2025-03-01"   # locked block
    if block == "dev":
        u = u[u.dev_part == "score"]
        assert u.session.min() >= "2025-09-09" and u.session.max() <= "2026-05-21"
    else:
        assert u.session.min() >= "2026-06-01" and u.session.max() <= "2026-12-23"
    u["symbol"] = u.symbol.astype(str)
    for c in ("common", "etb", "lev_inv", "class_known", "y_dn950", "y_up950", "ssr950", "ssr_prev", "ssr_today950",
              "shortable950", "ts_valid", "ts_stopped", "tl_valid", "tl_stopped", "valid90"):
        u[c] = u[c].fillna(False).astype(bool)
    u = u.sort_values(["session", "symbol"]).reset_index(drop=True)
    for nm in ("RDN950", "RSF950"):
        fc = R[nm]["features"]
        u["rk_" + nm] = rank_in_session(u, u[fc].to_numpy(float) @ np.asarray([R[nm]["coef"][c] for c in fc] if isinstance(R[nm]["coef"], dict) else R[nm]["coef"]) + R[nm]["intercept"])
    u = u.drop(columns=[c for c in feats if c not in ("ssr_f",)])
    u["top"] = u.rk_RDN950 < 50
    u["ev"] = u.top & u.shortable950 & u.ts_valid                      # C1 events
    fill = np.nan_to_num(u.ts_fill.to_numpy(float))
    u["ts_R_shB"] = u.ts_R_quote - (np.maximum(0.02, 7.2e-4 * u.p_e) + np.where(u.ts_stopped, 3e-4 * fill, 0.0)) / u.one_r
    return u


def sessions() -> pd.DataFrame:
    s = pd.read_csv(f"{RUN}/build/sessions.csv").set_index("session")
    d = pd.read_csv(f"{RUN}/build/daytype_holdout.csv").set_index("session")
    s.loc[d.index, "expost_type"] = d.expost_type
    return s
