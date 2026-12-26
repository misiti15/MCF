"""B14 skeptic 1, step 7: 1c, quiet minus loud (point values), sides and 15:55 exit from my own rebuild. No new config. Educational only - not financial advice."""
import numpy as np, pandas as pd, sk1_core as K; from sk1_stats import dayscore
E = pd.concat([pd.read_pickle(K.X / f"ev_{r}.pkl") for r in ("old", "new")]); E = E[(E.livefilter == 1) & E.h60.notna()]
for w, p in (("FIT+CHECK", ["FIT", "CHECK"]), ("RECENT", ["RECENT"])):
    for v in "ABC":
        d = E[E.per.isin(p) & (E.ev == v)]; g = d[d.tape != 1].groupby(["k", "tape"]).h60.agg(["mean", "size"]).unstack(); D = g["mean"][0] - g["mean"][2]; n = g["size"][0]; q = d[d.tape == 0]
        print(w, v, "quiet minus loud", round((D * n).sum() / n.sum(), 3), "| 15:55", *[round(dayscore(q, "h55", 3)[x], 2) for x in ("mean", "t")], "| long", *[round(dayscore(q[q.side == 1], "h60", 3)[x], 2) for x in ("n", "days", "mean", "t")], "| short", *[round(dayscore(q[q.side == -1], "h60", 3)[x], 2) for x in ("n", "days", "mean", "t")])
R = []
for rg in ("old", "new"):
    z = np.load(K.X / f"arr_{rg}.npz", allow_pickle=True); S = K.spy_state(rg); assert (S["lab"] == z["lab"]).all(); P, u = S["P"], S["use"]; m = np.column_stack([P.open(c + 65) / P.open(c + 5) - 1 for c in K.CS])[u]; r = np.abs(z["r60"] - z["beta"][:, :, None] * m[None]) * 1e4; x = np.nanmean(np.where(z["base"], r, np.nan), 0); R += [(d, k, z["lab"][t, k], x[t, k], abs(m[t, k]) * 1e4) for t, d in enumerate(z["days"]) for k in range(9) if np.isfinite(x[t, k])]
R = pd.DataFrame(R, columns=["d", "k", "lab", "stock", "spy"])
for w, a, b in (("FIT+CHECK", "2021-04-01", "2024-09-30"), ("RECENT", "2025-03-03", "2026-12-23")): g = R[R.d.between(a, b) & (R.lab >= 0)].groupby(["lab", "k"])[["stock", "spy"]].mean().groupby("lab").mean(); print("1c", w, g.round(2).to_dict(), "ratio q/l", (g.loc[0] / g.loc[2]).round(3).to_dict())
