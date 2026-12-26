"""B14 skeptic 3, POST HOC, hindsight pick from sk3_leads.py: stocks down (long) or up (short) at least 1 daily ATR since 09:50 on low volume while the tape is LOUD, faded to 15:55. Tries to kill it: year by year, equal-day against per-trade average,
10-session blocks, SPY's own direction, leftover SPY exposure (slope of the hedged move on SPY's later move, beta re-fitted on OLD), no hedge, clipped moves, and as trades with a 0.5 / 1.0 ATR stop and no target, flat 15:55 (4 new trade configs, loud: 2 stops x 2 sides). Educational only - not financial advice."""
import numpy as np, pandas as pd, lib, sim, t3_setups as t3
P = []
for rg in ("old", "new"):
    s = lib.sig(rg); z = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); per = lib.period(s["days"]); r = z["r55"]; H = (r - s["beta"][:, :, None] * r[0][None]) * 1e4; el, etb = s["elig"], s["etb"][:, None, None]; cu = {n: np.array(np.load(lib.D / f"cube_{rg}_{n}.npy", mmap_mode="r")) for n in "ohlc"}
    sp = np.array(cu["c"][0][s["U"]][:, lib.KC - 1] / cu["o"][0][s["U"]][:, 4][:, None] - 1)
    for sd, m in zip((1, -1), lib.masks(s)["A"]):
        m = m & (per != "")[None, :, None] & (s["tape"] >= 0)[None] & (s["rng"] >= 1); m &= np.cumsum(m, 2) == 1; i, t, k = np.nonzero(m); b = np.nanmean(np.where(el & (etb | (sd == 1)), H, np.nan), 0)
        d = pd.DataFrame(dict(side=sd, i=i, t=t, k=k, date=s["days"][t], per=np.where(per[t] == "RECENT", "RECENT", "OLD"), tape=s["tape"][t, k], h=sd * H[i, t, k], u=sd * r[i, t, k] * 1e4, x=sd * (H[i, t, k] - b[t, k]), spyf=sd * r[0][t, k] * 1e4, spyb=sd * sp[t, k], beta=s["beta"][i, t], atr=s["atr"][i, t], pf=s["pf"][i, t], gap=s["gap"][i, t], sym=np.array(s["sym"])[i]))
        d["cu"] = np.where(d.gap.abs() >= .2, 3, 1) * 2 * (100 / d.pf / z["entry"][i, t, k] + 1) + 1.4; d["cost"] = d.cu + 2.2 * d.beta; d = d.dropna(subset=["h"]).reset_index(drop=True); d["k0"] = lib.KC[d.k] + 1; d["tc"] = s["U"][d.t]
        for f in (.5, 1.): G, C, K = sim.path2(*[cu[n] for n in "ohlc"], d.i.to_numpy(np.int64), d.tc.to_numpy(np.int64), d.k0.to_numpy(np.int64), np.full(len(d), 76), d.side.to_numpy(np.int64), ((f * d.atr).to_numpy(np.float64), np.full(1, 0.)), (1 / d.pf).to_numpy(np.float64), np.where(d.gap.abs() >= .2, 3., 1.)); d[f"R{f}"] = G - C; d[f"G{f}"] = G
        P.append(d)
e = pd.concat(P, ignore_index=True); e["net"] = e.h - e.cost; e["netu"] = e.u - e.cu; q = np.sort(np.abs(e.h)); e["hc"] = e.h.clip(-q[int(.98 * len(q))], q[int(.98 * len(q))]); out = []
def bt(g, L=10, B=3000):
    m = g.mean().to_numpy(); n = len(m) // L; R = np.random.default_rng(2); return np.array([m[(R.integers(0, len(m) - L + 1, n + 1)[:, None] + np.arange(L)).ravel()].mean() for _ in range(B)]).std()
def row(d, **k):
    if d.groupby("date").size().ge(3).sum() < 5: return
    z, n, x, u, c = (lib.score(d, a) for a in ("h", "net", "x", "netu", "hc")); se = bt(d.groupby("date").h) if z["days"] > 60 else np.nan
    out.append(dict(k, n=z["n"], days=z["days"], mean=z["mean"], t=z["t"], block_t=d.groupby("date").h.mean().mean() / se, wo_best=z["wo_best"], wo_top2=z["wo_top2"], best_share=z["best_share"], tw=z["tw"], median=d.h.median(), clipped=c["mean"], clipped_t=c["t"], drift=x["mean"], drift_t=x["t"], net=n["mean"], net_t=n["t"], net_wo_best=n["wo_best"], net_tw=n["tw"], net_unhedged=u["mean"], net_unhedged_t=u["t"]))
L = e[e.tape == 2]
for sd, nm in ((1, "long"), (-1, "short")):
    a = L[L.side == sd]
    for p, b in a.groupby("per"): row(b, side=nm, cut=p); row(b[b.spyb < 0], side=nm, cut=p + " with SPY moving the same way as the stock"); row(b[b.spyb > 0], side=nm, cut=p + " SPY the other way")
    for y, b in a.groupby(a.date.str[:4]): row(b, side=nm, cut=y)
for tp in (0, 1, 2):
    for p, b in e[(e.tape == tp) & (e.side == 1)].groupby("per"): row(b, side="long", cut=f"{lib.TAPE[tp]} {p}")
o = pd.DataFrame(out); o.round(3).to_csv(lib.RES / "sk3_loud.csv", index=False); pd.set_option("display.width", 260); print(o.round(2).to_string())
for sd in (1, -1):
    for p, b in L[L.side == sd].groupby("per"):
        g = b.groupby("date").agg(h=("h", "mean"), f=("spyf", "mean"), n=("h", "size")); g = g[g.n >= 3]; X = np.column_stack([np.ones(len(g)), g.f]); w, *_ = np.linalg.lstsq(X, g.h, rcond=None); rs = g.h - X @ w; C = np.linalg.inv(X.T @ X); C = C @ (X.T * rs.to_numpy() ** 2) @ X @ C
        print("side", sd, p, "leftover SPY slope", w[1].round(2), "t", (w[1] / C[1, 1] ** .5).round(1), "| mean at zero SPY move", w[0].round(2), "t", (w[0] / C[0, 0] ** .5).round(2), "| SPY itself afterwards, side signed", g.f.mean().round(1), "| trades on the busiest 5 days", round(g.n.nlargest(5).sum() / g.n.sum(), 2))
        for f in (.5, 1.): z = t3.stats(b[f"R{f}"], b.date); print("    stop", f, "gross", round(b[f"G{f}"].mean(), 3), {k: round(float(v), 3) for k, v in z.items()})
