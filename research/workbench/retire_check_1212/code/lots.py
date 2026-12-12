"""RETIRE-CHECK 1212: closed live lots (journal run 1 = live, every account) of the four setups the owner named, LR8 R
after costs (mcf.costs.cost_r_lr8), identical signals across accounts (setup|symbol|date|entry minute) counted once
(first account in branch order, as mcf.report.footrace.live_trades), sessions to 2026-12-11.
Usage: python lots.py LIVE_ROOT JOURNAL_DIR OUT.parquet. Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import pandas as pd
LIVE, J, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(LIVE))
from mcf.config import load_config  # noqa
from mcf.costs import cost_r_lr8  # noqa
IDS = ["ST4-emadn-long-am-t1s05-FD", "orb20_a", "MF4-h40-open-flowsell", "CWT13-vwapstretch-z075-long", "orb20_a-WB3"]
BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "explore1": "mcf-data-explore1",
      "livelab": "mcf-data-livelab", "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge",
      "testingf": "mcf-data-testingf", "gen": "mcf-data-gen", "graveyard": "mcf-data-graveyard"}
q = ("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, shares, pnl,"
     " pnl_adj, r_multiple, mae_r, mfe_r FROM trades WHERE run_id=1 AND exit_time IS NOT NULL AND strategy IN (%s)" % ",".join("?" * len(IDS)))
fr = []
for a, b in BR.items():
    con = sqlite3.connect(J / f"{b}.db"); x = pd.read_sql(q, con, params=IDS); con.close()
    if len(x):
        x["account"] = a; fr.append(x)
t = pd.concat(fr, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t = t[t["date"] <= "2026-12-11"].copy()
t["r"] = cost_r_lr8(t, load_config()).astype(float)
t = t[t["r"].notna()]
et = pd.to_datetime(t["entry_time"].astype(str), utc=True, format="mixed").dt.tz_convert("America/New_York")
t["entry_et"] = et.dt.strftime("%Y-%m-%d %H:%M"); t["tod"] = (et.dt.hour * 100 + et.dt.minute).astype(int)
n0 = len(t)
t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"].astype(str).str[:16]
t = t.drop_duplicates("k").drop(columns=["k"]).reset_index(drop=True)
print("lots", n0, "->", len(t), t.groupby("strategy").size().to_dict())
t.to_parquet(OUT)
