"""KQ-16 skeptic: own split, own jackknife, own placebos. Educational only - not financial advice.
usage: python sk_score.py <sk_lots.parquet> <out json>
Source: Live lots (journal run 1), R after LR8 costs via mcf.costs.cost_r_lr8 on the full journal row (multi-part exits
costed per part). Arena for verdicts; Graveyard separate."""
import sys, json, math, itertools
import numpy as np, pandas as pd
from scipy import stats
L = pd.read_parquet(sys.argv[1]); OUT = {}
CORE = ["L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD"]
A = L[L.graveyard == 0]; PUB = ("2026-10-06", "2026-11-19")
def win(d, a, b): return d[(d.date >= a) & (d.date <= b)]

def figs(n, s):
    """n, s: [..., groups, 2] (0 = A). Returns G, I, W, F, D. I from raw group means (differences only), W = G - I."""
    n = n.astype(float); nA, nB = n[..., 0], n[..., 1]; sA, sB = s[..., 0], s[..., 1]
    NA, NB = nA.sum(-1), nB.sum(-1)
    with np.errstate(all="ignore"):
        G = sA.sum(-1) / NA - sB.sum(-1) / NB
        ov = (nA > 0) & (nB > 0)
        d = np.where(ov, sA / nA - sB / nB, 0.0)
        I = (0.5 * (nA / NA[..., None] + nB / NB[..., None]) * d).sum(-1)
        num = np.where(ov, sA - nA * (sA + sB) / (nA + nB), 0.0).sum(-1)       # sum (f - fbar_g) r
        den = np.where(ov, nA * nB / (nA + nB), 0.0).sum(-1)                   # sum (f - fbar_g)^2
        F = num / den
    return dict(G=G, I=I, W=G - I, F=F, D=2 * I - G)

def agg(f, r, g, s):
    gu, gi = np.unique(g, return_inverse=True); su, si = np.unique(s, return_inverse=True)
    k = (gi * len(su) + si) * 2 + (1 - f)
    n = np.bincount(k, minlength=len(gu) * len(su) * 2).reshape(len(gu), len(su), 2)
    ss = np.bincount(k, weights=r, minlength=len(gu) * len(su) * 2).reshape(len(gu), len(su), 2)
    return n, ss, su

def jk(n, s, su):
    tn, ts = n.sum(1), s.sum(1); pt = figs(tn, ts)
    dn = tn[None] - np.moveaxis(n, 1, 0); ds = ts[None] - np.moveaxis(s, 1, 0); th = figs(dn, ds)
    o = {"sessions": len(su)}
    for k in pt:
        v = th[k]; m = len(v); se = math.sqrt((m - 1) / m * ((v - v.mean()) ** 2).sum()); x = float(pt[k]); sg = 1 if x >= 0 else -1
        i1 = int(np.argmin(sg * v)); wo1 = float(v[i1])
        keep = [j for j in range(m) if j != i1]
        v2 = figs(dn[i1][None] - np.moveaxis(n[:, keep], 1, 0), ds[i1][None] - np.moveaxis(s[:, keep], 1, 0))[k]
        i2 = int(np.argmin(sg * v2))
        o[k] = dict(v=round(x, 4), t=round(x / se, 2), wo_best=round(wo1, 4), best_day=str(su[i1]), share=round(1 - wo1 / x, 3) if x else None, wo_top2=round(float(v2[i2]), 4), day2=str(su[keep[i2]]))
    return o

def split(d, flag, rcol="r", grp="strategy"):
    f = flag.to_numpy().astype(int); g = d[grp].to_numpy() if isinstance(grp, str) else grp
    n, s, su = agg(f, d[rcol].to_numpy(float), g, d.date.to_numpy()); o = jk(n, s, su)
    o["lots"] = [int(f.sum()), int((1 - f).sum())]
    return o

def bucket(d, rcol="r"):
    """robust.py-style columns for one bucket: avg R, w/o best day (session with the largest total R removed), best-day
    share of total R, day-clustered t (t of per-session mean R), avg R w/o top 2 days."""
    by = d.groupby("date")[rcol].agg(["sum", "count", "mean"]).sort_values("sum", ascending=False)
    tot, n = by["sum"].sum(), by["count"].sum()
    wo1 = (tot - by["sum"].iloc[0]) / (n - by["count"].iloc[0]); wo2 = (tot - by["sum"].iloc[:2].sum()) / (n - by["count"].iloc[:2].sum())
    t = by["mean"].mean() / (by["mean"].std(ddof=1) / math.sqrt(len(by)))
    return dict(lots=int(n), sessions=len(by), avg=round(tot / n, 4), wo_best=round(wo1, 4), share=(round(by["sum"].iloc[0] / tot, 3) if tot > 0 else None), day_t=round(t, 2), wo_top2=round(wo2, 4), best_day=by.index[0])

