"""DECAY-1222 step 1: closed live lots of every account (incl. Graveyard), run 1, LR8 R, identical signals once.
    python research/decay_1222/load.py <dir with <branch>.db (mcf-data = journal.db)> <out.parquet>
Educational only - not financial advice."""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, ".")
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

D, OUT, LAST = Path(sys.argv[1]), sys.argv[2], "2026-12-21"
cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    p = D / ("journal.db" if br == "mcf-data" else f"{br}.db")
    con = sqlite3.connect(str(p))
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, entry_time, exit_time, entry, stop, exit, shares, pnl, "
                    "pnl_adj, r_multiple FROM trades t JOIN runs r ON r.id = t.run_id "
                    "WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL", con)
    con.close()
    x["acct"] = acct
    parts.append(x)
T = pd.concat(parts, ignore_index=True)
T["entry_time"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = T["entry_time"].dt.strftime("%Y-%m-%d")
T = T[T.date <= LAST]
T["r_journal"] = T["r_multiple"]
T["r"] = cost_r_lr8(T, cfg).astype(float)
T = T[T.r.notna()]
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
order = {a: i for i, a in enumerate(BRANCHES)}
T = T.sort_values("acct", key=lambda s: s.map(order), kind="mergesort").drop_duplicates("k")
T[["strategy", "symbol", "side", "date", "entry_time", "r", "r_journal", "acct"]].to_parquet(OUT)
print("lots", len(T), T.date.min(), T.date.max(), T.groupby("acct").size().to_dict(), "setups", T.strategy.nunique())
