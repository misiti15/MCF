"""Independent replication (KQ-05). Educational only - not financial advice.
Inputs: data/oi.csv.gz, data/facts.csv, data/spy_1min.csv.gz. data/signal.csv is used ONLY for the
session-by-session comparison and for the valid/block flags. Written without reading signal.py,
analyst code or results. Run: python code/replicate.py
"""
import json, os
import numpy as np, pandas as pd
from math import sqrt, pi, erf

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
oi = pd.read_csv(f"{H}/data/oi.csv.gz", dtype={"session": str})
fx = pd.read_csv(f"{H}/data/facts.csv", dtype={"session": str})
ref = pd.read_csv(f"{H}/data/signal.csv", dtype={"session": str})
assert not ((oi.session >= "2024-11-01") & (oi.session <= "2025-02-28")).any()
oi["open_interest"] = oi["open_interest"].fillna(0.0)

MU, SD = 0.105344, 0.296082
T_FULL = (370 / 390) / 252

# ---------- 1. signal ----------
rows = []
g = {k: v for k, v in oi.groupby("session")}
for r in fx.itertuples():
    if r.session not in g or not np.isfinite(r.rv20_ann) or not np.isfinite(r.px_0950):
        continue
    S = r.px_0950; sig = max(r.rv20_ann, 0.08)
    T = T_FULL if r.is_half_day == 0 else (190 / 390) / 252
    d = g[r.session]; K = d.strike.values; q = d.open_interest.values
    sT = sig * sqrt(T)
    d1 = (np.log(S / K) + 0.5 * sig * sig * T) / sT
    gam = np.exp(-0.5 * d1 * d1) / sqrt(2 * pi) / (S * sT)
    dg = gam * q * 100 * S * S * 0.01
    c = dg[(d.type == "call").values].sum(); p = dg[(d.type == "put").values].sum()
    if c + p <= 0: continue
    gs = np.log(S / r.prior_close) / (sig / sqrt(252)) if np.isfinite(r.prior_close) else np.nan
    rows.append(dict(session=r.session, my_sigma=sig, my_call=c, my_put=p, my_ngr=(c - p) / (c + p), g_s=gs,
                     rng0=np.log((r.high_0930_0950 - r.low_0930_0950) / S)))
me = pd.DataFrame(rows)
df = ref.merge(me, on="session", how="left")
df["my_z"] = (df.my_ngr - MU) / SD
out = {}
def cmp(m, tag):
    a, b = m.my_ngr.values, m.ngr.values
    ok = np.isfinite(a) & np.isfinite(b)
    out[tag] = dict(n_ref=int(np.isfinite(b).sum()), n_mine=int(np.isfinite(a).sum()), n_both=int(ok.sum()),
                    max_abs_diff=float(np.abs(a[ok] - b[ok]).max()), corr=float(np.corrcoef(a[ok], b[ok])[0, 1]),
                    sign_flips=int((np.sign(a[ok]) != np.sign(b[ok])).sum()),
                    max_abs_diff_gex_call_rel=float(np.abs(m.my_call[ok] / m.gex_call[ok] - 1).max()),
                    max_abs_diff_gex_put_rel=float(np.abs(m.my_put[ok] / m.gex_put[ok] - 1).max()),
                    max_abs_diff_sigma=float(np.abs(m.my_sigma[ok] - m.sigma_used[ok]).max()),
                    max_abs_diff_z=float(np.abs(m.my_z[ok] - m.ngr_z[ok]).max()))
cmp(df[df.valid == 1], "signal_valid_599")
cmp(df[(df.valid == 1) & (df.block == "DEV")], "signal_DEV")
cmp(df[(df.valid == 1) & (df.block == "HOLDOUT")], "signal_HOLDOUT")
cmp(df[(df.valid != 1)], "signal_not_valid_rows")
cmp(df[(df.valid != 1) & (df.is_half_day == 1)], "signal_half_days")
v = df[df.valid == 1].copy()
lo, hi = 0.03200, 0.24411
v["my_reg"] = np.where(v.my_ngr <= lo, "low", np.where(v.my_ngr <= hi, "mid", "high"))
out["regime_mismatch"] = int((v.my_reg != v.ngr_regime).sum())
out["counts"] = {b: {k: int(n) for k, n in v[v.block == b].my_reg.value_counts().items()} for b in ("DEV", "HOLDOUT")}
out["my_ngr_stats"] = {b: dict(n=int((v.block == b).sum()), mean=float(v[v.block == b].my_ngr.mean()),
                               sd=float(v[v.block == b].my_ngr.std(ddof=1)), sd_pop=float(v[v.block == b].my_ngr.std(ddof=0)),
                               median=float(v[v.block == b].my_ngr.median()),
                               share_pos=float((v[v.block == b].my_ngr > 0).mean())) for b in ("DEV", "HOLDOUT")}
