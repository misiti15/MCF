"""GW16 part 1: Live quiet-tape payer screen. cd /home/user/MCF && python <this> <journal dir> <workdir> <outdir>.
Closed Live lots (run 1, kind paper) of the 9 non-Graveyard journals, entry sessions 2026-10-06..12-31, LR8 R.
Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

D, WK, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    if acct == "graveyard":
        continue
    p = D / ("j.db" if br == "mcf-data" else "j-" + br.replace("mcf-data-", "") + ".db")
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, "
                    "shares, pnl, pnl_adj, r_multiple FROM trades t JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' "
                    "AND exit_time IS NOT NULL AND t.date >= '2026-10-01'", con)
    con.close(); x["acct"] = acct; parts.append(x)
T = pd.concat(parts, ignore_index=True)
T["et"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = T["et"].dt.strftime("%Y-%m-%d")
T = T[(T.date >= "2026-10-06") & (T.date <= "2026-12-31")].copy()
T["r"] = cost_r_lr8(T, cfg).astype(float)
T = T.drop(columns=["meta"])
T.to_parquet(WK / "lots.parquet")
print("lots", len(T), "setups", T.strategy.nunique(), "sessions", T.date.nunique(), "R", round(T.r.sum(), 1))
print(T.groupby("acct").r.agg(["size", "sum"]).round(1).to_string())
