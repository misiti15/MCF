"""live trades (run_id 1) of every account through 12-04, LR8 R after costs. Educational only."""
import sqlite3, sys, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/mech1204")
from mcf.costs import with_cost_r
J = "/tmp/claude-0/s/804116598332/scratchpad/n1204/jdb/"
M = {"mcf-data": "primary", "mcf-data-gen": "gen", "mcf-data-testing": "testing", "mcf-data-testing2": "testing2",
     "mcf-data-explore1": "explore1", "mcf-data-livelab": "livelab", "mcf-data-testingd": "testingd",
     "mcf-data-testinge": "testinge", "mcf-data-testingf": "testingf", "mcf-data-graveyard": "graveyard"}
out = []
for b, a in M.items():
    c = sqlite3.connect(J + b + ".db")
    t = pd.read_sql("select * from trades where run_id=1 and exit_time is not null and date>='2026-10-09'", c)
    t["account"] = a; out.append(t)
t = pd.concat(out, ignore_index=True)
t = with_cost_r(t)
t["r"] = t["r_multiple"].astype(float)
t["date"] = t["date"].astype(str).str[:10]
t["setup"] = t["strategy"].astype(str)
n0 = len(t)
t = t.drop_duplicates(["setup", "symbol", "date", "side", "entry_time"])
print(n0, len(t), t.date.max())
t.to_pickle("/tmp/claude-0/s/804116598332/scratchpad/n1204/tx1204.pkl")
