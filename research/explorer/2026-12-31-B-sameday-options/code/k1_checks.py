"""B22 skeptic K1 - identification and statistics checks on the analysts' results. Source label: 10-year bars event study.
Reads the scratch panel only (locked-block guard), no network, no trade simulated. Educational only - not financial advice."""
import json, math, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, power
OUT = lib.RES + "/k1"; os.makedirs(OUT, exist_ok=True)
NCDF = power.NCDF; SIGN = np.array([1.0, -1.0, -1.0, 1.0]); R = []


def rec(k, what, **kw):
    R.append(dict(check=k, what=what, **{a: (round(float(b), 5) if isinstance(b, (float, np.floating)) else b) for a, b in kw.items()})); print(k, what, {a: (round(float(b), 4) if isinstance(b, (float, np.floating)) else b) for a, b in kw.items()}, flush=True)


def scores(d, x="m_star", y="a_star"):
    """DiD of cell slopes and each row's influence score (sum of scores = 0; cluster sums give the sandwich SE)."""
    cell = (2 * d.g.values + d.after.values).astype(int); X = d[x].values.astype(float); Y = d[y].values.astype(float); est = 0.0; u = np.zeros(len(d)); bs = []
    for c in range(4):
        k = cell == c; xc = X[k] - X[k].mean(); yc = Y[k] - Y[k].mean(); sxx = xc @ xc; b = xc @ yc / sxx; bs.append(b); est += SIGN[c] * b; u[k] = SIGN[c] * xc * (yc - b * xc) / sxx
    return est, u, bs


def cl(u, keys):
    g = pd.Series(u).groupby(keys).sum().values; G = len(g); return G / (G - 1) * (g @ g)


def did(d, **kw):
    est, u, bs = scores(d, **kw); return est, math.sqrt(cl(u, d.date.values)), bs


def slope(q, x="m_star", y="a_star"):
    X = q[x].values - q[x].values.mean(); Y = q[y].values - q[y].values.mean(); sxx = X @ X; b = X @ Y / sxx
    g = pd.Series(X * (Y - b * X) / sxx).groupby(q.date.values).sum().values; G = len(g); return b, math.sqrt(G / (G - 1) * (g @ g))


p = pd.read_parquet(lib.D + "/panel/panel.parquet"); lib.guard_dates(p.date); allp = p; p = p[p.news_day == 0].copy()
S = p[p.block == "S"]
c01 = S[S.wave.isin([0, 1]) & S.period.isin(["BEFORE", "AFTER"])].assign(g=lambda x: x.treated.astype(int), after=lambda x: (x.period == "AFTER").astype(int)).reset_index(drop=True)

# ---- K01 reproduce C01
e, s, bs = did(c01); rec("K01", "reproduce C01 (analyst: -0.003, SE 0.030)", est=e, se=s, rows=len(c01)); E0 = e

# ---- K02 other standard errors for C01: by name, two-way (day + name), Newey-West on day sums (5 lags)
_, u, _ = scores(c01); vd = cl(u, c01.date.values); vn = cl(u, c01.symbol.values); vi = (u @ u); v2 = vd + vn - vi
g = pd.Series(u).groupby(c01.date.values).sum().sort_index().values; nw = g @ g
for L in range(1, 6): nw += 2 * (1 - L / 6) * (g[L:] @ g[:-L])
rec("K02", "C01 standard error four ways", se_day=math.sqrt(vd), se_name=math.sqrt(vn), se_twoway=math.sqrt(max(v2, 0)), se_day_newey_west5=math.sqrt(max(nw, 0)), lo90_twoway=E0 - 1.645 * math.sqrt(max(v2, vd)), lag1_autocorr_day_scores=float(np.corrcoef(g[1:], g[:-1])[0, 1]))

# ---- K03 leave one name out / one month out
rows = []
for sy in sorted(c01.symbol.unique()):
    q = c01[c01.symbol != sy]; rows.append(dict(kind="name", left_out=sy, treated=int(c01.g[c01.symbol == sy].iloc[0]), did=did(q)[0]))
c01["ym"] = c01.date.str[:7]
for ym in sorted(c01.ym.unique()):
    q = c01[c01.ym != ym]; rows.append(dict(kind="month", left_out=ym, treated=-1, did=did(q)[0]))
