"""B14 skeptic 3, POST HOC, written after sk3_grid.py was read (so chosen with hindsight). 1) stretched A held to 15:55: 1.0 and 1.5 ATR, quiet and loud, by side and year (1.5 quiet, 1.0 loud, 1.5 loud = 3 new configs; sides and years are cuts).
2) cheap-to-trade or high-volatility halves of A / B / C, quiet, 60 minutes and 15:55 (12 configs; median split per event on OLD). 3) broad search: ridge on 17 signed features of every eligible stock on quiet slots, fitted on FIT, best / worst 2% and 10% per slot,
60 minutes and 15:55 (4 configs). 4) the opposite side of the three frozen Part 3 setups as real paths with stops (3 configs). 22 configs. Needs sk3_grid.py's pickle. Educational only - not financial advice."""
import json, numpy as np, pandas as pd, lib, sim, t3_setups as t3
e = pd.read_pickle(lib.D.parent / "sk3_e.pkl"); pd.set_option("display.width", 250); out = []
def show(d, h, **k):
    d = d.dropna(subset=[f"h{h}"]); d = d.assign(net=d[f"h{h}"] - d.cost)
    for p, a in d.groupby("per"):
        if a.groupby("date").size().ge(3).sum() < 10: continue
        z, x, n = lib.score(a, f"h{h}"), lib.score(a, f"x{h}"), lib.score(a, "net"); out.append(dict(k, hold=h, per=p, n=z["n"], days=z["days"], mean=z["mean"], t=z["t"], lo=z["lo"], hi=z["hi"], wo_best=z["wo_best"], best_share=z["best_share"], tw=z["tw"], drift=x["mean"], drift_t=x["t"], cost=z["mean"] - n["mean"], net=n["mean"], net_wo_best=n["wo_best"]))
if True:
    parts = []
    for rg in ("old", "new"):                                        # 1.5 ATR and the loud label need the tape at that slot
        s = lib.sig(rg); z = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); P = lib.period(s["days"]); L = lib.masks(s)["A"]; hh = {h: (z[f"r{r}"] - s["beta"][:, :, None] * z[f"r{r}"][0][None]) * 1e4 for h, r in (("60", "60"), ("55", "55"))}; el, etb = s["elig"], s["etb"][:, None, None]
        for th in (1., 1.5):
            for sd, m in zip((1, -1), L):
                m = m & (P != "")[None, :, None] & (s["tape"] >= 0)[None] & (s["rng"] >= th); m &= np.cumsum(m, 2) == 1; i, t, k = np.nonzero(m); d = pd.DataFrame(dict(th=th, side=sd, date=s["days"][t], per=np.where(P[t] == "RECENT", "RECENT", "OLD"), tape=s["tape"][t, k]))
                for h, v in hh.items(): b = np.nanmean(np.where(el & (etb | (sd == 1)), v, np.nan), 0); d[f"h{h}"] = sd * v[i, t, k]; d[f"x{h}"] = d[f"h{h}"] - sd * b[t, k]
                d["cost"] = np.where(np.abs(s["gap"][i, t]) >= .2, 3, 1) * 2 * (100 / s["pf"][i, t] / z["entry"][i, t, k] + 1) + 1.4 + 2.2 * s["beta"][i, t]; parts.append(d)
    a = pd.concat(parts, ignore_index=True)
    for (th, tp), d in a[a.tape != 1].groupby(["th", "tape"]):
        for sd, g in (("both", d), ("long", d[d.side == 1]), ("short", d[d.side == -1])): show(g, "55", part="A stretched", what=f"{th} ATR {lib.TAPE[tp]} {sd}")
        if tp == 0:
            for y, g in d.groupby(d.date.str[:4]): show(g, "55", part="A stretched", what=f"{th} ATR quiet {y}")
for ev, th in (("A", .5), ("B", 1.5), ("C", 2.5)):
    d = e[(e.ev == ev) & (e.th == th) & e.both]; O = d[d.per == "OLD"]
    for nm, m in (("cheap half", d.cost <= O.cost.median()), ("volatile half", d.atr >= O.atr.median())):
        for h in ("60", "55"): show(d[m], h, part="halves", what=f"{ev} {nm}")
