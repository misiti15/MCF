"""KQ-05 skeptic 2 (statistics and inference lens). Educational only - not financial advice.
Inputs: data/signal.csv, data/facts.csv, data/spy_1min.csv.gz (no API calls, locked block never present).
Every cut here beyond the registered A1 / A2 / B1 / B3 / C1 / C4 / C5 re-computation is POST HOC (numbered 32+).
Run: python code/skeptic_2.py   -> results/skeptic_2.json
"""
import json, os
from math import sqrt, erf
import numpy as np, pandas as pd

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sig = pd.read_csv(f"{H}/data/signal.csv", dtype={"session": str})
fx = pd.read_csv(f"{H}/data/facts.csv", dtype={"session": str})
bars = pd.read_csv(f"{H}/data/spy_1min.csv.gz", dtype={"session": str})
for d in (sig, fx, bars):
    assert not ((d.session >= "2024-11-01") & (d.session <= "2025-02-28")).any()
OUT = {}
POSTHOC = []          # every extra cut is listed here and counted


def ncdf(x): return 0.5 * (1 + erf(x / sqrt(2)))


def nw_cov(X, u, L=5):
    n, k = X.shape
    Xu = X * u[:, None]
    S = Xu.T @ Xu
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        G = Xu[l:].T @ Xu[:-l]
        S += w * (G + G.T)
    XXi = np.linalg.inv(X.T @ X)
    return XXi @ S @ XXi


def ols(X, y, L=5):
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y - X @ b
    se = np.sqrt(np.diag(nw_cov(X, u, L)))
    return b, se, u


def hc3_t(X, y, j):
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y - X @ b
    XXi = np.linalg.inv(X.T @ X)
    h = np.einsum("ij,jk,ik->i", X, XXi, X)
    Xu = X * (u / (1 - h))[:, None]
    V = XXi @ (Xu.T @ Xu) @ XXi
    return float(b[j] / sqrt(V[j, j])), float(h.max())


def six(x):
    x = np.asarray(x, float); n = len(x); s = np.sort(x)[::-1]; tot = x.sum()
    return dict(n=n, avg=float(x.mean()), avg_wo_best=float(s[1:].mean()),
                best_share=(float(s[0] / tot) if tot > 0 else None),
                day_t=float(x.mean() / (x.std(ddof=1) / sqrt(n))), avg_wo_top2=float(s[2:].mean()))


def mean_nw_t(f, L=5):
    b, se, _ = ols(np.ones((len(f), 1)), f, L)
    return float(b[0] / se[0])


def acf(x, l=1):
    x = np.asarray(x, float) - np.mean(x)
    return float((x[l:] * x[:-l]).sum() / (x * x).sum())


# ---------------- outcomes ----------------
v = sig[sig.valid == 1].merge(fx[["session", "high_0930_0950", "low_0930_0950", "prior_session"]], on="session")
daily = {}
px = {}
for s, b in bars.groupby("session"):
    b = b.set_index("minute")
    r = b.loc["09:30":"15:59"]
    daily[s] = dict(d_hi=r.h.max(), d_lo=r.l.min(), d_cl=r.c.iloc[-1], d_op=r.o.iloc[0])
    if s in set(v.session):
        a = b.loc["09:50":"15:59"]
        px[s] = dict(O0950=b.o["09:50"], P1200=b.c["11:59"], P1530=b.c["15:29"], P1555=b.c["15:54"],
                     PCL=b.c["15:59"], hi=a.h.max(), lo=a.l.min())
