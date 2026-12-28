"""I1 T4: does the direction of a reading flip between months? Top minus bottom fifth up-rate per month (t4_months.csv), 15 full months.
Q = heterogeneity chi-square of the monthly spreads around their weighted mean (14 df; small p = months really differ). Educational only."""
import sys; from pathlib import Path; import numpy as np, pandas as pd; from scipy.stats import chi2
R = Path(sys.argv[1]); m = pd.read_csv(R / "t4_months.csv"); O = []
for (v, l), g in m[~m.partial].groupby(["reading", "label"], sort=False):
    x = g.top_bottom_up_pts.to_numpy(); se = np.abs(x / g.top_bottom_t.to_numpy()); w = 1 / se ** 2; mu = (w * x).sum() / w.sum(); q = (w * (x - mu) ** 2).sum(); s = np.sign(x)
    O.append(dict(reading=v, label=l, mean_pts=mu, mean_t=mu * np.sqrt(w.sum()), months_plus=int((s > 0).sum()), months_minus=int((s < 0).sum()), sign_changes=int((s[1:] != s[:-1]).sum()), sig_plus=int((x / se > 1.96).sum()), sig_minus=int((x / se < -1.96).sum()), min_pts=x.min(), max_pts=x.max(), Q=q, p_same=chi2.sf(q, len(x) - 1), mean_bp=g.top_bottom_bp.mean()))
o = pd.DataFrame(O); o.to_csv(R / "t4_flip.csv", index=False, float_format="%.5g"); pd.set_option("display.width", 220); print(o[o.label.isin(["h1", "h3"])].round(3).to_string())
