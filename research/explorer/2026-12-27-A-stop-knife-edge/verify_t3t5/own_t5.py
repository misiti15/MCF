"""A16 verify T5: own rebuild of every 12-04..12-24 move made on a Live-record line, with knife days at their ends, plus every mix.
Written before reading t5_decisions/decide.py. Educational only - not financial advice.
usage: own_t5.py <scratchpad dir> <seat-use trades.csv.gz> <ledger> <footrace.json> <arena_reps.json> <out dir>"""
import sys, json, re, numpy as np, pandas as pd
B,TR,LG,FR,AR,O=sys.argv[1:7]; CORE=["R0","S1-","S1+","S2-","S2+","S3-","S3+"]
t=pd.read_csv(TR); ORD=["primary","testing","testing2","gen","graveyard","livelab","explore1","testingd","testinge","testingf"]
t["o"]=t.account.map({a:i for i,a in enumerate(ORD)}); t=t.sort_values("o",kind="stable")
t["k"]=t.setup+"|"+t.symbol+"|"+t.date+"|"+t.entry_time.str[:16]; full=t; t=t.drop_duplicates("k")
print("dups dropped",len(full)-len(t),"in window",int((full.date>="2026-12-02").sum()-(t.date>="2026-12-02").sum()))
dd=full[(full.date>="2026-12-02")&(full.account!="graveyard")]; print("window non-GY dup keys",int(dd.duplicated("k").sum()))
DAY={s:g.groupby("date").r.agg(["sum","size"]) for s,g in t.groupby("setup")}
RT={"wide":pd.read_pickle(f"{B}/vt2_r.pkl"),"nounk":pd.read_pickle(f"{B}/vt2_r2.pkl")}
def stat(S,N):
    """S,N: rows x dates (chronological). whole-record figures; a date with 0 trades is no session."""
    has=N>0; T=S.sum(1); M=N.sum(1); d=has.sum(1); b=np.where(has,S,-np.inf).argmax(1); i=np.arange(len(S))
    wo=(T-S[i,b])/np.maximum(M-N[i,b],1); mu=np.where(has,S/np.maximum(N,1),np.nan); dt=np.nanmean(mu,1)/(np.nanstd(mu,1,ddof=1)/np.sqrt(d))
    r=np.cumsum(has[:,::-1],1)[:,::-1]; l5=has&(r<=5); l10=has&(r<=10)
    return dict(n=M,days=d,total=T,avg=T/M,wo=wo,t=dt,last5=np.where(l5,S,0).sum(1)/np.where(l5,N,0).sum(1),last10=np.where(l10,S,0).sum(1),shr=T/(M+20))
LINE={"EXIT":lambda q:(q["n"]>=30)&(q["avg"]<=0)&(q["wo"]<=0)&(q["t"]<=-1.5),
      "RETIRE":lambda q:(q["days"]>=20)&(q["n"]>=150)&(q["wo"]<=-.10)&(q["last10"]<=0),
      "FLOOR":lambda q:(q["n"]>=40)&(q["shr"]<=-.10)&(q["wo"]<0)&(q["last5"]<0)}
def options(s,cut,mode="wide",adj=0.,vers=CORE):
    r=RT[mode]; r=r[(r.setup==s)&(r.date<=cut)&r.version.isin(vers)]; o=[]
    for (a,d),g in r.groupby(["account","date"]):
        if not g.changed.max(): continue
        L=full[(full.setup==s)&(full.date==d)&(full.account==a)]; c=g[g.unc==0]
        assert abs(L.r.sum()-g.live_total.iloc[0])<2e-3,(s,d,L.r.sum(),g.live_total.iloc[0])
        o.append((d,(c.total-c.live_total).values.astype(float)+adj*c.added.values,(c.added-c.removed).values.astype(float),list(c.version),len(c)<len(g)))
    return o
def judge(s,cut,rule,mode="wide",adj=0.,vers=CORE,extra=None):
    D=DAY[s]; D=D[D.index<=cut]; S0=D["sum"].values.astype(float); N0=D["size"].values.astype(float); ix={d:i for i,d in enumerate(D.index)}
    o=options(s,cut,mode,adj,vers); rng=np.random.default_rng(7)
    def mk(idx):
        S=np.repeat(S0[None],len(idx),0); N=np.repeat(N0[None],len(idx),0)
        for j,z in enumerate(o): S[:,ix[z[0]]]+=z[1][idx[:,j]]; N[:,ix[z[0]]]+=z[2][idx[:,j]]
        return S,N
    base=stat(S0[None],N0[None]); out=dict(base={k:float(v[0]) for k,v in base.items()},met=bool(LINE[rule](base)[0]),knife=len(o),unc=sum(z[4] for z in o))
    if o:
        lo=np.array([[int(np.argmin(z[1])) for z in o]]); hi=np.array([[int(np.argmax(z[1])) for z in o]])
        for nm,i in (("lo",lo),("hi",hi)):
            q=stat(*mk(i)); out[nm]={k:float(v[0]) for k,v in q.items()}; out["met_"+nm]=bool(LINE[rule](q)[0])
        sz=np.prod([len(z[1]) for z in o],dtype=float)
        idx=np.stack([a.ravel() for a in np.meshgrid(*[np.arange(len(z[1])) for z in o],indexing="ij")],1) if sz<=200000 else np.stack([rng.integers(0,len(z[1]),200000) for z in o],1)
        f=LINE[rule](stat(*mk(idx))); out["mix_other"]=float((f!=out["met"]).mean()); out["listed"]=bool(sz<=200000); out["src"]=[(z[0],dict(zip(z[3],zip(np.round(z[1],2).tolist(),z[2].tolist())))) for z in o]
    return out
