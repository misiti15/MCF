"""B3 skeptic (meaning, leakage). POST HOC checks, no new config. 2-year screen. Educational only - not financial advice.
sk_meaning.py <score dir> <results dir> <t3 dir>"""
import sys, json
from scipy.stats import rankdata
_a = list(sys.argv)
import filters as F
from filters import *
import relative as RL
o_ = {}; T3 = Path(_a[3]); nf = FIT.sum(); a = day_stats(N[:, FIT], S[:, FIT]); el, base, _ = make(a, nf)
# 1 selection uses FIT only: corrupt VALID, rebuild the R cuts
def cuts(NN, SS):
    q = day_stats(NN[:, FIT], SS[:, FIT]); pos = pd.Series((SS[:, FIT] > 0).sum(1) / np.maximum((NN[:, FIT] > 0).sum(1), 1)); return RL.rel(base, q, pos)
R = cuts(N, S); r_ = np.random.default_rng(0); S2, N2 = S.copy(), N.copy(); S2[:, VAL] = r_.normal(size=S2[:, VAL].shape); N2[:, VAL] = 1
o_["cuts_identical_when_VALID_scrambled"] = all((R[k] == cuts(N2, S2)[k]).all() for k in R)
# 2 finalists' R6 (t4_freeze, 305) vs scored R6 (relative.py, 304)
r6 = np.zeros(len(base), bool)
for c in np.unique(cell):
    i = np.flatnonzero(base & (cell == c)); q = a.iloc[i]; m = (rankdata(q["share"]) + rankdata(-q["eff"]) + rankdata(-q["eq"])) / 3; r6[i[np.lexsort((q["share"], m))[:len(i) // 3]]] = True
T = pd.read_csv(OUT / "finalists_frozen.csv"); fi = T.spec[T.id.str[0] == "F"].to_numpy(); pi = T.spec[T.id.str[0] == "P"].to_numpy()
o_["R6"] = dict(scored=int(R["R6"].sum()), freeze=int(r6.sum()), both=int((r6 & R["R6"]).sum()), finalists_in_scored=int(R["R6"][fi].sum()), placebos_in_scored=int(R["R6"][pi].sum()))
# 3 'no spec has enough effective days'
sig = (a.avg / a.t).abs() * np.sqrt(a.eff); e = el
et = .05 * np.sqrt(a.eff) / sig
o_["own_noise"] = {g: dict(specs=int(m.sum()), expected_t_ge2=int((et[m] >= 2).sum()), power80=int((et[m] >= 2.84).sum())) for g, m in (("eligible", e), ("BASE", base))}
o_["own_noise"]["eligible_by_exit_t2"] = {g: int((et[e & (geom == g)] >= 2).sum()) for g in np.unique(geom)}
# 4 which true edge do the observed shares look like? (sim rows, FIT eff mix of BASE)
G = pd.read_csv(OUT / "t2_genuine.csv"); LAB = ["<10", "10-20", "20-30", "30-40", "40-60", "60-80", "80+"]; b = np.digitize(a.eff[base], [0, 10, 20, 30, 40, 60, 80, 400]) - 1; mix = np.bincount(b, minlength=7) / len(b)
o_["share_ge50_given_pos_at_BASE_mix"] = {f"{n}_{x}": round(float(sum(mix[i] * G[(G.noise == n) & (G.true_edge == x) & (G.eff_days == LAB[i])].share_ge50_if_pos.iloc[0] for i in range(7))), 3) for n in ("boot", "flip") for x in (-.1, 0, .05, .1, .2)}
o_["observed_BASE_share_ge50"] = float((a.share[base] >= .5).mean()); o_["eligible_FIT_mean_R"] = float(a.avg[el].mean()); o_["eligible_FIT_mean_gross_approx"] = None
# 5 finalists group test: smallest detectable, chance of a true +0.05R passing t>=2.81 at its own VALID noise
v = day_stats(N[:, VAL], S[:, VAL]); g = json.load(open(OUT / "finalists_group.json")); from scipy.stats import norm
o_["finalist_min_detect"] = {k: round(2.8 * g[k]["se"], 3) for k in ("difference_R", "difference_excess")}
o_["pass_power"] = {f"{x}": [round(float(1 - norm.cdf(2.81 - x / (abs(v.avg[i] / v.t[i])))), 3) for i in fi] for x in (.05, .1, .2)}
# 6 cost decomposition
z = np.load(T3 / "decomp.npz"); dd = np.load(D / "days.npz"); od = np.argsort(dd["days"]); od = od[dd["keep"][od]]; ids = z["ids"]; ps = {i: j for j, i in enumerate(ids)}
K, Kc, E = (z[k][:, od].astype(float) for k in ("K", "Kc", "E")); nV = N[ids][:, VAL].sum(1); nF = N[ids][:, FIT].sum(1)
with np.errstate(all="ignore"):
    kv, kcv, kf, ev = K[:, VAL].sum(1) / nV, Kc[:, VAL].sum(1) / nV, K[:, FIT].sum(1) / nF, E[:, VAL].sum(1) / nV
    x = X[ids][:, VAL].sum(1) / nV
j = np.array([ps[i] for i in fi]); o_["finalists_VALID"] = [dict(id=f"F{q+1:02d}", avg=round(float(v.avg[i]), 4), cost=round(float(kv[p]), 4), gross=round(float(v.avg[i] + kv[p]), 4), excess=round(float(x[p]), 4), gross_excess=round(float(x[p] + kv[p] - kcv[p]), 4)) for q, (i, p) in enumerate(zip(fi, j))]
le = np.array([ps[i] for i in np.flatnonzero(el)]); lb = np.array([ps[i] for i in np.flatnonzero(base)])
o_["VALID_mean_of_specs"] = {n: dict(net=float((v.avg.to_numpy()[ids])[q].mean()), cost=float(kv[q].mean()), gross=float(((v.avg.to_numpy()[ids]) + kv)[q].mean()), entry_cost=float(ev[q].mean()), share_specs_entry_cost_gt_015=float((ev[q] > .15).mean())) for n, q in (("eligible", le), ("BASE", lb))}
o_["BASE_pos_on_VALID"] = float((v.avg[base] > 0).mean())
L = pd.read_csv(OUT / "live_link_setups.csv"); o_["live"] = dict(pos=int((L.live_avg > 0).sum()), pos_ge50=int((L.live_share[L.live_avg > 0] >= .5).sum()), min_share_pos=float(L.live_share[L.live_avg > 0].min()), days_median=float(L.live_days.median()), days_lt15=int((L.live_days < 15).sum()), n_med=float(L.live_n.median()), F1=L[L.fit_share < .5][["setup", "live_n", "live_days", "live_avg", "live_t"]].round(3).values.tolist())
json.dump(o_, open(OUT / "sk_meaning.json", "w"), indent=1, default=float); print(json.dumps(o_, indent=1, default=float))
