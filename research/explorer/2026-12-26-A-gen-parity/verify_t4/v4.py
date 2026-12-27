"""Verifier T4 part 4. Educational only — not financial advice"""
import pandas as pd,numpy as np,sys
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad";sys.path.insert(0,S)
from pop import d as P
P=P[P.gen&(P.date<="2026-12-22")];adv={(a,b,c):float(e.get("min_adv") or 0) for a,b,c,e in zip(P.date,P.account,P.setup,P.b)}
x=pd.read_pickle(S+"/vt4_x.pkl");w=x[x.date.between("2026-12-02","2026-12-22")&(x.G|x.o)].copy();dd=sorted(w.date.unique());K=["date","account","setup"]
T=pd.concat([pd.read_parquet(f"{S}/t2/traced_{d}.parquet") for d in dd]);T=T[T.emit].merge(w[K+["G","o"]],on=K);print(T.columns.tolist())
T["adv"]=[adv[k] for k in zip(T.date,T.account,T.setup)];print("hits by min_adv",T.groupby(["adv","G"]).size().unstack().to_string())
z=w.assign(adv=[adv[k] for k in zip(w.date,w.account,w.setup)]);z=z[z.adv.isin([0,5e8])];print(z.groupby(["adv","G","setup"]).sd.agg(["sum","size"]))
sy="symbol" if "symbol" in T else "sym"
sg=pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz");sg=sg.merge(w[K+["G","o"]],on=K)
a=T.groupby(K+[sy]).G.first().reset_index();b=sg.groupby(K+["symbol"]).G.first().reset_index().rename(columns={"symbol":sy})
m=a.merge(b,on=K+[sy],how="outer",indicator=True,suffixes=("_t","_l"));m["G"]=m.G_t.fillna(m.G_l)
print("setup+name: ",m.groupby("G")._merge.value_counts().unstack())
rng=np.random.default_rng(9)
q=m[m._merge!="right_only"].assign(c=lambda z:z._merge=="both")
for by in("date","setup"):
    v=[]
    t={g:q[q.G==g].groupby(by).c.agg(["sum","size"]) for g in(True,False)}
    for _ in range(4000):
        if by=="date":
            i=rng.choice(dd,len(dd));r=[t[g].reindex(i,fill_value=0).sum() for g in(True,False)]
        else: r=[t[g].iloc[rng.integers(0,len(t[g]),len(t[g]))].sum() for g in(True,False)]
        v.append(100*(r[0]["sum"]/r[0]["size"]-r[1]["sum"]/r[1]["size"]))
    print("name capture G-O",by,np.percentile(v,[2.5,97.5]).round(2))
def ci(y,by):
    y=y[y.sd];v=[]
    for _ in range(3000):
        if by=="date":
            t=y.groupby(["date","G"]).act.agg(["sum","size"]).unstack(fill_value=0).values;s=t[rng.integers(0,len(t),len(t))].sum(0);v.append(s[1]/s[3]-s[0]/s[2])
        else:
            r=[]
            for g in(True,False):
                t=y[y.G==g].groupby("setup").act.agg(["sum","size"]).values;s=t[rng.integers(0,len(t),len(t))].sum(0);r.append(s[0]/s[1])
            v.append(r[0]-r[1])
    return (100*np.percentile(v,[2.5,97.5])).round(1)
for d in (["2026-12-10"],["2026-12-10","2026-12-11"],["2026-12-02"]):
    y=w[~w.date.isin(d)];s=y[y.sd].groupby("G").act.agg(["sum","size"]);print("conv without",d,s.values.tolist(),round(100*(s["sum"]/s["size"]).diff().iloc[-1],2),ci(y,"date"),ci(y,"setup"))
h=sg[sg.G&(sg.bucket=="halted")].groupby("date").ts.agg(["min","size"]);print(h)
# 12 mixed per 100; daily conv
for r in [("2026-11-02","2026-11-13")]:
    y=x[x.date.between(*r)&x.G];print("gen before-window",len(y),y.sig_halted.sum(),(y.sig_halted>0).sum(),((y.sig_halted>0)&(y.sig_halted==y.signals)&~y.act).sum())
print("S2 csv kinds");c=pd.read_csv("../t4_movers/s2_departures.csv",comment="#");print(c[c.date!="2026-11-16"].groupby(["date","to"]).size())
from math import comb
print("exact upper 153/153",1-.025**(1/153))
