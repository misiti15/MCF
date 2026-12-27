"""[added] Copies counted once: greedy, setups sharing >=50% of (date,symbol,side) of the smaller one are one group. Educational only - not financial advice."""
import json,os,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__))
P=pd.read_csv(H+"/own_panel.csv");t=pd.read_csv(H+"/../../2026-12-24-A-seat-use/data/trades.csv.gz")
t=t[t.setup.isin(P.setup)];S={s:set(zip(x.date,x.symbol,x.side)) for s,x in t.groupby("setup")}
d=((P.b-P.y)**2-(P.a-P.y)**2).values;n=len(P);r=np.random.default_rng(20261227);o={}
for th in (.5,.8):
    lab=list(range(n))
    def f(i):
        while lab[i]!=i:i=lab[i]
        return i
    for i in range(n):
        for j in range(i):
            A,B=S[P.setup[i]],S[P.setup[j]]
            if len(A&B)>=th*min(len(A),len(B)): lab[f(i)]=f(j)
    c=pd.factorize(np.array([f(i) for i in range(n)]))[0];C=c.max()+1
    s=np.bincount(c,d);m=np.bincount(c);W=r.multinomial(C,np.ones(C)/C,10000)
    a=P.groupby(c)[["a","b","y"]].mean()
    o[str(th)]=dict(groups=int(C),largest=int(m.max()),ci=np.quantile((W@s)/(W@m),[.025,.975]).tolist(),diff_one_vote_per_group=float((s/m).mean()),diff_group_means=float(((a.b-a.y)**2-(a.a-a.y)**2).mean()))
rr=np.random.default_rng(20261227);I=rr.integers(0,n,(5000,n));o["corr_raw_later_ci_setups"]=np.quantile([np.corrcoef(P.a.values[i],P.y.values[i])[0,1] for i in I],[.025,.975]).tolist()
o["abs_err"]=dict(raw=float((P.a-P.y).abs().mean()),rew=float((P.b-P.y).abs().mean()))
w=(P.a-P.y)**2;o["top10_share_of_raw_sq_error"]=float(w.nlargest(10).sum()/w.sum())
u=np.minimum(P.na,P.nb);o["err_vs_min_days_rho"]=float((P.a-P.y).abs().corr(u,method="spearman"))
json.dump(o,open(H+"/copies.json","w"),indent=1);print(json.dumps(o,indent=1))
