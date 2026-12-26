"""B15 skeptic 2 extra checks: bar coverage and affected lots, exact mix split, two worst days, single-lot weight, flatten overlap of the 'after' placebo, stop-exit accounting. Source: Live.
Educational only - not financial advice."""
import os, glob, numpy as np, pandas as pd
import lib15
from lib15 import stat
from pathlib import Path
x = lib15.load().merge(pd.read_csv(lib15.RES / "a1_exit1_lots.csv"), on="lot"); L = x[x.side == 1]; A, P = L[L.arena], L[~L.arena]
R = []
for f in sorted(glob.glob(os.environ["B15"] + "/bars/1min-*.parquet")):
    b = pd.read_parquet(f, columns=["symbol", "ts"]); t = b[b.symbol == "SPY"].ts.dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute - 570; m = m[(m >= 0) & (m < 390)]; d = Path(f).stem[5:]; q = x[x.date == d]; last = m.max() + 1; R.append((d, len(m), last, len(q), int((q["xs"] // 60 > last).sum()), int(((q["xs"] // 60 > last) & (q.side == 1)).sum())))
R = pd.DataFrame(R, columns=["d", "spy_min", "last_m", "lots", "exit_after", "long_exit_after"]); print(R[(R.spy_min < 385)].to_string(), "\nlots on 12-02/12-15:", x[x.date.isin(["2026-12-02", "2026-12-15"])].groupby("side").size().to_dict())
a, p = A.groupby("setup").r.agg(["sum", "size"]), P.groupby("setup").r.agg(["sum", "size"]); st = a.index.intersection(p.index); jo, le = a.index.difference(st), p.index.difference(st); na, np_ = len(A), len(P)
m = lambda t, s: t.loc[s, "sum"].sum() / t.loc[s, "size"].sum(); wa, wp = a.loc[st, "size"].sum() / na, p.loc[st, "size"].sum() / np_; sa, sp = m(a, st), m(p, st)
wi = a.loc[st, "size"] / a.loc[st, "size"].sum(); vi = p.loc[st, "size"] / p.loc[st, "size"].sum(); ma, mp = a.loc[st, "sum"] / a.loc[st, "size"], p.loc[st, "sum"] / p.loc[st, "size"]
print("counts left/joined/stayed", len(le), len(jo), len(st), "means left", round(m(p, le), 3), "joined", round(m(a, jo), 3), "stay PRE/ARENA", round(sp, 3), round(sa, 3))
print("lens A: left+joined measured against stayers:", dict(left=round((1 - wp) * (sp - m(p, le)), 4), joined=round((1 - wa) * (m(a, jo) - sa), 4), stay_change=round(sa - sp, 4)), "sum", round((1 - wp) * (sp - m(p, le)) + (1 - wa) * (m(a, jo) - sa) + sa - sp, 4), "actual", round(A.r.mean() - P.r.mean(), 4))
print("within stayers ARENA weights", round((wi * (ma - mp)).sum(), 4), "PRE weights", round((vi * (ma - mp)).sum(), 4), "mid", round(((wi + vi) / 2 * (ma - mp)).sum(), 4))
for nm, q in (("no 12-10/11", A[~A.date.isin(["2026-12-10", "2026-12-11"])]), ("no best 2 days either", A[~A.date.isin(["2026-12-10", "2026-12-11"] + list(A.groupby("date").r.sum().nlargest(2).index))])): print(nm, {k: round(v, 3) for k, v in stat(q.r, q.date).items()})
for nm, q in (("ARENA", A), ("PRE", P)):
    s = q.trading.sort_values(); print(nm, "trading from worst 1% / 5% of lots", round(s.iloc[:len(s) // 100].sum() / s.sum(), 3), round(s.iloc[:len(s) // 20].sum() / s.sum(), 3), "lots with trading<0", round((s < 0).mean(), 3), "max |r|", round(q.r.abs().max(), 1))
print("same symbol-day lots per name", round(len(A) / A.groupby(["date", "symbol"]).ngroups, 2), "top setup share of lots", (A.setup.value_counts(normalize=True).head(3).round(3)).to_dict())
h = (A["xs"] - A.es) / (60 * 385 - A.es).clip(lower=60); print("hold as share of rest of day, median", round(h.median(), 2), "share >0.8", round((h > .8).mean(), 2))
Q = A[~A.date.isin(["2026-12-02", "2026-12-15"])]
g = Q.groupby(Q.setup.str.startswith("GEN")).agg(n=("r", "size"), net=("r", "mean"), pick=("pick", "mean"), pick1=("pick1", "mean"), trading=("trading", "mean")); print("GEN v rest, clean days\n", g.round(3))
