"""WB-QUEUE-1222 live records + C3-WB split for the shortlisted parents (same rules as research/workbench/wb_top25_1216/code/split.py:
journals run_id 1, closed lots, identical signals once, R = pnl_adj / (|entry - stop| x shares); FIT = first ceil(D/2) traded
sessions, CHECK = later sessions). Plus a day-type split from docs/live/spy_daytypes.json (09:50 SPY reference).
Usage: python live.py JOURNAL_DIR DAYTYPES_JSON OUT_JSON SETUP [SETUP ...]. Educational only - not financial advice."""
import json, math, sqlite3, sys
from pathlib import Path
import pandas as pd
J = Path(sys.argv[1]); DT = json.load(open(sys.argv[2]))["days"]; OUT = sys.argv[3]; P = sys.argv[4:]
NAME = {'mcf-data': 'primary', 'mcf-data-testing': 'testing', 'mcf-data-testing2': 'testing2', 'mcf-data-explore1': 'explore1',
        'mcf-data-livelab': 'livelab', 'mcf-data-testingd': 'testingd', 'mcf-data-testinge': 'testinge', 'mcf-data-testingf': 'testingf',
        'mcf-data-gen': 'gen', 'mcf-data-graveyard': 'graveyard'}
out = []
for b, n in NAME.items():
    c = sqlite3.connect(f"file:{J / (b + '.db')}?mode=ro", uri=True)
    df = pd.read_sql("select symbol,strategy,side,date,signal_time,entry_time,exit_time,entry,stop,shares,pnl_adj from trades "
                     "where run_id=1 and exit_time is not null", c)
    out.append(df.assign(account=n))
tx = pd.concat(out, ignore_index=True)
risk = (tx.entry - tx.stop).abs() * tx.shares.abs()
tx["r"] = tx.pnl_adj / risk
tx = tx[(risk > 0) & tx.r.notna()].copy()
tx["date"] = tx.date.str[:10]
tx = tx[tx.date <= "2026-12-21"]   # last complete session (as split.py)
tx = tx.sort_values(["date", "entry_time", "account"], kind="mergesort").drop_duplicates(["strategy", "symbol", "side", "date", "signal_time"])
tx["dtype"] = tx.date.map(lambda d: (DT.get(d) or {}).get("bucket", "unknown"))


def st(t):
    if not len(t):
        return dict(n=0, avg=None, wo=None, wo2=None, worst=None, total=0.0, days=0, best_share=None, t_day=None)
    d = t.groupby("date").r.sum(); m = t.groupby("date").r.mean(); b = d.idxmax(); rest = t[t.date != b]
    top2 = d.sort_values().index[-2:]; rest2 = t[~t.date.isin(top2)]
    tday = float(m.mean() / (m.std(ddof=1) / math.sqrt(len(m)))) if len(m) > 1 and m.std(ddof=1) > 0 else None
    return dict(n=int(len(t)), avg=round(float(t.r.mean()), 4), wo=round(float(rest.r.mean()), 4) if len(rest) else None,
                wo2=round(float(rest2.r.mean()), 4) if len(rest2) else None,
                worst=round(float(d.min()), 2), total=round(float(t.r.sum()), 2), days=int(d.size),
                best_share=round(float(d.max() / t.r.sum()), 2) if t.r.sum() > 0 else None,
                t_day=round(tday, 2) if tday is not None else None)


res = {}
for p in P:
    a = tx[tx.strategy == p]; t = a[a.account != "graveyard"]
    days = sorted(t.date.unique()); D = len(days); k = math.ceil(D / 2)
    fit, chk = days[:k], days[k:]
    dts = {b: st(t[t.dtype == b]) for b in ("up", "flat", "down", "unknown")}
    up, dn = dts["up"], dts["down"]
    res[p] = dict(first=days[0] if days else None, last=days[-1] if days else None, D=D, fit_days=fit, check_days=chk,
                  accounts=sorted(t.account.unique()), live_all=st(a), live_nongy=st(t), live_fit=st(t[t.date.isin(fit)]),
                  live_check=st(t[t.date.isin(chk)]), daytype=dts,
                  down_day_only=bool(up["n"] >= 10 and (up["avg"] or 0) <= -0.10 and (dn["avg"] or 0) > 0),
                  down_heavy=bool(dn["n"] >= 0.6 * max(1, len(t))),
                  proven=bool(len(a) and st(a)["avg"] > 0 and (st(a)["wo"] or -1) > 0),
                  losing100=bool(len(a) >= 100 and st(a)["avg"] < 0))
    print(p[:60], D, res[p]["accounts"], st(a), {b: (v["n"], v["avg"]) for b, v in dts.items()})
json.dump(res, open(OUT, "w"), indent=1)
