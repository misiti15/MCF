import pandas as pd, numpy as np
S="/tmp/claude-0/s/804116598332/scratchpad/"
t=pd.read_pickle(S+"trades.pkl"); t=t[(t.account!="graveyard")&(t.date>="2026-11-20")&t.et.notna()&t.xt.notna()].copy()
t["sig"]=pd.to_datetime(t.signal_time,utc=True,errors="coerce").dt.tz_convert("America/New_York").dt.tz_localize(None)
t=t.sort_values(["account","strategy","date","sig","et"]).reset_index(drop=True)
def sim(B):  # B None = closed -2R latch only
    keep=np.ones(len(t),bool); i0=0
    for _,g in t.groupby(["account","strategy","date"],sort=False):
        kept=[]
        for i,(e,x,r) in enumerate(zip(g.et.values,g.xt.values,g.r.values)):
            closed=sum(rr for (ee,xx,rr) in kept if xx<=e); openn=sum(1 for (ee,xx,rr) in kept if xx>e)
            ok = closed>-2 if B is None else (closed-openn-1)>=-B and closed>-2
            if ok: kept.append((e,x,r))
            else: keep[i0+i]=False
        i0+=len(g)
    return keep
cfg={"latch":None,"B2":2,"B4":4,"B6":6}
K={k:sim(v) for k,v in cfg.items()}
out=[]
for nm,w in [("11-20..12-04",t.index),("ex 11-25",t.index[t.date!="2026-11-25"]),("ARENA",t.index[t.date>="2026-12-02"])]:
    W=t.loc[w]; base=W.r.sum(); day=W.groupby("date").r.sum()
    for k in K:
        kk=K[k][w]; ps=W.groupby("strategy").apply(lambda g: g.r[kk[W.index.get_indexer(g.index)]].sum()-g.r.sum())
        ch=ps[ps.abs()>1e-9]; dk=W[kk].groupby("date").r.sum().reindex(day.index,fill_value=0)
        out.append(dict(window=nm,rule=k,base=round(base,1),new=round(W[kk].r.sum(),1),delta=round(W[kk].r.sum()-base,1),lots_cut=int((~kk).sum()),
          changed=len(ch),improve=int((ch>0).sum()),R_imp=round(ch[ch>0].sum(),1),worse=int((ch<0).sum()),R_worse=round(ch[ch<0].sum(),1),max_worse=round(ch.min(),1) if len(ch) else 0,
          worst_day=round(day.min(),1),worst_day_new=round(dk.min(),1),median_day=round(day.median(),1),median_day_new=round(dk.median(),1)))
        if nm=="ARENA" and k=="B4": print(ch.sort_values().round(1).head(8).to_string()); print(ch.sort_values().round(1).tail(6).to_string())
O=pd.DataFrame(out); print(O.to_string()); O.to_csv(S+"budget.csv",index=False)
