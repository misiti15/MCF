import sys, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/witis4")
from mcf.report import c20 as C20
from mcf.report import primary_candidates as PC
S="/tmp/claude-0/s/804116598332/scratchpad/"
t=pd.read_pickle(S+"trades.pkl"); t=t[t.account!="graveyard"]
lots=C20.lots_frame(t); lots["k"]=lots.groupby(["setup","date"]).cumcount()
days=sorted(lots.date.unique()); start="2026-10-27"
rows=[]
for i,d in enumerate(days):
    if d<start: continue
    prior=lots[lots.date<d]; b=PC.per_setup(prior)
    rec=set(lots[(lots.date<d)&(lots.date>=days[max(0,i-5)])].setup); b=b[b.index.isin(rec)]
    p10=prior[prior.k<10]; c=p10.groupby("setup").r.agg(["size","mean"]); c10=(c["mean"]*c["size"]/(c["size"]+20))
    b["c10"]=c10.reindex(b.index)
    e=b[(b.n>=20)&(b.exbest_avg_r>0)]
    today=lots[lots.date==d]
    for nm,mem in [("R0",list(e.sort_values(["c20","n"],ascending=False).index[:10])),("R4 c10",list(e.sort_values(["c10","n"],ascending=False).index[:10])),
                   ("R5 c10 no exbest",list(b[b.n>=20].sort_values(["c10","n"],ascending=False).index[:10]))]:
        x=today[today.setup.isin(mem)]
        rows.append(dict(date=d,rule=nm,trades=len(x),r=x.r.sum(),trades10=int((x.k<10).sum()),r10=x[x.k<10].r.sum()))
R=pd.DataFrame(rows)
def s(g,col,n):
    r=g[col].values; tot=r.sum(); sd=r.std(ddof=1)
    return pd.Series(dict(lots=int(g[n].sum()),total=round(tot,1),avg=round(tot/max(1,g[n].sum()),3),median=round(np.median(r),2),green=round((r>0).mean(),2),worst=round(r.min(),1),t=round(r.mean()/(sd/np.sqrt(len(r))),2)))
for nm,f in [("all",R),("ex 11-25",R[R.date!="2026-11-25"]),("ARENA",R[R.date>="2026-12-02"])]:
    print("==",nm); print(pd.concat({"as traded":f.groupby("rule").apply(s,"r","trades"),"first10/day":f.groupby("rule").apply(s,"r10","trades10")},axis=1).to_string())