def twoway(d, flag, rcol="r"):
    """coefficient on the flag with setup AND session dummies, + delete-one-session jackknife t."""
    def fit(x, f):
        g = pd.factorize(x.strategy)[0]; s = pd.factorize(x.date)[0]
        X = np.zeros((len(x), 1 + g.max() + 1 + s.max() + 1)); X[:, 0] = f; X[np.arange(len(x)), 1 + g] = 1; X[np.arange(len(x)), 2 + g.max() + s] = 1
        return float(np.linalg.lstsq(X, x[rcol].to_numpy(float), rcond=None)[0][0])
    f = flag.to_numpy().astype(float); b = fit(d, f); ds = sorted(d.date.unique())
    v = np.array([fit(d[d.date != x], f[(d.date != x).to_numpy()]) for x in ds]); m = len(v)
    se = math.sqrt((m - 1) / m * ((v - v.mean()) ** 2).sum())
    return dict(v=round(b, 4), t=round(b / se, 2), sessions=m)

def frames():
    c1 = win(A[A.side_lbl == "short"], *PUB); c1 = c1[c1.c1_third != "mid"]
    c3 = win(A, *PUB); c3 = c3[c3.c3_third.isin(["low", "high"])]
    c5 = win(A, "2026-10-06", "2026-12-24")
    c4 = win(A, "2026-12-02", "2026-12-24"); c4 = c4[c4.tide3 != "flat"]
    c2 = win(L[(L.acct == "primary") & L.strategy.isin(CORE)], *PUB)
    return {"C1": (c1, c1.c1_third == "wide"), "C3": (c3, c3.c3_third == "low"), "C5": (c5, c5.date >= "2026-12-02"),
            "C4": (c4, ((c4.side_lbl == "short") & (c4.tide3 == "down")) | ((c4.side_lbl == "long") & (c4.tide3 == "up"))), "C2": (c2, c2.hm < 780)}
FR = frames()
BARS = {"C1": (32, 2.74), "C3": (32, 2.74), "C5": (16, 2.92), "C4": (5, 4.03), "C2": (24, 2.80)}

# ---------------- 1. primary, own numbers
P = {}
for c, (d, f) in FR.items():
    o = split(d, f); o["bucketA"] = bucket(d[f]); o["bucketB"] = bucket(d[~f])
    o["pF"] = float(2 * stats.t.sf(abs(o["F"]["t"]), BARS[c][0])); o["pD"] = float(2 * stats.t.sf(abs(o["D"]["t"]), BARS[c][0]))
    o["study_r"] = {k: split(d, f, "r_nometa")[k]["v"] for k in ("G", "I", "F", "D")}      # the analysts' cost basis (no exit parts)
    o["zero_shift_check"] = round(split(d.assign(r=d.r + 5), f)["D"]["v"] - o["D"]["v"], 10)
    o["level3"] = {k: split(d, f, grp=(d.strategy + "|" + np.where(d.hm < 630, "a", np.where(d.hm < 750, "b", "c"))).to_numpy())[k] for k in ("I", "F", "D")} if c != "C2" else None
    P[c] = o
OUT["primary"] = P

