"""top5_0102 (copy of top5_1226/fetch_live.py; live 10-06..12-31, journals as of the 12-31 close (01-01 holiday); 0102: the Graveyard journal IS read again (task: top 20 on all live records, all accounts, GEN excluded); 1226 header: copy of top5_1219/fetch_live.py; live 10-06..12-24, journals as of the 12-24 close; 1226: the Graveyard and GEN journals are not read (owner task: top 20 from all non-Graveyard accounts, GEN out); journal.db read with git show origin/<branch>:journal.db): live trades for Part A (top-20 conditions) and Part B (top-5 execution).
Journal rows (runs.kind = 'paper', closed) from every account journal.db, fetched by `gh api .../git/trees/<branch>` -> blob
(the copies live in <scratch>/j/<branch>.db and are deleted after the run) (same reader as
mcf.report.footrace.live_trades, but keeping entry/exit time, side, MFE/MAE), R on the LR8 cost basis
(mcf.costs.cost_r_lr8 - every row priced with the live cost model, including rows before its 11-12 effective date),
identical signals across accounts counted once. GEN account rows kept in the file but excluded downstream.
Market data: Alpaca market-data GET only (daily bars of traded symbols 2026-07-01..11-21, SPY 1-minute per live date).
Compass at entry: recorded mcf-data-compass rows only (1128: the 10-13..11-10 scratch backfill is gone); sessions
without a compass row -> 'unconfirmed'.
Usage (from the repo checkout so mcf imports): python fetch_live.py <scratch>. Educational only - not financial advice."""
import io
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

sys.path.insert(0, ".")
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.data.bars import normalize, rth  # noqa: E402
from mcf.data.priors import _bars, _client  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

S = Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True)
OLD = Path(__file__).resolve().parents[4] / "live_compass.parquet"  # scratchpad/live_compass.parquet
OLD = OLD if OLD.exists() else Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/live_compass.parquet")

cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    if acct == "gen":
        continue
    p = S / "j" / f"{br}.db"
    if not p.exists():
        print("no journal", acct); continue
    con = sqlite3.connect(str(p))
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
                    "exit_reason, meta, shares, pnl, pnl_adj, r_multiple, mae_r, mfe_r FROM trades t JOIN runs r ON r.id = t.run_id "
                    "WHERE r.kind = 'paper' AND exit_time IS NOT NULL", con)
    con.close()
    x["acct"] = acct
    parts.append(x)
T = pd.concat(parts, ignore_index=True)
T["date"] = T["date"].astype(str).str[:10]
# 1205: the journals mix UTC (+00:00) and ET (-05:00 / -04:00) offsets; every timestamp is normalised to ET here, and the
# session date is taken from the ET entry time (a mismatch with the stored date is counted and printed).
for c in ("signal_time", "entry_time", "exit_time"):
    T[c] = pd.to_datetime(T[c], utc=True, format="mixed").dt.tz_convert("America/New_York")
_d = T["entry_time"].dt.strftime("%Y-%m-%d")
print("date != ET entry date:", int((_d != T["date"]).sum()))
T["date"] = _d
T["r_journal"] = T["r_multiple"]
T["r_multiple"] = cost_r_lr8(T, cfg).astype(float)
T = T[T.r_multiple.notna()]
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
order = {a: i for i, a in enumerate(BRANCHES)}
T = T.sort_values("acct", key=lambda s: s.map(order)).drop_duplicates("k").drop(columns=["meta"])
T.to_parquet(S / "trades.parquet")
print("trades", len(T), T.date.min(), T.date.max(), T.groupby("acct").size().to_dict())

dc = _client()
syms = sorted(set(T.symbol) | {"SPY", "QQQ"})
D = _bars(dc, syms, datetime(2026, 7, 1), datetime(2027, 1, 2), None, "sip").reset_index()
D.to_parquet(S / "daily.parquet")
print("daily", len(D), D.symbol.nunique())
fr = []
for d in sorted(T.date.unique()):
    a = datetime.combine(pd.Timestamp(d).date(), datetime.min.time()) + timedelta(hours=13)
    raw = _bars(dc, ["SPY"], a, a + timedelta(hours=8), 1, "sip")
    x = rth(normalize(raw.droplevel(0)))
    fr.append(x.reset_index().rename(columns={"index": "ts", "timestamp": "ts"}))
M = pd.concat(fr, ignore_index=True)
M.to_parquet(S / "spy_1m.parquet")
print("spy 1m", len(M), M.ts.min(), M.ts.max())

rows = []
if OLD.exists():  # 1128: the scratch backfill file is gone; recorded mcf-data-compass rows only (from 11-06)
    old = pd.read_parquet(OLD)
    old["source"] = old["backfilled"].map(lambda b: "backfill" if b else "recorded") if "backfilled" in old else "old"
    rows.append(old[["date", "T", "w60", "source"]])
omax = rows[0].date.max() if rows else "0000"
for p in subprocess.check_output(["git", "ls-tree", "--name-only", "origin/mcf-data-compass", "compass/"]).decode().split():
    d = p[8:18]
    if p.endswith(".csv") and d[:4] == "2026" and d > omax:
        r = pd.read_csv(io.BytesIO(subprocess.check_output(["git", "show", f"origin/mcf-data-compass:{p}"])))
        r["date"] = d; r["source"] = "recorded"
        rows.append(r[["date", "T", "w60", "source"]])
C = pd.concat(rows, ignore_index=True)
C.to_parquet(S / "compass.parquet")
print("compass sessions", C.date.nunique(), C.groupby("source").date.nunique().to_dict())