L1 = pd.DataFrame(rows); L1.to_csv(OUT + "/k1_c01_leave_one_out.csv", index=False, float_format="%.5f")
a = L1[(L1.kind == "name") & (L1.treated == 1)]; b = L1[(L1.kind == "name") & (L1.treated == 0)]; m = L1[L1.kind == "month"]
rec("K03", "C01 leave-one-out range", treated_min=a["did"].min(), treated_min_name=a.loc[a["did"].idxmin(), "left_out"], treated_max=a["did"].max(), treated_max_name=a.loc[a["did"].idxmax(), "left_out"],
    control_min=b["did"].min(), control_max=b["did"].max(), month_min=m["did"].min(), month_min_m=m.loc[m["did"].idxmin(), "left_out"], month_max=m["did"].max(), month_max_m=m.loc[m["did"].idxmax(), "left_out"])

# ---- K04 parallel pre-trends: treated-minus-control slope gap by month, and a linear trend of the gap inside BEFORE
names = sorted(c01.symbol.unique()); tr = np.array([c01.g[c01.symbol == s].iloc[0] == 1 for s in names])
def gap(q):
    (bt, st), (bc, sc) = slope(q[q.g == 1]), slope(q[q.g == 0]); return bt, bc, bt - bc
def gap_se(q):   # same-day clustered SE of the gap
    X = q.m_star.values; Y = q.a_star.values; u = np.zeros(len(q)); est = 0
    for gg, sg in ((1, 1.0), (0, -1.0)):
        k = q.g.values == gg; xc = X[k] - X[k].mean(); yc = Y[k] - Y[k].mean(); sxx = xc @ xc; bb = xc @ yc / sxx; est += sg * bb; u[k] = sg * xc * (yc - bb * xc) / sxx
    return est, math.sqrt(cl(u, q.date.values))
ev = []
for ym, q in c01.groupby("ym"):
    bt, bc, _ = gap(q); e_, s_ = gap_se(q); ev.append(dict(month=ym, after=int(q.after.iloc[0]), rows=len(q), days=q.date.nunique(), slope_treated=bt, slope_control=bc, gap=e_, se=s_))
EV = pd.DataFrame(ev); EV.to_csv(OUT + "/k1_gap_by_month.csv", index=False, float_format="%.5f")
pre = EV[EV.after == 0].reset_index(drop=True); w = 1 / pre.se ** 2; t_ = np.arange(len(pre)); tb = (w * t_).sum() / w.sum(); tslope = (w * (t_ - tb) * pre["gap"]).sum() / (w * (t_ - tb) ** 2).sum(); tse = math.sqrt(1 / (w * (t_ - tb) ** 2).sum())
bef = c01[c01.after == 0]; h1 = bef[bef.date < "2025-09-08"]; h2 = bef[bef.date >= "2025-09-08"]; g1, s1 = gap_se(h1); g2, s2 = gap_se(h2)
rec("K04", "pre-trend of the treated-minus-control slope gap inside BEFORE", months=len(pre), trend_per_month=tslope, trend_se=tse, trend_t=tslope / tse, gap_first_half=g1, gap_second_half=g2, half_diff=g2 - g1, half_diff_se=math.sqrt(s1 ** 2 + s2 ** 2),
    gap_before_all=gap_se(bef)[0], gap_before_se=gap_se(bef)[1], gap_after_all=gap_se(c01[c01.after == 1])[0], gap_after_se=gap_se(c01[c01.after == 1])[1])

# ---- K05 the Feb-Mar 2026 hint (analyst 1 X1): how unusual is the largest 2-period gap change once ALL periods are searched? random labels, 5,000 draws
def bucket(d):
    y = d.date.str[:4]; mth = d.date.str[5:7].astype(int)
    return np.where(d.date <= "2025-06-30", "1_MayJun25", np.where(d.date <= "2025-09-30", "2_JulSep25", np.where(d.date <= "2026-01-15", "3_Oct25Jan26", np.where(d.date <= "2026-03-31", "4_FebMar26", np.where(d.date <= "2026-06-30", "5_AprJun26", np.where(d.date <= "2026-09-30", "6_JulSep26", "7_OctDec26"))))))
c01["bk"] = bucket(c01); bks = sorted(c01.bk.unique()); ni = c01.symbol.map({s: i for i, s in enumerate(names)}).values; X = c01.m_star.values; Y = c01.a_star.values
T = np.zeros((len(bks) + 1, len(names), 5))
for j, bk in enumerate(bks + ["BEFORE"]):
    k = (c01.bk.values == bk) if bk != "BEFORE" else (c01.after.values == 0)
    for i, v in enumerate((np.ones(k.sum()), X[k], Y[k], X[k] * X[k], X[k] * Y[k])): T[j, :, i] = np.bincount(ni[k], v, len(names))