# ---------------- 2. cost / spread mechanics (C1, C3)
M = {}
for c in ("C1", "C3"):
    d, f = FR[c]; d = d.copy()
    mid = (d.bid + d.ask) / 2; rps = (d.entry - d.stop).abs(); sg = np.where(d.side_lbl == "long", 1, -1)
    d["entry_vs_mid_r"] = sg * (d.entry - mid) / rps                       # R given up at entry against the quote midpoint
    d["cost_r"] = d.r_gross - d.r
    d["r_mid"] = d.r_gross + d.entry_vs_mid_r                               # before costs, entry marked at the midpoint
    d["r_mid_rt"] = d.r_gross + d.entry_vs_mid_r + np.where(d.exit_reason.fillna("").str.contains("target"), 0, d.spread_frac / 2)
    ok = d.entry_vs_mid_r.notna()
    M[c] = dict(mean_spread_frac=[round(d[f].spread_frac.mean(), 4), round(d[~f].spread_frac.mean(), 4)],
                mean_cost_r=[round(d[f].cost_r.mean(), 4), round(d[~f].cost_r.mean(), 4)],
                mean_entry_vs_mid_r=[round(d[f].entry_vs_mid_r.mean(), 4), round(d[~f].entry_vs_mid_r.mean(), 4)],
                gross={k: split(d, f, "r_gross")[k] for k in ("G", "I", "F", "D")},
                entry_at_mid={k: split(d[ok], f[ok], "r_mid")[k] for k in ("G", "F", "D")},
                mid_round_trip={k: split(d[ok], f[ok], "r_mid_rt")[k] for k in ("G", "F", "D")})
    # by cost regime inside PUB-1119: modelled LR8 (to 11-11) vs booked LR8 (11-12..11-19)
    for nm, a, b in (("modelled_1006_1111", "2026-10-06", "2026-11-11"), ("booked_1112_1119", "2026-11-12", "2026-11-19")):
        x = win(d, a, b); fx = f[x.index]
        M[c][nm] = {k: {kk: split(x, fx)[k][kk] for kk in ("v", "t")} for k in ("G", "I", "F", "D")} | {"sessions": int(x.date.nunique()), "lots": len(x)}
# forward windows with the frozen breakpoints (all booked LR8)
for c, pop, col, a_, b_ in (("C1", A[A.side_lbl == "short"], "c1_third", "wide", "tight"), ("C3", A, "c3_third", "low", "high")):
    x = win(pop, "2026-11-20", "2026-12-31"); x = x[x[col].isin([a_, b_])]; fx = x[col] == a_
    M[c]["later_1120_1231"] = {k: split(x, fx)[k] for k in ("G", "I", "F", "D")} | {"gross_F": split(x, fx, "r_gross")["F"], "lots": [int(fx.sum()), int((~fx).sum())]}
OUT["cost_mechanics"] = M

# ---------------- 3. session confounding: cell level and two-way fixed effects (C1, C3, C2)
Cn = {}
for c in ("C1", "C3", "C2"):
    d, f = FR[c]; cell = (d.strategy + "|" + d.date).to_numpy()
    Cn[c] = dict(cell={k: split(d, f, grp=cell)[k] for k in ("I", "F", "D")}, twoway=twoway(d, f))
    if c != "C2": Cn[c]["twoway_gross"] = twoway(d, f, "r_gross")
OUT["session_confounding"] = Cn

# ---------------- 4. placebos
rng = np.random.default_rng(20270101); PL = {}
def shuffle_within(f, key, rng):
    o0 = np.argsort(key, kind="stable"); ks = key[o0]; o = np.lexsort((rng.random(len(ks)), ks)); out = np.empty(len(f), int); out[o0[o]] = f[o0]; return out
for c in ("C1", "C3", "C2"):
    d, f = FR[c]; f0 = f.to_numpy().astype(int); r = d.r.to_numpy(float); g = d.strategy.to_numpy(); s = d.date.to_numpy()
    gc = pd.factorize(d.strategy + "|" + d.date)[0]; gs = pd.factorize(d.strategy)[0]
    res = {}
    for nm, key, nd, with_t in (("within_setup_session", gc, 1000, False), ("within_setup", gs, 400, True)):
        Fv, Dv, Ft, Dt = [], [], [], []
        for _ in range(nd):
            fp = shuffle_within(f0, key, rng); n, ss, su = agg(fp, r, g, s)
            if with_t:
                j = jk(n, ss, su); Fv.append(j["F"]["v"]); Dv.append(j["D"]["v"]); Ft.append(j["F"]["t"]); Dt.append(j["D"]["t"])
            else:
                x = figs(n.sum(1), ss.sum(1)); Fv.append(float(x["F"])); Dv.append(float(x["D"]))
        Fv, Dv = np.array(Fv), np.array(Dv); rF, rD = P[c]["F"]["v"], P[c]["D"]["v"]
        res[nm] = dict(draws=nd, mean_F=round(Fv.mean(), 4), sd_F=round(Fv.std(), 4), mean_D=round(Dv.mean(), 4), sd_D=round(Dv.std(), 4),
                       share_F_ge_real=round(float((Fv >= rF).mean()), 4), share_D_ge_real=round(float((Dv >= rD).mean()), 4))
        if with_t:
            crit = stats.t.ppf(0.975, BARS[c][0]); res[nm] |= dict(share_absT_F_gt_5pct=round(float((np.abs(Ft) > crit).mean()), 3), share_tD_ge2=round(float((np.array(Dt) >= 2).mean()), 3), share_tD_le_m2=round(float((np.array(Dt) <= -2).mean()), 3))
    PL[c] = res