v = v.merge(pd.DataFrame.from_dict(px, orient="index").rename_axis("session").reset_index(), on="session")
v = v.sort_values("session").reset_index(drop=True)
bp = 1e4
v["g_s"] = np.log(v.px_0950 / v.prior_close) / (v.sigma_used / sqrt(252))
v["rng0"] = np.log((v.high_0930_0950 - v.low_0930_0950) / v.px_0950)
v["lsig"] = np.log(v.sigma_used)
v["ROD_pc"] = bp * np.log(v.P1530 / v.prior_close); v["ROD_50"] = bp * np.log(v.P1530 / v.O0950)
v["LH"] = bp * np.log(v.PCL / v.P1530)
v["m12"] = bp * np.log(v.P1200 / v.O0950); v["a12"] = bp * np.log(v.P1555 / v.P1200)
v["y"] = np.log((v.hi - v.lo) / v.O0950)
v["z"] = v.ngr_z
v["fri"] = (v.weekday == "Fri").astype(float); v["opex"] = v.is_monthly_opex.astype(float)
# prior-day features (past only; a look-back never crosses the locked block because those sessions are not in the file)
dd = pd.DataFrame.from_dict(daily, orient="index").rename_axis("session").reset_index().sort_values("session")
dd["lrange"] = np.log((dd.d_hi - dd.d_lo) / dd.d_cl)
dd["ret"] = np.log(dd.d_cl / dd.d_cl.shift(1))
dd["prev"] = dd.session.shift(1)
fxp = fx.set_index("session").prior_session
dd["contig"] = [fxp.get(s) == p for s, p in zip(dd.session, dd.prev)]      # previous row really is the prior session
dd.loc[~dd.contig, "ret"] = np.nan
dd["run"] = (~dd.contig).cumsum()
dd["lr5"] = dd.groupby("run").lrange.transform(lambda x: x.rolling(5).mean())
dd["absret5"] = dd.groupby("run").ret.transform(lambda x: np.log(x.abs().rolling(5).mean() + 1e-4))
pd_feat = dd.set_index("session")[["lrange", "ret", "lr5", "contig"]]
v["p_lrange"] = [pd_feat.lrange.get(p, np.nan) if p in pd_feat.index else np.nan for p in v.prior_session]
v["p_ret"] = [pd_feat.ret.get(p, np.nan) if p in pd_feat.index else np.nan for p in v.prior_session]
v["p_lr5"] = [pd_feat.lr5.get(p, np.nan) if p in pd_feat.index else np.nan for p in v.prior_session]
v["p_ret_sd"] = v.p_ret / (v.sigma_used / sqrt(252))
v["p_ret_neg"] = np.minimum(v.p_ret_sd, 0)
OUT["n_valid"] = {b: int((v.block == b).sum()) for b in ("DEV", "HOLDOUT")}
OUT["n_with_prior_day_features"] = int(v[["p_lrange", "p_ret", "p_lr5"]].notna().all(axis=1).sum())
DEV = (v.block == "DEV").values; HO = (v.block == "HOLDOUT").values
APR25 = ((v.session >= "2025-04-01") & (v.session <= "2025-04-30")).values
OUT["n_april_2025_sessions"] = int(APR25.sum())


# ---------------- 1. registered rows, recomputed (not new configurations) ----------------
def a_design(d, rod, z):
    return np.column_stack([np.ones(len(d)), d[rod], d[z], d[rod] * d[z], d.g_s, d[rod] * d.g_s])


def loo(X, y, j, k=2):
    """greedy: drop the session that moves coef j most toward zero, k times"""
    idx = np.arange(len(y)); b0 = np.linalg.lstsq(X, y, rcond=None)[0][j]; res = []; dropped = []
    for _ in range(k):
        best = None
        for i in range(len(idx)):
            m = np.delete(idx, i)
            b = np.linalg.lstsq(X[m], y[m], rcond=None)[0][j] * np.sign(b0)
            if best is None or b < best[0]: best = (b, i)
        dropped.append(int(idx[best[1]])); idx = np.delete(idx, best[1]); res.append(float(best[0] * np.sign(b0)))
    return res, dropped


def reg_row(d, X, y, j, tag):
    b, se, u = ols(X, y)
    t_hc3, hmax = hc3_t(X, y, j)
    b0, se0, _ = ols(X, y, 0)
    res, dropped = loo(X, y, j)
    rng = np.random.default_rng(20261230); n = len(y)
    bs = np.array([np.linalg.lstsq(X[ix], y[ix], rcond=None)[0][j] for ix in (rng.integers(0, n, n) for _ in range(4000))])
    OUT[tag] = dict(n=n, coef=float(b[j]), nw5_t=float(b[j] / se[j]), white_t=float(b[j] / se0[j]), hc3_t=t_hc3,
                    max_leverage=hmax, wo_best=res[0], wo_top2=res[1],
                    dropped=[d.session.values[i] for i in dropped],
                    boot95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                    boot_p_two_sided=float(2 * min((bs > 0).mean(), (bs < 0).mean())),
                    resid_acf1=acf(u), resid_kurtosis=float(((u - u.mean()) ** 4).mean() / u.var() ** 2))
    return OUT[tag]


