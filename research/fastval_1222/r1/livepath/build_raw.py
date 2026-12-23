"""All replay lots (every setup in each account run, not only the 24) with LR8 R, exit_time: input to LP1."""
import sys, os, glob, json
import pandas as pd, numpy as np
B = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fastval/baseline"
OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B); sys.path.insert(0, B + "/_code"); os.chdir(B + "/_code")
import mcf.costs as C
from mcf.costs import _report_cfg, live_model
MODEL = live_model(_report_cfg())
RUN = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rruns/aslive"
rows = []
for d in sorted(glob.glob(RUN + "/*/20*")):
    acc, day = d.split("/")[-2], d.split("/")[-1]
    f = d + "/trades.csv.gz"
    if not os.path.exists(f): continue
    tr = pd.read_csv(f)
    if not len(tr): continue
    key = tr["date"].astype(str).str[:10] + "|" + tr["broker_order_id"].astype(str)
    for oid, g in tr.groupby(key):
        f0 = g.iloc[0]
        e, s = float(f0["entry"]), float(f0["stop"])
        q = float(pd.to_numeric(g["shares"], errors="coerce").abs().sum())
        risk = abs(e - s) * q
        parts = [p for _, row in g.iterrows() for p in C.parts_from_row(row)]
        pnl = float(pd.to_numeric(g["pnl"], errors="coerce").sum())
        tgt = f0.get("target"); tgt = None if pd.isna(tgt) else float(tgt)
        cost = C.lot_costs(int(f0["side"]), e, q, parts, tgt, day, MODEL)["total"]
        rows.append(dict(setup=f0["strategy"], symbol=f0["symbol"], side=int(f0["side"]), entry_time=f0["entry_time"],
                         exit_time=str(g["exit_time"].astype(str).max()), exit_reason=str(f0["exit_reason"]),
                         entry=e, stop=s, exit=float(f0["exit"]), risk_usd=risk,
                         r=(pnl - cost) / risk if risk > 0 else np.nan, account=acc, date=day))
P = pd.DataFrame(rows); P.to_parquet(OUT + "/replay_all_lots.parquet")
print(len(P), P.setup.nunique(), P.groupby("account").size().to_dict())
