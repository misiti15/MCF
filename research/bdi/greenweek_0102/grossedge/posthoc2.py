"""GW4 POST HOC P2 (per-setup class on mid gross, ARENA window) and P3 (out-of-sample spread gap, 11-12..12-01), per
AMENDMENTS.md A2. Usage: python posthoc2.py REPO_ROOT ARENA.parquet PRE.parquet OUTDIR. Live only. Educational only."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1])
from mcf.analytics.robust import day_t
def prep(p):
    t = pd.read_parquet(p); t = t[t.account != "gen"].copy()
    t["risk_ps"] = (t.entry - t.stop).abs()
    t["xspread"] = t.spread_bps / 2e4 * t.entry / t.risk_ps * (1 + (t.exit_reason != "target"))
    t["midg"] = t.gross + t.xspread; t["wide"] = t.spread_bps >= 10
    return t
a, b, OUT = prep(sys.argv[2]), prep(sys.argv[3]), sys.argv[4]
rows = []
for s, x in a.groupby("strategy"):
    if len(x) < 30: continue
    d = x.groupby("date").midg.agg(["count", "sum"]); bd = d["sum"].idxmax()
    wob = (d["sum"].sum() - d.loc[bd, "sum"]) / max(1, d["count"].sum() - d.loc[bd, "count"])
    rows.append(dict(setup=s, lots=len(x), midgross_avg=x.midg.mean(), midgross_wob=wob, midgross_t=day_t((d["sum"] / d["count"]).tolist()),
                     spread_R=x.xspread.mean(), lr8_R=(x.gross - x.net).mean(), net_avg=x.net.mean(), pct_wide=x.wide.mean(),
                     net_narrow=x[~x.wide].net.mean() if (~x.wide).any() else np.nan, n_narrow=int((~x.wide).sum()),
                     net_wide=x[x.wide].net.mean() if x.wide.any() else np.nan, n_wide=int(x.wide.sum())))
M = pd.DataFrame(rows)
M["midgross_flipped"] = (M.midgross_avg > 0) & (M.midgross_wob > 0) & (M.net_avg <= 0)
M.sort_values("midgross_avg", ascending=False).round(4).to_csv(OUT + "/per_setup_midgross.csv", index=False)
print("setups", len(M), "mid gross > 0:", int((M.midgross_avg > 0).sum()), "| and w/o best day > 0:", int(((M.midgross_avg > 0) & (M.midgross_wob > 0)).sum()),
      "| MIDGROSS-FLIPPED:", int(M.midgross_flipped.sum()), "| net > 0:", int((M.net_avg > 0).sum()))
print(M[M.midgross_flipped][["setup", "lots", "midgross_avg", "midgross_wob", "midgross_t", "spread_R", "lr8_R", "net_avg", "pct_wide", "n_narrow", "net_narrow", "n_wide", "net_wide"]].round(3).to_string(index=False))
for lab, t in (("ARENA 12-02..12-31", a), ("PRE 11-12..12-01", b)):
    d = t.groupby(["date", "wide"])[["gross", "midg", "net"]].mean().unstack()
    out = [lab, "lots", len(t), "wide share", round(t.wide.mean(), 2)]
    for c in ("gross", "midg", "net"):
        df = (d[(c, True)] - d[(c, False)]).dropna(); out += [c, round(df.mean(), 3), "t", round(day_t(df.tolist()), 2), f"{int((df<0).sum())}/{len(df)}"]
    print(*out)
    for w, x in t.groupby("wide"):
        print("   ", "wide" if w else "narrow", len(x), "gross", round(x.gross.mean(), 3), "midg", round(x.midg.mean(), 3), "net", round(x.net.mean(), 3), "net total", round(x.net.sum(), 1))
