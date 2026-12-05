"""split.json for the GY-REVIEW 1205 parents: live traded sessions (all accounts, run kind paper, identical signals once)
to 2026-12-03 (last session on the engine's disk); FIT = first ceil(D/2). Educational only."""
import json, math, sys
import pandas as pd
G = sys.argv[1]
t = pd.read_parquet(f"{G}/lots.parquet").rename(columns={"strategy": "setup"})
t = t.drop_duplicates(["setup", "symbol", "date", "entry_et"])
bl = json.load(open(f"{G}/wbt/blocks_live.json"))
role = {"GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long": "promise", "MF1-945-flowsell-vwapup": "promise"}
def st(x):
    if not len(x): return dict(n=0)
    d = x.groupby("date").r.sum(); b = d.idxmax(); rest = x[x.date != b]
    return dict(n=int(len(x)), avg=round(x.r.mean(), 3), wo=round(rest.r.mean(), 3) if len(rest) else None, worst=round(d.min(), 2), total=round(x.r.sum(), 1))
out = {}
for p in bl:
    x = t[(t.setup == p) & (t.date <= "2026-12-03")]
    days = sorted(x.date.unique()); D = len(days); k = math.ceil(D / 2)
    a = st(x)
    out[p] = dict(first=days[0], fit_last=days[k - 1], D=D, fit_days=days[:k], check_days=days[k:], live_all=a,
                  live_fit=st(x[x.date <= days[k - 1]]), live_check=st(x[x.date > days[k - 1]]),
                  proven=bool(a["avg"] > 0 and (a["wo"] or -1) > 0), comeback=True, role=role.get(p, "archive"))
    print(p[:40], D, days[0], days[k - 1], a, out[p]["live_check"])
json.dump(out, open(f"{G}/wbt/split.json", "w"), indent=1)
