"""SKEPTIC: Part 1b verdict re-scored with own masks/stats (only the generator's own draw is imported; no common.py, no p1b code). Educational only - not financial advice."""
import os,sys,time,numpy as np,pandas as pd
from types import SimpleNamespace as NS
sys.path.insert(0,"/home/user/MCF")
from mcf.research.generator.screen import quantile_table,generate
D=os.environ["B1_PANEL"]; ld=lambda k:np.load(f"{D}/{k}.npy",mmap_mode="r"); days=pd.read_csv(D+"/days.csv",dtype=str).iloc[:,0].to_numpy(str)
dt=pd.read_csv(D+"/spy_daytypes.csv",dtype=str).set_index("date").iloc[:,-1].reindex(days).to_numpy(str); up=dt=="up"; fit=days<="2025-12-31"
A={f[2:-4]:ld(f[:-4]) for f in os.listdir(D) if f.startswith("a_")}; shim=NS(a=A,split=np.asarray(ld("split")))
seen=set(pd.read_csv(os.environ["B1_POOL"]).spec_key); S=[]
for z in range(2026122351,2026122357):
    s,_=generate(quantile_table(shim,seed=z),3000,z,seen,set()); seen|={x.key() for x in s}; S+=[x for x in s if x.side=="short"]
CT={"spy_fo","qqq_fo","breadth","breadth_open"}; isup=lambda s:any(c[0] in CT and c[1]==">" for c in s.conds)
print("shorts",len(S)); S=[s for s in S if isup(s)]; print("up-context",len(S)); day,sd,tod=np.asarray(ld("day")),ld("sd"),np.asarray(A["tod"])
W=dict(OPEN=(950,1030),AM=(950,1100),LAM=(1030,1200),MID=(1100,1300),LUNCH=(1130,1400),PM=(1300,1500),LATE=(1400,1500)); SEL=[]; REST=[]; ex="2025-04-07"; res=[]
t0=time.time()
for w,(lo,hi) in W.items():
    m=np.flatnonzero(up[day]&(tod>=lo)&(tod<=hi)); col={}; d=day[m]; q=np.asarray(sd[m]); one=.25*np.asarray(A["atr_d_pct"][m],float)/100; adv=A["adv20"][m]; RR={}
    for s in [s for s in S if s.window==w]:
        k=np.flatnonzero(adv>=s.min_adv)
        for c,op,v in s.conds:
            if c not in col: col[c]=np.asarray(A[c][m]).astype(np.float32)
            x=col[c][k]; v=np.float32(np.float16(v)); k=k[x>v if op==">" else x>=v if op==">=" else x<=v if op=="<=" else x<v if op=="<" else x==v]
        if len(k): k=k[np.r_[True,np.diff(q[k])!=0]]
        g=s.geom
        if g not in RR:
            r=np.asarray(A["r_short_"+g][m],float); st=.5 if g.endswith("s05") else 1.; RR[g]=r-1.4e-4/one-np.where(r<=-st,3e-4/one,0)
        r=RR[g][k]; ok=np.isfinite(r); k,r=k[ok],r[ok]; f=fit[d[k]]
        if f.sum()<30 or (~f).sum()<15: continue
        res.append((r[f].mean(),r[~f].mean())); (SEL if r[f].mean()>0 else REST).append((q[k][~f],d[k][~f],r[~f]))
    print(w,len(res),f"{time.time()-t0:.0f}s",flush=True)
def st(r,d):
    g=pd.DataFrame(dict(r=r,d=d)).groupby("d").r.agg(["sum","size"]); mu=np.mean(r); return dict(n=len(r),days=len(g),avg=round(mu,4),t=round(mu/(np.sqrt(((g["sum"]-g["size"]*mu)**2).sum())/len(r)),2),wo=round((g["sum"].sum()-g["sum"].max())/(len(r)-g["size"][g["sum"].idxmax()]),4))
for nm,G in(("SEL",SEL),("REST",REST)):
    x=pd.DataFrame({"q":np.concatenate([a[0] for a in G]),"d":np.concatenate([a[1] for a in G]),"r":np.concatenate([a[2] for a in G])}); y=x.groupby("q").agg(d=("d","first"),r=("r","mean")); print(nm,"specs",len(G),"dedup",st(y.r.to_numpy(),y.d.to_numpy()),"raw",st(x.r.to_numpy(),x.d.to_numpy()))
e=pd.DataFrame(res); print("eligible",len(e),"spearman",e.corr("spearman").iloc[0,1],"SEL valid>0",(e[1][e[0]>0]>0).sum())
