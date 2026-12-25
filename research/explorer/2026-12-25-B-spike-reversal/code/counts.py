"""Outcome-blind counts of spike mornings (no return after the trigger is read), for the power table in PREREG."""
import lib, pandas as pd
out = []
for s in ("SPY", "QQQ"):
    d = lib.bars(s); print(s, d.date.nunique(), "full sessions", d.date.min(), d.date.max())
    for W in (15, 30):
        for k in (2.5, 3, 4, 6, 'size1pct'):
            e = lib.events(s, W, 0, d, size=.01) if k == 'size1pct' else lib.events(s, W, k, d); g = e.groupby(["split", "dir"]).size().unstack(fill_value=0)
            out.append(dict(sym=s, W=W, k=k, n=len(e), **{f"{a}_{'up' if b > 0 else 'dn'}": int(g.at[a, b]) if a in g.index and b in g.columns else 0 for a in ("FIT", "CHECK", "RECENT") for b in (1, -1)}, med_move_bp=round(1e4 * e.move.abs().median(), 1), disc=[x for x in lib.DISCOVERY if x in set(e.date)]))
o = pd.DataFrame(out); print(o.to_string()); o.to_csv(lib.RES + "/counts.csv", index=False)
# Days with SPY and QQQ pooled, and the power lines. Afternoon returns are read on days when NEITHER index had a W15 k3 spike.
import numpy as np
D = {s: lib.bars(s) for s in ("SPY", "QQQ")}; E = {c: pd.concat([lib.events(s, *c, D[s]) for s in D]).query("split != 'RECENT'") for c in ((15, 2.5), (15, 3), (30, 3), (15, 4))}
for c, a in E.items():
    n = lambda x: x.date.nunique(); print(c, "days", n(a), *(f"{p} {n(a[a.split == p])}" for p in ("FIT", "CHECK")), "up", n(a[a.dir > 0]), "down", n(a[a.dir < 0]), "opposite", int((a.groupby("date").dir.nunique() > 1).sum()))
r = pd.DataFrame({s: 1e4 * np.log(lib.wide(D[s], "c")[lib.FLAT] / lib.wide(D[s], "o")[660]) for s in D}); r = r[(r.index < "2024-11-01") & ~r.index.isin(E[15, 3].date)].dropna()
sd = r.mean(axis=1).std(); print("non-spike days", len(r), "11:00-15:55 mean bp", r.mean().round(1).to_dict(), "sd bp", r.std().round(1).to_dict(), "SPY-QQQ average", round(sd, 1))
hi = lib.shaky(D["SPY"]).reindex(sorted(set(E[15, 3].date))); a, b = int((hi == 1).sum()), int((hi == 0).sum()); print("P4 days shaky", a, "calm", b, "no regime", int(hi.isna().sum()))
n1, n2, nc = E[15, 3].date.nunique(), E[15, 3].query("dir > 0").date.nunique(), E[15, 3].query("split == 'CHECK'").date.nunique(); s = 1.3 * sd
for nm, se in (("P1", s / n1 ** .5), ("P2", s / n2 ** .5), ("P4", s * (1 / a + 1 / b) ** .5)): print(nm, "80% power bp: plain 5%", round(2.80 * se, 1), "| strictest Holm step", round(3.34 * se, 1))
print("setup, CHECK days", nc, "average for t 2.52 at 80% power, bp", round(3.36 * s / nc ** .5, 1))
