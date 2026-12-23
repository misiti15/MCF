"""Step 4: timing ensemble (B=200). Educational only - not financial advice."""
import json, time, sys
import numpy as np, pandas as pd
import common as C, lib
SM = C.SM
t0 = time.time()
pop = C.patch_scorer()
sel = json.load(open(C.V + "/RESULTS_q.json"))["selection"]; margin = sel["margin"]
P = C.replay(); P = P[P.setup.isin(set(pop["CAL16"]) | set(pop["WIDE"]))].reset_index(drop=True)
L = C.live_all(); L = L[SM._cover_mask(L, C.COVER)].reset_index(drop=True)
off = np.load(C.V + "/cal_offsets.npy")
grid = np.array([0, 30, 60, 90]); q = grid[np.abs(np.clip(off, 0, 90)[:, None] - grid[None, :]).argmin(1)]
probs = np.array([(q == g).mean() for g in grid])
# precompute R for each offset in OFFS
Rk = {o: lib.reprice(P, float(o)).r.values - margin for o in C.OFFS}
miss = {o: lib.reprice(P, float(o)).attrs["missing_quotes"] for o in (0, 30, 90)}
rng = np.random.default_rng(11); Bn = 200
setups = P.setup.values; dates = P.date.values
draws = []
for b in range(Bn):
    lag = rng.choice(grid, size=len(P), p=probs)
    u = rng.random(len(P)); shift = np.where(u < 0.04, -60, np.where(u < 0.08, 60, 0))
    o = lag + shift
    r = np.zeros(len(P))
    for k in C.OFFS:
        mk = o == k; r[mk] = Rk[k][mk]
    draws.append(r)
draws = np.array(draws)  # B x n
# per-setup avg R and wo-best-day per draw
res = {}
lst = lib.setup_stats(lib.restrict(L, pop["CAL16"] + pop["WIDE"], "all"))
rows = []
for s in np.unique(setups):
    ix = np.where(setups == s)[0]
    if len(ix) < 10 or s not in lst.index or lst.loc[s].n < 10: continue
    avgs = draws[:, ix].mean(1)
    dd = pd.DataFrame(draws[:, ix].T); dd["date"] = dates[ix]
    ds = dd.groupby("date").sum(); dc = dd.groupby("date").size()
    tot = ds.sum(0); best = ds.max(0); bestc = dc.loc[ds.idxmax(0).values].values
    wo = (tot.values - best.values) / np.maximum(len(ix) - bestc, 1)
    n = len(ix); shr = n / (n + 150) * avgs + 150 / (n + 150) * (-0.10)
    live = lst.loc[s]
    rows.append(dict(setup=s, pop="CAL16" if s in pop["CAL16"] else "WIDE", old8=s in pop["OLD8"], n=n, live_avg=live.avg, live_wo=live.wo,
                     live_shrunk=live.shrunk, p_med=np.median(avgs), p10=np.percentile(avgs, 10), p90=np.percentile(avgs, 90),
                     p025=np.percentile(avgs, 2.5), p975=np.percentile(avgs, 97.5), spread=avgs.max() - avgs.min(), sd=avgs.std(),
                     sign_flip=bool((np.sign(avgs) != np.sign(np.median(avgs))).any()),
                     wo_med=np.median(wo), wo_flip=bool((np.sign(wo) != np.sign(np.median(wo))).any()),
                     shr_lo=np.percentile(shr, 2.5), shr_med=np.median(shr)))
T = pd.DataFrame(rows)
T.round(4).to_csv(C.V + "/ensemble_per_setup.csv", index=False)
for name, g in (("CAL16", T[T["pop"] == "CAL16"]), ("WIDE", T[T["pop"] == "WIDE"]), ("OLD8", T[T.old8])):
    res[name] = dict(setups=len(g), cover80=float(((g.live_avg >= g.p10) & (g.live_avg <= g.p90)).mean()),
                     cover95=float(((g.live_avg >= g.p025) & (g.live_avg <= g.p975)).mean()),
                     median_interval_width95=float((g.p975 - g.p025).median()), median_sd=float(g.sd.median()),
                     share_avg_moves_gt_0p01=float((g.spread > 0.01).mean()), share_sd_gt_0p01=float((g.sd > 0.01).mean()),
                     share_sign_flips=float(g.sign_flip.mean()), share_wo_sign_flips=float(g.wo_flip.mean()),
                     verdict_shrunk_lo_agree=float(((g.shr_lo > 0) == (g.live_shrunk > 0)).mean()),
                     verdict_shrunk_lo_false_pass=int(((g.shr_lo > 0) & ~(g.live_shrunk > 0)).sum()),
                     verdict_sign_wo_agree=float(((g.wo_med > 0) == (g.live_wo > 0)).mean()),
                     verdict_sign_wo_false_pass=int(((g.wo_med > 0) & ~(g.live_wo > 0)).sum()),
                     live_bad_wo=int((~(g.live_wo > 0)).sum()))
res["lag_grid_probs"] = dict(zip(map(int, grid), probs.round(3).tolist())); res["p_shift_each_side"] = 0.04
res["missing_quotes_at_offsets"] = miss; res["margin"] = margin; res["B"] = Bn; res["seconds"] = time.time() - t0
json.dump(res, open(C.V + "/ensemble.json", "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
