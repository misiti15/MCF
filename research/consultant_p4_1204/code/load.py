import sys, sqlite3, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/witis4")
from mcf.config import load_config
from mcf.costs import cost_r_lr8
J = "/tmp/claude-0/s/804116598332/scratchpad/jr/"
ACC = ["primary","testing","testing2","gen","graveyard","livelab","explore1","testingd","testinge","testingf"]
cfg = load_config(); tr=[]
for a in ACC:
    con = sqlite3.connect(J+a+".db")
    x = pd.read_sql("SELECT t.strategy, t.symbol, t.side, t.date, t.signal_time, t.entry_time, t.exit_time, t.entry, t.stop, t.target, t.exit, t.exit_reason, t.meta, t.shares, t.pnl, t.pnl_adj, t.r_multiple FROM trades t JOIN runs r ON t.run_id=r.id WHERE r.kind='paper' AND t.exit_time IS NOT NULL", con)
    x["account"]=a; tr.append(x); con.close()
t = pd.concat(tr, ignore_index=True)
t["date"]=t["date"].astype(str).str[:10]
t["r"]=cost_r_lr8(t,cfg).astype(float)
t=t[t["r"].notna()]
t["entry_time"]=t["entry_time"].astype(str).str[:16]
t["k"]=t["strategy"]+"|"+t["symbol"]+"|"+t["date"]+"|"+t["entry_time"]
print(len(t)); t=t.drop_duplicates("k").drop(columns="k").reset_index(drop=True)
print(len(t), t.date.min(), t.date.max()); print(t.groupby("account").agg(n=("r","size"),R=("r","sum"),last=("date","max")))
t.to_pickle("/tmp/claude-0/s/804116598332/scratchpad/trades.pkl")
