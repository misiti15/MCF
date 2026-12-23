import sys, re, json
import numpy as np, pandas as pd
T="/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth"
sys.path.insert(0,T); import truth
from scipy.stats import fisher_exact
ss,tr=truth.load(); v=truth.verdicts(); sp=truth.split()
seats=pd.read_csv(T+"/seats.csv")
rng=np.random.default_rng(20261223); B=5000
COPY=re.compile(r"-(FD|WB\d+|RQa-\d+)(-|$)")
def src(s,fam):
    if COPY.search(s): return "COPY"
    if fam=="GEN": return "GEN"
    if re.match(r"(heat_fade|exhaustion|orb20|intraday_momentum|MF[1-5]-|NS[1-5]-)",s): return "LEGACY"
    if re.match(r"(ST[1-8]-|ST7Q|RW[1-7]-|RW3S|RW6G1|L3-|NM-|NM1|LD[1-8]-|NS3V1)",s): return "SWARM"
    if s.startswith("CWT"): return "CWT"
    if re.match(r"(ULT-|ETFDISP|C5-|SR-|IDX|BEG-|LIQ-)",s): return "ADMIT"
    return "OTHER"
v["src"]=[src(s,f) for s,f in zip(v.setup,v.family)]
v["gen"]=(v.src=="GEN").astype(int)
# graveyard return flag
gy=seats[seats.account=="graveyard"].groupby("setup").date.min()
te=seats[seats.account!="graveyard"]
ret=set()
for s,d0 in gy.items():
    if (te[(te.setup==s)].date>d0).any(): ret.add(s)
v["gy_return"]=v.setup.isin(ret).astype(int)
arr=v[v.verdict.isin(["BAD","UNDECIDED","GOOD"])].copy()
arr["nb"]=(arr.verdict!="BAD").astype(int)
arr["era"]=np.where(arr.reps_met_date<"2026-12-02","PRE","ARENA")
arr["short"]=(arr.side=="short").astype(int)
arr["iscopy"]=(arr.src=="COPY").astype(int)
out={}
def wilson(k,n,z=1.96):
    if n==0: return [None,None]
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return [round(c-h,3),round(c+h,3)]
def gboot(df,stat):
    gs=df.group.unique(); idx={g:df.index[df.group==g] for g in gs}; vals=[]
    for _ in range(B):
        pick=rng.choice(gs,len(gs)); d=df.loc[np.concatenate([idx[g] for g in pick])]
        x=stat(d)
        if x is not None and np.isfinite(x): vals.append(x)
    return [round(float(np.percentile(vals,2.5)),4),round(float(np.percentile(vals,97.5)),4)] if vals else [None,None]
def diff(d,col="nb",g="gen"):
    a=d[d[g]==1][col]; b=d[d[g]==0][col]
    if len(a)==0 or len(b)==0: return None
    return a.mean()-b.mean()
def contrast(d,name,col="nb"):
    a=d[d.gen==1]; b=d[d.gen==0]
    r={"gen_nb":int(a[col].sum()),"gen_n":len(a),"non_nb":int(b[col].sum()),"non_n":len(b),
       "gen_share":round(a[col].mean(),3) if len(a) else None,"non_share":round(b[col].mean(),3) if len(b) else None,
       "gen_wilson":wilson(int(a[col].sum()),len(a)),"non_wilson":wilson(int(b[col].sum()),len(b))}
    dd=diff(d,col); r["diff"]=None if dd is None else round(dd,4)
    r["ci"]=gboot(d,lambda x:diff(x,col)) if dd is not None else [None,None]
    if len(a) and len(b): r["fisher_p"]=round(fisher_exact([[a[col].sum(),len(a)-a[col].sum()],[b[col].sum(),len(b)-b[col].sum()]])[1],4)
    out[name]=r; return r
contrast(arr,"P0_primary_pooled")
for e in ["PRE","ARENA"]: contrast(arr[arr.era==e],f"C2_era_{e}")
# stratified MH-style
def strat(d):
    num=0;den=0
    for _,g in d.groupby(["era","short"]):
        a=g[g.gen==1];b=g[g.gen==0]
        if len(a)==0 or len(b)==0: continue
        w=len(a)*len(b)/len(g); num+=w*(a.nb.mean()-b.nb.mean()); den+=w
    return num/den if den else None
out["C3_strat_era_side"]={"diff":round(strat(arr),4),"ci":gboot(arr,strat)}
for s in [0,1]: contrast(arr[arr.short==s],f"C3_side_{'short' if s else 'long'}")
contrast(arr[arr.iscopy==0],"C4_originals_only")
# C1 time-matched verdict at reps date
trm=tr.merge(arr[["setup","reps_met_date"]],on="setup")
rec=truth.record(trm[trm.date<=trm.reps_met_date]); rec["v1"]=truth.verdict_of(rec,min_active=0,min_trades=0)
arr=arr.merge(rec[["setup","v1"]],on="setup",how="left")
arr["nb1"]=(arr.v1!="BAD").astype(int)
contrast(arr,"C1_time_matched","nb1")
for e in ["PRE","ARENA"]: contrast(arr[arr.era==e],f"C1_time_matched_{e}","nb1")
# C5 seat-time terciles
arr["tt"]=pd.qcut(arr.reps_met_seat_sessions.rank(method="first"),3,labels=["fast","mid","slow"])
for t in ["fast","mid","slow"]: contrast(arr[arr.tt==t],f"C5_tercile_{t}")
out["C5_seat_sessions_to_reps_median"]={"gen":float(arr[arr.gen==1].reps_met_seat_sessions.median()),"non":float(arr[arr.gen==0].reps_met_seat_sessions.median())}
# C6 logistic
Xd=arr[["gen","short","iscopy"]].assign(arena=(arr.era=="ARENA").astype(int)).astype(float)
X=np.column_stack([np.ones(len(Xd)),Xd.values]); y=arr.nb.values.astype(float); bta=np.zeros(X.shape[1])
for _ in range(50):
    p=1/(1+np.exp(-X@bta)); W=p*(1-p); H=X.T@(X*W[:,None]); bta+=np.linalg.solve(H,X.T@(y-p))
