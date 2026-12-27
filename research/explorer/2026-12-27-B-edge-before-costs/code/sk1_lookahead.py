"""B16 skeptic 1: look-ahead test of panel.py on REAL bars. For 100 random recorded events all bars after the decision bar (that day) and all later days are
(a) blanked, (b) replaced by scrambled prices, for the stock and SPY; panel.detect must still fire the same event with the same known-at-decision values,
and no earlier event may appear. Control (c): blank the decision bar too -> event must vanish. Imports panel.py on purpose (it is the thing under test).
python sk1_lookahead.py . Educational only - not financial advice."""
import os, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
import panel as P
D = Path(os.environ["B16_DATA"]); g = np.random.default_rng(161); R = []
for rg in ("old", "new"):
    A = np.load(D / f"cube_{rg}.npy", mmap_mode="r"); me = pickle.load(open(D / f"meta_{rg}.pkl", "rb")); days = me["days"]
    e = pd.read_parquet(D / f"ev_{rg}.parquet"); use = [j for j, x in enumerate(days) if x not in P.HALF | P.BAD]; e = e[e.ev.between(1, 15) & (e.ev != 4)]
    # equal weight per event type so rare ones are tested too
    pick = e.groupby(["ev", "dir"]).sample(2, random_state=5); pick = pick.sample(50, random_state=3)
    for r in pick.itertuples():
        t = use[r.t]; d = 0 if r.dir > 0 else 1
        for mode in ("blank", "scramble", "control"):
            q, m = np.array(A[r.i]), np.array(A[0]); f = me["f"][r.i].copy()
            for x in (q, m):
                cut = r.k + 1 if mode != "control" else r.k
                if mode == "scramble":
                    w = np.exp(g.normal(0, .1, x[0].shape)).astype("f4"); x[:4, t, cut:] *= w[t, cut:]; x[:4, t + 1:] *= w[t + 1:]; x[4, t, cut:] *= 7
                else: x[:4, t, cut:] = np.nan; x[4, t, cut:] = 0; x[:4, t + 1:] = np.nan; x[4, t + 1:] = 0
            f[t:] = np.nan
            sp = P.daily(m, days, me["f"][0]); qq = P.daily(q, days, f); F, ok, beta, live = P.detect(qq, sp); row = F[r.ev, d, r.t]; first = np.flatnonzero(row)
            same = len(first) > 0 and first[0] == r.k; val = np.isclose(beta[r.t], r.beta, rtol=1e-5) and np.isclose((qq["atr"] / qq["pc"])[r.t], r.atrp, rtol=1e-5) and np.isclose(qq["pf"][r.t], r.pf) and np.isclose(P.ffill(qq["c"])[r.t, r.k], r.entry_ref, rtol=1e-5) if mode != "control" else True
            R.append((rg, mode, r.ev, r.dir, r.k, same, bool(val)))
o = pd.DataFrame(R, columns="period mode ev dir k same_event same_values".split()); s = o.groupby("mode")[["same_event", "same_values"]].agg(["sum", "size"]); print(s); print(o[(o["mode"] != "control") & ~(o.same_event & o.same_values)])
print("control still firing:", o[(o["mode"] == "control") & o.same_event].groupby("ev").size().to_dict())
o.to_csv(Path(__file__).resolve().parents[1] / "results/sk1_lookahead.csv", index=False)
