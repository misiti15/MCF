import pandas as pd, numpy as np
S="/tmp/claude-0/s/804116598332/scratchpad/"
t=pd.read_pickle(S+"trades.pkl"); t=t[(t.account!="graveyard")&(t.date>="2026-11-20")&t.et.notna()&t.xt.notna()].copy()
t["sig"]=pd.to_datetime(t.signal_time,utc=True,errors="coerce").dt.tz_convert("America/New_York").dt.tz_localize(None)
t=t.sort_values(["account","strategy","date","sig","et"])
res={}
for k in [3,5,8,12]:
    keep=np.ones(len(t),bool); idx=0
    for _,g in t.groupby(["account","strategy","date"],sort=False):
        ex=[]; 
        for i,(e,x) in enumerate(zip(g.et.values,g.xt.values)):
            openn=sum(1 for xx in ex if xx>e)
            if openn>=k: keep[idx+i]=False
            else: ex.append(x)
        idx+=len(g)
    res[k]=keep
for k,keep in res.items():
    t[f"k{k}"]=keep
out=[]
for nm,w in [("11-20..12-04",t),("ex 11-25",t[t.date!="2026-11-25"]),("ARENA 12-02..",t[t.date>="2026-12-02"])]:
    base=w.r.sum()
    for k in res:
        kk=w[w[f"k{k}"]]; drop=w[~w[f"k{k}"]]
        ps=w.groupby("strategy").apply(lambda g: g[g[f"k{k}"]].r.sum()-g.r.sum())
        ch=ps[ps.abs()>1e-9]
        day=w.groupby("date").r.sum(); dayk=kk.groupby("date").r.sum().reindex(day.index,fill_value=0)
        out.append(dict(window=nm,cap=k,base=round(base,1),capped=round(kk.r.sum(),1),delta=round(kk.r.sum()-base,1),lots_cut=len(drop),
          cut_avg=round(drop.r.mean(),3) if len(drop) else None,setups_changed=len(ch),improve=int((ch>0).sum()),R_improve=round(ch[ch>0].sum(),1),
          worse=int((ch<0).sum()),R_worse=round(ch[ch<0].sum(),1),max_worse=round(ch.min(),1) if len(ch) else 0,
          days_better=int((dayk>day+1e-9).sum()),days_worse=int((dayk<day-1e-9).sum()),worst_day_base=round(day.min(),1),worst_day_cap=round(dayk.min(),1)))
O=pd.DataFrame(out); print(O.to_string()); O.to_csv(S+"opencap.csv",index=False)
w=t[t.date!="2026-11-25"]
ps=w.groupby("strategy").apply(lambda g: pd.Series({"n":len(g),"R":g.r.sum(),"d5":g[g.k5].r.sum()-g.r.sum()}))
print(ps[ps.d5.abs()>0.5].sort_values("d5").round(1).to_string())
