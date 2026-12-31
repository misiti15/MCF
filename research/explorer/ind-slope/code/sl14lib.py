"""I9 (slope / trend) helpers shared by t1.py, t1_added.py, t4.py, t4_models.py (on top of ielib.py, which is I1's file, unchanged).
Educational only - not financial advice.
  load(pack)        ielib.Pack + a check that meta.json carries the I9 lists (PREREG.md; build_slope.py). The reading lists are always read from meta.json, never typed again.
                    Without DRY=1 a pack with fewer than 300 sessions is refused (a sample pack can never be scored with real labels).
  DRY               env DRY=1 = CODE TEST ONLY on the small sample pack:
                      (1) every outcome array (next-bar moves, up labels, first-minute move) is SHUFFLED WITHIN DAY among the valid rows, with one fixed permutation
                          (seed 0), so no number can say anything about a slope reading; extra label arrays go through dry_labels(pk, a);
                      (2) the sessions get made-up month labels (2 x "2025-08" = training only, 1 x "2026-11", the rest "2026-12"; the same as t2.py) so ielib's month folds run.
  resdir(path)      makes the results folder; under DRY=1 it must lie outside the repo (a dry run may never write into results/).
                    A DRY number is never a result; the scripts print "ran (DRY)" in place of scores.
  full_dec(pk)      True if December 2026 counts as a full month (pack ends 2026-12-30 or later; PREREG "Data"). PART = the part month's label or None.
  holm(p, m=15)     Holm step-down p-values, family fixed at 15.
  robust(...)       the day-and-ticker t and the skill without the top 2 days: the formula of ../../ind-rs/code/rslib.py `robust`, copied (that module asserts an I5 pack on load).
  name_class(pk)    0 = single stock, 1 = plain ETF, 2 = leveraged or inverse, from ../../ind-rs/results/name_class.csv (env NAME_CLASS overrides the path).
  joint(...)        "does it add to X?": 20 training-quantile bins of X x the reading's Bin1 cells, shrunk k=2000 to the X-only table (I1's t1_added.py, I5's rslib.joint).
  paired_row(...)   skill of p over p0 with the day-clustered t, CI, without best day / top 2 days, day-and-ticker t, log-loss, and the same on the sessions to 12-24."""
import os
from pathlib import Path
import numpy as np, pandas as pd
import ielib as L
DRY = os.environ.get("DRY") == "1"
NC = ["single stock", "plain ETF", "leveraged / inverse"]
META_KEYS = ("sl", "sl_new", "sl_own", "sl_cat", "sl_unsigned", "sl_ref", "sl_ctl", "no_slope", "t2", "base", "dates", "symbols", "g0")
SRC = "2-year backtest"; QBAR = 3.73; CUT1224 = "2026-12-24"
DRYMSG = "*** DRY=1: CODE TEST ONLY. Outcome labels are shuffled within day and the folds are made up: every score is meaningless and none is a result ***"


def load(pack):
    pk = L.Pack(pack); m = pk.m; assert all(k in m for k in META_KEYS), "not an I9 pack (build_slope.py)"
    assert len(m["sl"]) == 15 and len(m["sl_new"]) == 13 and len(m["sl_ref"]) == 3 and m["sl_ctl"] == ["lag1_lr6"] and m["sl_unsigned"] == ["u_lr6"] and len(m["sl_cat"]) == 2
    assert pk.dates[0] >= "2025-03-03", "locked block / earlier data must never be read"
    pk.real_month = pk.month.copy()
    if DRY:
        nd = len(pk.dates); assert 5 <= nd <= 60, "DRY=1 is for the small sample pack only"; pk.month = np.array(["2025-08"] * 2 + ["2026-11"] + ["2026-12"] * (nd - 3))     # the same made-up folds as t2.py
        rng = np.random.default_rng(0); w = 121 * len(pk.sym); perm = np.arange(int(np.prod(pk.shape))); V = pk.valid; cut = np.searchsorted(V, np.arange(nd + 1) * w)
        for d in range(nd): v = V[cut[d]:cut[d + 1]]; perm[v] = rng.permutation(v)
        pk.dry_perm = perm
        for h in (1, 2, 3): pk.ret[h] = pk.ret[h][perm]; pk.up[h] = pk.up[h][perm]
        pk.skip = pk.skip[perm]; pk.y = pk.up[1]; assert np.array_equal(pk.valid, np.flatnonzero(np.isfinite(pk.ret[1])))
        print(DRYMSG, f"({nd} sample sessions)", flush=True)
    else: assert len(pk.dates) >= 300, "this is not the full pack: a sample pack may only be run with DRY=1 (blindness, PREREG)"
    return pk


