"""I16 T4 part B (ind-bb's t4_sum.py unchanged but for this line and the tag note): result tables from t4.py's sums (no new fit). usage: t4_sum.py SCRATCH_DIR RESULTS_DIR     Educational only - not financial advice.
Reads every SCRATCH/t4_cells_*.parquet + t4_months_*.csv (tags: A = h1,h2,h3 for the 15; B = m2,m3 for the T1 Holm passers).
Writes RESULTS/t4_months.csv (per reading x label x month), t4_horizon.csv (per reading x label: day- and bar-clustered skill, skill on rows where
the reading exists, months positive), t4_flip.csv (direction by month: top minus bottom fifth up-rate, fifths cut on training rows; I12's t4_flip.py)
and t4_halves.csv (months 2025-09..2026-04 against 2026-05..2026-12: spread and Brier skill in each, day-clustered; z of the difference).
2-year backtest bars only."""
import sys, glob; from pathlib import Path; import numpy as np, pandas as pd; from scipy.stats import chi2
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L
S, R = Path(sys.argv[1]), Path(sys.argv[2]); R.mkdir(exist_ok=True, parents=True)
D = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(S / "t4_cells_*.parquet")))], ignore_index=True); M = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(S / "t4_months_*.csv")))], ignore_index=True)
assert not M.duplicated(["reading", "label", "month"]).any(); M.to_csv(R / "t4_months.csv", index=False, float_format="%.6g"); months = sorted(M.month.unique()); assert len(months) == 16; H1 = set(months[:8])

def wo_top(g, k):
    d = g.groupby("day")[["br", "br0"]].sum(); x = (d.br0 - d.br).sort_values(ascending=False); d = d.drop(x.index[:k]); return 100 * (1 - d.br.sum() / d.br0.sum())
T = []
for (v, l), g in D.groupby(["reading", "label"], sort=False):
    s = L.skill(g.br.to_numpy(), g.br0.to_numpy(), g.day.to_numpy()); s["n"] = int(g.n.sum()); sb = L.skill(g.br.to_numpy(), g.br0.to_numpy(), g.cell.to_numpy())
    c = L.skill(g.cbr.to_numpy(), g.cbr0.to_numpy(), g.day.to_numpy()); k = L.skill(g.ll.to_numpy(), g.ll0.to_numpy(), g.day.to_numpy()); ge = g[g.en > 0]; e = L.skill(ge.ebr.to_numpy(), ge.ebr0.to_numpy(), ge.day.to_numpy()); f = M[(M.reading == v) & (M.label == l)]
    sg = np.sign(f.top_bottom_up_pts); T.append(dict(reading=v, label=l, **s, se_bar=sb["se"], t_bar=sb["t"], bars=sb["days"], wo_top2_days=wo_top(g, 2), logloss_skill=k["skill"], logloss_t=k["t"], common_rows_skill=c["skill"], common_lo=c["lo"], common_hi=c["hi"], common_n=int(g.cn.sum()),
             exists_skill=e["skill"], exists_lo=e["lo"], exists_hi=e["hi"], exists_t=e["t"], exists_n=int(g.en.sum()), exists_months_pos=int((f.brier_skill_exists > 0).sum()),
             full_months=len(f), months_pos=int((f.brier_skill > 0).sum()), share_pos=(f.brier_skill > 0).mean(), worst_month=f.brier_skill.min(), best_month=f.brier_skill.max(), months_slope_neg=int((f.cal_slope <= 0).sum()),
             spread_med=f.top_bottom_up_pts.median(), spread_months_plus=int((sg > 0).sum()), spread_months_minus=int((sg < 0).sum()), spread_sig_plus=int((f.top_bottom_t > 1.96).sum()), spread_sig_minus=int((f.top_bottom_t < -1.96).sum())))
T = pd.DataFrame(T); T.to_csv(R / "t4_horizon.csv", index=False, float_format="%.6g")

