"""PILEUP-1130 leaderboard preview of the recommended "true metrics" (proposal only; nothing in mcf/ changes).
Live non-Graveyard closed trades (footrace basis, LR8 R after costs) up to 2026-11-27, setups with >= 20 lots.
Columns: today's score (A), capped score C10 (first 10 lots per setup-day), pile-up days (lots > max(20, 3 x median)),
pile-up lots share, R on pile-up days (flaw score), R without pile-up days, rank today vs rank on C10.
Usage (cwd = repo checkout): python research/pileup_1130/board_preview.py LIVE_ET.parquet OUTDIR
Educational only - not financial advice."""
import sys

import pandas as pd

sys.path.insert(0, "research/pileup_1130")
import wf  # noqa: E402

t = pd.read_parquet(sys.argv[1]); out = sys.argv[2]
t = t[(t.account != "graveyard") & (t.date <= "2026-11-27")]
lots = pd.DataFrame({"setup": t.strategy, "date": t.date, "ord": t.entry_time, "r": t.r}).sort_values(["setup", "date", "ord"])
S = wf.scores(lots)
S["total_R"] = lots.groupby("setup").r.sum()
S["avg_R"] = lots.groupby("setup").r.mean()
c = wf.capk(lots, 10)
S["avg_R_cap10"] = c.groupby("setup").r.mean(); S["n_cap10"] = c.groupby("setup").size()
S["pile_lot_share"] = S.pile_lots / S.n
S["R_ex_pile"] = S.total_R - S.pile_R
S = S[S.n >= 20].copy()
S["rank_A"] = S.A.rank(ascending=False).astype(int)
S["rank_C10"] = S.C10.rank(ascending=False).astype(int)
cols = ["n", "days", "total_R", "avg_R", "A", "rank_A", "n_cap10", "avg_R_cap10", "C10", "rank_C10", "pile_days", "pile_lots",
        "pile_lot_share", "pile_R", "R_ex_pile"]
S = S.sort_values("C10", ascending=False)[cols]
open(f"{out}/board_preview.csv", "w").write("# " + wf.NOTE + " Leaderboard preview (proposal), live to 2026-11-27, >= 20 lots.\n" + S.round(3).to_csv())
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 40)
top = S[S.rank_A <= 25]
print("setups", len(S), "| today's top 25 still top 25 on C10:", int((top.rank_C10 <= 25).sum()),
      "| today's top 25 with pile-up R > 0:", int((top.pile_R > 0).sum()), "| with R_ex_pile <= 0:", int((top.R_ex_pile <= 0).sum()))
print(S.head(25).round(3).to_string())
print("--- today's top 25 by A")
print(S.sort_values("rank_A").head(25)[["n", "total_R", "A", "rank_A", "C10", "rank_C10", "pile_days", "pile_R", "R_ex_pile"]].round(3).to_string())
