"""B3 task 2 sensitivity (POST HOC, no config): concentration and day noise on FIT with and without 2025-04-02..04-11 (tariff days).
t2_april.py <score dir> <results dir>. 2-year screen. Educational only - not financial advice."""
import json, sys, warnings
from pathlib import Path
import numpy as np
from common import day_stats
warnings.filterwarnings("ignore")
z = np.load(Path(sys.argv[1]) / "days.npz"); o = np.argsort(z["days"]); o = o[z["keep"][o]]; o = o[z["days"][o] <= "2025-12-31"]; dd = z["days"][o]
N, S = (z[k][:, o].astype(float) for k in "NS"); ap = (dd >= "2025-04-02") & (dd <= "2025-04-11"); J = {"april_days": int(ap.sum())}


def el_(f, nf): return ((f.n >= 60) & (f.days >= 20) & f.n.div(nf).between(1, 40)).to_numpy()


a, b = day_stats(N, S), day_stats(N[:, ~ap], S[:, ~ap]); ea, eb = el_(a, len(dd)), el_(b, (~ap).sum()); ba = ea & (a.avg > 0).to_numpy(); bb = eb & (b.avg > 0).to_numpy()
J["base"] = int(ba.sum()); J["base_still_positive_without_april"] = int((ba & (b.avg > 0).to_numpy()).sum()); J["base_avg_without_april_median"] = float(b.avg[ba].median()); J["april_share_of_base_trades_mean"] = float((N[ba][:, ap].sum(1) / N[ba].sum(1)).__array__().mean())
for k, f, e, m in (("with", a, ea, ba), ("without", b, eb, bb)):
    sg = ((f.avg / f.t).abs() * np.sqrt(f.eff))[e]; J[k] = dict(eligible=int(e.sum()), base=int(m.sum()), share_med=float(f.share[m].median()), share_ge50=float((f.share[m] >= .5).mean()), F1=int((f.share[m] < .5).sum()), F2=int((f.share[m] < .2).sum()), eff_med_elig=float(f.eff[e].median()), eff_med_base=float(f.eff[m].median()), eff_max_elig=float(f.eff[e].max()), sig_med=float(sg.median()), need_exp_t2_05=float((2 * sg.median() / .05) ** 2), need_80pct_05=float((2.84 * sg.median() / .05) ** 2), eff_ge60=int((f.eff[m] >= 60).sum()), eff_ge197=int((f.eff[e] >= 197).sum()))
json.dump(J, open(Path(sys.argv[2]) / "t2_april.json", "w"), indent=1); print(json.dumps(J, indent=1))
