"""B17 skeptic 3 (POST HOC): the size question under house rules, and how fast a record tells good from bad. python sk3_house.py old|new. env B16_DATA. One-off 5-minute simulator (E4, B17). Educational only - not financial advice.
Two sizings: `risk` = $125 at risk (0.125% of $100k) whatever the stop; `slot` = min($125 / stop, $500 slot), the live formula (400 slots x 2.0 buying power)."""
import os, sys
from pathlib import Path
import numba, numpy as np, pandas as pd
import score as S
RES = Path(__file__).resolve().parents[1] / "results"; rg = sys.argv[1]; lo, hi = dict(old=("2021-04-01", "2024-09-30"), new=("2025-05-28", "2026-12-23"))[rg]; PR = dict(old="MAIN", new="RECENT")[rg]
days = np.load(S.D / f"days_{rg}.npy", allow_pickle=True); kp = np.flatnonzero((days >= lo) & (days <= hi)); c = ["src", "fam", "i", "t", "k", "side", "style", "cent", "atrbp", "gap3"] + [f"{v}{x}{s}" for x in "HT" for s in S.TAG for v in ("g", "k")] + [f"jH{s}" for s in S.TAG]
e = pd.read_parquet(S.D / f"trades_{rg}.parquet", columns=c, filters=[("t", ">=", int(kp[0])), ("t", "<=", int(kp[-1]))]); e = e[e[[f"g{x}{s}" for x in "HT" for s in S.TAG]].notna().all(axis=1)].reset_index(drop=True); e["d"] = e.t.astype(int) - kp[0]; T = len(kp); C = S.costs(e); px = 100 / e.cent.to_numpy(float); ab = e.atrbp.to_numpy(float); src = e.src.to_numpy(); R = []; W = S.draws(T, 51)
def put(topic, **k): R.append(dict(period=PR, topic=topic) | k)
grp = {"events": src == 0, "random": src == 2} | ({"pool": src == 1} if (src == 1).any() else {})
# 1. what the live size formula and the live cost filter do
for gn, m in grp.items():
    P0 = ((4 + 2 * px / 100) / (px * .25 * ab / 1e4 * 100))[m] <= .15                          # same formula as runner.py, cents
    for s, a in S.TAG.items():
        stop = a * ab / 1e4; fl = (4 + 2 * px / 100) / (px * stop * 100) <= .15; notional = np.minimum(125 / stop, 500.); g = e[f"gH{s}"].to_numpy(float); n = g - C["H", s]; u = a * ab; j = e[f"jH{s}"].to_numpy(float)
        put("house", group=gn, stop=a, n=int(m.sum()), slot_binds=float((125 / stop > 500)[m].mean()), risk_usd_slot=float((notional * stop)[m].mean()), net_usd_slot=float((notional * n / 1e4)[m].mean()), cost_usd_slot=float((notional * C["H", s] / 1e4)[m].mean()), sd_usd_slot=float((notional * n / 1e4)[m].std()), net_usd_risk=float((125 / stop * n / 1e4)[m].mean()), notional_risk=float((125 / stop)[m].mean()), passes_cost_filter=float(fl[m].mean()), netR_all=float((n / u)[m].mean()), netR_pass=float((n / u)[m & fl].mean()), costR_pass=float((C["H", s] / u)[m & fl].mean()), netR_on_trades_passing_at_25=float((n / u)[m][P0].mean()), netbp_all=float(n[m].mean()), netbp_pass=float(n[m & fl].mean()), minutes_held=float(j[m].mean() * 5))
# 2. noise of a testing record. Outcomes are centred per day-independent group mean, then an edge is planted
rng = np.random.default_rng(3)
for gn in ("events", "random"):
    m = np.flatnonzero(grp[gn]); m = m[np.argsort(e.d.to_numpy()[m], kind="stable")]; d = e.d.to_numpy()[m]; st = np.searchsorted(d, np.arange(T)); cn = np.bincount(d, minlength=T); ok = np.flatnonzero(cn >= 5); pick = st[ok][None, :, None] + (rng.random((60, len(ok), 5)) * cn[ok][None, :, None]).astype(int)
    for x in "HT":
        for s, a in S.TAG.items():
            g = e[f"g{x}{s}"].to_numpy(float)[m]; g = g - g.mean(); cst = C[x, s][m]; u = a * ab[m]; frac = np.clip(e[f"jH{s}"].to_numpy(float)[m] / np.maximum(77 - e.k.to_numpy(float)[m], 1), 0, 1) if x == "H" else None
            for edge, kind in ((0, "none"), (10, "same bp at every stop"), (20, "same bp at every stop")) + (((10, "drift over the hold"), (20, "drift over the hold")) if x == "H" else ()):
                add = edge * (frac if kind[0] == "d" else 1.); y = (g + add - cst) / u; q = y[pick].mean(2); mu, sd1, sdd = y.mean(), y.std(), q.std(axis=1).mean(); rec = np.stack([q[r % 60][rng.integers(0, len(ok), 15)].mean() for r in range(6000)]); gr = ((g + add) / u).mean()
                put("record", group=gn, exit=x, stop=a, planted_bp=edge, plant=kind, n=len(m), grossR=gr, netR=mu, sd_trade=sd1, mean_over_sd=mu / sd1, gross_over_sd=gr / sd1, sd_day5=sdd, avg_kept_bp=float(np.mean(add)), days_for_80pct_gross=((1.645 + .84) * sdd / gr) ** 2 if edge else np.nan, green_after_15d_75tr=float((rec > 0).mean()))
