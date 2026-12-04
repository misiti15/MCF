import sys, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/witis4")
from mcf.report import c20 as C20
from mcf.report import primary_candidates as PC
S="/tmp/claude-0/s/804116598332/scratchpad/"
t=pd.read_pickle(S+"trades.pkl"); t=t[t.account!="graveyard"]
lots=C20.lots_frame(t); lots["week"]=PC._week(lots.date)
rows=[]
for wk in sorted(lots.week.unique())[2:]:
    prior=lots[lots.date<wk]; b=PC.per_setup(prior); b=b[b.n>=20]
    dd=prior.groupby(["setup","date"]).r.sum()
    dt=dd.groupby("setup").agg(lambda s: s.mean()/(s.std(ddof=1)/np.sqrt(len(s))) if len(s)>2 and s.std()>0 else np.nan)
    top2=dd.groupby("setup").apply(lambda s: s.sum()-s.nlargest(2).sum())
    last10=prior[prior.date>=sorted(prior.date.unique())[-min(10,prior.date.nunique())]].groupby("setup").r.mean()
    nxt=lots[lots.week==wk].groupby("setup").r.agg(["size","sum","mean"])
    for s,r in b.iterrows():
        if s not in nxt.index or nxt.at[s,"size"]<3: continue
        rows.append(dict(week=wk,setup=s,n=r.n,avg=r.avg_r,c20=r.c20,exbest=r.exbest_avg_r,share=r.best_share,
          shrunk=r.n/(r.n+150)*r.avg_r+150/(r.n+150)*-0.1,dayt=dt.get(s),wo_top2=top2.get(s),last10=last10.get(s),
          nxt_avg=nxt.at[s,"mean"],nxt_sum=nxt.at[s,"sum"],nxt_n=nxt.at[s,"size"]))
P=pd.DataFrame(rows); print(len(P),"setup-weeks", P.week.nunique(),"weeks")
for c in ["avg","c20","exbest","shrunk","share","dayt","wo_top2","last10","n"]:
    x=P[[c,"nxt_avg"]].dropna(); rho=x[c].rank().corr(x.nxt_avg.rank())
    # per-week rho mean
    wr=P.groupby("week").apply(lambda g: g[c].rank().corr(g.nxt_avg.rank()) if g[c].notna().sum()>4 else np.nan)
    print(f"{c:8s} pooled rho {rho:+.3f}  weekly mean {wr.mean():+.3f} (+ weeks {(wr>0).sum()}/{wr.notna().sum()})")
for nm,m in [("exbest>0",P.exbest>0),("exbest>0&share<.5",(P.exbest>0)&(P.share<0.5)),("exbest>0&dayt>=1.5",(P.exbest>0)&(P.dayt>=1.5)),("wo_top2>0",P.wo_top2>0),("avg<=0",P.avg<=0),("all",P.avg==P.avg)]:
    x=P[m]; print(f"{nm:22s} setup-wks {len(x):4d} next lots {x.nxt_n.sum():6.0f} next R {x.nxt_sum.sum():8.1f} avg/lot {x.nxt_sum.sum()/max(1,x.nxt_n.sum()):+.3f}  ex11-25 wk? ")
P.to_csv(S+"persist.csv",index=False)
