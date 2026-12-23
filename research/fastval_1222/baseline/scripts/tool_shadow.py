"""Score Shadow (run 3, mode of_live, fills B) against the baseline, 11-17..12-21, all 10 accounts."""
import sys, os, glob, json, sqlite3
import pandas as pd, numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B); sys.path.insert(0, B + "/_code"); os.chdir(B + "/_code")
from mcf.costs import cost_r
import score_method as SM
J = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim"
names = set(SM.setups_for("all"))
P, CV, SG = [], [], []
for f in [J + "/journal.db"] + sorted(glob.glob(J + "/mcf-data-*.db")):
    acc = "primary" if f.endswith("journal.db") else os.path.basename(f)[9:-3]
    c = sqlite3.connect(f)
    t = pd.read_sql("select * from trades where run_id=3 and date<='2026-12-21' and meta like '%of_live%'", c)
    t = t[t.strategy.isin(names) & t.exit_time.notna()].copy()
    t["r"] = cost_r(t); t["account"] = acc
    P.append(t.rename(columns={"strategy": "setup"}))
    cv = pd.read_sql("select distinct day as date from signals where run_id=3 and status='shadow_session' and day<='2026-12-21'", c)
    cv["account"] = acc; CV.append(cv)
    s = pd.read_sql("select day,ts,symbol,strategy,side,status,reason from signals where run_id=3 and status!='shadow_session' and day<='2026-12-21'", c)
    s = s[s.strategy.isin(names)]; s["account"] = acc; SG.append(s)
P = pd.concat(P, ignore_index=True); CV = pd.concat(CV, ignore_index=True); SG = pd.concat(SG, ignore_index=True)
keep = ["setup", "symbol", "side", "date", "entry_time", "entry", "stop", "exit", "exit_reason", "r", "account"]
P[keep].to_parquet(B + "/tools/shadow_pred.parquet"); CV.to_csv(B + "/tools/shadow_cover.csv", index=False)
SG.to_parquet(B + "/tools/shadow_signals.parquet")
print("shadow lots", len(P), "account-days", len(CV))
res = {}
for which in ["calibration", "holdout", "all"]:
    for scope in ["all", "clean"]:
        m = SM.score(P[keep], cover=CV, which=which, scope=scope, seconds_per_setup_session=None)
        res[f"{which}/{scope}"] = m
        print(which, scope, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items() if k not in ("per_setup", "bars")}, m["bars"])
json.dump(res, open(B + "/tools/shadow_scores.json", "w"), indent=1, default=str)