def gaps(Z):   # Z draws x names -> draws x (buckets + BEFORE) gaps
    out = []
    for j in range(len(T)):
        A = Z @ T[j]; B = (1 - Z) @ T[j]; out.append((A[:, 4] - A[:, 1] * A[:, 2] / A[:, 0]) / (A[:, 3] - A[:, 1] ** 2 / A[:, 0]) - (B[:, 4] - B[:, 1] * B[:, 2] / B[:, 0]) / (B[:, 3] - B[:, 1] ** 2 / B[:, 0]))
    return np.array(out).T
rng = np.random.default_rng(22); Z = np.zeros((5000, len(names))); [Z.__setitem__((i, rng.choice(len(names), 8, replace=False)), 1) for i in range(5000)]
Gr = gaps(tr[None, :].astype(float))[0]; Gp = gaps(Z); stat = lambda G: G[..., 3:7] - G[..., [7]]     # each AFTER bucket's gap minus the whole-BEFORE gap
sr = stat(Gr); sp = stat(Gp)
rec("K05", "Feb-Mar 2026 gap minus BEFORE gap; random-label p for that window alone and for the most negative of the 4 AFTER windows", febmar=sr[0], aprjun=sr[1], julsep=sr[2], octdec=sr[3],
    p_febmar_alone=float((sp[:, 0] <= sr[0]).mean()), p_min_over_4_windows=float((sp.min(1) <= sr.min()).mean()), perm_sd_febmar=float(sp[:, 0].std()))
# permutation spread of the full C01 DiD, and the chance the two verdict bars are met for a few true effects (normal, SE = permutation sd)
G2 = np.zeros((2, len(names), 5))
for a_ in (0, 1):
    k = c01.after.values == a_
    for i, v in enumerate((np.ones(k.sum()), X[k], Y[k], X[k] * X[k], X[k] * Y[k])): G2[a_, :, i] = np.bincount(ni[k], v, len(names))
def dd(Z):
    o = []
    for a_ in (0, 1):
        A = Z @ G2[a_]; B = (1 - Z) @ G2[a_]; o.append((A[:, 4] - A[:, 1] * A[:, 2] / A[:, 0]) / (A[:, 3] - A[:, 1] ** 2 / A[:, 0]) - (B[:, 4] - B[:, 1] * B[:, 2] / B[:, 0]) / (B[:, 3] - B[:, 1] ** 2 / B[:, 0]))
    return o[1] - o[0]
pd_ = dd(Z); sdp = float(pd_.std()); se0 = 0.0303
pw = {f"true_{t}": dict(p_not_supported=1 - NCDF((-0.05 + 1.645 * se0 - t) / se0), p_leaning_p10=NCDF((-1.2816 * se0 - t) / se0), p_holm_pass=NCDF((-2.24 * se0 - t) / se0)) for t in (0.0, -0.03, -0.05, -0.10)}
rec("K06", "C01 permutation spread and what the verdict bars could ever show (SE 0.030)", perm_sd=sdp, perm_p_two_sided=float((np.abs(pd_) >= abs(E0)).mean()), perm_lo5=float(np.quantile(pd_, 0.05)), perm_hi95=float(np.quantile(pd_, 0.95)),
    **{k + "_" + kk: vv for k, v in pw.items() for kk, vv in v.items()})

# ---- K07 the "2026 shift in both groups" claim: control pool AFTER minus BEFORE; by name; halves of AFTER; placebo cut dates; other instruments on the same windows
ctl = c01[c01.g == 0]; (bb, sb), (ba, sa) = slope(ctl[ctl.after == 0]), slope(ctl[ctl.after == 1]); per = []
for sy, q in c01.groupby("symbol"):
    q0, q1 = q[q.after == 0], q[q.after == 1]; per.append(dict(symbol=sy, treated=int(q.g.iloc[0]), slope_before=slope(q0)[0], slope_after=slope(q1)[0], n_before=len(q0), n_after=len(q1), atr_pct_med=q.atr_pct.median(), dvol_med=q.dollar_vol_20d.median()))
