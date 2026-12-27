"""B17 scoring (PREREG.md). python score.py counts | main | recent    env B16_DATA. `recent` needs results/survivors.json committed. Educational only - not financial advice.
Works on per-day sums, so every luck line redraws blocks of 10 sessions for all cells together."""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
D = Path(os.environ["B16_DATA"]); HERE = Path(__file__).resolve(); RES = HERE.parents[1] / "results"; ROOT = HERE.parents[4]; NB, BLOCK = 2000, 10; TAG = {"25": .25, "50": .5, "100": 1.}; X = "HT"
EV = dict(zip(range(17), "random minute|opening-range break|day-high break|yesterday's-high break|coil break|1 ATR day|10% day|gap 3%+ at 09:55|gap filled|VWAP cross|VWAP stretch|thrust bar|volume, no move|RSI exit|six-bar run|own news (z 2)|pullback".split("|")))
def load(rg):
    lo, hi = dict(old=("2021-04-01", "2024-09-30"), new=("2025-05-28", "2026-12-23"))[rg]; days = np.load(D / f"days_{rg}.npy", allow_pickle=True); keep = np.flatnonzero((days >= lo) & (days <= hi)); e = pd.read_parquet(D / f"trades_{rg}.parquet"); e = e[e.t.between(keep[0], keep[-1])].reset_index(drop=True); e["d"] = e.t - keep[0]
    ok = (e[[f"g{x}{s}" for x in X for s in TAG]].notna().all(axis=1)) & ((e.src == 1) | (e.adv >= 50e6)); e = e[ok].reset_index(drop=True)
    if len(e[e.src == 1]):
        p = pd.read_csv(ROOT / "research/gen_pool_1222/pool.csv"); g = p.mechanism_class + " " + p.side; names = sorted(g.unique()); m = np.array([names.index(x) for x in g]); e["c"] = np.where(e.src == 1, 1000 + m[np.where(e.src == 1, e.fam, 0)], 0)
    else: names = []; e["c"] = 0
    v = e.src == 0; e.loc[v, "c"] = e.fam[v] * 10 + (e["style"][v] > 0); lab = {ev * 100 + up * 10 + f: f"{EV[ev]} {'up' if up else 'down'}, {'follow' if f else 'fade'}" for ev in EV for up in (0, 1) for f in (0, 1)}; lab.update({1000 + i: "pool: " + n for i, n in enumerate(names)}); return e, len(keep), lab
def costs(e, basis="lr8"):
    """cost in bp per exit x stop; also the extra paid because the exit was a stop"""
    tier = np.where(e.gap3, 3., 1.); ent = (e.cent + 1) * np.where(e.k < 11, 1.4, 1.); mkt = np.maximum(e.cent, 1.); stp = {"lr8": np.maximum(2 * e.cent, 4.), "strict": 3 * e.cent + 4., "none": mkt}[basis]
    return {(x, s): (tier * (ent + np.where(e[f"k{x}{s}"] == 2, stp, np.where(e[f"k{x}{s}"] == 1, 0., mkt))) + 1.4, tier * np.where(e[f"k{x}{s}"] == 2, stp - mkt, 0.)) for x in X for s in TAG}
def sums(e, T, C, hedged=False):
    """per cell and day: n and sums. Z[(what, x, s)] = array cell x day. what: R net R, G gross R, S stop effect (R), P price part, V saved stop cost"""
    cells = np.sort(e.c.unique()); ci = np.searchsorted(cells, e.c); key = ci * T + e.d.to_numpy(); f = lambda v: np.bincount(key, v, minlength=len(cells) * T).reshape(len(cells), T); n = f(np.ones(len(e))); Z = {}; p = "h" if hedged else "g"
    for x in X:
        g0 = e[f"{p}{x}25"].to_numpy(float); c0, _ = C[x, "25"]
        for s, a in TAG.items():
            u = a * e.atrbp.to_numpy(float); g = e[f"{p}{x}{s}"].to_numpy(float); c, _ = C[x, s]; Z["R", x, s] = f((g - c) / u); Z["G", x, s] = f(g / u); Z["S", x, s] = f(((g - c) - (g0 - c0)) / u); Z["P", x, s] = f((g - g0) / u); Z["B", x, s] = f((g - g0) - (c - c0)); Z["K", x, s] = f((e[f"k{x}{s}"] == 2).to_numpy(float))
    return cells, n, Z
