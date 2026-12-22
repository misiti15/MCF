"""DECAY-1222 checks ADDED AFTER SCORING (labelled as such in NOTES), plus the two charts.
    python research/decay_1222/extra.py <lots.parquet>
Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OUT = Path("research/decay_1222")
sys.path.insert(0, str(OUT))
L = pd.read_parquet(sys.argv[1])
R = pd.read_csv(OUT / "rows.csv")
res = json.load(open(OUT / "results.json"))
D = R[(R.H == 15) & (R.fn >= 5)].copy()
ex = {}


def slope(d, x="avg", y="fut"):
    d = d[[x, y]].dropna()
    if len(d) < 5:
        return dict(n=len(d), b=None, a=None)
    b, a = np.polyfit(d[x], d[y], 1)
    return dict(n=len(d), b=round(float(b), 3), a=round(float(a), 3), rho=round(float(d[x].rank().corr(d[y].rank())), 3))


# 1 quintiles of past avg (and of avg w/o best day)
for m in ("avg", "exbest", "shrunk", "c20"):
    q = pd.qcut(D[m], 5, labels=False, duplicates="drop")
    ex[f"quintile_{m}"] = [dict(q=int(i) + 1, rows=int(len(g)), past=round(g[m].mean(), 3), future=round(g.fut.mean(), 3),
                                fut_pos=round(float((g.fut > 0).mean()), 2)) for i, g in D.groupby(q)]
# 2 non-Graveyard setups only (majority of lots to the cutoff outside the Graveyard)
gshare = {}
for c in D.cut.unique():
    P = L[L.date <= c]
    gshare[c] = P.assign(g=P.acct == "graveyard").groupby("strategy").g.mean()
D["gy"] = [gshare[c].get(s, 0) for c, s in zip(D.cut, D.setup)]
ex["non_graveyard"] = slope(D[D.gy < 0.5])
ex["graveyard"] = slope(D[D.gy >= 0.5])
# 3 post-ARENA future only (cutoffs 11-20, 11-27, rows with >= 5 post-12-02 trades)
ex["post_arena_future"] = slope(D[(D.cut >= "2026-11-20") & (D.fn_post >= 5)], y="fut_post")
ex["cut_1127"] = slope(D[D.cut == "2026-11-27"])
# 4 winsorised trade R (each lot clipped to [-2, +3]) - recompute past/future avg
Lw = L.assign(r=L.r.clip(-2, 3))
sess = sorted(L.date.unique())
rows = []
for c in D.cut.unique():
    i = sess.index(c)
    fut = sess[i + 1:i + 16]
    p = Lw[Lw.date <= c].groupby("strategy").r.mean()
    f = Lw[Lw.date.isin(fut)].groupby("strategy").r.mean()
    for s in D[D.cut == c].setup:
        rows.append(dict(avg=p[s], fut=f.get(s, np.nan)))
ex["winsorised"] = slope(pd.DataFrame(rows))
# 5 candidate-like rows (past avg > 0 AND w/o best day > 0), by past trades
G = D[(D.avg > 0) & (D.exbest > 0)]
ex["candidate_like_bins"] = [dict(bin=b, rows=int(len(g)), past=round(g.avg.mean(), 3), future=round(g.fut.mean(), 3),
                                  fut_pos=round(float((g.fut > 0).mean()), 2))
                             for b, g in G.groupby(pd.cut(G.n, [19, 40, 80, 150, 1e6],
                                                          labels=["20-40", "40-80", "80-150", "150+"]), observed=True)]
# 6 old Primary six (11-16 cutoff, record vs 11-17..12-21), LR8 basis
six = ["L3-gap-slope-fromopen-FD"]
P = L[L.date <= "2026-11-16"]
F = L[L.date > "2026-11-16"]
prim = L[(L.acct == "primary") & (L.date <= "2026-11-16") & (L.date >= "2026-11-10")].strategy.unique()
ex["old_primary"] = [dict(setup=s, n=int((P.strategy == s).sum()), sess=int(P[P.strategy == s].date.nunique()),
                          past=round(P[P.strategy == s].r.mean(), 3), past_journal=round(P[P.strategy == s].r_journal.mean(), 3),
                          fut_n=int((F.strategy == s).sum()), fut=round(F[F.strategy == s].r.mean(), 3),
                          fut_journal=round(F[F.strategy == s].r_journal.mean(), 3)) for s in sorted(prim)]
res["added_after_scoring"] = ex
json.dump(res, open(OUT / "results.json", "w"), indent=1, default=lambda o: None if o is None else float(o))
print(json.dumps(ex, indent=1, default=float))

# charts
fig, ax = plt.subplots(figsize=(7.5, 5.5))
x, y = D.avg.clip(-1.5, 1.5), D.fut.clip(-1.5, 1.5)
ax.scatter(x, y, s=12, alpha=0.45, color="#4a6fa5", label="setup at a Friday cutoff (540)")
xs = np.linspace(-1.5, 1.5, 10)
b, a = res["H15_fut"]["bins"]["all"]["b"], res["H15_fut"]["bins"]["all"]["a"]
ax.plot(xs, a + b * xs, color="#c0392b", lw=2, label=f"fitted: future = {a:+.2f} {b:+.2f} x past")
ax.plot(xs, xs, color="grey", ls="--", lw=1, label="if the past fully held up")
ax.axhline(0, color="black", lw=0.5); ax.axvline(0, color="black", lw=0.5)
ax.set_xlabel("avg R per trade up to the cutoff (live, after costs)")
ax.set_ylabel("avg R per trade, next 15 sessions")
ax.set_title("Past live avg R vs the next 15 sessions (clipped at +/-1.5R)")
ax.legend(fontsize=8, loc="upper left")
fig.text(0.01, 0.01, "Educational only - not financial advice. Live journals 10-06..12-21, LR8 costs.", fontsize=7)
fig.tight_layout(); fig.savefig(OUT / "past_vs_future.png", dpi=120); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.5, 4.5))
names = ["trades 20-40", "trades 40-80", "trades 80-150", "trades 150+", "sess <10", "sess 10-15", "sess 15-25",
         "sess 25+", "all"]
bb = [res["H15_fut"]["bins"][n]["b"] for n in names]
se = [res["H15_fut"]["bins"][n]["se_b"] for n in names]
cols = ["#4a6fa5"] * 4 + ["#7a9a5a"] * 4 + ["#555555"]
ax.bar(range(len(names)), bb, yerr=[1.96 * s for s in se], color=cols, capsize=4)
ax.axhline(1, color="grey", ls="--", lw=1); ax.text(8.4, 1.0, "fully holds", fontsize=8, va="bottom", ha="right")
ax.axhline(0, color="black", lw=0.6)
ax.set_xticks(range(len(names))); ax.set_xticklabels(names, rotation=30, ha="right", fontsize=8)
ax.set_ylabel("share of past avg R that survives (slope)")
ax.set_title("How much of past avg R survives, by record size (95% bars, clustered by setup)")
fig.text(0.01, 0.01, "Educational only - not financial advice.", fontsize=7)
fig.tight_layout(); fig.savefig(OUT / "slope_by_bin.png", dpi=120); plt.close(fig)
