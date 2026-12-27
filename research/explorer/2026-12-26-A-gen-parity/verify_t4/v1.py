"""Verifier of T4, own code. Educational only — not financial advice"""
import pandas as pd,numpy as np,json
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"
D="/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/"
a=pd.read_csv(D+"setup_sessions.csv.gz")
g=a[a.setup.str.startswith("GEN-")]
print("inferred/gen",g.groupby(["seated","seat_inferred"]).size(), "inferred seats by date",g[g.seat_inferred==1].date.agg(["min","max"]).tolist())
x=g[(g.seated==1)&(g.seat_inferred==0)].copy();x["sd"]=(x.signals>0)|(x.trades>0);x["act"]=x.trades>0
x["o"]=~x.account.isin(["gen","graveyard"]);x["G"]=x.account=="gen"
rng=np.random.default_rng(77)
def cl(y,by,num,den=None,n=4000):
    y=y if den is None else y[y[den]]
    def tab(z,ids): return z.groupby(by)[num].agg(["sum","size"]).reindex(ids,fill_value=0).to_numpy(float)
    ids=sorted(y[by].unique()); G=y[y.G];O=y[y.o]
    if by=="date":
        A,B=tab(G,ids),tab(O,ids);i=rng.integers(0,len(ids),(n,len(ids)));p,q=A[i].sum(1),B[i].sum(1)
    else:
        A,B=tab(G,sorted(G[by].unique())),tab(O,sorted(O[by].unique()))
        p=A[rng.integers(0,len(A),(n,len(A)))].sum(1);q=B[rng.integers(0,len(B),(n,len(B)))].sum(1)
    d=100*(p[:,0]/p[:,1]-q[:,0]/q[:,1]);return np.percentile(d,[2.5,97.5]).round(2).tolist()
def show(l,y,num,den=None):
    z=y if den is None else y[y[den]];G=z[z.G];O=z[z.o]
    print(l,f"G {G[num].sum()}/{len(G)} O {O[num].sum()}/{len(O)} d={100*(G[num].mean()-O[num].mean()):.2f}",cl(y,"date",num,den),cl(y,"setup",num,den))
m=x[(x.date>="2026-12-02")&(x.G|x.o)&(x.date<="2026-12-24")].copy()
H=pd.concat([pd.read_parquet(f"{S}/t1/hits_{d}.parquet") for d in sorted(m.date.unique())])
e=H[H.emit].groupby(["date","account","setup"]).size();m["td"]=[k in e.index for k in zip(m.date,m.account,m.setup)]
w=m[m.date<="2026-12-22"]
for l,y in (("main",w),("1224",m),("no1202",w[w.date>"2026-12-02"])):
    show(l+" gap",y,"sd");show(l+" tdgap",y,"td");show(l+" cap",y,"sd","td");print(" sd no td",(y.sd&~y.td).sum())
show("active",w,"act");show("conv",w,"act","sd")
hd=["2026-12-09","2026-12-10","2026-12-11","2026-12-14","2026-12-15"]
show("conv nohalt",w[~w.date.isin(hd)],"act","sd");show("conv onlyhalt",w[w.date.isin(hd)],"act","sd");show("active nohalt",w[~w.date.isin(hd)],"act")
# conversion if each halt-only silenced day is set aside
sc=[c for c in w if c.startswith("sig_")]
ho=(w.sig_halted>0)&~w.act&(w[sc].drop(columns="sig_halted").sum(axis=1)==0);show("conv w/o halt-only days",w[~ho],"act","sd")
print("lost",w[w.td&~w.sd][["date","account","setup"]].to_string())
T=pd.concat([pd.read_parquet(f"{S}/t2/traced_{d}.parquet") for d in sorted(w.date.unique())]);T=T[T.emit].merge(w[["date","account","setup","G","o"]],on=["date","account","setup"]);T["lost"]=~T.ok.astype(bool)
show("item11",T,"lost");print(T[T.lost].groupby(["G","cause"]).size());u=T.groupby(["date","account","setup","G"]).lost.all().groupby("G").agg(["sum","size"]);print(u)
print("ADV",[json.dumps(None)])
# wave
hm=x.pivot(index="setup",columns="date",values="account");ds=list(hm.columns)
bef=[d for d in ds if "2026-11-02"<=d<="2026-11-13"];print(len(bef),bef)
base=hm.index[hm["2026-11-13"]=="gen"];st=[s for s in base if hm.loc[s,"2026-11-16"]=="gen"];lv=[s for s in base if s not in st]
print("wave",len(base),len(st),len(lv),pd.Series([hm.loc[s,"2026-11-16"] for s in lv]).value_counts().to_dict())
r=x[x.G&x.date.isin(bef)&x.setup.isin(base)].groupby("setup").sd.mean()
def perm(p,q,n=20000):
    v=np.r_[p,q];k=len(p);ob=p.mean()-q.mean();z=np.array([(lambda t:t[:k].mean()-t[k:].mean())(rng.permutation(v)) for _ in range(n)]);return round(100*p.mean(),2),round(100*q.mean(),2),round(100*ob,2),round((abs(z)>=abs(ob)-1e-12).mean(),4),len(p),len(q)
