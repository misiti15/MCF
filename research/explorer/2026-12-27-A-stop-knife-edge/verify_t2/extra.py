"""Feed check, S5 vs core, first-refusal classes, OHLC of S5's one tie. Educational only - not financial advice."""
import json,numpy as np,pandas as pd,indep as I
S=I.D+"/../";K=["account","date","setup"];r=pd.read_pickle(S+"vt2_r.pkl");s5=pd.read_pickle(S+"vt2_s5.pkl")
f=I.s[I.s.reason.str.startswith("setup daily loss limit")];ff=f.drop_duplicates(["account","day","strategy","symbol","side"]);print("first refusals",len(ff),pd.Series([I.cand(q,False)[3] for q in ff.itertuples()]).value_counts().to_dict())
for v,d in {"S2+":.1,"S3+":.25,"S4+":.5}.items():
    ew=r[r.version==v].set_index(K).e; nf=wf=dd=0
    for k,g in f.groupby(["account","day","strategy"]):
        n=len(I.PT[k[:2]]);C=np.zeros(n);O=np.zeros(n);p=I.PG[k];C[p.i.values]=p.closed;O[p.i.values]=p.open;V=C+O if k[0]!="gen" and k[1]>"2026-12-02" else C
        h=np.flatnonzero(((V+d<=-2)&I.CHK[k[:2]])|(C+d<=-2));a=h[0] if len(h) else 10**9;b=ew[k];b=10**9 if b<0 else b
        nf+=(g.i<a).sum();wf+=(g.i<b).sum();dd+=a!=b
    print(v,"refusals released without feed",nf,"with feed",wf,"stop days whose latch the feed moves",dd)
c=r[r.version.isin(["R0","S1-","S1+","S2-","S2+","S3-","S3+"])].groupby(K).changed.max();q=s5[(s5.rem+s5["add"])>0];print("S5 changed days in core:",[int(c[t]) for t in map(tuple,q[K].values)])
k=("primary","2026-12-11","CWT14-failbrk-pdl-p10-lowvol-long-WB3");t=I.XG[k];d=t[t.duplicated(["symbol"],keep=False)];print(d[["symbol","entry","entry_time","exit_time","r_lr8"]]); print(r[(r.setup==k[2])&(r.date==k[1])&(r.version=="R0")].e.tolist())
d=pd.read_csv(I.O+"/../t2_sim/days.csv.gz")
for v in ["S2+","S3+","S4+"]:
    z=d[d.version==v].set_index(K);rel=z[["n_added","n_released_masked","n_released_notrade","n_released_repeat"]].sum(axis=1);ew=r[r.version==v].set_index(K).e
    for k,g in f.groupby(["account","day","strategy"]):
        b=ew[k];b=10**9 if b<0 else b;m=int((g.i<b).sum())
        if m!=rel[k]: print(v,k,"sim released",rel[k],"signals before latch",m,z.loc[[k],["n_added","n_released_masked","n_released_repeat","latch_i"]].values.tolist(),g[["id","i","symbol","side"]].head(8).values.tolist())
    print(v,"sim total",rel.sum())
