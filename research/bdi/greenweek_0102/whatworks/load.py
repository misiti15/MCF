"""GW11 step 1: closed Live lots (run 1, paper), all accounts but the Graveyard, 10-06..12-31, LR8 R; identical
signals across accounts once. Reads journals via `git show` one at a time (read-only).
Usage (from /home/user/MCF): python load.py SCRATCH_DIR OUT.parquet.  Educational only - not financial advice."""
import json, os, sqlite3, subprocess, sys
import pandas as pd
sys.path.insert(0, ".")
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import BRANCHES
D, OUT = sys.argv[1], sys.argv[2]
FIRST, LAST = "2026-10-06", "2026-12-31"
cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    if acct == "graveyard":
        continue
    p = os.path.join(D, "j.db")
    with open(p, "wb") as f:
        subprocess.run(["git", "show", f"origin/{br}:journal.db"], stdout=f, check=True)
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    x = pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, "
                    "meta, shares, pnl, pnl_adj, r_multiple FROM trades t JOIN runs r ON r.id = t.run_id "
                    "WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL", con)
    con.close(); os.remove(p)
    x["acct"] = acct
    parts.append(x); print(acct, len(x), flush=True)
T = pd.concat(parts, ignore_index=True)
T["et"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = T["et"].dt.strftime("%Y-%m-%d")
T = T[(T.date >= FIRST) & (T.date <= LAST)]
T["r"] = cost_r_lr8(T, cfg).astype(float)
T = T[T.r.notna()]
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.et.dt.strftime("%H:%M")
order = {a: i for i, a in enumerate(BRANCHES)}
n0 = len(T)
T = T.sort_values("acct", key=lambda s: s.map(order), kind="mergesort").drop_duplicates("k")
T["tod"] = T.et.dt.strftime("%H:%M")
T[["strategy", "symbol", "side", "date", "tod", "r", "r_multiple", "acct", "exit_reason"]].to_parquet(OUT)
print("lots", len(T), "dupes dropped", n0 - len(T), T.date.min(), T.date.max(), T.date.nunique(), "days",
      T.groupby("acct").size().to_dict(), "setups", T.strategy.nunique(), "R", round(T.r.sum(), 1))
