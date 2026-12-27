"""Verifier of T4 part 2, own code. Educational only — not financial advice"""
import pandas as pd,numpy as np,json,sys,itertools
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad";sys.path.insert(0,S)
x=pd.read_pickle(S+"/vt4_x.pkl");rng=np.random.default_rng(5)
hm=x.pivot(index="setup",columns="date",values="account");ds=list(hm.columns)
led=[json.loads(l) for l in open("/home/user/MCF/research/ledger.jsonl") if l.strip()];led={q["id"]:q for q in led}
L=led["2026-11-16-rot1-arena-block1"];t=json.dumps({k:v for k,v in L.items() if k not in("moves","patch")});print(t[:5000])
for i in ("2026-11-19-c3-exit100","2026-11-20-footrace-exit","2026-11-27-gyh-v1-v3"): print("\n",i,json.dumps(led[i])[:1500])
for q in led.values():
    if any(k in json.dumps(q) for k in ("GEN-261020-01","GEN-261029-01-")) and "2026-11-19"<q["id"][:10]<"2026-12-02": print("LED",q["id"],q["title"][:250])
sp=set(L["metrics_at_approval"]["spotlight"]);print("spot n",len(sp))
base=hm.index[hm["2026-11-13"]=="gen"];st=[s for s in base if hm.loc[s,"2026-11-16"]=="gen"];lv=[s for s in base if s not in st]
bef=[d for d in ds if "2026-11-02"<=d<="2026-11-13"];aft=[d for d in ds if "2026-11-16"<=d<="2026-11-30"];print("aft",aft)
print("gen/all daily sd rate");print(x[x.date.between("2026-10-19","2026-11-30")].groupby("date").apply(lambda z:pd.Series(dict(nG=z.G.sum(),G=z[z.G].sd.mean(),nO=z.o.sum(),O=z[z.o].sd.mean(),baseG=z[z.setup.isin(st)].sd.mean(),baseL=z[z.setup.isin(lv)].sd.mean(),minsig=z.signals.sum()))).round(3).to_string())
def perm(p,q,n=10000):
    v=np.r_[p,q];k=len(p);ob=p.mean()-q.mean();z=np.array([(lambda t:t[:k].mean()-t[k:].mean())(rng.permutation(v)) for _ in range(n)]);return [round(100*p.mean(),1),round(100*q.mean(),1),round(100*ob,1),round((abs(z)>=abs(ob)-1e-12).mean(),4),len(p),len(q)]
still=[s for s in st if hm.loc[s,"2026-12-02"]=="gen"];gone=[s for s in st if s not in still]
R=lambda ss,dd,gy=True:x[x.setup.isin(ss)&x.date.isin(dd)&(gy|(x.account!="graveyard"))].groupby("setup").sd.mean()
early=[d for d in ds if d<"2026-11-02"]
print("still/gone Oct dates (placebo)",perm(R(still,early).values,R(gone,early).values)); print("still/gone 11-16..11-18",perm(R(still,aft[:3]).values,R(gone,aft[:3]).values))
print("leavers/stayers Oct dates",perm(R(lv,early).values,R(st,early).values),"all to 11-13",perm(R(lv,early+bef).values,R(st,early+bef).values))
# leavers: to graveyard/off by 12-02 vs not, same process
isgone=lambda s:not isinstance(hm.loc[s,"2026-12-02"],str) or hm.loc[s,"2026-12-02"]=="graveyard"
lg=[s for s in lv if isgone(s)];ls=[s for s in lv if not isgone(s)]
b=R(base,bef);print("A-H movers still vs gone",perm(b[ls].values,b[lg].values))
def firstgy(s,after="2026-11-19"):
    r=hm.loc[s];p=[d for i,d in enumerate(ds[1:],1) if d>=after and (r[d]=="graveyard" or not isinstance(r[d],str)) and isinstance(r[ds[i-1]],str) and r[ds[i-1]]!="graveyard"];return p[0] if p else "guest?"
print("movers' exits",pd.Series([firstgy(s) for s in lg]).value_counts().to_dict())
e19=[s for s in lg if firstgy(s)=="2026-11-19"];print("moved & exited 11-19 rate",len(e19),b[e19].mean() if e19 else None, "stayers exited 11-19",b[[s for s in gone if hm.loc[s,"2026-11-19"]=="graveyard"]].mean())
tr=x[x.setup.isin(base)&(x.date<="2026-11-18")].groupby("setup").trades.sum()
for l,z in(("still",still),("gone",gone),("mv still",ls),("mv gone",lg)): print(l,"median trades to 11-18",tr[z].median(),"sd",round(b[z].mean(),3))
# gen effect in window at equal prior rate
w=x[x.date.between("2026-12-02","2026-12-22")&(x.G|x.o)]
ww=w[w.setup.isin(base)].groupby(["setup","G"]).sd.agg(["mean","size"]).reset_index();ww=ww[ww["size"]>=5];ww["b"]=b[ww.setup].values
ww["b0"]=R(base,early+bef).reindex(ww.setup).values
def reg(z,c):
    X=np.c_[np.ones(len(z)),z.G.astype(float),z[c]];return np.linalg.lstsq(X,z["mean"],rcond=None)[0]*[100,100,1]
for c in("b","b0"):
    bs=[reg(ww.iloc[rng.integers(0,len(ww),len(ww))],c)[1] for _ in range(4000)];print("window ~ G + prior",c,reg(ww,c).round(3),np.percentile(bs,[2.5,97.5]).round(1),len(ww),ww.G.sum())
