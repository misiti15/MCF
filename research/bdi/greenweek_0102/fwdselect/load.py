"""GW5 fwdselect step 1: closed live lots, all accounts except Graveyard, run 1, LR8 R, identical signals once.
    cd /home/user/MCF && python <this> <dir with j.db / j-<branch-suffix>.db> <out.parquet>
Educational only - not financial advice."""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, ".")
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

D, OUT = Path(sys.argv[1]), sys.argv[2]
FIRST, LAST = "2026-11-02", "2026-12-31"
cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    if acct == "graveyard":
        continue
    p = D / ("j.db" if br == "mcf-data" else "j-" + br.replace("mcf-data-", "") + ".db")
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    x = pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, "
                    "meta, shares, pnl, pnl_adj, r_multiple FROM trades t JOIN runs r ON r.id = t.run_id "
                    "WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL", con)
    con.close()
    x["acct"] = acct
    parts.append(x)
T = pd.concat(parts, ignore_index=True)
T["et"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = T["et"].dt.strftime("%Y-%m-%d")
T = T[(T.date >= FIRST) & (T.date <= LAST)]
T["r"] = cost_r_lr8(T, cfg).astype(float)
T = T[T.r.notna()]
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.et.dt.strftime("%H:%M")
order = {a: i for i, a in enumerate(BRANCHES)}
T = T.sort_values("acct", key=lambda s: s.map(order), kind="mergesort").drop_duplicates("k")
T["ord"] = T.et.dt.strftime("%H:%M:%S")
T[["strategy", "symbol", "side", "date", "ord", "r", "r_multiple", "acct"]].to_parquet(OUT)
print("lots", len(T), T.date.min(), T.date.max(), T.groupby("acct").size().to_dict(), "setups", T.strategy.nunique(),
      "R", round(T.r.sum(), 1), "journal R", round(T.r_multiple.sum(), 1))
