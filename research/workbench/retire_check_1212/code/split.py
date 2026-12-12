"""RETIRE-CHECK 1212 split.json for the engine parents (as gy_review_1212/code/blocks_split.py): live traded sessions in
ALL accounts (run 1, identical signals once) to 2026-12-11; FIT = first ceil(D/2) sessions (copy choice only), CHECK =
later sessions. Usage: python split.py lots.parquet WBT. Educational only - not financial advice."""
import json, math, sys
import pandas as pd
t = pd.read_parquet(sys.argv[1]); W = sys.argv[2]
PAR = {"ST4-emadn-long-am-t1s05-FD": "retire-check", "CWT13-vwapstretch-z075-long": "retire-check"}


def st(x):
    if not len(x):
        return dict(n=0)
    d = x.groupby("date").r.sum(); b = d.idxmax(); rest = x[x.date != b]
    return dict(n=int(len(x)), avg=round(x.r.mean(), 3), wo=round(rest.r.mean(), 3) if len(rest) else None, worst=round(d.min(), 2), total=round(x.r.sum(), 1))


out = {}
for p, role in PAR.items():
    x = t[t.strategy == p]; days = sorted(x.date.unique()); D = len(days); k = math.ceil(D / 2); a = st(x)
    out[p] = dict(first=days[0], fit_last=days[k - 1], D=D, fit_days=days[:k], check_days=days[k:], live_all=a,
                  live_fit=st(x[x.date <= days[k - 1]]), live_check=st(x[x.date > days[k - 1]]),
                  proven=bool(a["avg"] > 0 and (a["wo"] or -1) > 0), comeback=True, role=role)
    print(p, D, days[0], days[k - 1], a, out[p]["live_fit"], out[p]["live_check"])
json.dump(out, open(f"{W}/split.json", "w"), indent=1)
