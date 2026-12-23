"""Shadow (run 3, any mode) lots of every setup, 11-17..12-17, LR8 via mcf.costs.cost_r (as baseline tool_shadow.py).
Educational only - not financial advice. Research only."""
import sys, os, glob, sqlite3
import pandas as pd
A = os.path.dirname(os.path.abspath(__file__))
F = os.path.abspath(A + "/../..")
B = F + "/baseline"
sys.path.insert(0, B + "/_code"); os.chdir(B + "/_code")
from mcf.costs import cost_r
J = os.path.abspath(F + "/../prim")
P, CV = [], []
for f in [J + "/journal.db"] + sorted(glob.glob(J + "/mcf-data-*.db")):
    acc = "primary" if f.endswith("journal.db") else os.path.basename(f)[9:-3]
    c = sqlite3.connect(f)
    t = pd.read_sql("select * from trades where run_id=3 and date>='2026-11-17' and date<='2026-12-17'", c)
    t = t[t.exit_time.notna()].copy()
    t["r"] = cost_r(t); t["account"] = acc
    t["mode"] = t.meta.fillna("").str.extract(r"mode=([a-z_]+)")[0]
    P.append(t.rename(columns={"strategy": "setup"})[["setup", "symbol", "side", "date", "entry_time", "r", "account", "mode"]])
    cv = pd.read_sql("select distinct day as date from signals where run_id=3 and status='shadow_session' and day>='2026-11-17' and day<='2026-12-17'", c)
    cv["account"] = acc; CV.append(cv)
P = pd.concat(P, ignore_index=True); CV = pd.concat(CV, ignore_index=True)
P = P[~P.setup.str.startswith("BASE1:")]
P.to_parquet(A + "/data/shadow_lots.parquet"); CV.to_csv(A + "/data/shadow_cover.csv", index=False)
print(len(P), P.setup.nunique(), P["mode"].value_counts().to_dict(), len(CV))
