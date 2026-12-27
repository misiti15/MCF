"""B17 skeptic 2 (statistics), step 3: null calibration on the REAL day structure, best cells MAIN -> RECENT, upper bounds on net R, cost of a stop. POST HOC. Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
import sk2_stats as K                                                                         # prints its own section again
Z, mi, nm, boot, kind, RES = K.Z, K.mi, K.nm, K.boot, K.kind, K.RES; print("\n\n######## sk2_cells")
def perf(z, i, x, s):
    n, N = z["n"][i], z[f"N{x}{s}"][i]; h = n > 0; m, u = mi(N, n); S = max(K.se(u, 0), K.se(u, 10)); b = N.argmax(); o = np.argsort(N)[-2:]; w = np.delete(np.arange(len(n)), b); w2 = np.delete(np.arange(len(n)), o); dm = N[h] / n[h]; q = z["spy"] > 0
    return dict(n=int(n.sum()), days=int(h.sum()), netR=m, day_t=m / S, day_eq=dm.mean(), wo_best=N[w].sum() / n[w].sum(), wo_top2=N[w2].sum() / n[w2].sum(), best_share=N[b] / N.sum() if N.sum() > 0 else np.nan, up=N[q].sum() / n[q].sum(), down=N[~q].sum() / n[~q].sum(), effect_bp=z[f"B{x}{s}"][i].sum() / n.sum() if s != "25" else np.nan)
R = []
for r in ("old", "new"):
    z = Z[r]; ev, po = kind(z)
    for i in np.flatnonzero(ev | po):
        for x in "HT":
            for s in ("25", "50", "100"): R.append(dict(c=int(z["cell"][i]), name=nm(z["cell"][i], z), period=r, exit=x, stop=s) | perf(z, i, x, s))
R = pd.DataFrame(R); w = R[R.stop != "25"]; a = w[w.period == "old"]; e = a[a.c < 400].merge(w[w.period == "new"], on=["c", "name", "exit", "stop"], suffixes=("", "_rec")); keep = ["name", "exit", "stop", "n", "days", "netR", "day_t", "day_eq", "wo_best", "wo_top2", "best_share", "up", "down", "effect_bp"]
print("top MAIN, any cell\n", a.nlargest(8, "netR")[keep].round(3).to_string()); q = e.nlargest(12, "netR"); q[keep + [k + "_rec" for k in keep[3:]]].to_csv(RES / "sk2_best_cells.csv", index=False, float_format="%.4f"); print("best event cells MAIN -> RECENT\n", q[["name", "exit", "stop", "n", "netR", "day_t", "wo_best", "best_share", "n_rec", "days_rec", "netR_rec", "day_t_rec", "wo_best_rec", "best_share_rec", "effect_bp_rec"]].round(3).to_string())
b1 = e.sort_values("netR", ascending=False).drop_duplicates("c").head(5); print("best 5 DISTINCT event cells: MAIN mean", round(b1.netR.mean(), 4), "RECENT mean", round(b1.netR_rec.mean(), 4), "; all event cells RECENT", round(e.netR_rec.mean(), 4), "; rank corr", round(e.netR.corr(e.netR_rec, method="spearman"), 3)); print("RECENT best, look-ahead\n", w[w.period == "new"].nlargest(5, "netR")[keep].round(3).to_string())
print("share of cell x stop x exit with net R > 0:", w.groupby(["period", "stop", "exit"]).netR.agg(lambda v: (v > 0).mean()).round(3).to_dict())
for r in ("old", "new"):                                                                      # one-sided simultaneous upper bound on net R: how many cells are PROVEN losers, how many merely unproven
    z = Z[r]; k = z["cell"] < 500; ev, po = kind(z); k = ev | po; M, U = zip(*[mi(z[f"N{x}{s}"][k], z["n"][k]) for x in "HT" for s in ("50", "100")]); m, u = np.concatenate(M), np.concatenate(U); d = u @ boot(u.shape[1], 10, 3000).T; S = np.maximum(K.se(u, 0), d.std(1)); c = np.quantile((-d / S[:, None]).max(0), .95); up = m + c * S; print(r, "upper bound crit", round(float(c), 2), "proven losers", int((up < 0).sum()), "of", len(m), "| upper bound below +0.05R:", int((up < .05).sum()), "| point > 0:", int((m > 0).sum()), "| crit upper-side line", round(float(np.quantile((d / S[:, None]).max(0), .95)), 2), "max t", round(float((m / S).max()), 2), "| MDE median R (power .8)", round(float(np.median((3.6 + .84) * S)), 3))
print("per-trade cost bp and price part per trade that the 0.25 stop hit")
for r in ("old", "new"):
    z = Z[r]; ev, _ = kind(z); n = z["n"][ev].sum(1); print(r, "flat-exit cost bp", round(float((z["cost"][ev].sum(1) / n).mean()), 2), "stopped at 0.25", round(float((z["KH"][ev].sum(1) / n).mean()), 3), *[f"{s}: per hit trade {float((z['PH'+s][ev].sum(1)/z['KH'][ev].sum(1)).mean()):+.2f} bp, rms per trade {float(np.sqrt(z['PPH'+s][ev].sum()/n.sum())):.0f} bp, stop effect {float((z['BH'+s][ev].sum(1)/n).mean()):+.2f}, dR {float((z['DH'+s][ev].sum(1)/n).mean()):+.4f}, size-only dR {float((z['NH25'][ev].sum(1)/n).mean()*(25/float(s)-1)):+.4f};" for s in ("50", "100")])
print("=== null calibration on the real MAIN day structure: recentred data redrawn in blocks of 10, then the study's own score.py line applied")
import score as C; C.NB = 500; z = Z["old"]; ev, po = kind(z); T = z["n"].shape[1]; n = z["n"]; fo = z["cell"] % 2 == 1; ctl = z["cell"] >= 500; g = np.random.default_rng(91); res = []; k = ev | po
cen = lambda key: z[key] - (z[key].sum(1) / n.sum(1))[:, None] * n; PP = {s: cen(f"PH{s}") for s in ("50", "100")}; BB = [cen(f"B{x}{s}")[k] for x in "HT" for s in ("50", "100")]; NN = [cen(f"N{x}{s}")[k] for x in "HT" for s in ("50", "100")]
for it in range(400):
    st = g.integers(0, T, T // 10 + 1); i = ((st[:, None] + np.arange(10)) % T).ravel()[:T]; W = C.draws(T, 1000 + it); nn = n[:, i]; L, t0 = [], []
    for s in PP:
        m, u = mi(PP[s][:, i], nn); cm, cu = mi(PP[s][ctl][:, i].sum(0), nn[ctl].sum(0)); rows = [(m[ev].mean(), u[ev].mean(0)), (m[ev & fo].mean() - m[ev & ~fo].mean(), u[ev & fo].mean(0) - u[ev & ~fo].mean(0)), (m[ev].mean() - cm, u[ev].mean(0) - cu), (cm, cu), (m[po].mean(), u[po].mean(0)), (m[po].mean() - cm, u[po].mean(0) - cu)]
        for m0, u0 in rows: t, b, _ = C.stud(np.float64(m0), u0, W); L.append(np.abs(b)); t0.append(t)
    r = [np.abs(t0).max() > np.quantile(np.max(L, 0), .95), abs(t0[0]) > np.quantile(L[0], .95)]
    for arr, two in ((BB, 1), (NN, 0)):
        l, tt = [], []
        for A in arr: m, u = mi(A[:, i], nn[k]); t, b, _ = C.stud(m, u, W); l.append(np.abs(b) if two else b); tt.append(np.abs(t) if two else t)
        r.append(np.max(tt) > np.quantile(np.concatenate(l).max(0), .95))
    res.append(r)
p = np.mean(res, 0); print("400 made-up nulls: any of 12 answer rows, events row alone, any stop effect (280), any net R (280) =", (100 * p).round(1), "+-", (196 * np.sqrt(p * (1 - p) / 400)).round(1))