print("lv vs st",perm(r[lv].values,r[st].values))
led=[json.loads(l) for l in open("/home/user/MCF/research/ledger.jsonl") if l.strip()]
L=[q for q in led if q["id"]=="2026-11-16-rot1-arena-block1"][0]
print(json.dumps(L)[:6000]); sp=set(L["metrics_at_approval"]["spotlight"])
print("spot",perm(r[[s for s in lv if s in sp]].values,r[st].values),"reb",perm(r[[s for s in lv if s not in sp]].values,r[st].values))
still=[s for s in st if hm.loc[s,"2026-12-02"]=="gen"];gone=[s for s in st if s not in still]
print("still/gone",perm(r[still].values,r[gone].values))
print("PATHS stayers from 11-13");dd=[d for d in ds if d>="2026-11-13"]
c={"gen":"g","graveyard":"Y"}
for s in st: print(s[:13],round(r[s],2),"STILL" if s in still else "gone ","".join("." if not isinstance(v,str) else c.get(v,"o") for v in hm.loc[s,dd]))
# same filter in leavers: those in A-H on 12-02 vs not
l2=[s for s in lv if hm.loc[s,"2026-12-02"] not in ("graveyard",) and isinstance(hm.loc[s,"2026-12-02"],str)];l3=[s for s in lv if s not in l2]
print("leavers seated A-H 12-02 vs gone",perm(r[l2].values,r[l3].values))
ws=w.set_index("setup")
def f(ss,q): z=q[q.setup.isin(ss)];return f"{z.sd.sum()}/{len(z)}={100*z.sd.mean():.1f} n{z.setup.nunique()}"
print("window oct in gen",f(base,w[w.G]),"non-oct gen",f(set(w.setup)-set(base),w[w.G]),"leavers in AH",f(lv,w[w.o]),"others AH",f(set(w.setup)-set(base),w[w.o]))
ev=set(x[x.G].setup);print("ever",f(ev,w[w.o]),"never",f(set(w.setup)-ev,w[w.o]),"WB",f([s for s in w.setup.unique() if "-WB" in s],w[w.o]))
print("not in 11-13 gen but older batch in gen:",[s[:13] for s in w[w.G].setup.unique() if s not in base and s[4:8]=="2610"], "batches",pd.Series([s[4:8] for s in w[w.G].setup.unique()]).value_counts().to_dict())
y=w[~(w.G&w.setup.isin(base))];show("gap w/o oct G",y,"sd")
# fair: oct vs oct
y=w[w.setup.isin(base)];show("oct vs oct",y,"sd")
# seats' own-setup equal weight
print("LOO gap range",[round(min(v),2) for v in [[100*(w[w.G&(w.setup!=s)].sd.mean()-w[w.o].sd.mean()) for s in w[w.G].setup.unique()]]],round(max([100*(w[w.G&(w.setup!=s)].sd.mean()-w[w.o].sd.mean()) for s in w[w.G].setup.unique()]),2))
x.to_pickle(S+"/vt4_x.pkl")  # temporary: v2-v4 read it; delete afterwards