if __name__=="__main__":
    L={}
    for l in open(LG): r=json.loads(l); L[r["id"]]=r
    mv=[]
    num=lambda p,s:(lambda m:float(m.group(1)) if m else None)(re.search(p,s))
    def add(i,s,cut,rule):
        s=str(s); mv.append(dict(led=i,cut=cut,rule=rule,setup=s.split(":")[0].strip(),n=num(r"(\d+) tr\b",s),total=num(r"([+-]\d+\.\d)R, avg",s),avg=num(r"avg ([+-][\d.]+)",s),wo=num(r"w/o best day ([+-][\d.]+)",s),t=num(r"day t ([+-][\d.]+)",s),shr=num(r"shrunk ([+-][\d.]+)",s),last5=num(r"last-5 ([+-][\d.]+)",s),last10=num(r"last-10 ([+-][\d.]+)R",s)))
    for i,c in (("2026-12-07-friday-review-1204","2026-12-04"),("2026-12-14-friday-review-1211","2026-12-11"),("2026-12-21-friday-review-1218","2026-12-18")):
        [add(i,m,c,"EXIT") for m in L[i]["moves"]]; [add(i,m,c,"RETIRE") for m in L[i]["retired"]]
    for i,c in (("2026-12-09-rot-b5","2026-12-08"),("2026-12-15-rot-b6","2026-12-14"),("2026-12-21-rot-b7","2026-12-18"),("2026-12-28-rot-b8","2026-12-24")): [add(i,m,c,"FLOOR") for m in L[i]["moves"]]
    res=[]; bad=[]
    for m in mv:
        j=judge(m["setup"],m["cut"],m["rule"]); b=j["base"]
        for k,tol in (("n",0),("total",.06),("avg",.0011),("wo",.0011),("t",.011),("shr",.0011),("last5",.0011),("last10",.06)):
            if m[k] is not None and abs(b[k]-m[k])>tol: bad.append((m["setup"][:30],m["cut"],k,m[k],round(b[k],4)))
        j.update(setup=m["setup"],cut=m["cut"],rule=m["rule"]); jn=judge(m["setup"],m["cut"],m["rule"],"nounk"); ja=judge(m["setup"],m["cut"],m["rule"],adj=-.05)
        j["nounk_cross"]=(not jn.get("met_lo",True)) or (not jn.get("met_hi",True)); j["adj_cross"]=(not ja.get("met_lo",True)) or (not ja.get("met_hi",True)); res.append(j)
    print("moves",len(mv),"setups",len({m["setup"] for m in mv}),"mismatches",bad)
    df=pd.DataFrame(res); df["cross"]=df.apply(lambda r:r.knife>0 and not(r.met_lo and r.met_hi),axis=1); print(df.groupby("rule").agg(n=("setup","size"),knife=("knife",lambda z:int((z>0).sum())),met=("met","sum"),cross=("cross","sum"),nounk=("nounk_cross","sum"),adj=("adj_cross","sum"),unc=("unc",lambda z:int((z>0).sum()))))
    f=lambda d:{k:round(v,4) for k,v in d.items()} if isinstance(d,dict) else d
    for r in res:
        if r["knife"] and (not(r["met_lo"] and r["met_hi"]) or r["mix_other"]>0): print("\nCROSS",r["setup"],r["cut"],r["rule"],"other",r["mix_other"],r["met_lo"],r["met_hi"],"\n base",f(r["base"]),"\n lo",f(r["lo"]),"\n hi",f(r["hi"]),"\n",r["src"])
    # kept / listed
    for c in ("2026-12-04","2026-12-11","2026-12-18","2026-12-24"):
        r=judge("RW7-gapdn-bounce-early-short-FD",c,"EXIT"); print("RW7",c,r["met"],r.get("met_lo"),r.get("met_hi"),r.get("mix_other"),r["base"]["t"],r["lo"]["t"],r["hi"]["t"])
    # status at every cut, reps not applied (superset): which setups' R-line flips
    st={}
    for rule in LINE:
        n=k=met=0; fl=[]
        for s in DAY:
            if s not in set(RT["wide"].setup): continue
            r=judge(s,"2026-12-24",rule); n+=1; k+=r["knife"]>0; met+=r["met"]
            if r["knife"] and (r["mix_other"]>0 or r["met_lo"]!=r["met"] or r["met_hi"]!=r["met"]): fl.append((s[:40],r["met"],r["met_lo"],r["met_hi"],round(r["mix_other"],3)))
        st[rule]=dict(n=n,knife=int(k),met=int(met),flip=fl)
    print("status 12-24, any setup traded in window, no reps gate:",json.dumps(st,indent=0))
    json.dump(dict(moves=[{k:v for k,v in r.items() if k!="src"} for r in res],mismatch=bad,status=st),open(f"{O}/own_t5.json","w"),default=float)
