import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/witis4")
from mcf.report import c20 as C20
from mcf.report import primary_candidates as PC
S="/tmp/claude-0/s/804116598332/scratchpad/"
t=pd.read_pickle(S+"trades.pkl"); t=t[t.account!="graveyard"]
lots=C20.lots_frame(t)
days=sorted(lots.date.unique())
def shrunk(b): return b.n/(b.n+150)*b.avg_r + 150/(b.n+150)*(-0.10)
RULES={}
def pick(b, rule, n):
    e=b[(b.n>=20)&(b.exbest_avg_r>0)&b.recent].copy()
    if rule in ("R1","R2"): e=e[e.best_share<0.5]
    e["sh"]=shrunk(e)
    if rule in ("R2","R3"): e=e.sort_values(["sh","n"],ascending=[False,False],kind="mergesort")
    else: e=e.sort_values(["c20","n"],ascending=[False,False],kind="mergesort")
    return list(e.index[:n])
rows=[]; mem={}
for i,d in enumerate(days):
    prior=lots[lots.date<d]
    if len(prior)==0: continue
    b=PC.per_setup(prior)
    rec=set(lots[(lots.date<d)&(lots.date>=days[max(0,i-5)])].setup)
    b["recent"]=b.index.isin(rec)
    today=lots[lots.date==d]
    elig=int(((b.n>=20)&(b.exbest_avg_r>0)&b.recent).sum())
    for rule in ["R0","R1","R2","R3"]:
        for n in [5,10]:
            m=pick(b,rule,n); mem[(d,rule,n)]=m
            x=today[today.setup.isin(m)]
            rows.append(dict(date=d,rule=rule,N=n,size=len(m),elig=elig,trades=len(x),r=x.r.sum()))
    rows.append(dict(date=d,rule="ALL",N=0,size=today.setup.nunique(),elig=elig,trades=len(today),r=today.r.sum()))
R=pd.DataFrame(rows)
start=R[(R.rule=="R0")&(R.N==10)&(R.elig>=5)].date.min()
R=R[R.date>=start]
R.to_csv(S+"wf_days.csv",index=False)
import pickle; pickle.dump(mem,open(S+"wf_mem.pkl","wb"))
def summ(g):
    r=g.r.values; tot=r.sum(); n=g.trades.sum()
    bi=r.argmax(); ex=tot-r[bi]
    sd=r.std(ddof=1) if len(r)>1 else np.nan
    return pd.Series(dict(sessions=len(r),trades=int(n),total=round(tot,1),avg=round(tot/n,3) if n else np.nan,
        median=round(np.median(r),2),green=round((r>0).mean(),2),worst=round(r.min(),1),wo_best=round(ex,1),
        best_share=round(r[bi]/tot,2) if tot>0 else np.nan,day_t=round(r.mean()/(sd/np.sqrt(len(r))),2) if sd>0 else np.nan))
out={}
for nm,f in [("all",R),("pre-ARENA",R[R.date<"2026-12-02"]),("ARENA",R[R.date>="2026-12-02"]),("ex 11-25",R[R.date!="2026-11-25"]),("since 11-20",R[R.date>="2026-11-20"])]:
    s=f.groupby(["rule","N"]).apply(summ); print("=== ",nm,"from",f.date.min(),"to",f.date.max()); print(s.to_string()); out[nm]=s.reset_index().to_dict("records")
json.dump({"start":start,"summary":out},open(S+"wf_summary.json","w"),indent=1,default=str)
