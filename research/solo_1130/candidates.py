"""SOLO-1130 candidate list (frozen from live data up to 2026-11-27).
Leaderboard rule: closed live trades (run 1) of every non-Graveyard account journal (mcf-data* branches, read-only
git show), LR8 R after costs, identical signals once (footrace.live_trades), date <= 2026-11-27.
score = avg R x n / (n + 20) (scorecard.SHRINK_N); top 25 with >= 20 trades. Plus "up and coming": >= 10 trades
and total R without the best day > 0 (wo_total_r > 0 i.e. still positive w/o best day).
Usage: PYTHONPATH=. python research/solo_1130/candidates.py OUTDIR. Educational only - not financial advice."""
import json, sys
import pandas as pd
from mcf.report.footrace import live_trades, setup_stats

OUT = sys.argv[1]
t = live_trades()
t = t[(t.account != "graveyard") & (t.date <= "2026-11-27")]
st = setup_stats(t)
st["score"] = st.avg_r * st.n / (st.n + 20)
acc = t.groupby("strategy").account.agg(lambda a: "/".join(sorted(set(a))))
st["accounts"] = acc
st["first"] = t.groupby("strategy").date.min(); st["last"] = t.groupby("strategy").date.max()
top = st[st.n >= 20].sort_values("score", ascending=False).head(25)
up = st[(st.n >= 10) & (st.wo_total_r > 0) & ~st.index.isin(top.index)].sort_values("score", ascending=False)
cols = ["accounts", "n", "days", "first", "last", "total_r", "avg_r", "wo_total_r", "wo_avg_r", "best_share", "one_day", "score"]
top["group"] = "TOP25"; up["group"] = "UPCOMING"
C = pd.concat([top, up])[["group"] + cols]
open(f"{OUT}/candidates.csv", "w").write("# Educational only - not financial advice. SOLO-1130 candidates (candidates.py), frozen from live data to 2026-11-27.\n" + C.round(3).to_csv())
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
print("trades", len(t), "setups", len(st), ">=20:", (st.n >= 20).sum(), "upcoming", len(up))
print(C.round(3).to_string())
