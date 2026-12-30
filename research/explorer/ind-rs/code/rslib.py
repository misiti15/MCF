"""I5 helpers shared by t1 / t1_ret1 / t1_added / t2 / t2_score / t2_forward / t4 / t4_models (on top of ielib.py, which is I1's, unchanged).
Educational only - not financial advice.
  load(pack)        ielib.Pack + a check that the pack's meta.json carries the I5 lists (PREREG.md); the reading lists are always read from meta.json, never typed again.
  DRY               env DRY=1 = CODE TEST ONLY on a tiny sample pack: the sessions are given made-up month labels (first half "2025-08" = training only, then "2026-11",
                    "2026-12"), so ielib's month folds run with 2 small folds; boosting rounds and leaf sizes are shrunk in t2.py. A DRY number is never a result.
  holm(p, m=15)     Holm step-down p-values with the family size fixed at m (15 readings), also when fewer than m tests are in the table (the strict side).
  robust(g, z, day, tick)   for a skill = sum(g) / sum(z) (g = loss of the baseline minus loss of the model, z = loss of the baseline, per row):
                    the day-and-ticker t (two-way clustered: var_day + var_ticker - var_row, as ../../ind-vwap/code/skeptic_t1_score.py) and the skill without the top 2 days.
  name_class(pk)    0 = single stock (155), 1 = plain ETF (34), 2 = leveraged or inverse (11) per symbol, from results/name_class.csv (fixed before any score).
  joint(...)        the "does it add to X?" table of I1's t1_added.py: 20 training-quantile bins of X x the reading's Bin1 cells, shrunk k=2000 to the X-only table."""
import os
from pathlib import Path
import numpy as np, pandas as pd
import ielib as L
DRY = bool(os.environ.get("DRY"))
NC = ["single stock", "plain ETF", "leveraged / inverse"]
META_KEYS = ("rs", "rs_new", "rs_own", "rs_cat", "rs_ref", "no_rs", "rs_ctl", "own_leg", "t2", "legs", "hilo_first", "micro", "ctx", "base", "dates", "symbols", "g0")


def load(pack):
    pk = L.Pack(pack); m = pk.m; assert all(k in m for k in META_KEYS), "not an I5 pack (build_rs.py)"; assert len(m["rs"]) == 15 and len(m["rs_new"]) == 13 and len(m["rs_ref"]) == 6 and len(m["rs_ctl"]) == 6 and len(m["own_leg"]) == 13
    if DRY:
        nd = len(pk.dates); a = max(1, nd // 2); b = a + max(1, (nd - a) // 2); assert nd >= 3; pk.month = np.array(["2025-08"] * a + ["2026-11"] * (b - a) + ["2026-12"] * (nd - b))
        print(f"*** DRY=1: code test only, made-up folds on {nd} sample sessions; no number below is a result ***", flush=True)
    else: assert pk.dates[-1] <= os.environ.get("MAXDATE", "2026-12-24"), "main pack must be built with END=2026-12-24 (PREREG); the forward pack is read by t2_forward.py only"
    return pk


def holm(p, m=15):
    p = np.asarray(p, float); o = np.argsort(p); h = np.full(len(p), np.nan); h[o] = np.minimum(1, np.maximum.accumulate(p[o] * np.maximum(m - np.arange(len(p)), 1))); return h


def robust(g, z, day, tick):
    def cl(k):
        u, j = np.unique(k, return_inverse=True); a, b = np.bincount(j, g), np.bincount(j, z); s = a.sum() / b.sum(); e = a - s * b; G = len(u); return s, (e ** 2).sum() * G / max(G - 1, 1) / b.sum() ** 2, a, b
    s, vd, a, b = cl(day); _, vt, _, _ = cl(tick); vr = ((g - s * z) ** 2).sum() / z.sum() ** 2; w = np.argsort(-a)[2:]
    return dict(t_day_ticker=s / max(vd + vt - vr, 1e-30) ** .5, wo_top2_days=100 * a[w].sum() / b[w].sum() if len(w) else np.nan)


def name_class(pk):
    c = pd.read_csv(Path(__file__).parents[1] / "results" / "name_class.csv").set_index("symbol").name_class.map({"single_stock": 0, "plain_etf": 1, "leveraged_or_inverse": 2})
    assert set(pk.sym) == set(c.index) and c.notna().all() and (np.bincount(c.to_numpy(int)) == [155, 34, 11]).all(); return c.reindex(pk.sym).to_numpy(int)


def folds_pos(pk):
    """ielib folds as (month, slice of train, slice of test) in positions of pk.valid"""
    V = pk.valid; return [(m, slice(np.searchsorted(V, a[0]), np.searchsorted(V, a[-1]) + 1), slice(np.searchsorted(V, b[0]), np.searchsorted(V, b[-1]) + 1)) for m, a, b in pk.folds()]


def joint(FO, T0, T1, y, r, x, cat, K=2000):
    """walk-forward P(up) of the joint table (20 bins of r) x (cells of x) and of the r-only table, on the test positions T0..T1. y, r, x are aligned with pk.valid.
    Rows with a NaN label are not fitted on (their prediction is still written and dropped by the scorer)."""
    p, p0 = np.full(T1 - T0, np.nan), np.full(T1 - T0, np.nan)
    for _, a, b in FO:
        k = np.isfinite(y[a]); ra, xa, ya = r[a][k], x[a][k], y[a][k]; M = L.Bin1(20, K).fit(ra, ya); X = L.Bin1(20, K, cat).fit(xa, ya); n, w = len(M.t), len(X.t)
        c = M.code(ra) * w + X.code(xa); t = (np.bincount(c, ya, n * w) + K * np.repeat(M.t, w)) / (np.bincount(c, minlength=n * w) + K)
        s = slice(b.start - T0, b.stop - T0); j = M.code(r[b]); p[s] = t[j * w + X.code(x[b])]; p0[s] = M.t[j]
    return p, p0


def paired_row(p, p0, y, day, tick, **tag):
    """skill of p over p0 on the rows with a label: Brier (+ day-clustered t, CI, without best day / top 2 days, day-and-ticker t) and log-loss"""
    from scipy import stats
    k = np.isfinite(y) & np.isfinite(p) & np.isfinite(p0); p, p0, y, d, t = p[k], p0[k], y[k], day[k], tick[k]; (B, G), (B0, G0) = L.bl(p, y), L.bl(p0, y); s = L.skill(B, B0, d)
    return dict(tag, **s, p2=2 * stats.t.sf(abs(s["t"]), max(s["days"] - 1, 1)), ll_skill=L.skill(G, G0, d)["skill"], **robust(B0 - B, B0, d, t))
