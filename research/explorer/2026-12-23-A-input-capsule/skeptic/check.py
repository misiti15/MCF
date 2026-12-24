"""Final skeptic checks: re-score with own matcher, setup-clustered intervals, tier rule, borrow from universe.csv. Educational only - not financial advice."""
import sys, json, itertools
from pathlib import Path
import numpy as np, pandas as pd
S=Path(sys.argv[1]); D=S/"rb/research/explorer/2026-12-23-A-input-capsule"; H=D/"t4_replay/scripts"
sys.path.insert(0,str(H)); import ka_score as K
sys.path.insert(0,"/home/user/MCF"); 
ROOT=S/"eng/roots/cap"; days=["2026-12-02","2026-12-15","2026-12-21","2026-12-22","2026-12-23"]
tasks=[tuple(x) for x in json.load(open(D/"t4_replay/data/tasks_test.json"))]
T,Sl,BD,E,info=K.load_root(ROOT,days)
BU={}
for d in days:
    for f in sorted((ROOT/d/"universe").glob("*.csv")):
        u=pd.read_csv(f,keep_default_na=False)
        for y,a,b in zip(u.symbol,u.shortable,u.easy_to_borrow):
            BU[(d,f.stem,str(y))]=str(a) in("1","1.0","True") and str(b) in("1","1.0","True")
# union per day: accounts may differ; take primary-first any account
BUd={}; dis=set()
for (d,a,y),v in BU.items():
    if (d,y) in BUd and BUd[(d,y)]!=v: dis.add((d,y))
    BUd.setdefault((d,y),v)
def match(p,l):
    n=0; used=[]
    for k,g in l.groupby(["setup","symbol","date"]):
        q=p.get(k); 
        if q is None: continue
        q=list(q); c=sorted((abs((a-b).total_seconds()),i,j) for i,a in enumerate(g.entry_utc) for j,b in enumerate(q)); ui=set();uj=set()
        for t,i,j in c:
            if t<=120 and i not in ui and j not in uj: ui.add(i);uj.add(j)
        used.append((k,len(ui)))
    return used
out={"universe_flag_disagree_between_accounts":len(dis),"arms":{}}; per={}
for tag,bd in (("snapshot",BD),("universe",BUd)):
  for arm in ("K0","K1","K2","LEAK","LEAKSIP","K3a","K3b"):
    r=S/f"eng/runs/test_{arm}"
    P,Se,W,bad=K.load_engine(r,tasks); b={(n,d) for n,a,d in bad}
    keep={(n,a,d) for n,a,d in tasks}-set(map(tuple,bad))
    X=K.stack(P,W,bd,E); L=T[[x in keep for x in zip(T.setup,T.account,T.date)]]
    p={k:list(g.entry_time) for k,g in X.groupby(["setup","symbol","date"])}
    m=pd.DataFrame([(k[0],k[2],n) for k,n in match(p,L)],columns=["setup","date","m"])
    t=pd.concat([L.groupby(["setup","date"]).size().rename("live"),X.groupby(["setup","date"]).size().rename("eng"),m.groupby(["setup","date"]).m.sum()],axis=1).fillna(0)
    per[tag,arm]=t; f=lambda t:dict(live=int(t.live.sum()),eng=int(t.eng.sum()),matched=int(t.m.sum()),match=round(100*t.m.sum()/t.live.sum(),2),extra=round(100*(t.eng.sum()-t.m.sum())/t.live.sum(),2))
    q=t.reset_index(); out["arms"][f"{arm}|{tag}"]={"TEST":f(q),"FRESH":f(q[q.date>="2026-12-21"])}
# clustered contrast by setup family and by day; (match-extra)=(2m-eng)/live
import sys as _s
from ka_root import root
rng=np.random.default_rng(7); out["contrast"]={}
for a,b in (("K2","K0"),("K1","K0"),("K2","K1"),("K3a","K1"),("K3b","K2"),("LEAKSIP","K0")):
    A,B=per["snapshot",a],per["snapshot",b]; j=A.join(B,lsuffix="a",rsuffix="b",how="outer").fillna(0).reset_index()
    j["d"]=(2*j.ma-j.enga)-(2*j.mb-j.engb); j["live"]=j[["livea","liveb"]].max(axis=1); j["fam"]=j.setup.map(root)
    g=j.groupby("fam")[["d","live"]].sum(); v=[]
    for _ in range(4000):
        i=rng.integers(0,len(g),len(g)); v.append(100*g.d.values[i].sum()/g.live.values[i].sum())
    dd=j[j.date>="2026-12-21"].groupby("date")[["d","live"]].sum(); x=(100*dd.d/dd.live).values; h=4.303*x.std(ddof=1)/3**.5
    out["contrast"][f"{a}-{b}"]={"pts":round(100*j.d.sum()/j.live.sum(),2),"family_boot95":[round(z,2) for z in np.percentile(v,[2.5,97.5])],"n_fam":len(g),"fam_better_worse":[int((g.d>0).sum()),int((g.d<0).sum())],"top_fams":g.d.sort_values().iloc[[-1,-2,-3,0,1]].to_dict(),"fresh_daily_mean_t95":[round(x.mean()-h,2),round(x.mean()+h,2)]}
from mcf.research import effective as F
out["tier"]={}
for arm in ("K0","K1","K2","K3a","K3b","LEAK","LEAKSIP"):
    for w in ("TEST","FRESH"):
        z=out["arms"][f"{arm}|snapshot"][w]; out["tier"][f"{arm}|{w}"]=F.tier(z["match"]/100,z["extra"]/100,-0.016,None,5,z["live"])
sz=json.load(open(D/"t1_capsule/results.json")); it=sz["item_dedup_mb"]; out["size_items"]=it; 
json.dump(out,open(D/"skeptic/results.json","w"),indent=1,default=str); print(json.dumps(out,indent=1,default=str))
