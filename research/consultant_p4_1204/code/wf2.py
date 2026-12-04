import sys, pickle, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/witis4")
from mcf.report import c20 as C20
S="/tmp/claude-0/s/804116598332/scratchpad/"
t=pd.read_pickle(S+"trades.pkl"); t=t[t.account!="graveyard"]
lots=C20.lots_frame(t); mem=pickle.load(open(S+"wf_mem.pkl","rb"))
R=pd.read_csv(S+"wf_days.csv")
print(R[(R.N==10)].pivot(index="date",columns="rule",values="size").to_string())
# per-setup contributions under R0 N10 and R1
for rule,n in [("R0",10),("R1",10),("R3",5)]:
    rows=[]
    for d in sorted(R.date.unique()):
        for s in mem[(d,rule,n)]:
            x=lots[(lots.date==d)&(lots.setup==s)]
            rows.append(dict(date=d,setup=s,n=len(x),r=x.r.sum()))
    df=pd.DataFrame(rows); g=df.groupby("setup").agg(days_in=("date","size"),lots=("n","sum"),R=("r","sum")).sort_values("R")
    print("====",rule,n, "member-days",len(df),"member-days with 0 lots",(df.n==0).sum()); print(g.round(1).to_string())
