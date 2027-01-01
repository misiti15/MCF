"""KQ-12 data builder: cut the build_madj.py output to sessions from 2026-11-17 and print the data checks.
usage: python finalize_checks.py <lots.parquet> <madj_all.parquet (build_madj.py output)> <packs dir> <madj.parquet out>
Live (paper) lots, LR8 after costs. Educational only - not financial advice."""
import sys, glob, os
import numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
L = pd.read_parquet(sys.argv[1]); A = pd.read_parquet(sys.argv[2]); SINCE = "2026-11-17"
M = A[A.date >= SINCE].copy(); M.to_parquet(sys.argv[4])
print("lots.parquet", len(L), "rows", L.date.min(), "..", L.date.max(), L.date.nunique(), "sessions; dup rows", int(L.dup.sum()))
print("columns lots:", list(L.columns)); print("columns madj:", list(M.columns))
print("\n-- lots per account (all sessions; dup rows counted separately)")
print(L.groupby("acct").agg(n=("r", "size"), dup=("dup", "sum"), first=("date", "min"), last=("date", "max"), sessions=("date", "nunique")).to_string())
print("\n-- lots per session x account (non-dup), from", SINCE)
x = L[(~L.dup) & (L.date >= SINCE)]
p = x.pivot_table(index="date", columns="acct", values="r", aggfunc="size", fill_value=0); p["ALL"] = p.sum(axis=1)
m = M.groupby("date").size().reindex(p.index).fillna(0).astype(int); p["madj"] = m; p["madj_share"] = (m / p.ALL).round(3)
p["beta_fit"] = M.groupby("date").beta.apply(lambda s: s.notna().mean()).reindex(p.index).round(3)
print(p.to_string())
print("\nsessions with lots before", SINCE, "(not in madj.parquet):", L[L.date < SINCE].date.nunique(), "lots", int((~L[L.date < SINCE].dup).sum()))
print("share of non-dup lots from", SINCE, "with a market-adjusted value:", round(len(M) / len(x), 4), f"({len(M)} / {len(x)})")
print("share of ALL non-dup lots (10-06 on) with a market-adjusted value in madj.parquet:", round(len(M) / int((~L.dup).sum()), 4))
print("NaN in r_adj1 / r_adjb / spy_ret:", int(M.r_adj1.isna().sum()), int(M.r_adjb.isna().sum()), int(M.spy_ret.isna().sum()),
      " beta fitted share", round(M.beta.notna().mean(), 4), " lots on prior only", int(M.beta.isna().sum()), " symbols on prior only", M[M.beta.isna()].symbol.nunique())
# bars coverage of the lot's own window (SPY minute present at entry / exit minute; symbol in the day's pack)
miss = []
for d, g in M.groupby("date"):
    b = pd.read_parquet(os.path.join(sys.argv[3], f"1min-{d}.parquet"), columns=["symbol", "ts"])
    spy = set(b[b.symbol == "SPY"].ts.dt.tz_convert("America/New_York").dt.strftime("%H:%M")); have = set(b.symbol.astype(str).unique())
    e = g.entry_time.dt.strftime("%H:%M"); xx = g.exit_time.dt.strftime("%H:%M"); last = max(spy)
    miss.append(dict(date=d, lots=len(g), spy_bars=len(spy), spy_last=last, exit_after_spy_last=int((xx > last).sum()),
                     entry_min_no_spy_bar=int((~e.isin(spy)).sum()), exit_min_no_spy_bar=int((~xx.isin(spy)).sum()),
                     lots_symbol_not_in_pack=int((~g.symbol.isin(have)).sum()), symbols_not_in_pack=",".join(sorted(set(g.symbol) - have))[:80]))
print("\n-- SPY / symbol coverage per session (exit-minute gaps are forward-filled from the last SPY minute)")
print(pd.DataFrame(miss).to_string(index=False))
print("\n-- market-adjusted summary by block (arena = no Graveyard; Live, LR8 after costs); day t = t of the per-session mean")
def line(g, c):
    d = g.groupby("date")[c].agg(["sum", "count", "mean"]); b = d["sum"].idxmax(); t2 = d["sum"].nlargest(2).index; tot = g[c].sum(); n = len(g)
    return dict(avg=round(tot / n, 3), wo_best=round((tot - d.loc[b, "sum"]) / max(n - d.loc[b, "count"], 1), 3),
                wo_top2=round((tot - d.loc[t2, "sum"].sum()) / max(n - d.loc[t2, "count"].sum(), 1), 3),
                best_day_share=round(d.loc[b, "sum"] / tot, 2) if tot > 0 else np.nan, day_t=round(d["mean"].mean() / (d["mean"].std() / np.sqrt(len(d))), 2))
out = []
for name, g in (("arena 11-17..12-01", M[(M.acct != "graveyard") & (M.date < "2026-12-02")]), ("arena 12-02..12-24", M[(M.acct != "graveyard") & (M.date >= "2026-12-02") & (M.date <= "2026-12-24")]),
                ("arena 12-28..12-31", M[(M.acct != "graveyard") & (M.date >= "2026-12-28")]), ("arena 12-02..12-31", M[(M.acct != "graveyard") & (M.date >= "2026-12-02")]),
                ("arena 11-17..12-31", M[M.acct != "graveyard"]), ("graveyard 11-17..12-31", M[M.acct == "graveyard"])):
    for c in ("r", "r_adj1", "r_adjb"):
        out.append(dict(block=name, col=c, n=len(g), days=g.date.nunique(), **line(g, c)))
print(pd.DataFrame(out).to_string(index=False))
for name, g in (("12-02..12-24", M[(M.acct != "graveyard") & (M.date >= "2026-12-02") & (M.date <= "2026-12-24")]), ("12-02..12-31", M[(M.acct != "graveyard") & (M.date >= "2026-12-02")]), ("11-17..12-31", M[M.acct != "graveyard"])):
    d = g.pivot_table(index="date", columns="side", values=["r", "r_adj1", "r_adjb"], aggfunc="mean")
    print("long/short daily link (per-lot means), arena", name, ": raw", round(d["r"][1].corr(d["r"][-1]), 2), " adj beta=1", round(d["r_adj1"][1].corr(d["r_adj1"][-1]), 2), " adj point-in-time beta", round(d["r_adjb"][1].corr(d["r_adjb"][-1]), 2))