se=np.sqrt(np.diag(np.linalg.inv(H))); from scipy.stats import norm
out["C6_logit"]={k:{"coef":round(b,3),"se":round(e,3),"p":round(2*norm.sf(abs(b/e)),4)} for k,b,e in zip(["const"]+list(Xd.columns),bta,se)}
# H1 by-setup test part
contrast(arr[arr.part=="test"],"H1_test_part"); contrast(arr[arr.part=="fit"],"H1_fit_part")
# secondary sources table
tab={}
tseats=seats[seats.account!="graveyard"].groupby("setup").size()
v["tseat"]=v.setup.map(tseats).fillna(0)
for s,g in v.groupby("src"):
    a=arr[arr.src==s]
    tab[s]={"setups":len(g),"arrivals":len(a),"not_bad":int(a.nb.sum()),"good":int((a.verdict=="GOOD").sum()),
            "share":round(a.nb.mean(),3) if len(a) else None,"wilson":wilson(int(a.nb.sum()),len(a)),
            "testing_seat_sessions":int(g.tseat.sum()),
            "arrivals_per_100seat":round(100*len(a)/g.tseat.sum(),2),"notbad_per_100seat":round(100*a.nb.sum()/g.tseat.sum(),3)}
out["sources"]=tab
# GEN vs non-GEN efficiency
v["gen"]=(v.src=="GEN").astype(int); v["arr"]=v.verdict.isin(["BAD","UNDECIDED","GOOD"]).astype(int); v["nbx"]=v.verdict.isin(["UNDECIDED","GOOD"]).astype(int)
def eff(d,col):
    a=d[d.gen==1];b=d[d.gen==0]
    return 100*a[col].sum()/a.tseat.sum()-100*b[col].sum()/b.tseat.sum()
out["E1_notbad_per100seat_diff"]={"diff":round(eff(v,"nbx"),3),"ci":gboot(v,lambda d:eff(d,"nbx"))}
out["E1_arrivals_per100seat_diff"]={"diff":round(eff(v,"arr"),3),"ci":gboot(v,lambda d:eff(d,"arr"))}
out["gy_return"]={"setups":int(v.gy_return.sum()),"arrivals":int(arr.gy_return.sum()),"not_bad":int(arr[arr.gy_return==1].nb.sum())}
# K1 continuous per-setup avg R
k=v[v.trades>=30].copy()
for col in ["avg_r","avg_r_wo_best"]:
    d=diff(k,col); out[f"K1_{col}"]={"gen_mean":round(k[k.gen==1][col].mean(),4),"non_mean":round(k[k.gen==0][col].mean(),4),
       "n_gen":int(k.gen.sum()),"n_non":int((1-k.gen).sum()),"diff":round(d,4),"ci":gboot(k,lambda x:diff(x,col))}
kt=k[k.part=="test"]; out["K1_test_part_avg_r"]={"diff":round(diff(kt,"avg_r"),4),"ci":gboot(kt,lambda x:diff(x,"avg_r")),"n_gen":int(kt.gen.sum()),"n_non":int((1-kt.gen).sum())}
kn=k[k.src!="COPY"]; out["K1_originals_avg_r"]={"diff":round(diff(kn,"avg_r"),4),"ci":gboot(kn,lambda x:diff(x,"avg_r"))}
# K2 forward blocks
br=pd.read_csv("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r2/predledger/block_rows.csv")
br=br[br.scored_R==True].copy()
br["gen"]=br.setup.map(dict(zip(v.setup,v.gen))).fillna(br.family.eq("GEN").astype(int))
br["iscopy"]=br.setup.map(lambda s:int(bool(COPY.search(s))))
def cboot(d):
    ids=d.setup.unique(); idx={s:d.index[d.setup==s] for s in ids}; vals=[]
    for _ in range(2000):
        p=rng.choice(ids,len(ids)); x=d.loc[np.concatenate([idx[s] for s in p])]; dd=diff(x,"f_avg")
        if dd is not None: vals.append(dd)
    return [round(float(np.percentile(vals,2.5)),4),round(float(np.percentile(vals,97.5)),4)]
K2={}
for name,d in [("pooled",br),("pre_arena",br[br.era=="pre_arena"]),("arena",br[br.era=="arena"]),("pooled_originals",br[br.iscopy==0])]:
    K2[name]={"n_rows_gen":int(d.gen.sum()),"n_rows_non":int((1-d.gen).sum()),"gen_setups":d[d.gen==1].setup.nunique(),
              "gen_mean":round(d[d.gen==1].f_avg.mean(),4),"non_mean":round(d[d.gen==0].f_avg.mean(),4),"diff":round(diff(d,"f_avg"),4),"ci":cboot(d)}
K2["per_block"]={b:round(diff(g,"f_avg"),4) if diff(g,"f_avg") is not None else None for b,g in br.groupby("block")}
K2["per_block_fbad_share"]={b:{"gen":round(g[g.gen==1].f_bad.mean(),3),"non":round(g[g.gen==0].f_bad.mean(),3)} for b,g in br.groupby("block")}
out["K2_forward"]=K2
json.dump(out,open("results.json","w"),indent=1,default=str)
arr.to_csv("arrivals.csv",index=False)
print(json.dumps(out,indent=1,default=str))