for blk, m in (("DEV", DEV), ("HOLDOUT", HO)):
    d = v[m]
    reg_row(d, a_design(d, "ROD_pc", "z"), d.LH.values, 3, f"A1_{blk}")
    reg_row(d, a_design(d, "ROD_50", "z"), d.LH.values, 3, f"A2_{blk}")
    ag = (np.sign(d.m12) == np.sign(d.a12)).astype(float).values
    reg_row(d, np.column_stack([np.ones(len(d)), d.z, d.g_s]), ag, 1, f"B1_{blk}")
    reg_row(d, a_design(d, "m12", "z"), d.a12.values, 3, f"B3_{blk}")

# ---------------- 2. A1 / B3 sensitivities (POST HOC) ----------------
d = v[DEV & ~APR25]
b, se, _ = ols(a_design(d, "ROD_pc", "z"), d.LH.values)
OUT["PH32_A1_DEV_ex_april2025"] = dict(n=len(d), coef=float(b[3]), nw5_t=float(b[3] / se[3]),
                                       hc3_t=hc3_t(a_design(d, "ROD_pc", "z"), d.LH.values, 3)[0])
POSTHOC.append("32 A1 on DEV without April 2025 (tariff shock)")
# vol-scaled returns (the paper standardises): ROD and LH in units of the day's expected sd
for blk, m in (("DEV", DEV), ("HOLDOUT", HO)):
    d = v[m].copy(); sc = d.sigma_used / sqrt(252) * bp
    d["rs"] = d.ROD_pc / sc; d["ls"] = d.LH / sc
    X = np.column_stack([np.ones(len(d)), d.rs, d.z, d.rs * d.z, d.g_s, d.rs * d.g_s])
    b, se, _ = ols(X, d.ls.values)
    OUT[f"PH33_A1_volscaled_{blk}"] = dict(n=len(d), coef=float(b[3]), nw5_t=float(b[3] / se[3]), hc3_t=hc3_t(X, d.ls.values, 3)[0])
POSTHOC.append("33 A1 with returns scaled by trailing vol (both blocks)")
# plain momentum product series: autocorrelation, tariff exclusion
for blk, m in (("DEV", DEV), ("HOLDOUT", HO)):
    d = v[m]; x = (np.sign(d.ROD_pc) * d.LH).values
    r = six(x); r["nw5_t"] = mean_nw_t(x); r["acf1"] = acf(x); r["acf5"] = acf(x, 5)
    OUT[f"signROD_x_LH_{blk}"] = r
d = v[DEV & ~APR25]; OUT["PH34_signROD_x_LH_DEV_ex_april2025"] = six((np.sign(d.ROD_pc) * d.LH).values)
POSTHOC.append("34 sign(ROD) x LH on DEV without April 2025")
d = v[HO & (v.session != "2026-11-20").values]
X = a_design(d, "m12", "z"); b, se, _ = ols(X, d.a12.values)
OUT["PH35_B3_HOLDOUT_ex_2026-11-20"] = dict(n=len(d), coef=float(b[3]), nw5_t=float(b[3] / se[3]), hc3_t=hc3_t(X, d.a12.values, 3)[0])
POSTHOC.append("35 B3 on HOLDOUT without 2026-11-20")


# ---------------- 3. Block C: walk-forward lift, robustness ----------------
def walk(X0, X1, y, start=120, train_mask=None):
    n = len(y); f0 = np.full(n, np.nan); f1 = f0.copy()
    tm = np.ones(n, bool) if train_mask is None else train_mask
    for i in range(start, n):
        tr = np.arange(i)[tm[:i]]
        f0[i] = X0[i] @ np.linalg.lstsq(X0[tr], y[tr], rcond=None)[0]
        f1[i] = X1[i] @ np.linalg.lstsq(X1[tr], y[tr], rcond=None)[0]
    return f0, f1


