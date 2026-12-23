"""SKEPTIC independent re-implementation (no import of common.py or other agents' scripts). Part A: raw .npy panel. Educational only - not financial advice."""
import os, json, numpy as np, pandas as pd
D=os.environ["B1_PANEL"]; HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+"/../results"
ld=lambda k: np.load(f"{D}/{k}.npy",mmap_mode="r")
days=pd.read_csv(D+"/days.csv",dtype=str).iloc[:,0].to_numpy(str); syms=pd.read_csv(D+"/syms.csv",dtype=str,keep_default_na=False).iloc[:,0].to_numpy(str)
assert not ((days>="2024-11-01")&(days<="2025-02-28")).any()
dt=pd.read_csv(D+"/spy_daytypes.csv",dtype=str).set_index("date").iloc[:,-1].reindex(days).to_numpy(str)
# own day type from 1-min SPY: 09:50 close = last bar before 09:50; close = last bar before 16:00 (13:00 on half days)
s=pd.read_parquet("/home/user/MCF/data/cache_hist/1Min/SPY.parquet",columns=["close"]); s.index=s.index.tz_convert("America/New_York").tz_localize(None)
s=s[(s.index<"2024-11-01")|(s.index>="2025-03-01")]; HALF={"2025-07-03","2025-11-28","2025-12-24","2026-11-27"}; own={}
for d,g in s.groupby(s.index.strftime("%Y-%m-%d")):
    m=g.index.hour*60+g.index.minute; a=g.close[m<590]; z=g.close[m<(780 if d in HALF else 960)]
    v=(z.iloc[-1]/a.iloc[-1]-1)*100; own[d]=(v,"up" if v>.3 else "down" if v<-.3 else "flat",int(m.max()))
o=np.array([own.get(d,(0,"na",0))[1] for d in days]); bad=[(d,a,b,round(own[d][0],3),own[d][2]) for d,a,b in zip(days,dt,o) if a!=b]
print("day-type mismatches (date, file, own, own move, last minute):",bad); print("short sessions:",[(d,own[d][2]) for d in days if own[d][2]<955])
day=np.asarray(ld("day")); tod=np.asarray(ld("a_tod")).astype(np.int32); sd=ld("sd"); sc=ld("sym_codes"); adv=np.asarray(ld("a_adv20"))
spy=np.asarray(ld("a_spy_fo")); atrp=ld("a_atr_d_pct"); ST=dict(t05s1=1,t1s1=1,hold=1,holdtr=1)
def R(g,i,top=True):
    r=np.asarray(ld("a_r_short_"+g)[i],float)
    if top:
        one=np.asarray(atrp[i],float)*.25/100                    # 1R as a fraction of price
        r=r-1.4e-4/one-np.where(r<=-ST[g],3e-4/one,0)
    return r
def st(r,d):
    r=np.asarray(r,float); d=np.asarray(d); k=np.isfinite(r); r,d=r[k],d[k]
    if not len(r): return {}
    g=pd.Series(r).groupby(d).agg(["sum","size"]); mu=r.mean(); se=np.sqrt(((g["sum"]-g["size"]*mu)**2).sum())/len(r); b=g["sum"].idxmax(); w=g.drop(b)
    return dict(n=len(r),days=len(g),avg=mu,t=mu/se if se else np.nan,wo=w["sum"].sum()/max(1,w["size"].sum()),share=g["sum"].max()/r.sum() if r.sum()>0 else np.nan,best=days[b])
f16=lambda x: np.float32(np.float16(x))
def hits(lo,hi,cs,fl=95e6,su=.25):
    m=np.flatnonzero((tod>=lo)&(tod<=hi)&(adv>=fl)&(spy>np.float16(su)))
    for c,op,v in cs:
        x=np.asarray(ld("a_"+c)[m]).astype(np.float32); m=m[{">=":x>=f16(v),"<=":x<=f16(v),"<":x<f16(v),"==":x==f16(v)}[op]]
    q=pd.Series(m).groupby(np.asarray(sd[m])).min(); return np.sort(q.to_numpy())
I={"006":(950,1100,[("or_high_dist_atr",">=",.42),("range_exp",">=",1.6)],150e6,.5),"S1":(950,1100,[("or_high_dist_atr",">=",.5),("range_exp",">=",1.5),("upper_wick",">=",.5)]),
 "S2":(1100,1400,[("ret_since950_atr",">=",.5),("bars_since_hod",">=",3),("ret3","<",0)]),"S3":(1400,1500,[("fromOpen_atr",">=",1),("day_vs_prev_range",">=",1.25),("ret3","<",0)]),
 "S4":(1030,1400,[("bear_div","==",1),("fromOpen_atr",">=",.5),("rvol_day","<=",1)])}
fit=days<="2025-12-31"; up=dt=="up"; key=day.astype(np.int64)*2400+tod
def ctrl(g,i,fl):
    ks=np.unique(key[i]); m=np.flatnonzero((adv>=fl)&np.isin(key,ks)); r=R(g,m); k=np.isfinite(r); s=pd.Series(r[k]).groupby(key[m][k]).mean(); return s.reindex(key[i]).to_numpy()
