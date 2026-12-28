"""KM-01 skeptic 2 (statistics / tradeable-information lens). Own code; reads the OOS score file and v1.parquet only.

    python research/kestrel/runs/2026-12-28-KM-move-target/skeptic_stats.py <v1_oos.parquet> <v1.parquet> <out.json>

Source: Live lots (paper fills, LR8 R) + cached 5-minute bars. No model is fitted here (the post-hoc shuffled-label
null lives in skeptic_null.py). Report only. Educational only - not financial advice.
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

oos, full, outp = sys.argv[1:4]
P = pd.read_parquet(oos)
T = pd.read_parquet(full)
K = ["strategy", "symbol", "acct", "entry_time"]
P = P.merge(T[K + ["stop_dist", "atr_usd", "entry", "stop_atr", "stop_pct", "atr_pct_prior", "spread_bps", "stop_cost_r",
                   "mins_from_open", "from_open_atr", "spy_vs_open", "spy_vs_0950", "range_pos"]], on=K, how="left", validate="1:1")
assert len(P) == 34811 and P.date.nunique() == 36 and P.date.max() <= "2026-12-24"
P["cost_r"] = P.r_gross - P.r
P["side_spy60"] = P.side * P.spy_ret60
RNG = np.random.default_rng(20261228)
OUT = {}


def rho_by_day(D, s, y, minn=20):
    out = {}
    for d, g in D.groupby("date"):
        g = g[[s, y]].dropna()
        if len(g) >= minn and g[s].nunique() > 1 and g[y].nunique() > 1:
            out[d] = stats.spearmanr(g[s], g[y])[0]
    return pd.Series(out)


def summ(v, boot=10000):
    v = pd.Series(v).dropna()
    n = len(v)
    a = v.to_numpy()
    m, sd = a.mean(), a.std(ddof=1)
    t = m / (sd / np.sqrt(n))
    bs = a[RNG.integers(0, n, (boot, n))].mean(1)
    pos = int((a > 0).sum())
    wil = stats.wilcoxon(a, alternative="greater")[1] if n > 5 else np.nan
    srt = np.sort(a)[::-1]
    ac1 = float(np.corrcoef(a[:-1], a[1:])[0, 1]) if n > 3 else np.nan
    return dict(n=n, mean=float(m), sd=float(sd), t=float(t), p1=float(stats.t.sf(t, n - 1)),
                boot_lo=float(np.quantile(bs, .025)), boot_hi=float(np.quantile(bs, .975)), boot_p_le0=float((bs <= 0).mean()),
                pos=pos, sign_p=float(stats.binomtest(pos, n, 0.5, alternative="greater").pvalue), wilcoxon_p=float(wil),
                median=float(np.median(a)), wo_best=float(srt[1:].mean()), wo_best2=float(srt[2:].mean()),
                wo_best_t=float(srt[1:].mean() / (srt[1:].std(ddof=1) / np.sqrt(n - 1))),
                wo_best2_t=float(srt[2:].mean() / (srt[2:].std(ddof=1) / np.sqrt(n - 2))),
                wo_worst=float(srt[:-1].mean()), lag1_autocorr=ac1)


def top_stats(D, s, cols, q=0.9, minn=20):
    """within-session top decile by s: per-lot means, per-session gap, robust columns for each col."""
    rows = []
    for d, g in D.groupby("date"):
        g = g.dropna(subset=[s])
        if len(g) < minn:
            continue
        top = g[s] >= g[s].quantile(q)
        r = dict(date=d, n_top=int(top.sum()))
        for c in cols:
            r[c + "_top_sum"] = g.loc[top, c].sum()
            r[c + "_top_mean"] = g.loc[top, c].mean()
            r[c + "_rest_mean"] = g.loc[~top, c].mean()
        rows.append(r)
    R = pd.DataFrame(rows).set_index("date")
    o = dict(n_top=int(R.n_top.sum()))
    for c in cols:
        tot, n = R[c + "_top_sum"].sum(), R.n_top.sum()
        b = R[c + "_top_sum"].sort_values(ascending=False)
        gap = R[c + "_top_mean"] - R[c + "_rest_mean"]
        dm = R[c + "_top_mean"]
        o[c] = dict(total=float(tot), avg=float(tot / n),
                    wo_best_day=float((tot - b.iloc[0]) / (n - R.n_top[b.index[0]])),
                    wo_top2=float((tot - b.iloc[:2].sum()) / (n - R.n_top[b.index[:2]].sum())),
                    best_day_share=(float(b.iloc[0] / tot) if tot > 0 else None), best_day=b.index[0],
                    day_t=float(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm)))),
                    gap=summ(gap, 4000))
    return o


# ---------- (a) primary + bridge, own code ----------
a = {}
for name, (s, y) in {"P1_mhat60_vs_move60_atr": ("mhat60", "move60_atr"), "P2_mhat30_vs_move30_atr": ("mhat30", "move30_atr"),
                     "P3_mhat60r_vs_move60_r": ("mhat60r", "move60_r"), "R1_mhat60_vs_move60_atr_adj": ("mhat60", "move60_atr_adj"),
                     "bridge1_mhat60_vs_r": ("mhat60", "r"), "mhat30_vs_r": ("mhat30", "r"), "mhat60r_vs_r": ("mhat60r", "r"),
                     "M4_rhat_vs_r": ("r_hat", "r"), "M6_shuf_vs_move60_atr": ("mhat60_shuf", "move60_atr"),
                     "M5_noform_vs_move60_atr": ("mhat60_noform", "move60_atr"), "B1_vs_move60_atr": ("b_setup_move60", "move60_atr"),
                     "B3_rhat_vs_move60_atr": ("r_hat", "move60_atr"), "B4_vs_r": ("b_setup_avg", "r"), "B5_vs_r": ("b_shrunk", "r"),
                     "B4_vs_move60_atr": ("b_setup_avg", "move60_atr"), "B5_vs_move60_atr": ("b_shrunk", "move60_atr"),
                     "abs_mhat60_vs_abs_move": ("_abs_m", "_abs_y"), "mhat60_vs_abs_move": ("mhat60", "_abs_y")}.items():
    P["_abs_m"], P["_abs_y"] = P.mhat60.abs(), P.move60_atr.abs()
    v = rho_by_day(P, s, y)
    a[name] = summ(v)
    a[name]["pooled"] = float(stats.spearmanr(P[s], P[y], nan_policy="omit")[0])
# Holm
ps = sorted([(a[k]["p1"], k) for k in ["P1_mhat60_vs_move60_atr", "P2_mhat30_vs_move30_atr", "P3_mhat60r_vs_move60_r"]])
holm, alive = [], True
for i, (p, k) in enumerate(ps):
    thr = 0.05 / (3 - i)
    rej = alive and p <= thr
    alive = rej
    holm.append(dict(test=k, p=p, thr=thr, reject=bool(rej)))
a["holm"] = holm
# paired
r60, rr, r4, r5 = (rho_by_day(P, s, "r") for s in ["mhat60", "r_hat", "b_setup_avg", "b_shrunk"])
a["paired_mhat60_minus_rhat_vs_r"] = summ(r60 - rr, 4000)
a["paired_mhat60_minus_B4_vs_r"] = summ(r60 - r4, 4000)
a["paired_mhat60_minus_B5_vs_r"] = summ(r60 - r5, 4000)
p1v, r1v = rho_by_day(P, "mhat60", "move60_atr"), rho_by_day(P, "mhat60", "move60_atr_adj")
a["paired_P1_minus_R1"] = summ(p1v - r1v, 4000)
# fold-clustered t (8 folds share one model each)
fm = pd.DataFrame({"rho": p1v, "fold": P.groupby("date").fold.first()}).groupby("fold").rho.agg(["mean", "size"])
a["P1_by_fold"] = {str(k): [float(r["mean"]), int(r["size"])] for k, r in fm.iterrows()}
a["P1_fold_t"] = float(fm["mean"].mean() / (fm["mean"].std(ddof=1) / np.sqrt(len(fm))))
a["P1_per_session"] = {k: round(float(v), 4) for k, v in p1v.items()}
# random scores: null distribution of day t over 2000 iid random scores
tt, mm = [], []
ya = {d: g.move60_atr.to_numpy() for d, g in P.groupby("date")}
for _ in range(1000):
    v = np.array([stats.spearmanr(RNG.random(len(y)), y)[0] for y in ya.values()])
    mm.append(v.mean()); tt.append(v.mean() / (v.std(ddof=1) / np.sqrt(len(v))))
a["iid_random_null"] = dict(mean_sd=float(np.std(mm)), mean_q=[float(np.quantile(mm, q)) for q in (.025, .975)],
                            t_sd=float(np.std(tt)), t_q=[float(np.quantile(tt, q)) for q in (.025, .975)],
                            frac_abs_t_gt2=float((np.abs(tt) > 2).mean()), frac_mean_ge_obs=float((np.array(mm) >= a["P1_mhat60_vs_move60_atr"]["mean"]).mean()))
# cluster-level random null: random score constant within symbol-day-side cluster (mimics clustered model scores)
tt, mm = [], []
cl = {d: (pd.factorize(g.symbol + g.side.astype(str))[0], g.move60_atr.to_numpy()) for d, g in P.groupby("date")}
for _ in range(1000):
    v = np.array([stats.spearmanr(RNG.random(c.max() + 1)[c], y)[0] for c, y in cl.values()])
    mm.append(v.mean()); tt.append(v.mean() / (v.std(ddof=1) / np.sqrt(len(v))))
a["cluster_random_null"] = dict(mean_sd=float(np.std(mm)), mean_q=[float(np.quantile(mm, q)) for q in (.025, .975)],
                                t_sd=float(np.std(tt)), frac_abs_t_gt2=float((np.abs(tt) > 2).mean()),
                                frac_mean_ge_obs=float((np.array(mm) >= a["P1_mhat60_vs_move60_atr"]["mean"]).mean()))
# power
se = a["P1_mhat60_vs_move60_atr"]["sd"] / 6
a["power"] = dict(se=float(se), mde80_at_t2p22=float((2.215 + 0.85) * se), ci95=[float(a["P1_mhat60_vs_move60_atr"]["mean"] - 2.03 * se),
                                                                               float(a["P1_mhat60_vs_move60_atr"]["mean"] + 2.03 * se)])
OUT["a"] = a

# ---------- (c) fragility ----------
days = sorted(P.date.unique())
subs = {"all": P, "first_half_18": P[P.date.isin(days[:18])], "second_half_18": P[P.date.isin(days[18:])],
        "before_1202": P[P.date < "2026-12-02"], "arena_from_1202": P[P.date >= "2026-12-02"],
        "long": P[P.side == 1], "short": P[P.side == -1], "no_graveyard": P[P.acct != "graveyard"], "graveyard_only": P[P.acct == "graveyard"],
        "no_after_1500": P[P.entry_time.dt.hour < 15], "no_trunc60": P[P.trunc_60 == 0], "no_stale60": P[P.stale_60 == 0],
        "no_early_close": P[~P.date.isin(["2026-11-27", "2026-12-24"])], "no_split_fix": P[P.split_fix == 0],
        "first_lot_per_sym_day_side": P.sort_values("entry_time").drop_duplicates(["date", "symbol", "side"]),
        "no_last_fold_single_session": P[P.date < days[-1]]}
c = {}
for k, D in subs.items():
    c[k] = dict(lots=int(len(D)), P1=summ(rho_by_day(D, "mhat60", "move60_atr"), 2000), R1=summ(rho_by_day(D, "mhat60", "move60_atr_adj"), 2000),
                bridge=summ(rho_by_day(D, "mhat60", "r"), 2000))
# by account pool
c["by_acct_P1"] = {k: [int(len(D)), *[round(x, 4) for x in (lambda s: (s["mean"], s["t"], s["n"]))(summ(rho_by_day(D, "mhat60", "move60_atr"), 500))]]
                   for k, D in P.groupby("acct")}
OUT["c"] = c

# ---------- (d) confound ----------
d = {}
for nm, (s, y) in {"mhat60_vs_side_x_spy60": ("mhat60", "side_spy60"), "move60_atr_vs_side_x_spy60": ("move60_atr", "side_spy60"),
                   "mhat60_vs_side": ("mhat60", "side"), "move60_atr_vs_side": ("move60_atr", "side"),
                   "abs_mhat60_vs_cost_r": ("_abs_m", "cost_r"), "mhat60_vs_cost_r": ("mhat60", "cost_r"),
                   "abs_mhat60_vs_stop_atr": ("_abs_m", "stop_atr"), "mhat60_vs_stop_atr": ("mhat60", "stop_atr"),
                   "abs_mhat60_vs_atr_pct": ("_abs_m", "atr_pct_prior"), "mhat60_vs_atr_pct": ("mhat60", "atr_pct_prior"),
                   "abs_mhat60_vs_spread": ("_abs_m", "spread_bps"), "mhat60_vs_spread": ("mhat60", "spread_bps"),
                   "abs_mhat60_vs_stop_cost_r": ("_abs_m", "stop_cost_r"), "mhat60_vs_r_gross": ("mhat60", "r_gross"),
                   "abs_mhat60_vs_r": ("_abs_m", "r"), "abs_mhat60_vs_move60_atr_signed": ("_abs_m", "move60_atr"),
                   "abs_mhat60_vs_mins_from_open": ("_abs_m", "mins_from_open"), "mhat60_vs_mins_from_open": ("mhat60", "mins_from_open")}.items():
    v = rho_by_day(P, s, y)
    d[nm] = {k: summ(v, 500)[k] for k in ["n", "mean", "t", "pos"]}
P["mom_side"] = P.side * P.from_open_atr
P["spy_side_open"] = P.side * P.spy_vs_open
for nm, (s, y) in {"mhat60_vs_side_x_from_open_atr": ("mhat60", "mom_side"), "move60_atr_vs_side_x_from_open_atr": ("move60_atr", "mom_side"),
                   "mhat60_vs_side_x_spy_vs_open": ("mhat60", "spy_side_open"), "move60_atr_vs_side_x_spy_vs_open": ("move60_atr", "spy_side_open")}.items():
    v = rho_by_day(P, s, y)
    d[nm] = {k: summ(v, 500)[k] for k in ["n", "mean", "t", "pos"]}
# residualised P1: within session, rank-residualise both on side and side*spy60
res = {}
for dd, g in P.groupby("date"):
    X = np.column_stack([np.ones(len(g)), g.side, stats.rankdata(g.side_spy60)])
    e = lambda v: v - X @ np.linalg.lstsq(X, v, rcond=None)[0]
    res[dd] = stats.spearmanr(e(stats.rankdata(g.mhat60)), e(stats.rankdata(g.move60_atr)))[0]
d["P1_partial_out_side_and_side_x_spy60"] = summ(pd.Series(res), 2000)
# session level: top-decile long share vs SPY session drift proxy (mean spy_ret60 over the session's lots)
rows = []
for dd, g in P.groupby("date"):
    top = g.mhat60 >= g.mhat60.quantile(.9)
    rows.append(dict(date=dd, long_top=(g.side[top] == 1).mean(), long_all=(g.side == 1).mean(), spy60=g.spy_ret60.mean(),
                     spy_open=g.spy_vs_open.mean(), p1=p1v[dd], r1=r1v[dd], mean_move=g.move60_atr.mean()))
S = pd.DataFrame(rows)
S["tilt"] = S.long_top - S.long_all
d["session_corr"] = dict(tilt_vs_spy60=float(stats.spearmanr(S.tilt, S.spy60)[0]), tilt_x_spy60_vs_p1=float(stats.spearmanr(S.tilt * S.spy60, S.p1)[0]),
                         p1_vs_abs_spy60=float(stats.spearmanr(S.p1, S.spy60.abs())[0]), p1_minus_r1_vs_tilt_x_spy=float(stats.spearmanr(S.p1 - S.r1, S.tilt * S.spy60)[0]),
                         tilt_mean=float(S.tilt.mean()), tilt_sd=float(S.tilt.sd() if hasattr(S.tilt, "sd") else S.tilt.std()))
# |mhat60| deciles: cost, stop width, R
P["dabs"] = (P.groupby("date")._abs_m.rank(pct=True, method="first") * 10).clip(upper=9.999).astype(int)
P["dsgn"] = (P.groupby("date").mhat60.rank(pct=True, method="first") * 10).clip(upper=9.999).astype(int)
P["m60r_c3"] = P.move60_r.clip(-3, 3)
P["stop_over_atr"] = P.stop_dist / P.atr_usd
agg = dict(n=("r", "size"), cost_r=("cost_r", "mean"), stop_over_atr=("stop_over_atr", "median"), atr_pct=("atr_pct_prior", "median"),
           spread_bps=("spread_bps", "median"), abs_move=("_abs_y", "mean"), move60_atr=("move60_atr", "mean"), move60_r=("move60_r", "mean"),
           move60_r_c3=("m60r_c3", "mean"), move60_r_med=("move60_r", "median"), r_gross=("r_gross", "mean"), r=("r", "mean"), long=("side", lambda s: (s == 1).mean()))
d["by_abs_decile"] = P.groupby("dabs").agg(**agg).round(4).reset_index().to_dict("records")
d["by_signed_decile"] = P.groupby("dsgn").agg(**agg).round(4).reset_index().to_dict("records")
OUT["d"] = d

# ---------- (e) economic size ----------
e = {}
for s in ["mhat60", "mhat30", "mhat60r", "r_hat"]:
    e[s] = top_stats(P, s, ["move60_atr", "move60_atr_adj", "move60_r", "m60r_c3", "r_gross", "r", "cost_r"])
e["pool"] = {k: float(P[k].mean()) for k in ["move60_atr", "move60_r", "m60r_c3", "r_gross", "r", "cost_r", "stop_over_atr"]}
e["pool"]["cost_atr"] = float((P.cost_r * P.stop_dist / P.atr_usd).mean())
# top decile + bottom decile (long-short style) spread
e["dec10_minus_dec1"] = {k: float(P[P.dsgn == 9][k].mean() - P[P.dsgn == 0][k].mean()) for k in ["move60_atr", "m60r_c3", "r_gross", "r"]}
# session-bootstrapped share decomposition for C's 54/11/35 (OOS and all-lots)
def decomp(D, B=4000):
    g = D.groupby("date").agg(n=("r", "size"), mv=("move60_r", "sum"), mvc=("m60r_c3", "sum"), rg=("r_gross", "sum"), r=("r", "sum"))
    A = g.to_numpy()
    idx = RNG.integers(0, len(A), (B, len(A)))
    Sx = A[idx].sum(1)
    out = {}
    for nm, col in (("raw", 1), ("clip3", 2)):
        dirn, geo, cost = Sx[:, col] / Sx[:, 4], (Sx[:, 3] - Sx[:, col]) / Sx[:, 4], (Sx[:, 4] - Sx[:, 3]) / Sx[:, 4]
        tot = A.sum(0)
        out[nm] = dict(direction=float(tot[col] / tot[4]), geometry=float((tot[3] - tot[col]) / tot[4]), cost=float((tot[4] - tot[3]) / tot[4]),
                       direction_ci=[float(np.quantile(dirn, q)) for q in (.025, .975)], geometry_ci=[float(np.quantile(geo, q)) for q in (.025, .975)],
                       cost_ci=[float(np.quantile(cost, q)) for q in (.025, .975)])
    return out
T["m60r_c3"] = T.move60_r.clip(-3, 3)
Tn = T[T.move60_r.notna()]
e["decomp_oos"] = decomp(P)
e["decomp_all57"] = decomp(Tn)
e["decomp_oos_no_graveyard"] = decomp(P[P.acct != "graveyard"])
e["decomp_arena"] = decomp(P[P.date >= "2026-12-02"])
e["decomp_all_median_move_r"] = float(Tn.move60_r.median())
# descriptive mean move: fragility
def dm(D, col):
    g = D.groupby("date")[col].mean()
    s = summ(g, 1000)
    return dict(lots=int(len(D)), per_lot=float(D[col].mean()), day_mean=s["mean"], day_t=s["t"], pos=s["pos"], n=s["n"])
e["mean_move"] = {k: {c2: dm(D, c2) for c2 in ["move30_atr", "move60_atr", "move60_atr_adj", "r"]} for k, D in
                  {"oos": P, "oos_before_1202": P[P.date < "2026-12-02"], "oos_arena": P[P.date >= "2026-12-02"], "oos_no_graveyard": P[P.acct != "graveyard"],
                   "oos_graveyard": P[P.acct == "graveyard"], "oos_arena_no_graveyard": P[(P.date >= "2026-12-02") & (P.acct != "graveyard")],
                   "oos_first_lot": P.sort_values("entry_time").drop_duplicates(["date", "symbol", "side"])}.items()}
pre, post = P[P.date < "2026-12-02"].groupby("date").move60_atr.mean(), P[P.date >= "2026-12-02"].groupby("date").move60_atr.mean()
w = stats.ttest_ind(post, pre, equal_var=False)
e["arena_vs_before_move60_welch"] = dict(diff=float(post.mean() - pre.mean()), t=float(w.statistic), p2=float(w.pvalue))
OUT["e"] = e

json.dump(OUT, open(outp, "w"), indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str))