def resdir(path):
    r = Path(path).resolve(); assert not (DRY and Path(__file__).resolve().parents[4] in r.parents), "DRY=1 needs a scratch RESULTS_DIR outside the repo"; r.mkdir(exist_ok=True, parents=True); return r


def dry_labels(pk, a):
    """under DRY=1 apply the same within-day permutation to one more label array (flat, pack grid); otherwise unchanged"""
    return a[pk.dry_perm] if DRY else a


def full_dec(pk): return (not DRY) and pk.dates[-1] >= "2026-12-30"
def part_month(pk): return None if full_dec(pk) else "2026-12"


def holm(p, m=15):
    p = np.asarray(p, float); o = np.argsort(p); h = np.full(len(p), np.nan); h[o] = np.minimum(1, np.maximum.accumulate(p[o] * np.maximum(m - np.arange(len(p)), 1))); return h


def robust(g, z, day, tick):
    def cl(k):
        u, j = np.unique(k, return_inverse=True); a, b = np.bincount(j, g), np.bincount(j, z); s = a.sum() / b.sum(); e = a - s * b; G = len(u); return s, (e ** 2).sum() * G / max(G - 1, 1) / b.sum() ** 2, a, b
    s, vd, a, b = cl(day); _, vt, _, _ = cl(tick); vr = ((g - s * z) ** 2).sum() / z.sum() ** 2; w = np.argsort(-a)[2:]
    return dict(t_day_ticker=s / max(vd + vt - vr, 1e-30) ** .5, wo_top2_days=100 * a[w].sum() / b[w].sum() if len(w) else np.nan)


def name_class(pk):
    f = Path(os.environ.get("NAME_CLASS", Path(__file__).resolve().parents[2] / "ind-rs" / "results" / "name_class.csv"))
    c = pd.read_csv(f).set_index("symbol").name_class.map({"single_stock": 0, "plain_etf": 1, "leveraged_or_inverse": 2})
    assert set(pk.sym) <= set(c.index) and c.notna().all(), "name_class.csv does not cover the pack's names"; return c.reindex(pk.sym).to_numpy(int)


def folds_pos(pk):
    """ielib folds as (month, slice of train, slice of test) in positions of pk.valid; training always ends on an earlier session than the test month"""
    V = pk.valid; F = [(m, slice(np.searchsorted(V, a[0]), np.searchsorted(V, a[-1]) + 1), slice(np.searchsorted(V, b[0]), np.searchsorted(V, b[-1]) + 1)) for m, a, b in pk.folds()]
    for m, a, b in F: assert pk.day[a.stop - 1] < pk.day[b.start]
    assert all(F[i][2].stop == F[i + 1][2].start for i in range(len(F) - 1)); return F


def bin1(F, T0, T1, x, y, cat, K=2000, nb=20):
    """walk-forward Bin1: probabilities, training base rate and bin codes on the test positions (rows with a NaN label are not fitted on and are dropped by the scorer)"""
    p, b0 = np.full(T1 - T0, np.nan), np.full(T1 - T0, np.nan); c = np.zeros(T1 - T0, np.int16)
    for _, a, b in F:
        k = np.isfinite(y[a]); M = L.Bin1(nb, K, cat).fit(x[a][k], y[a][k]); s = slice(b.start - T0, b.stop - T0); c[s] = M.code(x[b]); p[s] = M.t[c[s]]; b0[s] = M.base
    return p, b0, c