rows=[]; H={}
for k,a in I.items():
    i=hits(*a); H[k]=i; fl=a[3] if len(a)>3 else 95e6
    print(k,"first-hit time counts",dict(zip(*np.unique(tod[i],return_counts=True))) if k in("006","S1") else "")
    for g in (("holdtr",) if k=="006" else ("t05s1","t1s1","holdtr")):
        r=R(g,i); d=day[i]; c=ctrl(g,i,fl) if k in("006","S1") else np.full(len(i),np.nan)
        for nm,w in dict(all=d>=0,FIT=fit[d],VALID=~fit[d],up=up[d],up_FIT=up[d]&fit[d],up_VALID=up[d]&~fit[d],up_own=o[d]=="up",ex0407=days[d]!="2025-04-07",exboth=~np.isin(days[d],["2025-04-07","2026-04-02"])).items():
            z=st(r[w],d[w]); z["excess"]=np.nanmean((r-c)[w]) if np.isfinite(c).any() else np.nan; rows.append(dict(setup=k,exit=g,cut=nm,**z))
T=pd.DataFrame(rows); T.round(4).to_csv(OUT+"/sk_panel.csv",index=False); pd.set_option("display.width",220,"display.max_rows",300); print(T.round(4).to_string())
np.savez(os.environ["B1_TMP"]+"/sk_hits.npz",**H)
# range_exp availability by bar
for t in (950,1000,1010,1015,1020,1025,1030,1035):
    j=np.flatnonzero(tod==t)[::50]; print(t,"share range_exp finite",np.isfinite(ld("a_range_exp")[j]).mean().round(3),end="; ")
# plateau
P=[]
for a in (.3,.42,.55):
    for b in (1.4,1.6,1.8):
        for c in (.25,.5,.75):
            i=hits(950,1100,[("or_high_dist_atr",">=",a),("range_exp",">=",b)],150e6,c); r=R("holdtr",i); d=day[i]; v=up[d]&~fit[d]; P.append((a,b,c,len(r),np.nanmean(r),np.nanmean(r[v])))
P=np.array(P); print("\nplateau pass",int(((P[:,4]>0)&(P[:,5]>0)).sum()),"overall>0",int((P[:,4]>0).sum()),"upV>0",int((P[:,5]>0).sum()))
# 2b
i=np.flatnonzero(np.isin(tod,[h*100+m for h in range(10,16) for m in(0,30) if h*100+m<=1500])&(spy>np.float16(.25))&(adv>=95e6)); d=day[i]; u=up[d]; F=fit[d]; T_=tod[i]; print("2b rows",len(i),"days",len(np.unique(d)))
ses=[]
for g in ("t1s1","hold"):
    r=R(g,i); ok=np.isfinite(r); cm=pd.Series(r[ok]).groupby(key[i][ok]).mean(); x=r-cm.reindex(key[i]).to_numpy(); raw=R(g,i,False)
    print(g,"base up",st(r[u],d[u]),"all",st(r,d))
    def con(a,b,x,lab):
        for nm,w in(("FIT",u&F),("VALID",u&~F)):
            A=pd.Series(x[a&w]).groupby(d[a&w]).agg(["mean","count"]); B=pd.Series(x[b&w]).groupby(d[b&w]).agg(["mean","count"]); J=A.join(B,rsuffix="b",how="inner"); J=J[(J["count"]>=5)&(J.countb>=5)]; q=J["mean"]-J.meanb
            print(" ",g,lab,nm,"diff %.3f t %.2f days %d"%(q.mean(),q.mean()/q.std()*len(q)**.5,len(q)))
    for c in ("atr_d_pct","ret_since950_atr","or_high_dist_atr"):
        v=np.asarray(ld("a_"+c)[i],float); e=np.nanquantile(v[F],[1/3,2/3]); hi,lo=v>e[1],v<=e[0]; con(hi,lo,x,c)
        if c=="atr_d_pct" and g=="t1s1":
            # exact gross: target exits are +1, stops -1; the cost of a target exit is 1-raw, of a stop -1-raw; time exits: add an estimated cost
            tg=raw>.0; gross=raw.copy(); cost={}
            for nm,k in(("lo",lo),("hi",hi),("mid",~hi&~lo)):
                s_=k&(raw<=-1); cs=(-1-raw[s_]); cost[nm]=cs.mean()
            # classify: stop raw<=-1; target within 0.4 below 1 is ambiguous with time exits, so use upper/lower bound for the time-exit cost
            v1=np.where(raw<=-1,-1.,raw)            # stops made cost free; others keep cost
            print("  mean stop cost by tercile",cost); con(hi,lo,v1,"atr_d_pct, stops cost-free, others with cost")
            est=np.select([lo,hi],[cost["lo"],cost["hi"]],cost["mid"]); con(hi,lo,np.where(raw<=-1,-1.,raw+est),"atr_d_pct, over-corrected (every non-stop gets the full stop cost back)")
    con(T_>=1400,T_<1400,r,"14-15h raw"); con(T_<=1100,T_>1100,r,"10-11h raw")
