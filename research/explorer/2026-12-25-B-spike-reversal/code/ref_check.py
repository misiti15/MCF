"""B11 referee check. Rebuilds the deciding numbers from raw 5-min bars (events from lib.py, everything after the trigger written here)
and the finalists' day records from t3_trades.csv; writes results/ref_check.csv. Educational only - not financial advice."""
import json, sys, numpy as np, pandas as pd
from scipy import stats
from lib import bars, wide, events, shaky, RES, DISCOVERY
D = {s: bars(s) for s in ("SPY", "QQQ")}; O = {s: wide(D[s], "o") for s in D}; C = {s: wide(D[s], "c") for s in D}
out = []
def add(item, x):
    x = pd.Series(x).dropna(); n = len(x); t = x.mean() / (x.std() / n ** .5); b = x.max()
    out.append(dict(item=item, days=n, mean=x.mean(), t=t, p=2 * stats.t.sf(abs(t), n - 1), lo=x.mean() - stats.t.ppf(.975, n - 1) * x.std() / n ** .5,
        hi=x.mean() + stats.t.ppf(.975, n - 1) * x.std() / n ** .5, wo_best=(x.sum() - b) / (n - 1), best_share=b / x.sum() if x.sum() > 0 else np.nan)); return out[-1]["p"]
def ev(W, k, **a):
    e = pd.concat([events(s, W, k, D[s], **a) for s in D], ignore_index=True)
    e["ret"] = [1e4 * np.log(C[r.sym].at[r.date, 950] / O[r.sym].at[r.date, r.close_min]) for r in e.itertuples()]
    e["rev"] = -e.dir * e.ret; return e
e = ev(15, 3); main = e[e.split != "RECENT"]; day = e.groupby("date").agg(rev=("rev", "mean"), split=("split", "first"))
for s in ("FIT", "CHECK", "RECENT"): add("P1 " + s, day.rev[day.split == s])
add("P1 RECENT w/o two mornings", day.rev[(day.split == "RECENT") & ~day.index.isin(DISCOVERY)])
P = {"P1": add("P1 FIT+CHECK", day.rev[day.split != "RECENT"])}
base = {}                                                       # P2: drift = same minutes, same year, that index's non-spike days
u = main[main.dir > 0].copy()
for r in u.itertuples():
    key = (r.sym, r.date[:4], r.close_min)
    if key not in base:
        ds = [d for d in C[r.sym].index if d[:4] == r.date[:4] and d <= "2024-10-31"]; ds = sorted(set(ds) - set(e.date[e.sym == r.sym]))
        base[key] = 1e4 * np.log(C[r.sym].loc[ds, 950] / O[r.sym].loc[ds, r.close_min]).mean()
u["adj"] = [-(r.ret - base[(r.sym, r.date[:4], r.close_min)]) for r in u.itertuples()]
P["P2"] = add("P2 FIT+CHECK", u.groupby("date").adj.mean())
w = ev(15, 2.5); w = w[w.split != "RECENT"]; w["az"] = w.z.abs(); g = w.groupby("date")[["rev", "az"]].mean()
rho = stats.spearmanr(g.rev, g.az); P["P3"] = rho.pvalue; out.append(dict(item="P3 rho (asymptotic p)", days=len(g), mean=rho[0], p=rho.pvalue))
m = day[day.split != "RECENT"].join(shaky(D["SPY"]).rename("sh")); a, b = m.rev[m.sh == 1], m.rev[m.sh == 0]; q = stats.ttest_ind(a, b, equal_var=False)
P["P4"] = q.pvalue; out.append(dict(item=f"P4 shaky {len(a)} minus calm {len(b)}", days=len(a) + len(b), mean=a.mean() - b.mean(), t=q.statistic, p=q.pvalue))
run = 0
for i, (k, p) in enumerate(sorted(P.items(), key=lambda z: z[1])): run = max(run, min(1, p * (4 - i))); out.append(dict(item="Holm " + k, p=run))
for nm, x in (("6x", ev(15, 6)), ("1% size", ev(15, 0, size=.01))):   # the two tempting wider cells, by period; no new cut (skeptic 1 ran it)
    dd = x.groupby("date").agg(rev=("rev", "mean"), split=("split", "first"))
    for s in ("FIT", "CHECK", "RECENT"): add(f"{nm} {s}", dd.rev[dd.split == s])
f = pd.read_csv(RES + "/t3_trades.csv"); f["cost_R"] = f.gross_R - f.R
for k, x in f.groupby("strategy"):
    dx = x.groupby("day").agg(R=("R", "mean"), G=("gross_R", "mean"), s=("split", "first")); fc = dx[dx.s != "RECENT"]
    for s in ("FIT", "CHECK"): add(f"{k} {s}", dx.R[dx.s == s])
    add(f"{k} FIT+CHECK", fc.R); add(f"{k} FIT+CHECK before costs", fc.G); add(f"{k} FIT+CHECK cost in R", fc.G - fc.R)
    y = fc.R.groupby(fc.index.str[:4]).mean(); out.append(dict(item=f"{k} positive years of {len(y)}", mean=(y > 0).sum()))
r = pd.DataFrame(out).round(4); r.to_csv(RES + "/ref_check.csv", index=False); print(r.to_string())
