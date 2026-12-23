import pandas as pd, numpy as np
T="/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth/"
po=pd.read_csv("vpolls.csv.gz"); po=po[po.lm.notna()&(po.stale!=True)]
po["m"]=po.lm.str[:2].astype(int)*60+po.lm.str[3:5].astype(int)
EV={k:set(g.m) for k,g in po.groupby(["account","day"])}
hh=lambda m:(m//60)*100+m%60
def labbars(lo,hi,day):
    if day=="2026-11-27": hi=min(hi,1300)
    return [m for m in range(589,900) if m%5==4 and lo<=hh(m+1)<=hi]
# account-day grid
r=[]
for (a,d),ev in EV.items():
    b=labbars(950,1500,d); r.append((a,d,len(b),sum(x not in ev for x in b)))
ad=pd.DataFrame(r,columns=["a","d","nb","lost"]); ad["s"]=ad.lost/ad.nb
for nm,x in [("design",ad[ad.d<"2026-12-08"]),("hold",ad[ad.d>="2026-12-08"])]:
    print(nm,len(x),round(x.s.mean(),4))
sn=pd.read_csv("vsnaps.csv.gz").drop_duplicates(["account","day","setup"])
SN={(r.account,r.day,r.setup):r for r in sn.itertuples()}
seats=pd.read_csv(T+"seats.csv"); seats=seats[seats.seated==1]
ss=pd.read_csv(T+"setup_sessions.csv")
x=seats.merge(ss[["setup","account","date","trades","signals"]],on=["setup","account","date"],how="left").fillna({"trades":0,"signals":0})
print("seats",len(x)," with poll log",sum((a,d) in EV for a,d in zip(x.account,x.date)))
x=x[[(a,d) in EV for a,d in zip(x.account,x.date)]].copy()
kind=[];nb=[];nl=[];l0949=[]
for q in x.itertuples():
    s=SN.get((q.account,q.date,q.setup))
    if s is None or s.type!="lab": kind.append("other");nb.append(0);nl.append(0);l0949.append(0);continue
    lo=950 if pd.isna(s.lo) else max(950,int(s.lo)); hi=1500 if pd.isna(s.hi) else min(1500,int(s.hi))
    b=labbars(lo,hi,q.date); ev=EV[(q.account,q.date)]
    kind.append("lab");nb.append(len(b));nl.append(sum(m not in ev for m in b));l0949.append(int(589 in b and 589 not in ev))
x["kind"]=kind;x["bars"]=nb;x["lost"]=nl;x["l0949"]=l0949
x.to_csv("vseat.csv.gz",index=False)
lab=x[(x.kind=="lab")&(x.account!="graveyard")]
print(x.kind.value_counts().to_dict())
for nm,y in [("design",lab[lab.date<"2026-12-08"]),("hold",lab[lab.date>="2026-12-08"])]:
    sil=y[y.trades==0]
    print(nm,"n",len(y),"days",y.date.nunique(),"share",round(y.lost.sum()/y.bars.sum(),4),"silent",round(len(sil)/len(y),4),
          "silent_w_lost",round((sil.lost>0).mean(),4),"active",round((y.trades>0).mean(),4),"trades",y.trades.sum())