# C5: the real flag is one block of dates. Placebo = every block of 17 consecutive sessions INSIDE the 40 pre-ARENA sessions vs the other 23 (no rulebook change inside)
d, f = FR["C5"]; pre = d[d.date < "2026-12-02"]; ds = sorted(pre.date.unique()); gl, fl, dl = [], [], []
for i in range(len(ds) - 16):
    blk = set(ds[i:i + 17]); fp = pre.date.isin(blk); n, ss, su = agg(fp.to_numpy().astype(int), pre.r.to_numpy(float), pre.strategy.to_numpy(), pre.date.to_numpy())
    x = figs(n.sum(1), ss.sum(1)); gl.append(float(x["G"])); fl.append(float(x["F"])); dl.append(float(x["D"]))
gl, fl = np.array(gl), np.array(fl)
PL["C5_block17_inside_pre_arena"] = dict(blocks=len(gl), G_min=round(gl.min(), 4), G_max=round(gl.max(), 4), G_sd=round(gl.std(), 4), share_absG_ge_real=round(float((np.abs(gl) >= abs(P["C5"]["G"]["v"])).mean()), 3),
                                         F_min=round(fl.min(), 4), F_max=round(fl.max(), 4), F_sd=round(fl.std(), 4), real_G=P["C5"]["G"]["v"], real_F=P["C5"]["F"]["v"])
# C4: exact relabelling of which 6 of the 12 tide sessions are 'up'
d, f = FR["C4"]; ds = sorted(d.date.unique()); isl = (d.side_lbl == "long").to_numpy(); si = pd.factorize(d.date, sort=True)[0]; gl, fl = [], []
r = d.r.to_numpy(float); ra = None
for up in itertools.combinations(range(12), 6):
    u = np.zeros(12, bool); u[list(up)] = True; fp = (u[si] == isl).astype(int)
    n, ss, su = agg(fp, r, d.strategy.to_numpy(), d.date.to_numpy()); x = figs(n.sum(1), ss.sum(1)); gl.append(float(x["G"])); fl.append(float(x["F"]))
gl, fl = np.array(gl), np.array(fl)
PL["C4_exact_6_of_12"] = dict(relabellings=len(gl), share_G_ge_real=round(float((gl >= P["C4"]["G"]["v"] - 1e-12).mean()), 4), share_F_ge_real=round(float((fl >= P["C4"]["F"]["v"] - 1e-12).mean()), 4),
                              share_absG_ge_real=round(float((np.abs(gl) >= P["C4"]["G"]["v"] - 1e-12).mean()), 4))
OUT["placebo"] = PL

# ---------------- 5. era / survivorship (C5) and one-day carry
E5 = {}
d, f = FR["C5"]
E5["without_1125"] = {k: split(d[d.date != "2026-11-25"], f[d.date != "2026-11-25"])[k] for k in ("G", "I", "F", "D")}
ac = d.groupby(["strategy", f.rename("since")]).acct.agg(lambda x: tuple(sorted(set(x)))).unstack()
both = ac.dropna(); same = both[both[False] == both[True]].index; moved = both[both[False] != both[True]].index
E5["overlap_setups"] = dict(both=len(both), same_account_set=len(same), account_changed=len(moved))
for nm, ix in (("same_account_setups", same), ("account_changed_setups", moved)):
    x = d[d.strategy.isin(ix)]; E5[nm] = {k: split(x, f[x.index])[k] for k in ("G", "F")} | {"lots": [int(f[x.index].sum()), int((~f[x.index]).sum())]}
g = d.strategy + "|" + d.acct; E5["inside_setup_x_account"] = {k: split(d, f, grp=g.to_numpy())[k] for k in ("I", "F", "D")}
pre_set = set(d[~f].strategy); since_set = set(d[f].strategy)
gy = L[(L.graveyard == 1) & (L.date >= "2026-12-02") & (L.date <= "2026-12-24")]
gone = pre_set - since_set
E5["survivorship"] = dict(before_only_setups=len(gone), before_only_lots=int(d[~f].strategy.isin(gone).sum()), before_only_avg_r=round(d[~f & d.strategy.isin(gone)].r.mean(), 4),
                          before_both_avg_r=round(d[~f & d.strategy.isin(since_set)].r.mean(), 4),
                          since_only_setups=len(since_set - pre_set), since_only_lots=int(d[f].strategy.isin(since_set - pre_set).sum()), since_only_avg_r=round(d[f & d.strategy.isin(since_set - pre_set)].r.mean(), 4),
                          since_both_avg_r=round(d[f & d.strategy.isin(pre_set)].r.mean(), 4),
                          arena_before_setups_trading_in_graveyard_since=dict(setups=int(gy[gy.strategy.isin(pre_set)].strategy.nunique()), lots=int(gy.strategy.isin(pre_set).sum()), avg_r=round(gy[gy.strategy.isin(pre_set)].r.mean(), 4),
                                                                              of_which_not_in_arena_since=dict(setups=int(gy[gy.strategy.isin(gone)].strategy.nunique()), lots=int(gy.strategy.isin(gone).sum()), avg_r=round(gy[gy.strategy.isin(gone)].r.mean(), 4))))
