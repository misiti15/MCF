"""B14: event counts, days dropped and the smallest visible effect (3.25 x SE, spread from NON-event stock-slots at the same day, slot and side). No event outcome is read. python counts.py. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
s = lib.sig("old"); e = lib.events("old"); e = e[e.per.isin(["FIT", "CHECK"])]
z = np.load(lib.D / "out_old.npz"); h = (z["r60"] - s["beta"][:, :, None] * z["r60"][0][None]) * 1e4; M = lib.masks(s); ev = np.any([m for p in M.values() for m in p], 0); free = s["elig"] & ~ev & np.isfinite(h); rng = np.random.default_rng(1); out = []
for (k, tp), d in e.groupby(["ev", "tape"]):
    n = d.groupby("date").size(); g = d.groupby(["t", "k", "side"]).size().reset_index(name="n"); ses = []
    for _ in range(5):
        r = []
        for t, c, sd, m in g.itertuples(index=False):
            i = np.flatnonzero(free[:, t, c]); r += [(t, sd * x) for x in h[rng.choice(i, min(m, len(i)), replace=False), t, c]]
        r = pd.DataFrame(r, columns=["t", "x"]).groupby("t").x.agg(["mean", "size"]); r = r[r["size"] >= 3]["mean"]; ses.append(r.std() / len(r) ** .5)
    out.append(dict(event=k, tape=lib.TAPE[tp], events=len(d), long=(d.side == 1).mean(), FIT=(d.per == "FIT").sum(), CHECK=(d.per == "CHECK").sum(), days=len(n), days_3plus=(n >= 3).sum(), events_dropped=n[n < 3].sum(), median_per_day=n.median(), max_per_day=n.max(), SE_bp=np.mean(ses), visible_bp=3.25 * np.mean(ses)))
o = pd.DataFrame(out).round(3); o.to_csv(lib.RES / "counts.csv", index=False); print(o.to_string()); print(e.groupby(["ev", "tape", "slot"]).size().unstack().to_string()); print(e[["beta", "atr", "pf", "gap"]].describe().to_string())
print("beta spread, eligible:", np.nanpercentile(s["beta"][s["elig"].any(2)], [5, 25, 50, 75, 95]))