PN = pd.DataFrame(per); PN["chg"] = PN.slope_after - PN.slope_before; PN.to_csv(OUT + "/k1_per_name_change.csv", index=False, float_format="%.5f")
cn = PN[PN.treated == 0]; tn = PN[PN.treated == 1]
from math import comb
kneg = int((cn.chg < 0).sum()); psign = sum(comb(len(cn), i) for i in range(kneg, len(cn) + 1)) / 2 ** len(cn)
rec("K07a", "control pool slope AFTER minus BEFORE (the 'market-wide 2026 shift')", before=bb, after=ba, chg=ba - bb, se=math.sqrt(sb ** 2 + sa ** 2), t=(ba - bb) / math.sqrt(sb ** 2 + sa ** 2), names_more_negative=kneg, names=len(cn), sign_test_p_one_sided=psign,
    name_level_mean_chg=cn.chg.mean(), name_level_t=cn.chg.mean() / (cn.chg.std(ddof=1) / math.sqrt(len(cn))), treated_names_more_negative=int((tn.chg < 0).sum()), treated_name_mean_chg=tn.chg.mean(),
    treated_name_t=tn.chg.mean() / (tn.chg.std(ddof=1) / math.sqrt(len(tn))))
allS = pd.concat([c01]).sort_values("date"); aft = allS[allS.after == 1]
for nm, lo, hi in (("Feb-Jun 2026", "2026-02-02", "2026-06-30"), ("Jul-Dec 2026", "2026-07-01", "2026-12-31"), ("Oct-Dec 2026", "2026-10-01", "2026-12-31")):
    q = aft[(aft.date >= lo) & (aft.date <= hi)]; bt, st = slope(q[q.g == 1]); bc, sc = slope(q[q.g == 0]); rec("K07b", "AFTER split: slopes in " + nm, treated=bt, treated_se=st, control=bc, control_se=sc, control_minus_before=bc - bb, se=math.sqrt(sc ** 2 + sb ** 2))
# all 38 names pooled: placebo cut dates across the whole Block S span (every month start), slope after-cut minus before-cut
al = c01.copy(); cuts = sorted(set(al.ym))[3:-3]; pc = []
for ym in cuts:
    q0, q1 = al[al.ym < ym], al[al.ym >= ym]; (b0, s0), (b1, s1) = slope(q0), slope(q1); pc.append(dict(cut=ym, chg=b1 - b0, t=(b1 - b0) / math.sqrt(s0 ** 2 + s1 ** 2)))
PC = pd.DataFrame(pc); PC.to_csv(OUT + "/k1_cut_dates_all38.csv", index=False, float_format="%.4f")
rec("K07c", "all 38 names pooled, slope change at every monthly cut date (is 2026-02 special?)", cut_2026_02_t=float(PC.t[PC.cut == "2026-02"].iloc[0]), most_negative_t=PC.t.min(), at_cut=PC.cut[PC.t.idxmin()], cuts=len(PC), cuts_with_t_below_minus2=int((PC.t < -2).sum()))
# same two windows in instruments outside the stock set
br = p[p.block == "bridge"].copy(); br["after"] = np.where((br.date >= "2025-05-01") & (br.date <= "2026-01-15"), 0, np.where(br.date >= "2026-02-02", 1, -1)); br = br[br.after >= 0]
for nm, syms in (("11 sector ETFs (SPY-hedged)", [s for s in br.symbol.unique() if s.startswith("XL")]), ("SPY (unhedged)", ["SPY"]), ("QQQ, IWM (SPY-hedged)", ["QQQ", "IWM"])):
    q = br[br.symbol.isin(syms)]; (b0, s0), (b1, s1) = slope(q[q.after == 0]), slope(q[q.after == 1]); rec("K07d", "same BEFORE / AFTER windows: " + nm, before=b0, after=b1, chg=b1 - b0, se=math.sqrt(s0 ** 2 + s1 ** 2), t=(b1 - b0) / math.sqrt(s0 ** 2 + s1 ** 2))
# unhedged SPY-move regime: how big were mornings in the two windows (volatility regime)
sp_ = br[br.symbol == "SPY"]; rec("K07e", "regime description: SPY morning move size (bp, |m|) and stock m* spread by window", spy_abs_m_before=sp_[sp_.after == 0].m.abs().mean(), spy_abs_m_after=sp_[sp_.after == 1].m.abs().mean(),
    sd_mstar_treated_before=c01[(c01.g == 1) & (c01.after == 0)].m_star.std(), sd_mstar_treated_after=c01[(c01.g == 1) & (c01.after == 1)].m_star.std(), sd_mstar_control_before=c01[(c01.g == 0) & (c01.after == 0)].m_star.std(), sd_mstar_control_after=c01[(c01.g == 0) & (c01.after == 1)].m_star.std())

