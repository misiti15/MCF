"""GW4 POST HOC (found after scoring, not pre-registered; 1 extra configuration): decision spread >= 10 bps vs < 10 bps,
A-H Live lots 12-02..12-31. Per-day paired gross difference, per-setup sign count, share of lots by side / account.
Usage: python posthoc_spread.py REPO_ROOT LIVE.parquet. Educational only - not financial advice."""
import sys
import pandas as pd
sys.path.insert(0, sys.argv[1])
from mcf.analytics.robust import day_t
t = pd.read_parquet(sys.argv[2]); t = t[t.account != "gen"].copy()
t["wide"] = t.spread_bps >= 10
d = t.groupby(["date", "wide"]).gross.mean().unstack()
diff = (d[True] - d[False]).dropna()
print("days", len(diff), "mean wide-narrow gross/lot", round(diff.mean(), 3), "day t", round(day_t(diff.tolist()), 2),
      "days wide worse", int((diff < 0).sum()))
dn = t.groupby(["date", "wide"]).net.mean().unstack(); dd = (dn[True] - dn[False]).dropna()
print("net diff", round(dd.mean(), 3), "day t", round(day_t(dd.tolist()), 2))
for w, x in t.groupby("wide"):
    print("wide" if w else "narrow", len(x), "gross", round(x.gross.mean(), 3), "cost", round((x.gross - x.net).mean(), 3),
          "net", round(x.net.mean(), 3), "short share", round((x.side == -1).mean(), 2), "median price", round(x.entry.median(), 1))
s = t.groupby(["strategy", "wide"]).gross.agg(["size", "mean"]).unstack()
s = s[(s[("size", True)] >= 10) & (s[("size", False)] >= 10)]
dif = s[("mean", True)] - s[("mean", False)]
print("setups with >=10 lots each side", len(s), "wide worse", int((dif < 0).sum()), "wide better", int((dif > 0).sum()),
      "median diff", round(dif.median(), 3), "mean worse by", round(dif[dif < 0].mean(), 3), "mean better by", round(dif[dif > 0].mean(), 3))
for side, x in t.groupby("side"):
    print("side", side, x.groupby("wide").gross.mean().round(3).to_dict())

# Part 2 (POST HOC): paper fills already cross the quote, so "gross" (raw broker R) has the spread inside it. Estimated
# crossing in R = half the decision spread at entry + half at exit for non-target exits (targets are limits), over
# risk per share. "mid gross" = gross + that estimate (an ESTIMATE: exit-time spread not logged, decision spread used).
t["risk_ps"] = (t.entry - t.stop).abs()
half = t.spread_bps / 2e4 * t.entry / t.risk_ps
t["xspread"] = half * (1 + (t.exit_reason != "target"))
t["midg"] = t.gross + t.xspread
print("\nest. spread crossing R/lot", round(t.xspread.mean(), 3), "total", round(t.xspread.sum(), 1),
      "| mid gross total", round(t.midg.sum(), 1), "avg", round(t.midg.mean(), 3))
for w, x in t.groupby("wide"):
    print("wide" if w else "narrow", "xspread", round(x.xspread.mean(), 3), "mid gross", round(x.midg.mean(), 3))
dm = t.groupby(["date", "wide"]).midg.mean().unstack(); dmd = (dm[True] - dm[False]).dropna()
print("mid-gross wide-narrow", round(dmd.mean(), 3), "day t", round(day_t(dmd.tolist()), 2))