Dd = D.groupby(["reading", "label", "month", "day"], sort=False)[["br", "br0", "ebr", "ebr0", "n", "nA", "sA", "nB", "sB"]].sum().reset_index()
def spr(g):
    """pooled top minus bottom fifth up-rate (pts) with a day-clustered se"""
    NA, NB = g.nA.sum(), g.nB.sum()
    if NA < 100 or NB < 100: return np.nan, np.nan
    a, b = g.sA.sum() / NA, g.sB.sum() / NB; e = (g.sA - a * g.nA) / NA - (g.sB - b * g.nB) / NB; G = len(g); return 100 * (a - b), 100 * np.sqrt((e ** 2).sum() * G / (G - 1))
O, Hh = [], []
for (v, l), g in M.groupby(["reading", "label"], sort=False):
    g = g[np.isfinite(g.top_bottom_up_pts) & np.isfinite(g.top_bottom_t) & (g.top_bottom_t != 0)]; x = g.top_bottom_up_pts.to_numpy(); se = np.abs(x / g.top_bottom_t.to_numpy()); w = 1 / se ** 2; mu = (w * x).sum() / w.sum(); q = (w * (x - mu) ** 2).sum(); s = np.sign(x)
    d = Dd[(Dd.reading == v) & (Dd.label == l)]; a, b = d[d.month.isin(H1)], d[~d.month.isin(H1)]; (xa, ea), (xb, eb), (xx, ex) = spr(a), spr(b), spr(d)
    sa, sb = L.skill(a.br.to_numpy(), a.br0.to_numpy(), a.day.to_numpy()), L.skill(b.br.to_numpy(), b.br0.to_numpy(), b.day.to_numpy()); ea_, eb_ = L.skill(a.ebr.to_numpy(), a.ebr0.to_numpy(), a.day.to_numpy()), L.skill(b.ebr.to_numpy(), b.ebr0.to_numpy(), b.day.to_numpy())
    O.append(dict(reading=v, label=l, months_with_spread=len(x), plain_mean_pts=x.mean(), median_pts=float(np.median(x)), se_vs_spread_corr=float(np.corrcoef(se, x)[0, 1]), mean_pts=mu, mean_t=mu * np.sqrt(w.sum()), months_plus=int((s > 0).sum()), months_minus=int((s < 0).sum()), sign_changes=int((s[1:] != s[:-1]).sum()), sig_plus=int((x / se > 1.96).sum()), sig_minus=int((x / se < -1.96).sum()),
                  min_pts=x.min(), max_pts=x.max(), Q=q, p_same=chi2.sf(q, len(x) - 1), mean_bp=g.top_bottom_bp.mean(), pooled_pts=xx, pooled_t=xx / ex))
    Hh.append(dict(reading=v, label=l, h1_days=len(a), h2_days=len(b), h1_spread_pts=xa, h1_spread_t=xa / ea, h2_spread_pts=xb, h2_spread_t=xb / eb, spread_sign_flips=bool(np.sign(xa) * np.sign(xb) < 0), both_sig_opposite=bool((xa / ea) * (xb / eb) < 0 and min(abs(xa / ea), abs(xb / eb)) > 1.96),
                   diff_pts=xb - xa, diff_z=(xb - xa) / np.hypot(ea, eb), h1_skill=sa["skill"], h1_lo=sa["lo"], h1_hi=sa["hi"], h1_t=sa["t"], h2_skill=sb["skill"], h2_lo=sb["lo"], h2_hi=sb["hi"], h2_t=sb["t"],
                   skill_diff_z=(sb["skill"] - sa["skill"]) / np.hypot(sa["se"], sb["se"]), h1_exists_skill=ea_["skill"], h1_exists_t=ea_["t"], h2_exists_skill=eb_["skill"], h2_exists_t=eb_["t"]))
o, h = pd.DataFrame(O), pd.DataFrame(Hh); o.to_csv(R / "t4_flip.csv", index=False, float_format="%.5g"); h.to_csv(R / "t4_halves.csv", index=False, float_format="%.5g"); pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60)
print(T[["reading", "label", "skill", "lo", "hi", "t", "t_bar", "n", "wo_best_day", "wo_top2_days", "best_day_share", "logloss_skill", "common_rows_skill", "exists_skill", "exists_lo", "exists_t", "exists_n", "months_pos", "exists_months_pos", "worst_month", "best_month"]].round(4).to_string())
print(o.round(3).to_string()); print(h.round(4).to_string()); print("DONE")
