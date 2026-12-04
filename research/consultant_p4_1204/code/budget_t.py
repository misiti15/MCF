import sys, pandas as pd, numpy as np
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/witis4")
from mcf.report import c20 as C20
S="/tmp/claude-0/s/804116598332/scratchpad/"
T=pd.read_pickle(S+"trades.pkl"); T=T[T.account!="graveyard"]
lots=C20.lots_frame(T)
t=T[(T.date>="2026-11-20")&T.et.notna()&T.xt.notna()].copy()
t["sig"]=pd.to_datetime(t.signal_time,utc=True,errors="coerce").dt.tz_convert("America/New_York").dt.tz_localize(None)
t=t.sort_values(["account","strategy","date","sig","et"]).reset_index(drop=True)
flag={}
for d in sorted(t.date.unique()):
    b=C20.board(lots[lots.date<d]); flag[d]=set(b.index[(b.pile_days>0)&(b.pile_r<0)])
keep=np.ones(len(t),bool); i0=0; B=4
for (a,s,d),g in t.groupby(["account","strategy","date"],sort=False):
    tgt = s in flag[d]; kept=[]
    for i,(e,x,r) in enumerate(zip(g.et.values,g.xt.values,g.r.values)):
        closed=sum(rr for (ee,xx,rr) in kept if xx<=e); openn=sum(1 for (ee,xx,rr) in kept if xx>e)
        ok = closed>-2 and (not tgt or (closed-openn-1)>=-B)
        if ok: kept.append((e,x,r))
        else: keep[i0+i]=False
    i0+=len(g)
for nm,m in [("11-20..12-04",t.date>=""),("ex 11-25",t.date!="2026-11-25"),("ARENA",t.date>="2026-12-02")]:
    W=t[m]; k=keep[m.values]; day=W.groupby("date").r.sum(); dk=W[k].groupby("date").r.sum().reindex(day.index,fill_value=0)
    ps=(W[k].groupby("strategy").r.sum().reindex(W.strategy.unique(),fill_value=0)-W.groupby("strategy").r.sum()); ch=ps[ps.abs()>1e-9]
    print(nm,"base",round(W.r.sum(),1),"new",round(W[k].r.sum(),1),"delta",round(W[k].r.sum()-W.r.sum(),1),"cut",int((~k).sum()),
      "better",int((ch>0).sum()),round(ch[ch>0].sum(),1),"worse",int((ch<0).sum()),round(ch[ch<0].sum(),1),"maxworse",round(ch.min(),1) if len(ch) else 0,
      "worstday",round(day.min(),1),"->",round(dk.min(),1),"median",round(day.median(),1),"->",round(dk.median(),1))
    if nm=="ARENA": print(ch.sort_values().round(1).to_string())
print({d:len(v) for d,v in flag.items()})