def draws(T, seed=17):
    g = np.random.default_rng(seed); s = g.integers(0, T, (NB, T // BLOCK + 1)); i = ((s[:, :, None] + np.arange(BLOCK)) % T).reshape(NB, -1)[:, :T]; return np.stack([np.bincount(r, minlength=T) for r in i]).astype(np.float32)
def est(z, n, W):
    """trade-weighted mean, bootstrap se, centred bootstrap t's (linearised ratio)"""
    N = n.sum(1); m = z.sum(1) / N; u = (z - m[:, None] * n) / N[:, None]; B = u @ W.T; se = B.std(1, ddof=1); return m, se, B / se[:, None]
def day_eq(z, n):
    """one number per day; days with 3+ trades"""
    with np.errstate(all="ignore"): return np.where(n >= 3, z / n, np.nan)
def table(e, T, C, hedged=False):
    cells, n, Z = sums(e, T, C, hedged); W = draws(T); R = []; TT = {"S": [], "R": []}
    for x in X:
        for s in TAG:
            r, rs, rb = est(Z["R", x, s], n, W); q, qs, qb = est(Z["S", x, s], n, W); G = Z["G", x, s].sum(1) / n.sum(1); P_, ps, _ = est(Z["P", x, s], n, W); B = Z["B", x, s].sum(1) / n.sum(1); K = Z["K", x, s].sum(1) / n.sum(1); tot = Z["R", x, s]; best = tot.max(1); ib = tot.argmax(1); wo = (tot.sum(1) - best) / (n.sum(1) - n[np.arange(len(n)), ib]); de = day_eq(tot, n); test = (cells >= 100) & (s != "25"); TT["S"].append(np.abs(qb[test])) if s != "25" else None; TT["R"].append(rb[test]) if s != "25" else None
            R += [dict(c=c, exit=x, stop=TAG[s], n=int(n[i].sum()), days=int((n[i] > 0).sum()), grossR=G[i], netR=r[i], R_se=rs[i], day_t=r[i] / rs[i], day_eq=np.nanmean(de[i]), wo_best=wo[i], best_share=best[i] / tot[i].sum() if tot[i].sum() > 0 else np.nan, effect=q[i], effect_se=qs[i], price_part=P_[i], price_se=ps[i], effect_bp=B[i], stopped=K[i]) for i, c in enumerate(cells)]
    o = pd.DataFrame(R); o["crit_effect"] = np.quantile(np.concatenate(TT["S"]).max(0), .95); o["crit_R"] = np.quantile(np.concatenate(TT["R"]).max(0), .95); return o, (cells, n, Z, W)
def overall(pack):
    """equal-weight average over groups of cells"""
    cells, n, Z, W = pack; G = {"events (28 x follow+fade)": (cells >= 100) & (cells < 1000), "follow": (cells >= 100) & (cells < 1000) & (cells % 10 == 1), "fade": (cells >= 100) & (cells < 1000) & (cells % 10 == 0), "pool": cells >= 1000, "random minutes": cells < 100}; o = []
    for g, m in G.items():
        if not m.any(): continue
        for x in X:
            for s in ("50", "100"):
                r = dict(group=g, exit=x, stop=TAG[s])
                for w, nm in (("R", "netR"), ("S", "effect"), ("P", "price_part")):
                    z, k = Z[w, x, s][m], n[m]; N = k.sum(1); a = z.sum(1) / N; u = ((z - a[:, None] * k) / N[:, None]).mean(0); se = (W @ u).std(ddof=1); r |= {nm: a.mean(), nm + "_se": se, nm + "_t": a.mean() / se}
                r["base_scaled"] = r["netR"] - r["effect"]; r["effect_bp"] = (Z["B", x, s][m].sum(1) / n[m].sum(1)).mean(); o.append(r)
    return pd.DataFrame(o)
def survive(o): return (o.c >= 100) & (o.stop > .25) & (o.day_t > o.crit_R) & (o.effect > 0) & (o.day_eq > 0) & (o.wo_best > 0) & (o.best_share < .5)
if __name__ == "__main__":
    w = sys.argv[1]; pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 500); rg = "new" if w == "recent" else "old"
    if w == "recent":
        subprocess.run(["git", "ls-files", "--error-unmatch", str(RES / "survivors.json")], check=True, cwd=RES); assert not subprocess.run(["git", "status", "--porcelain", str(RES / "survivors.json")], capture_output=True, text=True, cwd=RES).stdout, "commit survivors first"
    e, T, lab = load(rg)
    if w == "counts":                                                        # no average is revealed: every day's sign is flipped at random
        g = np.random.default_rng(5).choice([-1., 1.], T)[e.d]
        for x in X:
            for s in TAG: e[f"g{x}{s}"] = e[f"g{x}{s}"] * g
        z = {k: (v[0] * 0, v[1]) for k, v in costs(e).items()}; o, _ = table(e, T, z); o = o[(o.stop > .25)]; o["visible_R"] = (o.crit_R + .84) * o.R_se; o["visible_effect"] = (o.crit_effect + .84) * o.effect_se; o["name"] = o.c.map(lab); o[["c", "name", "exit", "stop", "n", "days", "visible_R", "visible_effect", "stopped"]].to_csv(RES / "counts.csv", index=False, float_format="%.4f"); print(o[["name", "exit", "stop", "n", "days", "visible_R", "visible_effect"]].round(4).to_string()); sys.exit()
    o, pack = table(e, T, costs(e)); o["name"] = o.c.map(lab); o["survives"] = survive(o); v = overall(pack); o.to_csv(RES / f"{w}.csv", index=False, float_format="%.5f"); v.to_csv(RES / f"{w}_overall.csv", index=False, float_format="%.5f"); print(v.round(4).to_string()); print(o.drop(columns=["c"]).round(4).to_string())
    if w == "main": json.dump([dict(c=int(r.c), name=r["name"], exit=r.exit, stop=r.stop) for _, r in o[o.survives].iterrows()], open(RES / "survivors.json", "w"), indent=1)
    for tag, kw in (("strict", dict(C=costs(e, "strict"))), ("no_stop_extra", dict(C=costs(e, "none"))), ("hedged", dict(C=costs(e), hedged=True))):
        overall(table(e, T, **kw)[1]).to_csv(RES / f"{w}_overall_{tag}.csv", index=False, float_format="%.5f")
