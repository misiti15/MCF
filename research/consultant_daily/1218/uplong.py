"""UPLONG-1218 (consultant daily check-in 2026-12-18; research only, no live change). Educational only - not financial advice.
Pre-registered, 1 configuration: live non-Graveyard LONG setups (assignments.json 12-18), closed live lots (run 1, LR8 R after
costs, identical signals once, c20.lots_frame), sessions 11-20..12-18; "up day" = SPY 09:50 -> close > 0 (hindsight label,
known only at the close: this is a description, NOT a usable switch). Eligible: >= 4 up days traded and >= 20 up-day lots.
Pass = up-day avg R > 0 in both halves of the up days (first 5 / last 5 by date), up-day R without its best up day > 0,
day-clustered t >= 1.0. Usage: python uplong.py <lots.pkl> <spy_days.csv> <assignments.json> <out.csv>"""
import sys, json, numpy as np, pandas as pd
lots = pd.read_pickle(sys.argv[1]); sp = pd.read_csv(sys.argv[2]).set_index("date")["from950"]
asg = json.load(open(sys.argv[3]))["setups"]
live = {s for s, v in asg.items() if v.get("accounts") and "graveyard" not in v["accounts"]}
a = lots[(lots.date >= "2026-11-20") & lots.setup.str.contains("long") & lots.setup.isin(live)]
ud = sorted(d for d in a.date.unique() if sp.get(d, 0) > 0); dd = sorted(d for d in a.date.unique() if sp.get(d, 0) <= 0)
h1 = set(ud[:len(ud) // 2]); u = a[a.date.isin(ud)]; rows = []
for s, g in u.groupby("setup"):
    d = g.groupby("date").r.sum(); n = len(g)
    if d.size < 4 or n < 20:
        continue
    t = d.mean() / (d.std() / np.sqrt(len(d))) if d.std() > 0 else np.nan
    dn = a[(a.setup == s) & a.date.isin(dd)].r
    rows.append(dict(setup=s, acct=",".join(asg[s]["accounts"]), n=n, days=d.size, R=d.sum(), avg=g.r.mean(),
                     a1=g[g.date.isin(h1)].r.mean(), a2=g[~g.date.isin(h1)].r.mean(), wob=d.sum() - d.max(), t=t,
                     green=int((d > 0).sum()), dnR=dn.sum(), dnn=len(dn)))
r = pd.DataFrame(rows); r["pass"] = (r.a1 > 0) & (r.a2 > 0) & (r.wob > 0) & (r.t >= 1.0)
r.to_csv(sys.argv[4], index=False); print(len(r), int(r["pass"].sum()))