# ---- K08 comparability of controls and selection by the news-day rule and clipping
Sa = allp[(allp.block == "S") & allp.wave.isin([0, 1]) & allp.period.isin(["BEFORE", "AFTER"])]; nd = Sa.groupby(["treated", "period"]).news_day.mean()
rec("K08", "comparability: treated vs control names; news-day drop share per cell; clipped rows", atr_pct_med_treated=tn.atr_pct_med.median(), atr_pct_med_control=cn.atr_pct_med.median(), dvol_med_treated=tn.dvol_med.median(), dvol_med_control=cn.dvol_med.median(),
    news_drop_treated_before=nd[(1, "BEFORE")], news_drop_treated_after=nd[(1, "AFTER")], news_drop_control_before=nd[(0, "BEFORE")], news_drop_control_after=nd[(0, "AFTER")],
    clipped_share=float(((c01.m_star.abs() >= 3) | (c01.a_star.abs() >= 3)).mean()), slope_gap_before=float(g1 * 0 + gap_se(bef)[0]))

# ---- K09 robustness of the outcome: C01 with other measures of "comes back"
c = c01.copy(); c["rx"] = c.groupby(["g", "after"]).m_star.rank(pct=True) - 0.5; c["ry"] = c.groupby(["g", "after"]).a_star.rank(pct=True) - 0.5
e, s, _ = did(c, x="rx", y="ry"); rec("K09a", "C01 with ranks (Spearman-type slope; not driven by big rows)", est=e, se=s, t=e / s)
c["sx"] = np.sign(c.m_star); c["sy"] = np.sign(c.a_star); e, s, _ = did(c, x="sx", y="sy"); rec("K09b", "C01 with signs only (same direction vs opposite)", est=e, se=s, t=e / s)
big = c[c.m_star.abs() >= 0.5]; e, s, bs = did(big); rec("K09c", "C01 slope on rows with |m*| >= 0.5 only", est=e, se=s, t=e / s, rows=len(big))
c["m_bp_h"] = c.m_h; c["a_bp_h"] = c.a_h; e, s, _ = did(c, x="m_bp_h", y="a_bp_h"); rec("K09d", "C01 in raw hedged bp (no ATR scaling: volatile names weigh more)", est=e, se=s, t=e / s)
# controls restricted to the 15 calmer names (closer to the treated names' range)
calm = set(cn.sort_values("atr_pct_med").symbol.iloc[:15]); q = c01[(c01.g == 1) | c01.symbol.isin(calm)]; e, s, _ = did(q); rec("K09e", "C01 against the 15 calmer control names only", est=e, se=s, t=e / s)
wild = c01[(c01.g == 1) | ~c01.symbol.isin(calm)]; e, s, _ = did(wild); rec("K09f", "C01 against the 15 more volatile control names only", est=e, se=s, t=e / s)
# expiry days only in AFTER for treated (Mon/Wed/Fri expiry) vs all control days: where the story should be strongest
q = c01[~((c01.g == 1) & (c01.after == 1) & (c01.expiry_day == 0))]; e, s, _ = did(q); rec("K09g", "C01 keeping only expiry days in the treated-after cell", est=e, se=s, t=e / s, treated_after_rows=int(((q.g == 1) & (q.after == 1)).sum()))

# ---- K10 analyst 2 X1 (sector ETFs, 2022-26 minus 2016-21, t -2.4): every other break year, drop one year, per ETF, yearly-slope t
sec = p[(p.block == "bridge") & p.symbol.str.startswith("XL")].copy(); sec["yr"] = sec.date.str[:4].astype(int); bk = []
for y in range(2018, 2026):
    (b0, s0), (b1, s1) = slope(sec[sec.yr < y]), slope(sec[sec.yr >= y]); bk.append(dict(first_late_year=y, early=b0, late=b1, chg=b1 - b0, se=math.sqrt(s0 ** 2 + s1 ** 2), t=(b1 - b0) / math.sqrt(s0 ** 2 + s1 ** 2)))
BK = pd.DataFrame(bk); d1 = []
for y in sorted(sec.yr.unique()):
    q = sec[sec.yr != y]; (b0, s0), (b1, s1) = slope(q[q.yr < 2022]), slope(q[q.yr >= 2022]); d1.append(dict(dropped_year=y, chg=b1 - b0, t=(b1 - b0) / math.sqrt(s0 ** 2 + s1 ** 2)))