b2=ww[ww.b<=.5];print("matched on prior<=.5: G",b2[b2.G]["mean"].mean(),b2[b2.G].b.mean(),"O",b2[~b2.G]["mean"].mean(),b2[~b2.G].b.mean(),len(b2))
# composition of the 14 in time
g=w[w.G&w.setup.isin(base)];full=[s for s in g.setup.unique() if (hm.loc[s,[d for d in ds if "2026-11-16"<=d<="2026-12-22"]]=="gen").all()];print("14: really never left to 12-22:",len(full),"sd",g[g.setup.isin(full)].sd.agg(["sum","size"]).tolist(),"rest",g[~g.setup.isin(full)].sd.agg(["sum","size"]).tolist())
# gap w/o just those full; gap by oct subset; post-hoc null: random 14-of-34 removals
y=w[w.G];O=w[w.o].sd.mean();al=y.setup.unique();c=[]
for _ in range(10000):
    k=set(rng.choice(al,14,replace=False));z=y[~y.setup.isin(k)] if False else None;break
m=y.groupby("setup").sd.agg(["sum","size"]);
for _ in range(20000):
    k=rng.permutation(len(m))[14:];q=m.values[k].sum(0);c.append(100*(q[0]/q[1]-O))
print("random removal of 14: P(gap>=-0.21)",np.mean(np.array(c)>=-.22),"mean",np.mean(c))
new=y[~y.setup.isin(base)];print("new gen batches age",new.groupby(new.setup.str[4:8]).sd.agg(["sum","size"]))
# S3
def s3(gy,B,F,mn=5):
    o=[]
    for s in base:
        r=x[(x.setup==s)&(gy|(x.account!="graveyard"))];p=r[r.date.isin(B)];q=r[r.date.isin(F)]
        q=q[q.account=="gen"] if s in st and not gy else (q[q.account!="gen"] if not gy else q)
        if len(p)>=mn and len(q)>=mn:o.append((s in lv,s in sp,p.sd.mean(),q.sd.mean()))
    o=pd.DataFrame(o,columns=["mv","sp","p","q"]);o["c"]=100*(o.q-o.p);M=o[o.mv].c.values;T=o[~o.mv].c.values
    bs=[rng.choice(M,len(M)).mean()-rng.choice(T,len(T)).mean() for _ in range(5000)]
    return dict(n=(len(M),len(T)),mv=(100*o[o.mv][["p","q"]].mean()).round(1).tolist(),st=(100*o[~o.mv][["p","q"]].mean()).round(1).tolist(),d=round(M.mean()-T.mean(),2),ci=np.percentile(bs,[2.5,97.5]).round(1).tolist(),spot=round(o[o.mv&o.sp].c.mean()-T.mean(),2),reb=round(o[o.mv&~o.sp].c.mean()-T.mean(),2))
print("S3",s3(False,bef,aft));print("no1127",s3(False,bef,[d for d in aft if d!="2026-11-27"]));print("GY",s3(True,bef,aft));print("min3",s3(False,bef,aft,3));print("first3 days",s3(False,bef,aft[:3],3));print("to12-22",s3(True,bef,[d for d in ds if "2026-11-16"<=d<="2026-12-22"]))
print("placebo pre split: ",s3(True,bef[:5],bef[5:],3));print("prior incl Oct",s3(False,early+bef,aft))
con=[s for s in base if (hm.loc[s,bef+aft]=="gen").all()];print("const",len(con),R(con,bef).round(2).tolist(),R(con,aft).round(2).tolist())
con2=[s for s in lv if hm.loc[s,aft].isin(["testing","testing2","testingd","testinge","testingf","livelab","explore1","primary"]).all()];print("movers seated A-H all 10",len(con2),R(con2,bef).mean(),R(con2,aft).mean())
# departures
for i in range(1,len(ds)):
    d,p=ds[i],ds[i-1];o=[s for s in hm.index if hm.loc[s,p]=="gen" and hm.loc[s,d]!="gen"]
    if o and d!="2026-11-16":
        pre=ds[max(0,i-10):i];S0=[s for s in hm.index if hm.loc[s,d]=="gen"];q=[]
        for s in o:
            me=x[(x.setup==s)&x.G&x.date.isin(pre)];q.append((me.sd.mean(),x[x.G&x.setup.isin(S0)&x.date.isin(me.date)].sd.mean()))
        q=np.array(q);print(d,{str(k):v for k,v in pd.Series([str(hm.loc[s,d]) for s in o]).value_counts().items()},(100*q.mean(0)).round(1),"back later",sum((hm.loc[s,ds[i:]]=="gen").any() for s in o))
# December movers live
from pop import d as P
m=x[x.date.between("2026-12-02","2026-12-22")];H=pd.concat([pd.read_parquet(f"{S}/t1/hits_{d}.parquet") for d in sorted(m.date.unique())]);e=set(map(tuple,H[H.emit][["date","setup"]].drop_duplicates().values))
for s in [s for s in m.setup.unique() if m[m.setup==s].G.any() and m[m.setup==s].o.any()]:
    z=m[(m.setup==s)&(m.G|m.o)];z=z.assign(td=[(d,s) in e for d in z.date]);f=z[z.o];q=z[z.G];print(s[:13],f.date.min(),"gen live",q.sd.sum(),"td",q.td.sum(),len(q),"after live",f.sd.sum(),"td",f.td.sum(),len(f),"mismatch",(f.sd!=f.td).sum())
