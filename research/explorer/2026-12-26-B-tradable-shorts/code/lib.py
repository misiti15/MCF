"""B13 shared scoring code: loading, exclusions, statistics. Definitions = PREREG.md. Env B13_DATA (made by build.py).
TRAP: nx_c depends on how the trade ended (a target exit pays no exit cost, a stop pays extra). Never filter trades on nx_c: it is look-ahead and turns the losing OLD record into a fake +0.119R. Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
DATA = Path(os.environ["B13_DATA"]); RES = Path(__file__).parents[1] / "results"; ROOT = Path(__file__).resolve().parents[4]
HALF = {"2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
BAD = {"2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}
APR = ("2025-04-03", "2025-04-11")
def usable(date): d = pd.Series(date).astype(str); return ~(d.isin(HALF | BAD) | d.between("2025-03-03", "2025-03-21")).to_numpy()
def load(rg, allow_old=False):
    """trades_<rg>.parquet. pub = R on the pool's own basis; nx = nx_g - nx_c = R after costs on the next-minute fill; m_g / m_c = average tradable short at that minute (v_* = same ATR bin)"""
    assert rg == "new" or allow_old, "OLD may be read only after the survivor list is pushed"
    d = pd.read_parquet(DATA / f"trades_{rg}.parquet"); assert not d.date.between("2024-11-01", "2025-02-28").any()
    d["nx"] = d.nx_g - d.nx_c; d["stock"] = d.kind == "STOCK"; d["trad"] = d.stock & d.etb; d["ok"] = usable(d.date); return d
def stats(r, date):
    """n, days, avg, day-clustered t, equal-day average (and its t), effective days, w/o best day / top 2 days, best-day share (None when the total is not positive)"""
    r = np.asarray(r, float); date = np.asarray(date); k = np.isfinite(r); r, date = r[k], date[k]
    if not len(r): return dict(n=0, days=0)
    u, inv = np.unique(date, return_inverse=True); S, N = np.bincount(inv, r), np.bincount(inv); mu = r.mean(); D = len(u)
    se = np.sqrt(((S - N * mu) ** 2).sum()) / len(r) * np.sqrt(D / max(D - 1, 1)); m = S / N; o = np.argsort(-S); wo = lambda j: float((S.sum() - S[o[:j]].sum()) / (N.sum() - N[o[:j]].sum())) if D > j else np.nan
    return dict(n=len(r), days=D, avg=float(mu), t=float(mu / se) if se > 0 else np.nan, eq_day=float(m.mean()), eq_t=float(m.mean() / (m.std(ddof=1) / D ** .5)) if D > 2 else np.nan, eff_days=float(N.sum() ** 2 / (N ** 2).sum()),
                wo_best=wo(1), wo_top2=wo(2), best_share=float(S[o[0]] / S.sum()) if S.sum() > 0 else np.nan, best_day=str(u[o[0]]))
def table(d, col="nx", by="id"): return pd.DataFrame([{by: k, **stats(g[col], g.date)} for k, g in d.groupby(by)]).set_index(by)
def rule_boot(d, cols, rules=None, B=5000, seed=1, min_n=30, by="id"):
    """mean over rules of each rule's trade average, for several columns, days redrawn together across rules. returns point (len cols), draws (B x cols), per-rule table"""
    d = d.dropna(subset=cols); n = d.groupby(by).size(); keep = [r for r in (rules if rules is not None else n.index) if n.get(r, 0) >= min_n]; d = d[d[by].isin(keep)]; ri = pd.Categorical(d[by], categories=keep).codes; u, di = np.unique(d.date, return_inverse=True)
    A = np.zeros((len(cols) + 1, len(u), len(keep)))
    for j, c in enumerate(cols): np.add.at(A[j], (di, ri), d[c].to_numpy(float))
    np.add.at(A[-1], (di, ri), 1.); rng = np.random.default_rng(seed); W = rng.multinomial(len(u), np.ones(len(u)) / len(u), size=B).astype(float)
    with np.errstate(all="ignore"): N = W @ A[-1]; X = np.stack([np.nanmean((W @ A[j]) / N, axis=1) for j in range(len(cols))], 1)
    per = pd.DataFrame({c: A[j].sum(0) / A[-1].sum(0) for j, c in enumerate(cols)}, index=keep); return per.mean().to_numpy(), X, per
def holm(p):
    k = sorted(p, key=p.get); o, m = {}, 0.
    for i, x in enumerate(k): m = max(m, min(1., p[x] * (len(k) - i))); o[x] = m
    return o
def flip_p(S, B=20000, seed=7):
    """one-sided day sign-flip p for a series of day totals"""
    S = np.asarray(S, float); S = S[S != 0]; rng = np.random.default_rng(seed); T = S.sum(); c = sum(int(((rng.integers(0, 2, (2000, len(S))) * 2 - 1) @ S >= T - 1e-12).sum()) for _ in range(B // 2000)); return (1 + c) / (B + 1)
def day_total(r, date): return pd.Series(np.asarray(r, float)).groupby(np.asarray(date)).sum()