x = pd.concat([d[f], gy[gy.strategy.isin(gone)]]);
E5["since_bucket_with_departed_setups_graveyard_lots_added_back"] = dict(lots=len(x), avg_r=round(x.r.mean(), 4), gap_vs_before=round(x.r.mean() - d[~f].r.mean(), 4))
# pre-ARENA split by sizing change 11-17 (TSZ1) as a mix check
E5["before_bucket_by_subperiod"] = {nm: bucket(win(d, a, b)) for nm, a, b in (("1006_1111", "2026-10-06", "2026-11-11"), ("1112_1201", "2026-11-12", "2026-12-01"), ("1120_1201", "2026-11-20", "2026-12-01"))}
OUT["c5_era"] = E5
# C2 one-day carry and cells
d, f = FR["C2"]; C2 = {}
C2["by_setup"] = {s_: dict(A=bucket(x[x.hm < 780]), B=bucket(x[x.hm >= 780]) if (x.hm >= 780).sum() else None) for s_, x in d.groupby("strategy")}
for dd in ("2026-10-22", "2026-11-12"):
    x = d[d.date != dd]; C2["without_" + dd] = {k: {kk: split(x, f[x.index])[k][kk] for kk in ("v", "t")} for k in ("G", "F")}
ps = d.groupby(["date", f.rename("a")]).r.mean().unstack().dropna(); z = ps[True] - ps[False]
C2["paired_sessions"] = dict(n=len(z), mean=round(z.mean(), 4), t=round(z.mean() / (z.std(ddof=1) / math.sqrt(len(z))), 2), share_positive=round(float((z > 0).mean()), 3))
C2["before13_by_day_top3"] = d[f].groupby("date").r.agg(["sum", "count"]).sort_values("sum", ascending=False).head(3).round(2).reset_index().values.tolist()
C2["before13_total_r"] = round(d[f].r.sum(), 2)
OUT["c2"] = C2
# C4 cells
d4 = win(A, "2026-12-02", "2026-12-24"); OUT["c4_cells"] = {f"{s_}_{t_}": bucket(x) for (s_, t_), x in d4.groupby(["side_lbl", "tide3"])}
# C1 / C3 middle thirds + monotone check (description)
x = win(A[A.side_lbl == "short"], *PUB); OUT["c1_thirds"] = {k: bucket(v) for k, v in x.groupby("c1_third")}
x = win(A, *PUB); x = x[x.c3_third != ""]; OUT["c3_thirds"] = {k: bucket(v) for k, v in x.groupby("c3_third")}
# dropped-lot check for C3 (3 lots without a quote) and the 113 multi-part lots
OUT["multi_part"] = dict(n=int(L.multi.sum()), in_primary_cuts={c: int(d.multi.sum()) for c, (d, f) in FR.items()}, mean_diff=round((L.r - L.r_nometa)[L.multi].mean(), 5))
json.dump(OUT, open(sys.argv[2], "w"), indent=1, default=str)
for c in ("C1", "C3", "C5", "C4", "C2"):
    o = P[c]; print(c, o["lots"], o["sessions"], {k: (o[k]["v"], o[k]["t"], o[k]["wo_best"], o[k]["share"], o[k]["wo_top2"]) for k in ("G", "I", "W", "F", "D")}, "pF %.2g pD %.2g" % (o["pF"], o["pD"]), "study-basis", o["study_r"], "A", o["bucketA"], "B", o["bucketB"], "L3", o["level3"], sep="\n  ")
for k in ("cost_mechanics", "session_confounding", "placebo", "c5_era", "c2", "c4_cells", "c1_thirds", "c3_thirds", "multi_part"):
    print("==", k); print(json.dumps(OUT[k], indent=0, default=str))