def score(y, f0, f1, m, full=False):
    e0 = (y - f0)[m]; e1 = (y - f1)[m]; adj = (f0 - f1)[m] ** 2
    f = e0 ** 2 - e1 ** 2 + adj; gain = e0 ** 2 - e1 ** 2; n = len(f)
    o = np.argsort(gain)[::-1]
    lift = lambda ix: float(1 - (e1[ix] ** 2).sum() / (e0[ix] ** 2).sum())
    r = dict(n=n, lift=lift(np.arange(n)), cw_t_nw5=mean_nw_t(f, 5), share_days_better=float((gain > 0).mean()))
    if full:
        r.update(cw_t_nw0=mean_nw_t(f, 0), cw_t_nw1=mean_nw_t(f, 1), cw_t_nw10=mean_nw_t(f, 10), cw_t_nw20=mean_nw_t(f, 20),
                 dm_t_unadjusted_nw5=mean_nw_t(gain, 5), f_acf1=acf(f), f_acf5=acf(f, 5),
                 f_kurtosis=float(((f - f.mean()) ** 4).mean() / f.var() ** 2),
                 lift_wo_best=lift(o[1:]), lift_wo_top2=lift(o[2:]), lift_wo_top5=lift(o[5:]),
                 cw_t_wo_best=mean_nw_t(np.delete(f, np.argmax(f)), 5),
                 cw_t_wo_top2=mean_nw_t(np.delete(f, np.argsort(f)[-2:]), 5),
                 cw_adjustment_share_of_mean_f=float(adj.mean() / f.mean()))
        rng = np.random.default_rng(20261230)
        # moving-block bootstrap (block 5) of the Clark-West mean and of the lift
        nb = int(np.ceil(n / 5)); cwb = []; lb = []
        for _ in range(10000):
            st = rng.integers(0, n - 4, nb); ix = (st[:, None] + np.arange(5)[None, :]).ravel()[:n]
            cwb.append(f[ix].mean()); lb.append(lift(ix))
        cwb = np.array(cwb); lb = np.array(lb)
        r.update(block_boot_p_cw_mean_le_0=float((cwb <= 0).mean()), block_boot_p_lift_le_0=float((lb <= 0).mean()),
                 block_boot_lift_95=[float(np.percentile(lb, 2.5)), float(np.percentile(lb, 97.5))],
                 cw_t_from_block_boot_se=float(f.mean() / cwb.std(ddof=1)))
    return r


y = v.y.values
B0 = np.column_stack([np.ones(len(v)), v.rng0, v.lsig, v.g_s, np.abs(v.g_s)])
CAL = np.column_stack([v.fri, v.opex])
f0, f1 = walk(B0, np.column_stack([B0, v.z]), y)
FC = np.isfinite(f0)
OUT["C1_DEV"] = score(y, f0, f1, DEV & FC, True); OUT["C1_HOLDOUT"] = score(y, f0, f1, HO & FC, True)
e0 = y - f0; e1 = y - f1; g = e0 ** 2 - e1 ** 2
top = v.loc[HO].assign(gain=g[HO]).nlargest(3, "gain")[["session", "gain"]]
OUT["C1_HOLDOUT_top_gain_days"] = [[s, float(x)] for s, x in top.values]
# halves of the HOLDOUT (descriptive, post hoc)
hs = v.session.values
OUT["PH36_C1_HOLDOUT_halves"] = {"2026H1": score(y, f0, f1, HO & FC & (hs < "2026-07-01")),
                                 "2026H2": score(y, f0, f1, HO & FC & (hs >= "2026-07-01"))}
POSTHOC.append("36 C1 HOLDOUT lift by half-year")
b0c = np.column_stack([B0, CAL]); f0c, f1c = walk(b0c, np.column_stack([b0c, v.z]), y)
OUT["C4_HOLDOUT"] = score(y, f0c, f1c, HO & FC); OUT["C4_DEV"] = score(y, f0c, f1c, DEV & FC)
f0a, f1a = walk(B0, np.column_stack([B0, v.alt1_z]), y)
OUT["C5_HOLDOUT"] = score(y, f0a, f1a, HO & FC); OUT["C5_DEV"] = score(y, f0a, f1a, DEV & FC)

# tariff-shock sensitivity: April 2025 out of the training set and out of the DEV score
tm = ~APR25
f0t, f1t = walk(B0, np.column_stack([B0, v.z]), y, train_mask=tm)
OUT["PH37_C1_ex_april2025"] = {"DEV_scored_ex_apr": score(y, f0t, f1t, DEV & FC & tm), "HOLDOUT": score(y, f0t, f1t, HO & FC)}
POSTHOC.append("37 C1 with April 2025 removed from training and DEV scoring")