D1 = pd.DataFrame(d1); ys = sec.groupby("yr").apply(lambda q: slope(q)[0]); e_, l_ = ys[ys.index < 2022], ys[ys.index >= 2022]; sp2 = math.sqrt(((len(e_) - 1) * e_.var() + (len(l_) - 1) * l_.var()) / (len(ys) - 2) * (1 / len(e_) + 1 / len(l_)))
pe = sec.groupby("symbol").apply(lambda q: slope(q[q.yr >= 2022])[0] - slope(q[q.yr < 2022])[0])
BK.to_csv(OUT + "/k1_sector_break_years.csv", index=False, float_format="%.4f"); D1.to_csv(OUT + "/k1_sector_drop_year.csv", index=False, float_format="%.4f")
# permutation over which years are "late": all C(11,5) splits of yearly slopes
import itertools
yv = ys.values; real = l_.mean() - e_.mean(); cnt = tot = 0
for comb_ in itertools.combinations(range(len(yv)), len(l_)):
    m_ = np.zeros(len(yv), bool); m_[list(comb_)] = True; tot += 1; cnt += (yv[m_].mean() - yv[~m_].mean()) <= real + 1e-12
rec("K10", "sector ETF slope, late minus early: other break years, drop one year, per ETF, years as the unit", t_2022_break=float(BK.t[BK.first_late_year == 2022].iloc[0]), t_2021_break=float(BK.t[BK.first_late_year == 2021].iloc[0]), most_negative_t=BK.t.min(), at_year=int(BK.first_late_year[BK.t.idxmin()]),
    drop_year_weakest_t=D1.t.max(), drop_year_weakest=int(D1.dropped_year[D1.t.idxmax()]), drop_2026_t=float(D1.t[D1.dropped_year == 2026].iloc[0]), etfs_negative=int((pe < 0).sum()), etfs=len(pe), yearly_mean_diff=real, yearly_t_9df=real / sp2, year_permutation_p_one_sided=cnt / tot)

# ---- K11 analyst 3: recompute Day t from the trade file for the CONFIRM stock cells
tr3 = pd.read_csv(OUT + "/../a3/a3_trades.csv"); lib.guard_dates(tr3.date); ck = []
for (cf, pe_), q in tr3.groupby(["config", "period"]):
    dm = q.groupby("date").R.mean(); dg = q.groupby("date").gross_R.mean(); ck.append(dict(config=cf, period=pe_, n=len(q), days=len(dm), avg_R=q.R.mean(), day_mean_R=dm.mean(), day_t=dm.mean() / (dm.std(ddof=1) / math.sqrt(len(dm))) if len(dm) > 2 else np.nan,
                                                                                         day_t_before_cost=dg.mean() / (dg.std(ddof=1) / math.sqrt(len(dg))) if len(dg) > 2 else np.nan))
CK = pd.DataFrame(ck); CK.to_csv(OUT + "/k1_a3_day_t_recheck.csv", index=False, float_format="%.4f"); print(CK[CK.period == "CONFIRM"].round(3).to_string())

# ---- K12 one family for everything that was looked at (mechanism tests, one-sided p in the predicted direction): Holm
allp_ = {"C01": 0.466, "C03": 0.663, "C04": 0.564, "C05": 0.800, "C06": 0.487, "C07": 0.229, "C08": 0.963, "C09": 0.806, "C10": 0.220, "C11": 0.229, "C12": 0.138, "C13": 0.113, "C14": 0.225, "C15": 0.803, "C16": 0.503, "C17": 0.228, "C18": 0.911,
         "K05_febmar_searched": float((sp.min(1) <= sr.min()).mean())}
srt = sorted(allp_.items(), key=lambda kv: kv[1]); rec("K12", "Holm over every mechanism test looked at (18 incl. the Feb-Mar hint)", smallest=srt[0][0], smallest_p=srt[0][1], holm_p_smallest=min(1.0, len(srt) * srt[0][1]), negatives=sum(1 for k in ("C01", "C03", "C07", "C08", "C10", "C11", "C13", "C14", "C15", "C16", "C17") if k not in ("C03", "C08", "C15", "C16")))
pd.DataFrame(R).to_csv(OUT + "/k1_checks.csv", index=False); json.dump(R, open(OUT + "/k1_checks.json", "w"), indent=1, default=str)
