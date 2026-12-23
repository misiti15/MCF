"""Build the baseline live-trade table from all account journals (run 1 = live paper), LR8 costs. Research only."""
import sqlite3, glob, os, sys
import pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + "/_code"); os.chdir(B + "/_code")
from mcf.costs import with_cost_r, _report_cfg
J = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim"
ACC = {"journal.db": "primary"}
for f in glob.glob(J + "/mcf-data-*.db"):
    ACC[os.path.basename(f)] = os.path.basename(f)[len("mcf-data-"):-3]
LAST = "2026-12-21"
trs, sigs = [], []
for f, acc in ACC.items():
    c = sqlite3.connect(J + "/" + f)
    t = pd.read_sql("select * from trades where run_id=1 and date<=?", c, params=(LAST,))
    t["account"] = acc
    trs.append(t)
    s = pd.read_sql("select * from signals where run_id in (1,3) and day<=?", c, params=(LAST,))
    s["account"] = acc
    sigs.append(s)
T = pd.concat(trs, ignore_index=True)
print("raw live rows", len(T), "cfg", bool(_report_cfg()))
T = with_cost_r(T)
T = T.rename(columns={"r_multiple": "r", "strategy": "setup"})
T["cost_r"] = T["r_raw"] - T["r"]
T = T[T["exit_time"].notna()]
n0 = len(T)
T = T.sort_values(["account"]).drop_duplicates(["setup", "symbol", "entry_time"], keep="first")
print("closed", n0, "after dedupe", len(T))
T.to_parquet(B + "/_all_live.parquet")
S = pd.concat(sigs, ignore_index=True).rename(columns={"strategy": "setup"})
S.to_parquet(B + "/_all_signals.parquet")
print("signals", len(S))