# 3. best cells as they are
cell = e.fam.to_numpy(int) * 10 + (e["style"].to_numpy(int) > 0)
for nm, f in (("10% day up, follow", 61 * 10 + 1), ("gap filled up, follow", 81 * 10 + 1), ("10% day down, fade", 600), ("VWAP stretch down, fade", 1000)):
    m = np.flatnonzero((src == 0) & (cell == f))
    for s, a in S.TAG.items():
        y = ((e[f"gH{s}"].to_numpy(float) - C["H", s]) / (a * ab))[m]; d = e.d.to_numpy()[m]; n = np.bincount(d, minlength=T).astype(float); z = np.bincount(d, y, minlength=T); mu, uu = S.infl(z, n); t, _, se = S.stud(np.float64(mu), uu, W); b = z.argmax(); put("best cell", group=nm, stop=a, n=len(m), days=int((n > 0).sum()), netR=mu, day_t=float(t), sd_trade=y.std(), mean_over_sd=mu / y.std(), wo_best=(z.sum() - z[b]) / (n.sum() - n[b]), best_share=z[b] / z.sum() if z.sum() > 0 else np.nan)
# 4. the -2R per-setup stop on closed R after costs
@numba.njit
def latch(cid, d, k, j, r, lim):
    keep = np.ones(len(d), np.bool_); a = 0; N = len(d)
    while a < N:
        b = a
        while b < N and cid[b] == cid[a] and d[b] == d[a]: b += 1
        on = False
        for q in range(a, b):
            if not on:
                tot = 0.
                for p in range(a, q):                                                         # only trades taken and closed by this decision; path matters
                    if keep[p] and k[p] + j[p] <= k[q]:
                        tot += r[p]
                # latched once any earlier decision saw <= lim: checked at every entry time, a close approximation
                if tot <= lim: on = True
            if on: keep[q] = False
        a = b
    return keep
for gn, m in grp.items():
    if gn == "random": continue
    ix = np.flatnonzero(m); cid = (cell[ix] if gn == "events" else e.fam.to_numpy(int)[ix]); o = np.lexsort((e.i.to_numpy()[ix], e.k.to_numpy()[ix], e.d.to_numpy()[ix], cid)); ix = ix[o]; cid = cid[o]; d = e.d.to_numpy()[ix].astype(int); k = e.k.to_numpy()[ix].astype(int)
    for s, a in S.TAG.items():
        n = (e[f"gH{s}"].to_numpy(float) - C["H", s])[ix]; r = n / (a * ab[ix]); j = e[f"jH{s}"].to_numpy(int)[ix]; kpt = latch(cid, d, k, j, r, -2.); key = cid.astype(np.int64) * 10000 + d; dd = len(np.unique(key)); usd = np.minimum(125 / (a * ab[ix] / 1e4), 500.) * n / 1e4; day = np.bincount(np.unique(key, return_inverse=True)[1], usd * kpt)
        put("daily stop", group=gn, stop=a, n=len(ix), setup_days=dd, days_latched=float(len(np.unique(key[~kpt])) / dd), trades_blocked=float(1 - kpt.mean()), netbp_no_stop=n.mean(), netbp_kept=n[kpt].mean(), netbp_blocked=n[~kpt].mean() if (~kpt).any() else np.nan, netR_no_stop=r.mean(), netR_kept=r[kpt].mean(), usd_slot_per_setup_day=float((usd * kpt).sum() / dd), usd_slot_worst1pct_day=float(np.quantile(day, .01)))
o = pd.DataFrame(R); pd.set_option("display.width", 300, "display.max_columns", 60, "display.max_rows", 300)
for tp, g in o.groupby("topic", sort=False): g = g.dropna(axis=1, how="all"); g.to_csv(RES / f"sk3_{tp.replace(' ', '_')}_{rg}.csv", index=False, float_format="%.4f"); print(g.drop(columns=["period", "topic"]).round(4).to_string())
