# owner_1228 copy of gy_review_1226/code/lots.py (cutoff 2026-12-24: last completed session; 12-28 in progress, excluded)
"""Closed live lots (run kind 'paper') of every account journal, LR8 R after costs, ET-normalised, identical signals once
per account. Writes lots.parquet. Educational only - not financial advice."""
import sqlite3, sys, json
from pathlib import Path
import pandas as pd
LIVE = Path(sys.argv[1]); J = Path(sys.argv[2]); OUT = Path(sys.argv[3])
sys.path.insert(0, str(LIVE))
from mcf.config import load_config
from mcf.costs import cost_r_lr8
cfg = load_config()
BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen",
      "graveyard": "mcf-data-graveyard", "livelab": "mcf-data-livelab", "explore1": "mcf-data-explore1",
      "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
fr = []
for a, b in BR.items():
    con = sqlite3.connect(J / f"{b}.db")
    x = pd.read_sql("SELECT t.strategy, t.symbol, t.side, t.date, t.entry_time, t.exit_time, t.entry, t.stop, t.target, t.exit,"
                    " t.exit_reason, t.meta, t.shares, t.pnl, t.pnl_adj, t.r_multiple FROM trades t JOIN runs r ON t.run_id=r.id"
                    " WHERE r.kind='paper' AND t.exit_time IS NOT NULL", con)
    con.close(); x["account"] = a; fr.append(x)
t = pd.concat(fr, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t = t[t["date"] <= "2026-12-24"].reset_index(drop=True)
t["r"] = cost_r_lr8(t, cfg).astype(float)
t = t[t["r"].notna()].copy()
et = pd.to_datetime(t["entry_time"].astype(str), utc=True, format="mixed").dt.tz_convert("America/New_York")
t["entry_et"] = et.dt.strftime("%Y-%m-%d %H:%M")
assert (et.dt.strftime("%Y-%m-%d") == t["date"]).mean() > 0.99
t["k"] = t["account"] + "|" + t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_et"]
n0 = len(t); t = t.drop_duplicates("k").drop(columns=["k"]).reset_index(drop=True)
print("lots", n0, "->", len(t), t.groupby("account").size().to_dict())
t.to_parquet(OUT)
