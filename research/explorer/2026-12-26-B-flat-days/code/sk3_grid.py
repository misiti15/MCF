"""B14 skeptic 3, POST HOC: do the three Part 2 results depend on arbitrary choices, and does the opposite side pay? Full grid fixed before the first run:
4 quiet rules (both = PREREG; move only; range only; lowest fifth of the range over 60 sessions) x 3 holds (30, 60 minutes, 15:55) x 3 thresholds per event (A range 0.5/0.75/1.0 ATR, B peer |z| 1.5/2/2.5, C |z| 2.5/3.5/5) x 3 events = 108 cells,
of which 6 were planned (PREREG rule and threshold, 60 minutes and 15:55) = 102 post hoc. A stricter threshold takes the first slot that meets it. The opposite side = minus the move, less the same cost.
Then 9 hindsight cells (all tapes, SPY rest of day c+5 -> 15:55 within 0.3%: 3 events x 3 holds). python sk3_grid.py. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
TH = {"A": (.5, .75, 1.), "B": (1.5, 2., 2.5), "C": (2.5, 3.5, 5.)}; HOLD = ("30", "60", "55"); E = []
for rg in ("old", "new"):
    s = lib.sig(rg); z = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); P = lib.period(s["days"]); T = len(P); mv, sr = s["spy_mv"], s["spy_rng"]
    q = lambda x, p: np.array([np.nanquantile(x[t - 60:t], p, axis=0) if t >= 60 else np.full(9, np.nan) for t in range(T)]); m5, r5, r2 = q(mv, .5), q(sr, .5), q(sr, .2)
    Q = {"both": (mv <= m5) & (sr <= r5), "move": mv <= m5, "range": sr <= r5, "range20": sr <= r2}; ok = s["tape"] >= 0; assert ((s["tape"] == 0) == (Q["both"] & ok)).all()
    o = np.load(lib.D / f"cube_{rg}_o.npy", mmap_mode="r"); ent = z["entry"]; x30 = np.stack([np.array(o[:, :, k + 7])[:, s["U"]] for k in lib.KC], 2); R = {"30": x30 / ent - 1, "60": z["r60"], "55": z["r55"]}; del x30
    el, etb = s["elig"], s["etb"][:, None, None]; H = {h: (r - s["beta"][:, :, None] * r[0][None]) * 1e4 for h, r in R.items()}; spy55 = R["55"][0]
    base = {h: {1: np.nanmean(np.where(el, v, np.nan), 0), -1: np.nanmean(np.where(el & etb, v, np.nan), 0)} for h, v in H.items()}
    with np.errstate(invalid="ignore"): sc = {"A": np.where(s["rvol"] < 1.5, s["rng"], np.nan), "B": np.abs(s["peer"]), "C": np.where(s["rvol"] >= 2, np.abs(s["zA"]), np.nan)}
    for ev, ms in lib.masks(s).items():
        for th in TH[ev]:
            for sd, m in zip((1, -1), ms):
                m = m & (P != "")[None, :, None] & ok[None] & (sc[ev] >= th); m = m & (np.cumsum(m, 2) == 1); i, t, k = np.nonzero(m)
                d = pd.DataFrame(dict(ev=ev, th=th, side=sd, date=s["days"][t], per=P[t], k=k, beta=s["beta"][i, t], atr=s["atr"][i, t] / s["pc"][i, t]))
                for h in HOLD: d[f"h{h}"] = sd * H[h][i, t, k]; d[f"x{h}"] = d[f"h{h}"] - sd * base[h][sd][t, k]
                for n, v in Q.items(): d[n] = v[t, k]
                d["flat"] = np.abs(spy55[t, k]) <= .003; tier = np.where(np.abs(s["gap"][i, t]) >= .2, 3, 1); d["cu"] = tier * 2 * (100 / s["pf"][i, t] / ent[i, t, k] + 1) + 1.4; d["cost"] = d.cu + 2.2 * d.beta; E.append(d.dropna(subset=["h60"]))
e = pd.concat(E, ignore_index=True); e["per"] = np.where(e.per == "RECENT", "RECENT", "OLD"); e.to_pickle(lib.D.parent / "sk3_e.pkl"); out = []; DAY = {}
def cell(d, h, **k):
    r = {}
    for p in ("OLD", "RECENT"):
        a = d[d.per == p].dropna(subset=[f"h{h}"]); a = a.assign(net=a[f"h{h}"] - a.cost, flip=-a[f"h{h}"] - a.cost); z = lib.score(a, f"h{h}"); x = lib.score(a, f"x{h}"); n, f = lib.score(a, "net"), lib.score(a, "flip")
        r |= {f"{p}_{a_}": b for a_, b in (("n", z["n"]), ("days", z["days"]), ("mean", z["mean"]), ("t", z["t"]), ("lo", z["lo"]), ("hi", z["hi"]), ("wo_best", z["wo_best"]), ("best_share", z["best_share"]), ("tw", z["tw"]), ("drift", x["mean"]), ("drift_t", x["t"]), ("net", n["mean"]), ("net_t", n["t"]), ("flip_net", f["mean"]), ("flip_net_t", f["t"]), ("flip_wo_best", f["wo_best"]), ("cost", z["mean"] - n["mean"]))}
        DAY[tuple(k.values()) + (h, p)] = lib.daily(a, f"h{h}")["mean"]
    return dict(k, hold=h, **r)
for (ev, th), d in e.groupby(["ev", "th"]):
    for q in ("both", "move", "range", "range20"):
        for h in HOLD: out.append(cell(d[d[q]], h, event=ev, thr=th, rule=q))
    if th == TH[ev][0]:
        for h in HOLD: out.append(cell(d[d.flat], h, event=ev, thr=th, rule="hindsight_flat_rest"))
o = pd.DataFrame(out); o.round(3).to_csv(lib.RES / "sk3_grid.csv", index=False); g = o[~o.rule.str.startswith("hind")]; pd.set_option("display.width", 250); C = ["event", "thr", "rule", "hold", "OLD_n", "OLD_days", "OLD_mean", "OLD_t", "OLD_lo", "OLD_hi", "OLD_cost", "OLD_drift", "OLD_drift_t", "OLD_net", "OLD_flip_net", "RECENT_n", "RECENT_days", "RECENT_mean", "RECENT_t", "RECENT_net", "RECENT_flip_net"]
print(o[C].round(2).to_string()); print("cells", len(g), "net>0 OLD", (g.OLD_net > 0).sum(), "RECENT", (g.RECENT_net > 0).sum(), "both", ((g.OLD_net > 0) & (g.RECENT_net > 0)).sum(), "| flip net>0 OLD", (g.OLD_flip_net > 0).sum(), "RECENT", (g.RECENT_flip_net > 0).sum(), "both", ((g.OLD_flip_net > 0) & (g.RECENT_flip_net > 0)).sum())
for ev, a in g.groupby("event"): print(ev, "OLD: 95% top of the event side below cost in", (a.OLD_hi < a.OLD_cost).sum(), "| of the flip in", (-a.OLD_lo < a.OLD_cost).sum(), "of", len(a), "| RECENT", (a.RECENT_hi < a.RECENT_cost).sum(), (-a.RECENT_lo < a.RECENT_cost).sum(), "| mean > 0 OLD / RECENT", (a.OLD_mean > 0).sum(), (a.RECENT_mean > 0).sum())
# luck check: flip the sign of whole days, the same draw for every cell, largest |t| over the 108 cells
rng = np.random.default_rng(3)
for p in ("OLD", "RECENT"):
    M = pd.DataFrame({k: v for k, v in DAY.items() if k[-1] == p and not k[2].startswith("hind")}); X = np.nan_to_num(M.to_numpy()); N = M.notna().sum().to_numpy(); sq = (X ** 2).sum(0); W = rng.choice([-1., 1.], (4000, len(X))); S = W @ X; tt = S / np.sqrt((sq - S ** 2 / N) * N / (N - 1)); mx = np.abs(tt).max(1); a = np.abs(X.sum(0) / np.sqrt((sq - X.sum(0) ** 2 / N) * N / (N - 1)))
    j = a.argmax(); print(p, "largest |t|", M.columns[j], round(a[j], 2), "luck 95% bar", round(np.quantile(mx, .95), 2), "family p", (mx >= a[j]).mean())
