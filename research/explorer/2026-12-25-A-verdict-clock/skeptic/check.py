"""Skeptic A8: re-check of the numbers on which tracks and verifiers disagree. Educational only - not financial advice."""
import sys, os, json; H=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
sys.path[:0]=[H+"/../t2_forecast",H+"/../t3_slow"]
import numpy as np, pandas as pd, forecast as T, importlib.util
sp=importlib.util.spec_from_file_location("t3",H+"/../t3_slow/run.py"); R=importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
out={}; S0=T.SEED; seeds=[S0,1,2,3,4,5,6,7]
# A. T2 bars by seed
past,full=T.load("2026-12-11"),T.load("2026-12-24"); T2=[]
def cov(d): return round(((d.actual>=d.F3k5_q10)&(d.actual<=d.F3k5_q90)).mean(),3)
for sd in seeds:
    T.SEED=sd; d=T.rows(past,full,*T.HOLD,[5]); x=T.rows(past,full,*T.HOLD,[5],drop="2026-12-24"); n=x[~x.setup.str.startswith(tuple(m+"-" if m[:3]=="GEN" else m for m in T.MOVED))]; assert len(n)==89
    T2.append(dict(seed=sd,cov=cov(d),cov_no1224=cov(x),cov_no1224_nomovers=cov(n),ratio=round(d.F3k5_mean.sum()/d.actual.sum(),2),ratio_no=round(x.F3k5_mean.sum()/x.actual.sum(),2),
      brier_gap_F1=round((T.brier(d,"F3k5")-T.brier(d,"F1")).mean(),4),p50plus=int((d.F3k5_p>=.5).sum()),p50plus_crossed=int(d.crossed[d.F3k5_p>=.5].sum()),
      expect=round(d.F3k5_p.sum(),1),crossed=int(d.crossed.sum()),under20=int((d.F3k5_p<.2).sum()),under20_crossed=int(d.crossed[d.F3k5_p<.2].sum()),under20_expected=round(d.F3k5_p[d.F3k5_p<.2].sum(),1)))
out["t2_by_seed"]=T2
# timing: date lean among hold-out: count reaching P50 inside window vs actual, by session
T.SEED=S0
# B. T3 classes and ceilings by seed; pace on all days vs only days since 12-02
p=T.load("2026-12-24"); names=sorted(p[(p.date=="2026-12-24")&(p.testing==1)].setup); o=R.opps("2026-12-24"); acc=[]
for sd in seeds[:5]:
    T.SEED=sd; b=R.classes(p,names,p); slow=list(b.index[b.cls.isin(R.SLOW)]); r=dict(seed=sd,**b.cls.value_counts().to_dict(),slow=len(slow),p50_GEN_261202_05=int(b.p50[[x for x in b.index if x.startswith("GEN-261202-05")][0]]))
    def leave(u,ref=slow): c=R.classes(p,ref,u); return int((~c.cls.isin(R.SLOW)).sum())
    r["all"]=leave(R.lifted(p,o,R.KINDS,slow)); r["account"]=leave(R.lifted(p,o,["account"],slow))
    def rec(u): # keep a setup only if it has days since 12-02
        return u[u.date>=R.START]
    r["recent_nolift"]=leave(rec(p)); r["recent_all"]=leave(rec(R.lifted(p,o,R.KINDS,slow))); r["recent_all_pool"]=leave(rec(R.lifted(p,o,R.KINDS,None)))
    if sd==S0:
        q=o[o.setup.isin(slow)]; r["signals"]=len(q); r["blocked"]=int((q.traded==0).sum()); w=o[o.setup.isin(set(names)-set(slow))]; r["others_blocked_pct"]=round(100*(w.traded==0).mean(),1)
    acc.append(r)
out["t3_by_seed"]=acc
# C. T4 crossers
c=pd.read_csv(H+"/../t4_rules/crossers.csv"); print(c.columns.tolist()); print(c.head(3).to_string())
s=pd.read_csv(H+"/../t1_status/status.csv"); so=s[s["class"]=="SOON"]; out["t1"]=dict(classes=s["class"].value_counts().to_dict(),soon_missing=so.missing_leg.value_counts().to_dict())
out["configs_tried"]=2
json.dump(out,open(H+"/results.json","w"),indent=1); 
for k in ("t2_by_seed","t3_by_seed"): print(pd.DataFrame(out[k]).T.to_string())
print(out["t1"])
