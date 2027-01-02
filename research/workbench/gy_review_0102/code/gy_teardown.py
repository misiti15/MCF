"""GY-REVIEW 1226 teardown (copy of 1219) on the Graveyard-period record (closed live lots in the Graveyard account, LR8): per setup the
best day vs the losing days (SPY from open at 09:50 and at the close, % ; trades; first entry), the best day's share of
the long/short market that day (mean LR8 R of every other setup's same-side lots in all accounts that date = "tape"),
exit-reason split. Diagnosis only. Usage: python gy_teardown.py LOTS CSV SPY1M M1NEW_SPY OUT.json. Educational only."""
import json, sys
import numpy as np, pandas as pd
t = pd.read_parquet(sys.argv[1]); cls = pd.read_csv(sys.argv[2])
spy = pd.concat([pd.read_parquet(sys.argv[3]).set_index("ts")[["open", "close"]],
                 pd.read_parquet(sys.argv[4])[["open", "close"]]])
spy.index = pd.DatetimeIndex(spy.index).tz_convert("America/New_York"); spy = spy[~spy.index.duplicated()].sort_index()
d = spy.index.strftime("%Y-%m-%d")
op = spy.groupby(d).open.first(); cl = spy.groupby(d).close.last()
at950 = spy[spy.index.strftime("%H:%M") == "09:49"].groupby(d[spy.index.strftime("%H:%M") == "09:49"]).close.last()
S950 = ((at950 / op - 1) * 100).round(2); SCL = ((cl / op - 1) * 100).round(2)
out = {}
for _, row in cls[cls.cls.isin(["Promise", "Archive candidate"])].iterrows():
    s = row.setup
    g = t[(t.strategy == s) & (t.account == "graveyard")].copy()
    if not len(g):
        continue
    side = int(g.side.iloc[0])
    day = g.groupby("date").agg(n=("r", "size"), R=("r", "sum"), first=("entry_et", "min"))
    day["first"] = day["first"].str[11:]
    day["spy950"] = day.index.map(S950); day["spyclose"] = day.index.map(SCL)
    oth = t[(t.strategy != s) & (t.side == side)]
    day["tape"] = day.index.map(oth.groupby("date").r.mean()).astype(float).round(3)
    day = day.round(2)
    b = day.R.idxmax(); los = day[day.R < 0]
    out[s] = dict(cls=row.cls, side="long" if side == 1 else "short", days=day.reset_index().to_dict("records"), best=b,
                  best_vs_losing={c: [None if pd.isna(day.loc[b, c]) else float(day.loc[b, c]),
                                      None if not len(los) else round(float(los[c].mean()), 3)]
                                  for c in ("n", "R", "spy950", "spyclose", "tape")},
                  losing_days=int(len(los)), n_days=int(len(day)),
                  exits={k: [int(v["size"]), round(float(v["sum"]), 1)] for k, v in g.groupby("exit_reason").r.agg(["size", "sum"]).iterrows()})
    print(f"{s[:46]:46} {row.cls[:7]} best {b} {day.loc[b,'R']:+.1f}R n{day.loc[b,'n']} spy950 {day.loc[b,'spy950']} close {day.loc[b,'spyclose']} tape {day.loc[b,'tape']} | losing {len(los)}/{len(day)} spy950 {los.spy950.mean():.2f} close {los.spyclose.mean():.2f} tape {los.tape.mean():.3f}")
json.dump(out, open(sys.argv[5], "w"), indent=1, default=str)
