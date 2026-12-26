"""KQ-09 tables: raw vs market-adjusted R. usage: python madj_stats.py <out of build_madj.py> [since=2026-12-02]
Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
M = pd.read_parquet(sys.argv[1]); since = sys.argv[2] if len(sys.argv) > 2 else "2026-12-02"
A = M[(M.acct != "graveyard") & (M.date >= since)].copy()
def line(g, col):
    d = g.groupby("date")[col].agg(["sum", "count", "mean"]); n = len(g); tot = g[col].sum()
    b = d["sum"].idxmax(); t2 = d["sum"].nlargest(2).index
    dt = d["mean"].mean() / (d["mean"].std() / np.sqrt(len(d))) if len(d) > 2 else np.nan
    return dict(tot=round(tot, 1), avg=round(tot / n, 3), wo1=round((tot - d.loc[b, "sum"]) / max(n - d.loc[b, "count"], 1), 3),
                wo2=round((tot - d.loc[t2, "sum"].sum()) / max(n - d.loc[t2, "count"].sum(), 1), 3) if len(d) > 2 else np.nan,
                dayt=round(dt, 2), day_sd=round(d["sum"].std(), 1), sd_daymean=round(d["mean"].std(), 3))
def tab(keys, minn=40):
    out = []
    for k, g in (A.groupby(keys, observed=True) if keys else [("all", A)]):
        if len(g) < minn or g.date.nunique() < 5: continue
        r = dict(key=k, n=len(g), days=g.date.nunique())
        for col, tag in (("r", "raw"), ("r_adj1", "adj1"), ("r_adjb", "adjb")):
            r.update({f"{tag}_{a}": b for a, b in line(g, col).items()})
        # sessions for t = 2 at +0.05R per lot, from the sd of the per-day mean
        for tag in ("raw", "adjb"): r[f"{tag}_sess_005"] = int(round((2 * r[f"{tag}_sd_daymean"] / 0.05) ** 2))
        out.append(r)
    return pd.DataFrame(out)
cols = ["key", "n", "days", "raw_avg", "raw_wo1", "raw_wo2", "raw_dayt", "adjb_avg", "adjb_wo1", "adjb_wo2", "adjb_dayt", "adj1_avg", "adj1_dayt", "raw_day_sd", "adjb_day_sd", "raw_sess_005", "adjb_sess_005"]
print(f"== arena (no Graveyard), Live, LR8 after costs, {A.date.min()}..{A.date.max()}, {A.date.nunique()} sessions, {len(A)} lots")
print("mean market component per lot (beta):", round(A.mkt_rb.mean(), 4), " longs", round(A[A.side == 1].mkt_rb.mean(), 4), " shorts", round(A[A.side == -1].mkt_rb.mean(), 4))
print("lot sd raw", round(A.r.std(), 3), "adjb", round(A.r_adjb.std(), 3), " corr(r, mkt_rb)", round(A.r.corr(A.mkt_rb), 3))
for name, keys in (("ALL", None), ("SIDE", "side"), ("ACCOUNT", "acct"), ("FAMILY x SIDE", ["fam", "side"])):
    print("\n--", name); print(tab(keys)[cols].to_string(index=False))
d = A.pivot_table(index="date", columns="side", values=["r", "r_adjb"], aggfunc="mean")
print("\nlong/short daily link (per-lot means): raw", round(d["r"][1].corr(d["r"][-1]), 2), " adjusted", round(d["r_adjb"][1].corr(d["r_adjb"][-1]), 2))
s = tab("strategy", 30); s = s[s.days >= 8]
print("\n-- SETUPS >= 30 lots, >= 8 days:", len(s), " raw avg>0:", int((s.raw_avg > 0).sum()), " adjb avg>0:", int((s.adjb_avg > 0).sum()),
      " adjb avg>0 & wo2>0:", int(((s.adjb_avg > 0) & (s.adjb_wo2 > 0)).sum()), " raw avg>0 & wo2>0:", int(((s.raw_avg > 0) & (s.raw_wo2 > 0)).sum()))
print("median sessions for +0.05R at t=2: raw", int(s.raw_sess_005.median()), " adjusted", int(s.adjb_sess_005.median()))
print(s[(s.adjb_avg > 0) | (s.raw_avg > 0)].sort_values("adjb_dayt", ascending=False)[cols].to_string(index=False))
# odd / even session persistence of setup avg, raw vs adjusted
dl = sorted(A.date.unique()); odd = set(dl[::2])
for col in ("r", "r_adjb"):
    a = A[A.date.isin(odd)].groupby("strategy")[col].agg(["mean", "count"]); b = A[~A.date.isin(odd)].groupby("strategy")[col].agg(["mean", "count"])
    j = a.join(b, lsuffix="_a", rsuffix="_b").dropna(); j = j[(j.count_a >= 15) & (j.count_b >= 15)]
    print("odd/even session rank corr of setup avg", col, round(j.mean_a.corr(j.mean_b, method="spearman"), 3), "setups", len(j))