def joint(F, T0, T1, y, r, x, cat, K=2000):
    """walk-forward P(up) of the joint table (20 bins of r) x (cells of x) and of the r-only table, on the test positions T0..T1. y, r, x are aligned with pk.valid."""
    p, p0 = np.full(T1 - T0, np.nan), np.full(T1 - T0, np.nan)
    for _, a, b in F:
        k = np.isfinite(y[a]); ra, xa, ya = r[a][k], x[a][k], y[a][k]; M = L.Bin1(20, K).fit(ra, ya); X = L.Bin1(20, K, cat).fit(xa, ya); n, w = len(M.t), len(X.t)
        c = M.code(ra) * w + X.code(xa); t = (np.bincount(c, ya, n * w) + K * np.repeat(M.t, w)) / (np.bincount(c, minlength=n * w) + K)
        s = slice(b.start - T0, b.stop - T0); j = M.code(r[b]); p[s] = t[j * w + X.code(x[b])]; p0[s] = M.t[j]
    return p, p0


def paired_row(p, p0, y, day, tick, dates=None, **tag):
    """skill of p over p0 on the rows with a label (2-year backtest bars): Brier (+ day-clustered t, 95% CI, without best day / top 2 days, day-and-ticker t), log-loss,
    and, when `dates` (the pack's session dates) is given, the same Brier skill on the sessions to 2026-12-24 only (the I1-I7 comparison rows; same predictions, no refit)."""
    from scipy import stats
    k = np.isfinite(y) & np.isfinite(p) & np.isfinite(p0); p, p0, y, d, t = p[k], p0[k], y[k], day[k], tick[k]; (B, G), (B0, G0) = L.bl(p, y), L.bl(p0, y); s = L.skill(B, B0, d); g = L.skill(G, G0, d)
    r = dict(tag, source=SRC, brier_skill=s["skill"], lo=s["lo"], hi=s["hi"], se=s["se"], t=s["t"], p2=2 * stats.t.sf(abs(s["t"]), max(s["days"] - 1, 1)) if np.isfinite(s["t"]) else np.nan, **robust(B0 - B, B0, d, t),
             wo_best_day=s["wo_best_day"], best_day_share=s["best_day_share"], days_better=s["days_better"], ll_skill=g["skill"], ll_lo=g["lo"], ll_hi=g["hi"], n=s["n"], days=s["days"])
    if dates is not None:
        u = np.asarray(dates)[d] <= CUT1224
        if u.sum() > 1: a = L.skill(B[u], B0[u], d[u]); r.update(skill_to1224=a["skill"], lo_to1224=a["lo"], hi_to1224=a["hi"], t_to1224=a["t"], days_to1224=a["days"], **{f"{q}_to1224": w for q, w in robust((B0 - B)[u], B0[u], d[u], t[u]).items()})
    return r


def add_holm(R, mask, bar=True):
    """Holm over 15 inside the rows of `mask` (must be the 15 readings); pass = Holm p < .05 and skill > 0; the queue bars on the day-clustered t"""
    from scipy import stats
    assert mask.sum() == 15; R.loc[mask, "p_holm"] = holm(R.loc[mask, "p2"].to_numpy(), 15); R["pass_holm"] = (R.p_holm < .05) & (R.brier_skill > 0)
    if bar: q300 = float(stats.t.isf(.025 / 300, max(int(R.loc[mask, "days"].max()) - 1, 2))); R["pass_queue_bar"] = mask & (R.t >= QBAR); R["pass_queue_bar_20x15"] = mask & (R.t >= q300); R["queue_bar_20x15_t"] = q300
    return R
