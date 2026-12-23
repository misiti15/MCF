"""Dated shortability from live journals (12-18 snapshot), using only setups NOT in the 24 baseline (no leakage)."""
import sqlite3, glob, os, sys, pandas as pd
B = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fastval/baseline"
sys.path.insert(0, B); import score_method as SM
base = set(SM.setups_for("all"))
J = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/jr"
fr = []
for f in glob.glob(J + "/*.db"):
    con = sqlite3.connect(f)
    q = pd.read_sql("select day, symbol, strategy, side, status, reason from signals where run_id=1 and day>='2026-11-10' and side=-1", con)
    fr.append(q)
S = pd.concat(fr); S = S[~S.strategy.isin(base)]
etb = S[S.reason.astype(str).str.startswith("not shortable")][["day", "symbol"]].drop_duplicates()
ok = S[(S.status == "submitted")][["day", "symbol"]].drop_duplicates()
m = etb.merge(ok, how="left", indicator=True); m = m[m._merge == "left_only"][["day", "symbol"]]
m.to_csv(os.path.dirname(os.path.abspath(__file__)) + "/etb_dated.csv", index=False)
print("etb symbol-days", len(etb), "after removing days with a submitted short", len(m), "days", m.day.nunique())
