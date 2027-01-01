"""I12 T4 (I11's t4_flip.py unchanged but for this line): does the direction of a reading flip between months, or between the first and second half of the test months?
usage: t4_flip.py SCRATCH_DIR RESULTS_DIR      after t4.py.      Educational only - not financial advice.
Direction = top minus bottom fifth up-rate (fifths cut on training rows). No new fit: splits of the t4.py predictions.
Months (I1's t4_flip.py): Q = heterogeneity chi-square of the 16 monthly spreads around their weighted mean (15 df; small p = months really differ).
mean_pts / mean_t / Q use 1 / se^2 weights; where a month's se moves with its spread (se_vs_spread_corr) they lean to the low-se months, so the
plain mean and the median of the 16 monthly spreads are printed next to them [added columns, same predictions].
Halves [added split]: months 2025-09..2026-04 against 2026-05..2026-12, spread and Brier skill in each, day-clustered; z of the difference.
Writes RESULTS/t4_flip.csv (per reading x label) and t4_halves.csv."""
import sys; from pathlib import Path; import numpy as np, pandas as pd; from scipy.stats import chi2
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L
S, R = Path(sys.argv[1]), Path(sys.argv[2]); m = pd.read_csv(R / "t4_months.csv"); D = pd.read_parquet(S / "t4_cells.parquet")
D = D.groupby(["reading", "label", "month", "day"], sort=False)[["br", "br0", "n", "nA", "sA", "nB", "sB"]].sum().reset_index(); months = sorted(D.month.unique()); assert len(months) == 16; H1 = set(months[:8])

def spr(g):
    """pooled top minus bottom fifth up-rate (pts) with a day-clustered se"""
    NA, NB = g.nA.sum(), g.nB.sum()
    if NA < 100 or NB < 100: return np.nan, np.nan
    a, b = g.sA.sum() / NA, g.sB.sum() / NB; e = (g.sA - a * g.nA) / NA - (g.sB - b * g.nB) / NB; G = len(g); return 100 * (a - b), 100 * np.sqrt((e ** 2).sum() * G / (G - 1))

O, Hh = [], []
for (v, l), g in m.groupby(["reading", "label"], sort=False):
    g = g[np.isfinite(g.top_bottom_up_pts) & np.isfinite(g.top_bottom_t) & (g.top_bottom_t != 0)]; x = g.top_bottom_up_pts.to_numpy(); se = np.abs(x / g.top_bottom_t.to_numpy()); w = 1 / se ** 2; mu = (w * x).sum() / w.sum(); q = (w * (x - mu) ** 2).sum(); s = np.sign(x)
    d = D[(D.reading == v) & (D.label == l)]; a, b = d[d.month.isin(H1)], d[~d.month.isin(H1)]; (xa, ea), (xb, eb), (xx, ex) = spr(a), spr(b), spr(d)
    sa, sb = L.skill(a.br.to_numpy(), a.br0.to_numpy(), a.day.to_numpy()), L.skill(b.br.to_numpy(), b.br0.to_numpy(), b.day.to_numpy())
    O.append(dict(reading=v, label=l, months_with_spread=len(x), plain_mean_pts=x.mean(), median_pts=float(np.median(x)), se_vs_spread_corr=float(np.corrcoef(se, x)[0, 1]), mean_pts=mu, mean_t=mu * np.sqrt(w.sum()), months_plus=int((s > 0).sum()), months_minus=int((s < 0).sum()), sign_changes=int((s[1:] != s[:-1]).sum()), sig_plus=int((x / se > 1.96).sum()), sig_minus=int((x / se < -1.96).sum()),
                  min_pts=x.min(), max_pts=x.max(), Q=q, p_same=chi2.sf(q, len(x) - 1), mean_bp=g.top_bottom_bp.mean(), pooled_pts=xx, pooled_t=xx / ex))
    Hh.append(dict(reading=v, label=l, h1_days=len(a), h2_days=len(b), h1_spread_pts=xa, h1_spread_t=xa / ea, h2_spread_pts=xb, h2_spread_t=xb / eb, spread_sign_flips=bool(np.sign(xa) * np.sign(xb) < 0), both_sig_opposite=bool((xa / ea) * (xb / eb) < 0 and min(abs(xa / ea), abs(xb / eb)) > 1.96),
                   diff_pts=xb - xa, diff_z=(xb - xa) / np.hypot(ea, eb), h1_skill=sa["skill"], h1_lo=sa["lo"], h1_hi=sa["hi"], h1_t=sa["t"], h2_skill=sb["skill"], h2_lo=sb["lo"], h2_hi=sb["hi"], h2_t=sb["t"]))
o, h = pd.DataFrame(O), pd.DataFrame(Hh); o.to_csv(R / "t4_flip.csv", index=False, float_format="%.5g"); h.to_csv(R / "t4_halves.csv", index=False, float_format="%.5g"); pd.set_option("display.width", 300)
print(o[o.label.isin(["h1", "h3"])].round(3).to_string()); print(h[h.label.isin(["h1", "h3"])].round(4).to_string()); print("DONE")