out["rank_corr_ngr_morning"] = float(v[["my_ngr", "g_s"]].corr(method="spearman").iloc[0, 1])

# ---------- 2. outcomes (valid sessions only; locked block never present) ----------
bars = pd.read_csv(f"{H}/data/spy_1min.csv.gz", dtype={"session": str})
assert not ((bars.session >= "2024-11-01") & (bars.session <= "2025-02-28")).any()
bars = bars[bars.session.isin(set(v.session))]
px = {}
for s, b in bars.groupby("session"):
    b = b.set_index("minute")
    rth = b.loc["09:50":"15:59"]
    px[s] = dict(O0950=b.o["09:50"], P1200=b.c["11:59"], P1530=b.c["15:29"], P1555=b.c["15:54"], PCL=b.c["15:59"],
                 hi=rth.h.max(), lo=rth.l.min(), nb=len(rth))
v = v.merge(pd.DataFrame.from_dict(px, orient="index").rename_axis("session").reset_index(), on="session")
v = v.sort_values("session").reset_index(drop=True)
out["bars_0950_1559_min_max"] = [int(v.nb.min()), int(v.nb.max())]
bp = 1e4
v["ROD_pc"] = bp * np.log(v.P1530 / v.prior_close); v["LH"] = bp * np.log(v.PCL / v.P1530)
v["m12"] = bp * np.log(v.P1200 / v.O0950); v["a12"] = bp * np.log(v.P1555 / v.P1200)
v["y"] = np.log((v.hi - v.lo) / v.O0950)
v["z"] = v.my_z   # MY signal drives every test

def ncdf(x): return 0.5 * (1 + erf(x / sqrt(2)))
def ols_nw(X, y, L=5, dfc=False):
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; e = y - X @ b
    Xe = X * e[:, None]; Sm = Xe.T @ Xe
    for l in range(1, L + 1):
        G = Xe[l:].T @ Xe[:-l]; Sm += (1 - l / (L + 1)) * (G + G.T)
    V = XtXi @ Sm @ XtXi
    if dfc: V *= n / (n - k)
    return b, np.sqrt(np.diag(V))
def coef_row(X, y, j, seed=20261230, nb=10000):
    b, se = ols_nw(X, y); _, se2 = ols_nw(X, y, dfc=True)
    t = b[j] / se[j]; n = len(y)
    def loo(X, y):
        best = None
        for i in range(len(y)):
            m = np.ones(len(y), bool); m[i] = False
            bi = np.linalg.lstsq(X[m], y[m], rcond=None)[0][j]
            val = bi * np.sign(b[j])           # smaller = more toward zero (may cross)
            if best is None or val < best[0]: best = (val, i, bi)
        m = np.ones(len(y), bool); m[best[1]] = False
        return best[2], best[1], X[m], y[m]
    b1, i1, X1, y1 = loo(X, y); b2, i2, _, _ = loo(X1, y1)
    rng = np.random.default_rng(seed); bs = np.empty(nb)
    for r in range(nb):
        ix = rng.integers(0, n, n); bs[r] = np.linalg.lstsq(X[ix], y[ix], rcond=None)[0][j]
    return dict(n=n, coef=float(b[j]), nw_se=float(se[j]), nw_t=float(t), p_two_sided=float(2 * (1 - ncdf(abs(t)))),
                nw_t_with_n_over_n_minus_k=float(b[j] / se2[j]),
                coef_wo_best_day=float(b1), best_day_share=float(1 - b1 / b[j]), coef_wo_top2=float(b2),
                boot95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], all_coefs=[float(x) for x in b])
