"""BOARDQ-1130: per-account closed lots (run_id=1, LR8 R after costs, house basis) for 10-23..11-30, every non-Graveyard
account, NOT deduplicated across accounts (account-level stops act on each account's own lots). Entry / exit times in ET.
Usage (cwd = repo checkout): PYTHONPATH=. python research/boardq_1130/lots.py JOURNAL_DIR OUT.parquet
JOURNAL_DIR holds <account>.db copied with `git show origin/<branch>:journal.db`. Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import pandas as pd
from mcf.config import load_config
from mcf.costs import cost_r_lr8
ACCTS = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen"]
src, parts = Path(sys.argv[1]), []
for a in ACCTS:
    con = sqlite3.connect(src / f"{a}.db")
    x = pd.read_sql("SELECT id, strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, "
                    "meta, shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
    con.close(); x["account"] = a; parts.append(x)
t = pd.concat(parts, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t = t[(t.date >= "2026-10-23") & (t.date <= "2026-11-30")].copy()
t["r"] = cost_r_lr8(t, load_config()).astype(float)
t = t[t.r.notna()].copy()
tz = "America/New_York"
t["et"] = pd.to_datetime(t.entry_time.astype(str), utc=True, format="mixed").dt.tz_convert(tz).dt.tz_localize(None)
t["xt"] = pd.to_datetime(t.exit_time.astype(str), utc=True, format="mixed").dt.tz_convert(tz).dt.tz_localize(None)
t["k"] = t.strategy + "|" + t.symbol + "|" + t.date + "|" + t.et.dt.strftime("%H:%M")
t["dup_other_acct"] = t.duplicated("k", keep=False) & (t.groupby("k").account.transform("nunique") > 1)
t[["account", "id", "strategy", "symbol", "side", "date", "et", "xt", "entry", "r", "dup_other_acct"]].to_parquet(sys.argv[2])
print(len(t), "lots;", int(t.dup_other_acct.sum()), "share a signal with another account")
print(t.groupby("account").agg(lots=("r", "size"), R=("r", "sum"), days=("date", "nunique")).round(1))
