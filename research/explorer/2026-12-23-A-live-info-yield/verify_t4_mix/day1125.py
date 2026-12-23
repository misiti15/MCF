import pandas as pd
import os; B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t=pd.read_csv(B+"/data/trades.csv.gz");t=t[t.account!="graveyard"]
l=t[t.family=="L3"];d=l[l.date=="2026-11-25"]
print(d.groupby(["account","setup"]).r.agg(["size","sum"]),d.symbol.value_counts().head(6),d.exit_reason.value_counts().head(),(pd.to_datetime(d.exit_time)-pd.to_datetime(d.entry_time)).dt.total_seconds().describe(),d.entry_time.str[11:15].value_counts().head(8))
for f in("L3","RW3","RW5"):
    x=t[(t.family==f)&(t.date!="2026-11-25")];g=x.groupby("date").r.agg(["sum","size","mean"]);o=g.drop(g["sum"].idxmax())
    print(f,"ex 11-25",len(x),len(g),x.r.mean(),o["sum"].sum()/o["size"].sum(),g["sum"].max()/x.r.sum(),g["mean"].mean()/g["mean"].std()*len(g)**.5)
    for s,y in x.groupby("setup"):print("  ",s,len(y),round(y.r.mean(),3),round(y.r.sum(),1))
