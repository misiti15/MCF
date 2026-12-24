"""Sanity checks on live_t6: near-duplicate signals, outlier trades, signal-time cut, baseline limited to the same morning direction, SPY after the trigger.
    B5_DATA=<scratch> python live_chk.py <dir with journal copies>
Educational only - not financial advice."""
import contextlib, io, runpy
import numpy as np, pandas as pd
import lib
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(lib.HERE + "/live_t6.py")
T, V, E, N, st = (g[k] for k in ("T", "V", "E", "N", "st"))
q = T.sort_values(["strategy", "symbol", "side", "date", "mins"]); k = ["strategy", "symbol", "side", "date"]
near = (q.groupby(k).mins.diff() <= 3) & (q.groupby(k).acct.shift() != q.acct); print("same setup+symbol, other account, within 3 min:", int(near.sum()), "of", len(q))
sg = pd.to_datetime(V.signal_time, utc=True, format="mixed").dt.tz_convert("America/New_York"); late = sg.dt.hour * 60 + sg.dt.minute >= V.date.map(E.mins)
print("|R|>3:", int((V.r.abs() > 3).sum()), "min/max", V.r.min(), V.r.max(), "| signal before trigger end:", int((~late).sum()))
sh = lambda X: X[(X.rel == "with") & (X.s < 0)]; p = lambda n, X: print(n, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in st(X).items()})
p("failed-rise shorts, clipped 2R", sh(V.assign(r=V.r.clip(-2, 2)))); p("  signal after trigger", sh(V[late])); p("  first per symbol-day", sh(V).sort_values("mins").drop_duplicates(["date", "symbol"]))
p("  no 11-10", sh(V[V.date != "2026-11-10"]))
M = {d: lib.spy_m(lib.day(d))[1] for d in N}
for name, side, s in (("failed rise, with (short)", -1, -1), ("failed rise, against (long)", 1, -1), ("failed drop, with (long)", 1, 1), ("failed drop, against (short)", -1, 1)):
    out = []
    for d in E.index[E.s == s]:
        c = [n for n in N if np.sign(lib.extreme(M[n], E.k[d])[1]) == -s and abs(lib.extreme(M[n], E.k[d])[1]) >= .2]
        e = V[(V.date == d) & (V.side == side)].r.mean(); b = T[T.date.isin(c) & (T.side == side) & (T.mins >= E.mins[d])].groupby("date").r.mean(); out.append((e, b.mean(), len(b)))
    o = pd.DataFrame(out, columns=["event", "base", "nb"]); w = o.event - o.base; print(name, "| same-morning-direction base", o.mean().round(3).to_dict(), "diff", round(w.mean(), 3), "t (events only)", round(w.mean() / (w.std() / len(w) ** .5), 2))
for d in E.index:
    z = lib.day(d); i, _ = lib.spy_m(z); o = z["o"][i]; print(d, E.time[d], "turn", E.s[d], "SPY after entry, signed with turn, bp to 15:55:", round(E.s[d] * (o[77] / o[E.k[d] + 2] - 1) * 1e4, 1))
