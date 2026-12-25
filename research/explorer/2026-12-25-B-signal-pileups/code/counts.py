"""B12 pile-up counts for the plan: how often, when, which side, and the spread of SPY's 60-minute move on bars WITHOUT a pile. No return after a pile is read.
Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
E = pd.concat([lib.piles(r, 20).assign(rg=r) for r in ("old", "new")]); E.to_parquet(lib.DATA / "piles20.parquet"); B = pd.concat([lib.bars(r) for r in ("old", "new")]); B.to_parquet(lib.DATA / "bars_all.parquet"); out = []
print("sessions", B.groupby("period").date.nunique().to_dict(), "stocks >= $20M", B.groupby("period").n20.median().to_dict())
for n in (20, 50, 100):
    for p, g in E[E.n >= n].groupby("period"):
        f = g[g.fresh]; first = f.sort_values(["bar", "n"], ascending=[True, False]).drop_duplicates(["date", "side"])
        out.append(dict(n=n, period=p, piles=len(g), fresh=len(f), rules=f.s.nunique(), days=f.date.nunique(), day_long=f[f.side > 0].date.nunique(), day_short=f[f.side < 0].date.nunique(), both=first.groupby("date").size().eq(2).sum(),
            med_time=int(first.minute.median()) // 60 * 100 + int(first.minute.median()) % 60, pre11=(first.minute < 660).mean(), late=(first.minute > 895).sum(), top_rule_share=first.id.value_counts(normalize=True).iloc[0]))
O = pd.DataFrame(out); O.to_csv("../results/counts.csv", index=False); print(O.round(2).to_string())
f = E[(E.n >= 50) & E.fresh & (E.period != "RECENT")].sort_values(["bar", "n"], ascending=[True, False]).drop_duplicates(["date", "side"])
print(f.groupby(["side", "mech"]).size().unstack(0)); print(f.id.value_counts().head(12))
# context gates that flip on at the pile bar: how many first piles come one bar after the gate opened
R = lib.rules(); K = B.set_index(["day", "bar"]); from fires import OPS, CONTEXT
def flip(e):
    try: a, b = K.loc[(e.day, e.bar)], K.loc[(e.day, e.bar - 1)]
    except KeyError: return np.nan
    c = [x for x in R[e.s]["conds"] if x[0] in CONTEXT]; return all(OPS[o](a[k], v) for k, o, v in c) and not all(OPS[o](b[k], v) for k, o, v in c)
print("market gate opened on this very bar:", np.nanmean([flip(e) for e in f.itertuples()]).round(2))
import collections
nb = set(zip(f.date, f.bar)); sd = []
for y in ("old",):
    s = pd.read_parquet(lib.DATA / "1Min_old/SPY.parquet"); s["date"] = s.ts.dt.strftime("%Y-%m-%d"); s["m"] = s.ts.dt.hour * 60 + s.ts.dt.minute; P = s.pivot_table(index="date", columns="m", values="open").ffill(axis=1); pd_ = set(f.date); Q = P[~P.index.isin(pd_) & (P.index >= "2021")]
    for m in (620, 660, 720): print("days without a pile", len(Q), "SPY 60-min sd (bp) from minute", m, round(1e4 * (Q[m + 60] / Q[m] - 1).std(), 1))