# 3 broad ridge
def rows(rg):
    s = lib.sig(rg); z = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); P = lib.period(s["days"]); m = s["elig"] & (s["tape"] == 0)[None] & (P != "")[None, :, None]; i, t, k = np.nonzero(m); g = lambda n: np.nan_to_num(s[n][i, t, k].astype("f4")); cl = lambda x, c: np.clip(x, -c, c)
    a, p, q = cl(g("zA"), 5), cl(g("zP"), 5), cl(g("peer"), 5); st = (np.clip(g("pos"), 0, 1) - .5) * np.clip(g("rng"), 0, 2); rv = np.log(np.clip(np.nan_to_num(s["rvol"][i, t, k], nan=1), .2, 8)); gp = cl(np.nan_to_num(s["gap"][i, t]) / (s["atr"][i, t] / s["pc"][i, t]), 4); ck = (k - 4) / 4; vol = s["atr"][i, t] / s["pc"][i, t]
    X = np.column_stack([a, p, q, st, gp, a * rv, p * rv, st * rv, q * (np.abs(p) < .5), a * ck, p * ck, st * ck, gp * rv, a * np.abs(a), p * np.abs(p), q * np.abs(q), rv]).astype("f8"); d = pd.DataFrame(dict(t=t, k=k, date=s["days"][t], P=P[t], etb=s["etb"][i], vol=vol))
    for h in ("60", "55"): r = z[f"r{h}"]; d[f"h{h}"] = ((r[i, t, k] - s["beta"][i, t] * r[0][t, k]) * 1e4).astype("f8")
    d["cost"] = np.where(np.abs(s["gap"][i, t]) >= .2, 3, 1) * 2 * (100 / s["pf"][i, t] / z["entry"][i, t, k] + 1) + 1.4 + 2.2 * s["beta"][i, t]; return X, d
Xo, do = rows("old"); Xn, dn = rows("new"); F = (do.P == "FIT").to_numpy(); mu, sd = Xo[F].mean(0), Xo[F].std(0); res = []
for h in ("60", "55"):
    ok = F & np.isfinite(do[f"h{h}"]).to_numpy(); y = do[f"h{h}"].to_numpy()[ok] / do.vol.to_numpy()[ok]; y = np.clip(y, *np.quantile(y, [.005, .995])); c = pd.Series(y); y = y - c.groupby([do.t.to_numpy()[ok], do.k.to_numpy()[ok]]).transform("mean").to_numpy(); Z = (Xo[ok] - mu) / sd; w = np.linalg.solve(Z.T @ Z + 1e4 * np.eye(Z.shape[1]), Z.T @ y)
    for X, d in ((Xo, do), (Xn, dn)):
        d["s"] = ((X - mu) / sd @ w) * d.vol; g = d.dropna(subset=[f"h{h}"]).copy(); g["rl"] = g.groupby(["t", "k"]).s.rank(pct=True, ascending=False); b = g[g.etb].copy(); b["rl"] = b.groupby(["t", "k"]).s.rank(pct=True)
        for f in (.02, .1):
            u = pd.concat([g[g.rl <= f].assign(q=1), b[b.rl <= f].assign(q=-1)]); u["m"] = u.q * u[f"h{h}"]; u["net"] = u.m - u.cost
            for p, v in u.groupby("P"): z, n = lib.score(v, "m"), lib.score(v, "net"); res.append(dict(hold=h, tail=f, per=p, n=z["n"], days=z["days"], mean=z["mean"], t=z["t"], wo_best=z["wo_best"], best_share=z["best_share"], cost=z["mean"] - n["mean"], net=n["mean"], net_t=n["t"], long=v[v.q == 1].m.mean(), short=v[v.q == -1].m.mean()))
o = pd.DataFrame(out); o.round(3).to_csv(lib.RES / "sk3_leads.csv", index=False); print(o.round(2).to_string()); r = pd.DataFrame(res); r.round(3).to_csv(lib.RES / "sk3_ridge.csv", index=False); print(r.round(2).to_string()); del Xo, Xn, do, dn
Fz = json.load(open(lib.RES / "frozen.json")); q = []
for rg, per in (("old", ["FIT", "CHECK"]), ("new", ["RECENT"])):
    d = t3.trades(rg, per, []); et = lib.sig(rg)["etb"]; d = d[(d.side == -1) | et[d.i]].reset_index(drop=True); d["side"] = -d.side; cu = {n: np.array(np.load(lib.D / f"cube_{rg}_{n}.npy", mmap_mode="r")) for n in "ohlc"}
    for v, x in Fz.items():
        a = d[d.ev == v].reset_index(drop=True); a["g"], a["c"], _ = sim.run(a, cu, x); a["r"] = a.g - a.c
        for p, b in a.groupby("per"): q.append(dict(event="opposite of " + v, exit=x, per=p, gross=b.g.mean(), cost=b.c.mean(), **t3.stats(b.r, b.date)))
q = pd.DataFrame(q); q.round(4).to_csv(lib.RES / "sk3_opposite_trades.csv", index=False); print(q.round(3).to_string())
