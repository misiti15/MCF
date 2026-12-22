"""upshort_1222 step 1 (live data): arena trades from every account journal except the Graveyard (journal.db fetched by
gh api blob into <scratch>/j/<branch>.db, deleted after the run), run kind 'paper' (run_id 1), closed rows, R on the LR8
basis (mcf.costs.cost_r_lr8), identical signals across accounts counted once (strategy|symbol|date|entry minute, the
footrace dedupe). Market data: Alpaca market-data GET only (keys from env, never printed): daily bars of traded symbols
+ SPY/QQQ, and SPY/QQQ 5-minute bars for the live dates.
    python research/bdi/upshort_1222/live_fetch.py <scratch>      (run from the repo checkout)
Educational only - not financial advice."""
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, ".")
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.data.priors import _bars, _client  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

S = Path(sys.argv[1])
LAST = "2026-12-21"   # last closed session (12-22 is in progress: never used)
cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    if acct == "graveyard":
        continue
    p = S / "j" / f"{br}.db"
    con = sqlite3.connect(str(p))
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
                    "exit_reason, shares, pnl, pnl_adj, r_multiple, mae_r, mfe_r FROM trades t JOIN runs r ON r.id = t.run_id "
                    "WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL", con)
    con.close()
    x["acct"] = acct
    parts.append(x)
T = pd.concat(parts, ignore_index=True)
for c in ("signal_time", "entry_time", "exit_time"):
    T[c] = pd.to_datetime(T[c], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = T["entry_time"].dt.strftime("%Y-%m-%d")
T = T[T.date <= LAST]
T["r_journal"] = T["r_multiple"]
T["r_multiple"] = cost_r_lr8(T, cfg).astype(float)
T = T[T.r_multiple.notna()]
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
order = {a: i for i, a in enumerate(BRANCHES)}
T = T.sort_values("acct", key=lambda s: s.map(order)).drop_duplicates("k")
T.to_parquet(S / "trades.parquet")
print("trades", len(T), T.date.min(), T.date.max(), T.groupby("acct").size().to_dict())

dc = _client()
syms = sorted(set(T.symbol) | {"SPY", "QQQ"})
D = _bars(dc, syms, datetime(2026, 8, 1), datetime(2026, 12, 22), None, "sip").reset_index()
D.to_parquet(S / "daily.parquet")
print("daily", len(D), D.symbol.nunique())
M = _bars(dc, ["SPY", "QQQ"], datetime(2026, 10, 1), datetime(2026, 12, 22), 5, "sip").reset_index()
M.to_parquet(S / "idx_5m.parquet")
print("idx 5m", len(M), M.timestamp.min(), M.timestamp.max())
