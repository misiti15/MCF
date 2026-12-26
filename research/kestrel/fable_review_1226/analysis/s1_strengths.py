"""Strengths cuts (Live, LR8 after costs, identical signals once). usage: python s1_strengths.py <lots.parquet from load.py>
Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
pd.set_option("display.width",250); pd.set_option("display.max_rows",400); pd.set_option("display.max_columns",40)
T=pd.read_parquet(sys.argv[1]); T=T[~T.dup].copy()
T["gross"]=T.r_multiple.astype(float)
T["wk"]=pd.to_datetime(T.date).dt.to_period("W-SAT").dt.start_time.dt.strftime("%m-%d")
def rob(g):
    d=g.groupby("date").r.agg(["sum","count","mean"]); n=len(g); tot=g.r.sum()
    o=dict(n=n,days=len(d),tot=round(tot,1),avg=round(tot/n,3),wo1=np.nan,**{"best%":np.nan},wo2=np.nan,dayt=np.nan)
    if len(d)>1:
        b=d["sum"].idxmax(); o["wo1"]=round((tot-d.loc[b,"sum"])/max(n-d.loc[b,"count"],1),3); o["best%"]=round(100*d.loc[b,"sum"]/tot) if tot>0 else np.nan
    if len(d)>2:
        t2=d["sum"].nlargest(2).index; o["wo2"]=round((tot-d.loc[t2,"sum"].sum())/max(n-d.loc[t2,"count"].sum(),1),3)
        o["dayt"]=round(d["mean"].mean()/(d["mean"].std()/np.sqrt(len(d))),2)
    o["green%"]=round(100*(d["sum"]>0).mean()); return pd.Series(o)
A=T[T.acct!="graveyard"]; P=A[A.date>="2026-12-02"]
print("WEEKS arena"); w=A.groupby("wk").apply(rob); w["gross"]=A.groupby("wk").gross.mean().round(3); w["cost"]=(A.groupby("wk").gross.mean()-A.groupby("wk").r.mean()).round(3)
dd=A.groupby(["wk","date"]).r.sum(); w["worstday"]=dd.groupby("wk").min().round(1); w["sd_lot"]=A.groupby("wk").r.std().round(2); w["p_le_-1.5"]=(A.r<=-1.5).groupby(A.wk).mean().round(3)
print(w)
print("WEEKS primary/H"); print(T[T.acct=="primary"].groupby("wk").apply(rob))
print("account-day worst pre/post"); ad=A.groupby(["acct","date"]).r.sum().reset_index(); ad["post"]=ad.date>="2026-12-02"
print(ad.groupby("post").r.describe(percentiles=[.01,.05,.25,.5,.75,.95]))
print("lots tails pre/post"); A2=A.assign(post=A.date>="2026-12-02"); print(A2.groupby("post").r.agg(["count","mean","std",lambda x:(x<=-1.5).mean(),lambda x:(x<=-2).mean(),lambda x:(x>=1).mean(),lambda x:(x>0).mean()]))
print("cost per lot pre/post", A2.groupby("post").apply(lambda g:(g.gross-g.r).mean()))
print("\nSETUPS since ARENA n>=25 days>=8"); s=P.groupby("strategy").apply(rob); s=s[(s.n>=25)&(s.days>=8)]; print(len(s)); print(s[(s.avg>0)].sort_values("dayt",ascending=False))
print("\nSETUPS all history arena+gy n>=60 days>=15 avg>0"); s=T.groupby("strategy").apply(rob); s2=s[(s.n>=60)&(s.days>=15)]; print(len(s2)); print(s2[s2.avg>0].sort_values("dayt",ascending=False))
print("\nFAM x side since ARENA"); f=P.groupby(["fam","side"]).apply(rob); print(f[(f.n>=40)].sort_values("avg",ascending=False).head(25))
print("\nacct since ARENA"); print(P.groupby("acct").apply(rob))
print("\nexit_reason x side post"); print(P.groupby(["side","exit_reason"]).apply(rob))
P=P.assign(hb=pd.cut(P.hm,[0,600,630,660,720,780,840,900,960],labels=["<10","10-1030","1030-11","11-12","12-13","13-14","14-15","15+"]))
print("\ntime x side post"); print(P.groupby(["side","hb"],observed=True).apply(rob))
print("\nhold bucket post"); P=P.assign(hbk=pd.cut(P.hold,[0,5,15,30,60,120,240,400])); print(P.groupby(["hbk"],observed=True).apply(rob))
