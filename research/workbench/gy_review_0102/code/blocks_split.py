"""GY-REVIEW 0102 (copy of 1226, cutoff 12-31): split.json for the engine parents (blocks_live.json = live Graveyard YAML blocks, config as of trunk
2026-12-26): live traded sessions in ALL accounts (run kind paper, identical signals once) to 2026-12-24 (engine disk
extended 12-04..12-24 by a GET-only Alpaca SIP fetch); FIT = first ceil(D/2) sessions (choice
only), CHECK = later sessions. Usage: python blocks_split.py OUTDIR(lots.parquet) WBT. Educational only - not financial advice."""
import json, math, sys
import pandas as pd
G, WBT = sys.argv[1], sys.argv[2]
ROLE = json.load(open(f"{WBT}/roles.json"))
t = pd.read_parquet(f"{G}/lots.parquet").rename(columns={"strategy": "setup"})
t = t.drop_duplicates(["setup", "symbol", "date", "entry_et"])
def st(x):
    if not len(x): return dict(n=0)
    d = x.groupby("date").r.sum(); b = d.idxmax(); rest = x[x.date != b]
    return dict(n=int(len(x)), avg=round(x.r.mean(), 3), wo=round(rest.r.mean(), 3) if len(rest) else None, worst=round(d.min(), 2), total=round(x.r.sum(), 1))
out = {}
for p, role in ROLE.items():
    x = t[(t.setup == p) & (t.date <= "2026-12-31")]
    days = sorted(x.date.unique()); D = len(days); k = math.ceil(D / 2)
    a = st(x)
    out[p] = dict(first=days[0], fit_last=days[k - 1], D=D, fit_days=days[:k], check_days=days[k:], live_all=a,
                  live_fit=st(x[x.date <= days[k - 1]]), live_check=st(x[x.date > days[k - 1]]),
                  proven=bool(a["avg"] > 0 and (a["wo"] or -1) > 0), comeback=True, role=role)
    print(p[:40], role, D, days[0], days[k - 1], a, out[p]["live_check"])
json.dump(out, open(f"{WBT}/split.json", "w"), indent=1)