def six(x):
    x = np.asarray(x, float); n = len(x); s = np.sort(x)[::-1]; tot = x.sum()
    return dict(n=n, avg=float(x.mean()), avg_wo_best=float(s[1:].mean()), best_share=(float(s[0] / tot) if tot > 0 else None),
                day_t=float(x.mean() / (x.std(ddof=1) / sqrt(n))), avg_wo_top2=float(s[2:].mean()))

for blk in ("DEV", "HOLDOUT"):
    d = v[v.block == blk]
    # A1
    X = np.column_stack([np.ones(len(d)), d.ROD_pc, d.z, d.ROD_pc * d.z, d.g_s, d.ROD_pc * d.g_s])
    out[f"A1_{blk}"] = coef_row(X, d.LH.values, 3)
    d2 = d.assign(prod=np.sign(d.ROD_pc) * d.LH)
    out[f"A1_{blk}_tercile_signROD_x_LH_bp"] = {k: six(d2[d2.my_reg == k]["prod"]) for k in ("low", "mid", "high")}
    # B1
    e = d[(d.m12 != 0) & (d.a12 != 0)]
    ag = (np.sign(e.m12) == np.sign(e.a12)).astype(float).values
    X = np.column_stack([np.ones(len(e)), e.z, e.g_s])
    out[f"B1_{blk}"] = coef_row(X, ag, 1); out[f"B1_{blk}"]["base_rate_agree12"] = float(ag.mean())
    out[f"B1_{blk}"]["dropped_zero"] = int(len(d) - len(e))
    out[f"B1_{blk}_agree_by_tercile"] = {k: [int((e.my_reg == k).sum()), float(ag[(e.my_reg == k).values].mean())] for k in ("low", "mid", "high")}
    e2 = e.assign(prod=np.sign(e.m12) * e.a12)
    out[f"B1_{blk}_tercile_signm12_x_a12_bp"] = {k: six(e2[e2.my_reg == k]["prod"]) for k in ("low", "mid", "high")}

# C1 expanding walk-forward over all valid sessions by date
X0 = np.column_stack([np.ones(len(v)), v.rng0, np.log(v.my_sigma), v.g_s, np.abs(v.g_s)])
X1 = np.column_stack([X0, v.z]); y = v.y.values
f0 = np.full(len(v), np.nan); f1 = f0.copy()
for i in range(120, len(v)):
    f0[i] = X0[i] @ np.linalg.lstsq(X0[:i], y[:i], rcond=None)[0]
    f1[i] = X1[i] @ np.linalg.lstsq(X1[:i], y[:i], rcond=None)[0]
def cw(m):
    e0 = (y - f0)[m]; e1 = (y - f1)[m]; adj = (f0 - f1)[m] ** 2
    f = e0 ** 2 - (e1 ** 2 - adj); n = len(f)
    b, se = ols_nw(np.ones((n, 1)), f)
    gain = e0 ** 2 - e1 ** 2; o = np.argsort(gain)[::-1]
    def lift(ix): return float(1 - (e1[ix] ** 2).sum() / (e0[ix] ** 2).sum())
    rng = np.random.default_rng(20261230); bs = [lift(rng.integers(0, n, n)) for _ in range(10000)]
    return dict(n=n, lift=lift(np.arange(n)), sse0=float((e0 ** 2).sum()), sse1=float((e1 ** 2).sum()),
                cw_t=float(b[0] / se[0]), p_one_sided=float(1 - ncdf(b[0] / se[0])),
                lift_wo_best_day=lift(o[1:]), lift_wo_top2=lift(o[2:]),
                lift_boot95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                dm_t_unadjusted=float(gain.mean() / (gain.std(ddof=1) / sqrt(n))))
for blk in ("DEV", "HOLDOUT"):
    m = (v.block == blk).values & np.isfinite(f0)
    out[f"C1_{blk}"] = cw(m)
    d = (v.block == blk).values
    b, se = ols_nw(X1[d], y[d])
    out[f"C1_{blk}"]["coef_ngr_z_block_fit"] = float(b[5]); out[f"C1_{blk}"]["coef_nw_t"] = float(b[5] / se[5])
os.makedirs(f"{H}/results", exist_ok=True)
json.dump(out, open(f"{H}/results/replication.json", "w"), indent=1)
print(json.dumps(out, indent=1))
