import pandas as pd, numpy as np
t=pd.read_pickle("/tmp/claude-0/s/804116598332/scratchpad/trades.pkl")
t=t[t.account!="graveyard"]
t["fam"]=t.strategy.str.split("-").str[0]
t["et"]=pd.to_datetime(t.entry_time.str[:16].str.replace("T"," "),errors="coerce")
t["hm"]=t.et.dt.strftime("%H:%M")
t["bucket"]=pd.cut(t.et.dt.hour*60+t.et.dt.minute,[0,600,630,690,780,870,900,930,960],labels=["<10:00","10:00-10:30","10:30-11:30","11:30-13:00","13:00-14:30","14:30-15:00","15:00-15:30","15:30+"])
for nm,w in [("since 11-20",t[t.date>="2026-11-20"]),("ARENA 12-02..",t[t.date>="2026-12-02"])]:
  print("=== ",nm, len(w), round(w.r.sum(),1))
  print(w.groupby("bucket",observed=True).r.agg(["size","sum","mean"]).round(3))
  print(w.groupby("side").r.agg(["size","sum","mean"]).round(3))
  g=w.groupby("fam").r.agg(["size","sum","mean"]).sort_values("sum"); print(g.head(8).round(2)); print(g.tail(4).round(2))
  print(w.groupby("account").r.agg(["size","sum","mean"]).round(2))
  print(w.exit_reason.value_counts().head(8))
  print(w.groupby("exit_reason").r.agg(["size","sum","mean"]).sort_values("sum").head(6).round(2))
