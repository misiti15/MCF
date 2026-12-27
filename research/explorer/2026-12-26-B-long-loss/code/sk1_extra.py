"""B15 skeptic 1: spot checks of secondary claims (spread, exits, cost filter share, same-setup fade, fake dates) on the independent rebuild. Source: Live.
Educational only - not financial advice."""
import contextlib, io, re
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): from sk1_score import u, A, P, S, same, TR, RES
R = []; add = lambda k, q, c: R.append(dict(cell=k, part=c, **S(q, c)))
for q in (A, P):
    for k in ("bid", "ask"): q[k] = pd.to_numeric(q.meta.fillna("").str.extract(rf'"{k}": ?([\d.]+)')[0], errors="coerce")
    mid = (q.bid + q.ask) / 2; q["half"] = -(q.ask - q.bid) / 2 / q.D; q["slip"] = (q.ask - q.entry) / q.D; q["scr"] = (2 * (.01 + mid / 1e4) + .02) / (mid - q.stop).abs(); q["stopbp"] = q.D / q.entry * 1e4
A2 = A[~A.day.isin(TR)]
for nm, q in (("ARENA 15d", A2), ("PRE", P)):
    print(nm, "quotes known", q.half.notna().mean().round(3), "over 0.15R", (q.scr > .15).sum(), round((q.scr > .15).mean(), 4), "exit mix", q.exit_reason.value_counts(normalize=True).round(3).head(6).to_dict(), "median stop bp", q.stopbp.median())
    for c in ("half", "slip"): add(nm, q[q[c].notna()], c)
    for r in ("stop", "target", "flatten"):
        for c in ("trading", "trading_x1"): add(nm + " exit " + r, q[q.exit_reason == r], c)
    add(nm + " Gen", q[q.strategy.str.startswith("GEN")], "pick"); add(nm + " CWT", q[q.strategy.str.startswith("CWT")], "pick")
    qs = pd.qcut(q.stopbp, 5, labels=False); add(nm + " tightest stops", q[qs == 0], "trading_x1"); add(nm + " widest stops", q[qs == 4], "trading_x1"); add(nm + " tightest stops", q[qs == 0], "net"); add(nm + " widest stops", q[qs == 4], "net")
R = pd.DataFrame(R); R.to_csv(RES / "sk1_extra.csv", index=False); print(R.drop(columns=["se", "wo_worst"]).round(4).to_string())
a, p = (q.groupby("strategy").net.agg(["mean", "size"]) for q in (A, P)); z = a.join(p, lsuffix="a", rsuffix="p", how="inner"); z = z[(z.sizea >= 10) & (z.sizep >= 10)]; up = z.meanp > 0; print("P8 setups positive in PRE", int(up.sum()), "of which fell", int((z.meana < z.meanp)[up].sum()), "| others fell", int((z.meana < z.meanp)[~up].sum()), "of", int((~up).sum()))
for d in ("2026-10-26", "2026-11-02", "2026-11-09", "2026-11-16"): e = same(P[P.day >= d], P[P.day < d]); print("fake date", d, [round(float(v), 4) for v in e], "t", round(e[0] / e[1], 2))
g = u.pick[(u.arena) & (u.side == 1)]; print("lot corr pick/group", np.corrcoef(A.pick, A.group)[0, 1], "clip3 net", A.net.clip(-3, 3).mean(), "largest |net|", A.net.abs().nlargest(3).round(2).tolist())
print("clean flips: distinct day totals of P5", A.groupby("day").trading.sum().round(1).to_dict())
