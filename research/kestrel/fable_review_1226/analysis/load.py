import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import BRANCHES, family_of
D=Path(sys.argv[1]); cfg=load_config(); parts=[]
for acct, br in BRANCHES.items():
    p = D / ("journal.db" if br == "mcf-data" else f"{br}.db")
    con = sqlite3.connect(str(p))
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason, shares, pnl, pnl_adj, r_multiple FROM trades t JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL", con)
    con.close(); x["acct"]=acct; parts.append(x)
T=pd.concat(parts, ignore_index=True)
T["entry_time"]=pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["exit_time"]=pd.to_datetime(T["exit_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"]=T.entry_time.dt.strftime("%Y-%m-%d")
T["r"]=cost_r_lr8(T, cfg).astype(float)
T=T[T.r.notna()&np.isfinite(T.r)]
T["fam"]=T.strategy.map(family_of)
T["k"]=T.strategy+"|"+T.symbol+"|"+T.date+"|"+T.entry_time.dt.strftime("%H:%M")
T["dup"]=T.duplicated("k")
T["hold"]=(T.exit_time-T.entry_time).dt.total_seconds()/60
T["hm"]=T.entry_time.dt.hour*60+T.entry_time.dt.minute
T.drop(columns=["signal_time"]).to_parquet(sys.argv[2])
print(len(T), T.date.min(), T.date.max(), T.groupby("acct").size().to_dict())
print(T[["r","r_multiple"]].describe())
