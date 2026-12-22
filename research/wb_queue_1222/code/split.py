"""C3-WB rule 3 split per parent (WB-QUEUE-1222: through 2026-12-21): live traded sessions through LAST in every non-Graveyard account it ran in
(journals run_id 1, closed lots, identical signals once = drop duplicates on strategy, symbol, side, date, signal_time;
R = pnl_adj / (|entry - stop| x shares)). FIT = first ceil(D/2) traded sessions, CHECK = sessions after the last FIT
session through 2026-12-16. Writes WBT/split.json and WBT/tx.pkl. Usage: python split.py WBT JOURNAL_DIR.
Educational only - not financial advice."""
import json, math, sqlite3, sys
from pathlib import Path
import pandas as pd
SP = Path(sys.argv[1]); J = Path(sys.argv[2])
NAME = {'mcf-data': 'primary', 'mcf-data-testing': 'testing', 'mcf-data-testing2': 'testing2', 'mcf-data-explore1': 'explore1',
        'mcf-data-livelab': 'livelab', 'mcf-data-testingd': 'testingd', 'mcf-data-testinge': 'testinge', 'mcf-data-testingf': 'testingf',
        'mcf-data-gen': 'gen', 'mcf-data-graveyard': 'graveyard'}
# split sessions: non-Graveyard accounts only (task rule). Parent RECORD for the C3-WB menu (proven / refire / losing
# 100+): every live account incl. the Graveyard (as WB-TOP30-1204's live_all and the round's parents.json live stats).
LAST = "2026-12-21"   # WB-QUEUE-1222: last complete session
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
tx = tx[tx.date <= LAST]
tx = tx.sort_values(["date", "entry_time", "account"], kind="mergesort").drop_duplicates(["strategy", "symbol", "side", "date", "signal_time"])
tx.to_pickle(SP / "tx.pkl")
txall = tx
tx = tx[tx.account != "graveyard"]


def st(t):
    if not len(t):
        return dict(n=0, avg=None, wo=None, worst=None, total=0.0)
    d = t.groupby("date").r.sum(); b = d.idxmax(); rest = t[t.date != b]
    return dict(n=int(len(t)), avg=round(float(t.r.mean()), 4), wo=round(float(rest.r.mean()), 4) if len(rest) else None,
                worst=round(float(d.min()), 2), total=round(float(t.r.sum()), 2), days=int(d.size),
                best_share=round(float(d.max() / t.r.sum()), 2) if t.r.sum() > 0 else None)


P = [r["setup"] for r in json.load(open(SP / "parents.json"))["fresh"]]
res = {}
for p in P:
    t = tx[tx.strategy == p]
    days = sorted(t.date.unique()); D = len(days); k = math.ceil(D / 2)
    fit, chk = days[:k], days[k:]
    la = st(t); lg = st(txall[txall.strategy == p])
    res[p] = dict(first=days[0], fit_last=fit[-1], D=D, fit_days=fit, check_days=chk, accounts=sorted(t.account.unique()),
                  live_all=lg, live_nongy=la, live_fit=st(t[t.date.isin(fit)]), live_check=st(t[t.date.isin(chk)]),
                  proven=bool(lg["avg"] > 0 and (lg["wo"] or -1) > 0),
                  losing100=bool(lg["n"] >= 100 and lg["avg"] < 0))
    print(p[:58], D, fit[-1], res[p]["accounts"], "nonGY", la, "all", lg, "proven", res[p]["proven"], "losing100", res[p]["losing100"])
json.dump(res, open(SP / "split.json", "w"), indent=1)
