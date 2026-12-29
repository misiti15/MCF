"""SETUP PULSE step 0: read-only extract from the 10 account journals (copies of journal.db from the mcf-data* branches).
  signals.parquet: every Live signal row (run kind 'paper': submitted = fired, skipped / rejected = blocked) with ET minute
                   and market exposure (side x beta sign of the symbol; inverse / long-vol ETPs flipped, compass_gate classes).
  trades.parquet:  every closed Live trade, R after costs on ONE LR8 basis (mcf.costs.with_cost_r, rule 32).
Shadow and what-if rows are excluded. No near-miss rows exist in the journals (the polls/ logs are bar-fetch telemetry).
    PYTHONPATH=<code worktree> python sp_extract.py <journal dir> <out dir>.  Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "forward" / "compass_gate"))
import shadow as CG  # noqa: E402  (frozen instrument classes)
from mcf.costs import with_cost_r  # noqa: E402

J, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sig, trd = [], []
for acct, br in CG.BRANCHES.items():
    c = sqlite3.connect(f"file:{J / (br + '.db')}?mode=ro", uri=True)
    s = pd.read_sql("SELECT s.day, s.ts, s.symbol, s.strategy, s.side, s.status, s.reason FROM signals s JOIN runs r "
                    "ON r.id=s.run_id WHERE r.kind='paper'", c)
    t = pd.read_sql("SELECT t.* FROM trades t JOIN runs r ON r.id=t.run_id WHERE r.kind='paper' AND t.exit_time IS NOT NULL", c)
    c.close()
    s["account"] = acct; t["account"] = acct
    sig.append(s); trd.append(t)
s = pd.concat(sig, ignore_index=True)
et = pd.to_datetime(s.ts, utc=True, format="mixed").dt.tz_convert("America/New_York")
s["minute"] = et.dt.hour * 60 + et.dt.minute + et.dt.second / 60
s["date"] = s.day.astype(str).str[:10]
s["exposure"] = s.side.apply(lambda x: int(x > 0) * 2 - 1) * s.symbol.map(CG.beta_sign)
s["reason"] = s.reason.astype(str).str.replace(r"[0-9.]+", "#", regex=True).str[:40]
s[["date", "account", "strategy", "symbol", "side", "exposure", "minute", "status", "reason"]].to_parquet(OUT / "signals.parquet")
t = with_cost_r(pd.concat(trd, ignore_index=True))
t["R"] = t.r_multiple
et = pd.to_datetime(t.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
t["entry_min"] = et.dt.hour * 60 + et.dt.minute + et.dt.second / 60
t["date"] = t.date.astype(str).str[:10]
t["exposure"] = t.side.apply(lambda x: int(x > 0) * 2 - 1) * t.symbol.map(CG.beta_sign)
t = t[t.R.notna()]
t[["date", "account", "strategy", "symbol", "side", "exposure", "entry_min", "R"]].to_parquet(OUT / "trades.parquet")
print("signals", len(s), s.date.min(), s.date.max(), "| trades", len(t), t.date.min(), t.date.max())
