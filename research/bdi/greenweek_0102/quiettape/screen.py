"""GW16 part 1 screen (PREREG part 1). python -I screen.py <workdir> <outdir>. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
WK, O = Path(sys.argv[1]), Path(sys.argv[2])
T = pd.read_parquet(WK / "lots.parquet"); S = pd.read_csv(WK / "spy_days.csv").set_index("date")
T = T[T.date.isin(S.index)].copy()
T["Q"] = T.date.map(S.rng950 <= 0.89); T["Q30"] = T.date.map(S.rng930 <= 0.89)

def st(x):
    """robust stats of a lot frame (r, date)."""
    if not len(x): return dict(n=0)
    g = x.groupby("date").r.agg(["sum", "size", "mean"])
    tot, n = g["sum"].sum(), g["size"].sum()
    b = g["sum"].idxmax(); top2 = g["sum"].nlargest(2).index
    dm = g["mean"]
    t = dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))) if len(dm) > 2 and dm.std(ddof=1) > 0 else np.nan
    return dict(n=int(n), days=len(g), avg=tot / n,
                wob=(tot - g.loc[b, "sum"]) / (n - g.loc[b, "size"]) if n > g.loc[b, "size"] else np.nan,
                best_share=g.loc[b, "sum"] / tot if tot > 0 else np.nan,
                wot2=(tot - g.loc[top2, "sum"].sum()) / (n - g.loc[top2, "size"].sum()) if len(g) > 2 else np.nan,
                t=t, tot=tot)

def payers(T, qcol):
    rows = []
    for s, x in T.groupby("strategy"):
        if len(x) < 30: continue
        q = x[x[qcol]]; nq = x[~x[qcol]]
        a, b, c = st(x), st(q), st(nq)
        rows.append(dict(setup=s, side="/".join(sorted(map(str, x.side.unique()))), accts=",".join(sorted(x.acct.unique())),
                         **{f"all_{k}": v for k, v in a.items()}, **{f"q_{k}": v for k, v in b.items()}, nq_n=c.get("n", 0), nq_avg=c.get("avg", np.nan),
                         last=x.date.max()))
    P = pd.DataFrame(rows)
    P["payer"] = (P.q_avg > 0) & (P.q_wob > 0)
    P["robust"] = P.payer & (P.q_n >= 30) & (P.q_t >= 1.0) & (P.q_wot2 > 0)
    return P

P = payers(T, "Q"); P30 = payers(T, "Q30")
# permutation control: relabel sessions
rng = np.random.default_rng(20270102); days = np.array(sorted(T.date.unique())); qd = set(S.index[S.rng950 <= 0.89]) & set(days)
nq = len(qd); cnt = []
pre = {s: x[["date", "r"]] for s, x in T.groupby("strategy") if len(x) >= 30}
for i in range(500):
    lab = set(rng.choice(days, nq, replace=False)); c1 = c2 = 0
    for s, x in pre.items():
        q = x[x.date.isin(lab)]
        if len(q) == 0: continue
        g = q.groupby("date").r.agg(["sum", "size"]); n = g["size"].sum(); tot = g["sum"].sum()
        if tot <= 0: continue
        b = g["sum"].idxmax()
        if n - g.loc[b, "size"] <= 0 or (tot - g.loc[b, "sum"]) <= 0: continue
        c1 += 1
        if n >= 30 and len(g) > 2:
            dm = q.groupby("date").r.mean(); t = dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))) if dm.std(ddof=1) > 0 else 0
            top2 = g["sum"].nlargest(2).index
            if t >= 1 and (tot - g.loc[top2, "sum"].sum()) > 0: c2 += 1
    cnt.append((c1, c2))
cnt = np.array(cnt)
P.to_csv(O / "part1_setups.csv", index=False, float_format="%.4f"); P30[["setup", "q_n", "q_avg", "q_wob", "payer", "robust"]].to_csv(O / "part1_setups_q30.csv", index=False, float_format="%.4f")
qs = sorted(qd)
lines = [f"Quiet (Q, SPY 09:50->15:55 range <= 0.89%) sessions in window: {nq} of {len(days)}: " + ", ".join(d[5:] for d in qs),
         f"Q30 (09:30->15:55 range <= 0.89%) sessions: {int(S.loc[days].rng930.le(0.89).sum())}",
         f"Eligible setups (>= 30 lots): {len(P)}; payers: {int(P.payer.sum())}; robust payers: {int(P.robust.sum())}",
         f"Permutation (500 relabels of {nq} quiet sessions): payers mean {cnt[:,0].mean():.1f} p95 {np.percentile(cnt[:,0],95):.0f}; robust mean {cnt[:,1].mean():.1f} p95 {np.percentile(cnt[:,1],95):.0f}; "
         f"P(perm >= observed) payers {(cnt[:,0] >= P.payer.sum()).mean():.3f}, robust {(cnt[:,1] >= P.robust.sum()).mean():.3f}",
         f"Q30 screen: payers {int(P30.payer.sum())}, robust {int(P30.robust.sum())}; overlap of payer lists {len(set(P[P.payer].setup) & set(P30[P30.payer].setup))}",
         f"All lots: quiet-session avg R {T[T.Q].r.mean():+.4f} (n {int(T.Q.sum())}), other {T[~T.Q].r.mean():+.4f} (n {int((~T.Q).sum())})"]
print("\n".join(lines))
pd.set_option("display.width", 250)
cols = ["setup", "side", "accts", "all_n", "all_days", "all_avg", "all_wob", "all_best_share", "all_t", "all_wot2", "q_n", "q_days", "q_avg", "q_wob", "q_t", "q_wot2", "nq_avg", "robust", "last"]
print(P[P.payer].sort_values("q_avg", ascending=False)[cols].round(3).to_string(index=False))
(WK / "part1_summary.txt").write_text("\n".join(lines))
