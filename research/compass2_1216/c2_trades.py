"""COMPASS2: every closed Live trade (run kind 'paper'; what-if / shadow excluded) of the 10 account journals, R after
costs on ONE LR8 basis (mcf.costs.with_cost_r, rule 32). Read-only on the journal copies.
    python c2_trades.py <journal dir with mcf-data*.db> <out parquet>. Educational only - not financial advice."""
import sqlite3
import sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from mcf.costs import with_cost_r  # noqa: E402
sys.path.insert(0, str(HERE.parents[0] / "forward" / "compass_gate"))
import shadow as CG  # noqa: E402  (frozen instrument classes, family_of)

J = Path(sys.argv[1]); OUT = Path(sys.argv[2])
parts = []
for acct, br in CG.BRANCHES.items():
    c = sqlite3.connect(f"file:{J / (br + '.db')}?mode=ro", uri=True)
    t = pd.read_sql("SELECT t.* FROM trades t JOIN runs r ON r.id=t.run_id WHERE r.kind='paper' AND t.exit_time IS NOT NULL", c)
    c.close()
    t["account"] = acct
    parts.append(t)
t = pd.concat(parts, ignore_index=True)
t = with_cost_r(t)
t["R"] = t.r_multiple
et = pd.to_datetime(t.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
t["entry_min"] = et.dt.hour * 60 + et.dt.minute + et.dt.second / 60
t["date"] = t.date.astype(str).str[:10]
t["exposure"] = t.side.apply(lambda s: int(s > 0) * 2 - 1) * t.symbol.map(CG.beta_sign)
t["family"] = t.strategy.map(CG.family_of)
t = t[["date", "account", "strategy", "family", "symbol", "side", "exposure", "entry_min", "R", "r_raw"]]
t.to_parquet(OUT)
print(len(t), t.date.min(), t.date.max(), round(t.R.sum(), 1))
