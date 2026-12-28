"""owner_1228 split.json (C3-WB rule 3): live traded sessions in ALL accounts (run kind paper, identical signals once) to
2026-12-24; FIT = first ceil(D/2) traded sessions (choice only), CHECK = later sessions. Stored bars end 2026-12-03, so
the Session replay CHECK leg ends there. ST7-...-WB1: its own later half (12-08..12-23) is not on stored bars, so the
replay split of its parent ST7 is used (first 2026-10-12, fit_last 2026-11-18) - pre-registered deviation.
Usage: python split.py lots.parquet WBT. Educational only - not financial advice."""
import json, math, sys
import pandas as pd
G, WBT = sys.argv[1], sys.argv[2]
P = ["CWT05-flush-m075-v3-long", "ST7-rsi50dn-long-pm-t1s1-FD", "ST7-rsi50dn-long-pm-t1s1-FD-WB1"]
t = pd.read_parquet(G).rename(columns={"strategy": "setup"})
t = t.drop_duplicates(["setup", "symbol", "date", "entry_et"])
def st(x):
    if not len(x): return dict(n=0)
    d = x.groupby("date").r.sum(); b = d.idxmax(); rest = x[x.date != b]
    return dict(n=int(len(x)), avg=round(x.r.mean(), 3), wo=round(rest.r.mean(), 3) if len(rest) else None, worst=round(d.min(), 2), total=round(x.r.sum(), 1))
out = {}
for p in P:
    x = t[(t.setup == p) & (t.date <= "2026-12-24")]
    days = sorted(x.date.unique()); D = len(days); k = math.ceil(D / 2)
    a = st(x)
    out[p] = dict(first=days[0], fit_last=days[k - 1], D=D, fit_days=days[:k], check_days=days[k:], live_all=a,
                  live_fit=st(x[x.date <= days[k - 1]]), live_check=st(x[x.date > days[k - 1]]),
                  proven=bool(a["avg"] > 0 and (a["wo"] or -1) > 0), comeback=True, role="owner-1228")
w = out["ST7-rsi50dn-long-pm-t1s1-FD-WB1"]; s7 = out["ST7-rsi50dn-long-pm-t1s1-FD"]
w["own_first"], w["own_fit_last"] = w["first"], w["fit_last"]
w["first"], w["fit_last"] = s7["first"], s7["fit_last"]
w["note"] = "replay split of the parent ST7 (own later half 12-08..12-23 not on stored bars)"
for p in P: print(p, out[p]["D"], out[p]["first"], out[p]["fit_last"], out[p]["live_all"], out[p]["live_check"])
json.dump(out, open(f"{WBT}/split.json", "w"), indent=1)