# ---- is NGR the volatility level / calendar in disguise? ----
feat = ["lsig", "rng0", "g_s", "p_lrange", "p_lr5", "p_ret_sd", "fri", "opex"]
cor = {}
for blk, m in (("DEV", DEV), ("HOLDOUT", HO)):
    d = v[m]
    c = {f: float(d[["z", f]].corr(method="spearman").iloc[0, 1]) for f in feat}
    c["abs_g_s"] = float(pd.concat([d.z, d.g_s.abs()], axis=1).corr(method="spearman").iloc[0, 1])
    c["alt1_vs_p_ret_sd"] = float(d[["alt1_z", "p_ret_sd"]].corr(method="spearman").iloc[0, 1])
    c["alt1_vs_p_lrange"] = float(d[["alt1_z", "p_lrange"]].corr(method="spearman").iloc[0, 1])
    c["alt1_vs_lsig"] = float(d[["alt1_z", "lsig"]].corr(method="spearman").iloc[0, 1])
    c["absz_vs_lsig"] = float(pd.concat([d.z.abs(), d.lsig], axis=1).corr(method="spearman").iloc[0, 1])
    # how much of NGR do decision-time controls explain (R2 of ngr_z on everything)
    dd2 = d.dropna(subset=["p_lrange", "p_lr5", "p_ret_sd"])
    Xc = np.column_stack([np.ones(len(dd2)), dd2.rng0, dd2.lsig, dd2.g_s, dd2.g_s.abs(), dd2.p_lrange, dd2.p_lr5,
                          dd2.p_ret_sd, dd2.p_ret_neg, dd2.fri, dd2.opex])
    for nm, col in (("ngr_z", "z"), ("alt1_z", "alt1_z")):
        bb = np.linalg.lstsq(Xc, dd2[col].values, rcond=None)[0]; u = dd2[col].values - Xc @ bb
        c[f"R2_{nm}_on_all_controls"] = float(1 - u.var() / dd2[col].values.var())
    Xb = Xc[:, :5]; bb = np.linalg.lstsq(Xb, dd2.z.values, rcond=None)[0]; u = dd2.z.values - Xb @ bb
    c["R2_ngr_z_on_registered_baseline"] = float(1 - u.var() / dd2.z.values.var())
    c["mean_z_by_weekday"] = {k: float(x) for k, x in d.groupby("weekday").z.mean().items()}
    cor[blk] = c
OUT["PH38_signal_correlations"] = cor
POSTHOC.append("38 correlation / R2 of NGR and ALT1 with vol, calendar and prior-day inputs (inputs only)")

# augmented baselines on the sessions that have every prior-day feature
ok = v[["p_lrange", "p_lr5", "p_ret_sd"]].notna().all(axis=1).values
w = v[ok].reset_index(drop=True); yw = w.y.values
Bw = np.column_stack([np.ones(len(w)), w.rng0, w.lsig, w.g_s, np.abs(w.g_s)])
DW = (w.block == "DEV").values; HW = (w.block == "HOLDOUT").values
extra = {
    "39 same sample, registered baseline": np.empty((len(w), 0)),
    "40 + prior-day log range": np.column_stack([w.p_lrange]),
    "41 + prior 5-day mean log range": np.column_stack([w.p_lr5]),
    "42 + prior-day return (signed, and its negative part)": np.column_stack([w.p_ret_sd, w.p_ret_neg]),
    "43 + g_s squared and negative part of g_s": np.column_stack([w.g_s ** 2, np.minimum(w.g_s, 0)]),
    "44 + weekday dummies and monthly expiry": np.column_stack([(w.weekday == k).astype(float) for k in ("Mon", "Tue", "Wed", "Thu")] + [w.opex]),
    "45 + all of 40-44": np.column_stack([w.p_lrange, w.p_lr5, w.p_ret_sd, w.p_ret_neg, w.g_s ** 2, np.minimum(w.g_s, 0)] +
                                         [(w.weekday == k).astype(float) for k in ("Mon", "Tue", "Wed", "Thu")] + [w.opex]),
}
aug = {}
for sgn, col in (("NGR", "z"), ("ALT1", "alt1_z")):
    for name, E in extra.items():
        X0 = np.column_stack([Bw, E]); X1 = np.column_stack([X0, w[col]])
        a0, a1 = walk(X0, X1, yw); fc = np.isfinite(a0)
        row = {}
        for blk, m in (("DEV", DW), ("HOLDOUT", HW)):
            s = score(yw, a0, a1, m & fc)
            b, se, _ = ols(X1[m], yw[m])
            s["block_fit_coef"] = float(b[-1]); s["block_fit_nw5_t"] = float(b[-1] / se[-1])
            bb = np.linalg.lstsq(X0[m], yw[m], rcond=None)[0]
            s["baseline_rmse_block_fit"] = float(np.sqrt(((yw[m] - X0[m] @ bb) ** 2).mean()))
            s["baseline_oos_rmse"] = float(np.sqrt((((yw - a0)[m & fc]) ** 2).mean()))
            row[blk] = s
        aug[f"{sgn} | {name}"] = row
        POSTHOC.append(f"{name} [{sgn}]")
