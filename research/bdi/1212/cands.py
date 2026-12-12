"""BD&I 1212: Primary candidates group (docs/live/primary_candidates.json, size 10, picked the night before) - week
12-07..12-11 daily R from the live journals (run 1, LR8 R after costs, identical signals once as in the leaderboard is NOT
re-applied here: lots counted per account), plus each current member's record (avg R w/o best day, best-day share,
day t, w/o top 2 days). Usage: MCF_CODE=<code> python cands.py <dir with <branch>.db>. Educational only - not financial advice."""
import json, os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, os.environ["MCF_CODE"])
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
S = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent / "out"
PC = json.load(open(Path(os.environ["MCF_CODE"]) / "docs/live/primary_candidates.json"))
BR = ["mcf-data", "mcf-data-testing", "mcf-data-testing2", "mcf-data-explore1", "mcf-data-livelab", "mcf-data-testingd", "mcf-data-testinge", "mcf-data-testingf", "mcf-data-gen"]
CFG = load_config(); T = []
for b in BR:
    t = pd.read_sql("select * from trades where run_id=1 and exit_time is not null", sqlite3.connect(S / f"{b}.db"))
    t["date"] = t.date.astype(str).str[:10]; t["R"] = cost_r_lr8(t, CFG).astype(float); t["br"] = b; T.append(t.dropna(subset=["R"]))
T = pd.concat(T, ignore_index=True)
DAYS = ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"]
log = sorted(PC["membership_log"], key=lambda x: x["after"])
def group(d):
    m = [x for x in log if x["after"] < d]
    return set(m[-1]["members"]["10"]) if m else set()
rows = []
for d in DAYS:
    g = group(d); x = T[(T.date == d) & T.strategy.isin(g)]
    rows.append(dict(day=d, members=len(g), trades=len(x), R=round(x.R.sum(), 2)))
D = pd.DataFrame(rows); dr = D.R
dt = dr.mean() / (dr.std(ddof=1) / np.sqrt(len(dr)))
txt = "Group of 10 picked the night before, week 12-07..12-11 (lots per account, LR8):\n" + D.to_string(index=False)
srt = dr.sort_values(ascending=False)
n = D.trades.sum(); tot = dr.sum()
bd = D.loc[dr.idxmax()]
txt += (f"\n total {tot:+.1f}R / {n} lots, avg {tot / n:+.3f}, w/o best day {(tot - bd.R) / (n - bd.trades):+.3f}, best day {bd.day} share "
        f"{bd.R / tot:.0%}, day t {dt:+.2f}, w/o top 2 days {(tot - srt.iloc[:2].sum()) / (n - D.loc[srt.index[:2]].trades.sum()):+.3f}\n")
def rec(s):
    x = T[T.strategy == s]; g = x.groupby("date").R.agg(["sum", "count", "mean"]); tot = x.R.sum(); nn = len(x)
    b = g["sum"].idxmax(); t2 = g.sort_values("sum", ascending=False).head(2)
    w = x[x.date.isin(DAYS)]
    return dict(setup=s[:60], accts=",".join(sorted(set(x.br.str.replace("mcf-data-", "").str.replace("mcf-data", "primary")))), trades=nn, sessions=len(g),
                total=round(tot, 1), avg=round(tot / nn, 3), wo_best=round((tot - g.loc[b, "sum"]) / max(1, nn - g.loc[b, "count"]), 3),
                best_share=round(g.loc[b, "sum"] / tot, 2) if tot > 0 else None,
                day_t=round(g["mean"].mean() / (g["mean"].std(ddof=1) / np.sqrt(len(g))), 2) if len(g) > 1 else None,
                wo_top2=round((tot - t2["sum"].sum()) / max(1, nn - t2["count"].sum()), 3), week_R=round(w.R.sum(), 1), week_n=len(w))
M = pd.DataFrame([rec(s) for s in PC["groups"]["10"]["members"]])
pd.set_option("display.width", 300)
txt += "\nCurrent members (as of 12-11 night), whole live record:\n" + M.to_string(index=False)
(OUT / "cands_out.txt").write_text(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