OUT["PH39_45_augmented_baselines"] = aug

# lift by trailing-vol tercile of the HOLDOUT (is the gain only in one vol state?)
q = np.quantile(v.lsig[DEV], [1 / 3, 2 / 3])
vt = np.where(v.lsig <= q[0], "low vol", np.where(v.lsig <= q[1], "mid vol", "high vol"))
OUT["PH46_C1_HOLDOUT_by_DEV_vol_tercile"] = {k: score(y, f0, f1, HO & FC & (vt == k)) for k in ("low vol", "mid vol", "high vol")}
POSTHOC.append("46 C1 HOLDOUT lift by trailing-vol tercile (DEV cuts)")
OUT["PH47_C1_HOLDOUT_by_weekday"] = {k: score(y, f0, f1, HO & FC & (v.weekday == k).values) for k in ("Mon", "Tue", "Wed", "Thu", "Fri")}
POSTHOC.append("47 C1 HOLDOUT lift by weekday")

# ---------------- 4. Benjamini-Hochberg over the 18 gamma secondaries (HOLDOUT p as reported) ----------------
P = dict(A2=0.308, A6=0.748, A7=0.611, A10=0.745, A11=0.151, A12=0.474, B2=0.968, B3=0.0288, B5=0.590, B6=0.925,
         B8=0.892, B9=0.776, B10=0.996, C2=0.182, C3=0.181, C4=0.027, C5=0.032, C7=0.089)


def bh(P, q=0.10):
    it = sorted(P.items(), key=lambda kv: kv[1]); m = len(it); k = 0
    for i, (_, p) in enumerate(it, 1):
        if p <= q * i / m: k = i
    return dict(m=m, survivors=[n for n, _ in it[:k]], ranked=[[n, p, round(q * i / m, 4)] for i, (n, p) in enumerate(it[:6], 1)])


OUT["BH_as_reported"] = bh(P)
P2 = dict(P); [P2.__setitem__(k, min(1.0, 2 * P[k])) for k in ("C2", "C3", "C4", "C5")]
OUT["BH_all_two_sided"] = bh(P2)
P3 = dict(P2); P3["C3"] = 1.0   # C3 lift is negative on the HOLDOUT: a one-sided "lift > 0" test cannot be near 0.18
OUT["BH_two_sided_C3_fixed"] = bh(P3)

# ---------------- 5. power / false-positive arithmetic ----------------
def power(mu, thr): return float(1 - ncdf(thr - mu) + ncdf(-thr - mu))
n = 247
OUT["power"] = dict(
    t_needed_80pct=2.39 + 0.8416, partial_r_80pct=float((2.39 + 0.8416) / sqrt(n)),
    power_published_r2_1p6=power(sqrt(0.016 * n), 2.39),
    power_at_t_1p89_true=power(1.89, 2.39), power_promising_at_t_1p89_true=float(1 - ncdf(1.96 - 1.89)),
    false_promising_primaries=float(1 - (1 - 0.025) ** 3), false_promising_with_BH_q10_upper=float(1 - (1 - 0.025) ** 3 * (1 - 0.10)),
    false_promising_stated="1 in 8 (12.5%)")
OUT["post_hoc_cuts"] = POSTHOC; OUT["n_post_hoc"] = len(POSTHOC)
json.dump(OUT, open(f"{H}/results/skeptic_2.json", "w"), indent=1, default=float)
print(json.dumps(OUT, indent=1, default=float))
