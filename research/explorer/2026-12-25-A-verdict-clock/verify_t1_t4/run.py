"""Independent check of T1 and T4. Educational only - not financial advice. Own code; track files read only for comparison."""
import json, re, numpy as np, pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parent; D=H.parents[1]/"2026-12-24-A-seat-use/data"
S=pd.read_csv(D/"setup_sessions.csv.gz"); T=pd.read_csv(D/"trades.csv.gz"); R={}
cal=sorted(S.date.unique()); CUT="2026-12-24"; K=5
def pct(x): return x
def tstat(v):
    v=np.asarray(v,float); return v.mean()/(v.std(ddof=1)/np.sqrt(len(v))) if len(v)>2 and v.std()>0 else 0.
def table(cut):
    s=S[(S.date<=cut)&(S.seat_inferred==0)]; t=T[T.date<=cut]
    lastd=s[s.date==cut]; seats=lastd.groupby("setup").account.agg(set)
    now=sorted(k for k,a in seats.items() if a-{"graveyard"})
    d=s.groupby("setup").date.nunique(); n=t.groupby("setup").size(); sg=S[S.date<=cut].groupby("setup").signals.sum()
    td=t.groupby("setup").date.nunique()
    q=pd.DataFrame(dict(days=d,trades=n,sig=sg,td=td)).fillna(0).loc[now]; q["seats"]=[seats[k] for k in now]
    q["ready"]=(q.days>=15)&(q.trades>=30); return q
q=table(CUT); R["counts"]=[len(q),int((q.days>=15).sum()),int((q.trades>=30).sum()),int(q.ready.sum())]
R["trades_table_vs_session_table_mismatch"]=int((S[S.date<=CUT].groupby("setup").trades.sum().reindex(q.index)!=q.trades).sum())
R["missing"]={"trades_only":int(((q.days>=15)&(q.trades<30)).sum()),"days_only":int(((q.days<15)&(q.trades>=30)).sum()),"both":int(((q.days<15)&(q.trades<30)).sum())}
R["never_traded"]=int((q.trades==0).sum()); R["under5"]=int((q.days<5).sum()); R["max_days"]=int(q.days.max())
u=T.assign(k=T.setup+T.symbol+T.date+T.entry_time.str[:16]).drop_duplicates("k").groupby("setup").size().reindex(q.index).fillna(0)
R["ready_if_footrace_dedupe"]=int(((u>=30)&(q.days>=15)).sum())
late=S[(S.seat_inferred==0)&S.date.isin(["2026-12-17","2026-12-18"])].groupby("setup").date.nunique().reindex(q.index).fillna(0)
R["late_flip"]=q.index[q.ready&(q.days-late<15)].tolist()
# ---- own F3
real=S[S.seat_inferred==0].groupby(["setup","date"]).agg(n=("trades","sum"),fam=("family","first")).reset_index()
def pool(s,f): return ("GEN-short" if "-short" in s else "GEN-long") if s.startswith("GEN") else f
real["pool"]=[pool(a,b) for a,b in zip(real.setup,real.fam)]
def f3(past,s,hor,seed,k=K,nsim=4000):
    own=past[past.setup==s].n.values; fam=real[real.setup==s].pool.iloc[0]; r=past[past.setup!=s]
    p=r[r.pool==fam].n.values; p=p if len(p)>=100 else r.n.values
    g=np.random.default_rng(seed)
    # stick: gamma weights own days (1 each), pool days (k/size)
    v,inv=np.unique(np.r_[own,p],return_inverse=True); a=np.bincount(inv,np.r_[np.ones(len(own)),np.full(len(p),k/len(p))])
    G=g.gamma(a,size=(nsim,len(a))); G/=G.sum(1,keepdims=True); C=np.cumsum(G,1); U=g.random((nsim,hor))
    ix=np.stack([(U[:,j,None]>C).sum(1) for j in range(hor)],1).clip(max=len(v)-1); return v[ix]
def classes(past,seed):
    out={};P={}
    for i,s in enumerate(q.index):
        if q.ready[s]: out[s]=("READY",0);P[s]=np.ones(64);continue
        x=f3(past,s,64,[seed,i]).cumsum(1)+q.trades[s]
        p=((x>=30)&(q.days[s]+np.arange(1,65)>=15)).mean(0); P[s]=p
        n=int(np.argmax(p>=.5))+1 if p[-1]>=.5 else 65
        out[s]=("SOON" if n<=9 else "ON THE WAY" if n<=23 else "SLOW" if n<=64 else "STUCK",n)
    return pd.Series({k:v[0] for k,v in out.items()}),pd.DataFrame(P).T
O=["READY","SOON","ON THE WAY","SLOW","STUCK"]; cnt=lambda c:[int((c==x).sum()) for x in O]
st=pd.read_csv(H.parent/"t1_status/status.csv").set_index("setup").reindex(q.index)
base,runs=None,[]
for sd in (1,2,3):
    c,P=classes(real,sd); runs.append(c)
    if base is None: base=c;PB=P
    R.setdefault("f3_class_counts_by_seed",[]).append(cnt(c)); R.setdefault("class_diff_vs_track",[]).append(int((c!=st["class"]).sum()))
    R.setdefault("expected_past",[]).append([round(float(P[j].sum()),1) for j in (8,22,63)])
    R.setdefault("p80_none",[]).append(int((P[63]<.8).sum()))
R["diff_names_seed1"]={s:[st["class"][s],base[s]] for s in q.index if base[s]!=st["class"][s]}
R["median_p_0129_nonready"]=float(PB[22][~q.ready].median())
R["weekly_expected"]=[round(float(PB[j].sum()),1) for j in (3,8,13,17,22,27,32,36,41,46,51,56,60,63)]
for nm,p in (("no1224",real[real.date!=CUT]),("arena",real[real.date>="2026-12-02"])):
    c,P=classes(p,1); R["var_"+nm]=[cnt(c),int((c!=base).sum()),int((c!=st["class_without_1224" if nm=="no1224" else "class_arena_days_only"]).sum())]
from scipy.stats import poisson
m=real.groupby("setup").n.mean(); c={}
for s in q.index:
    p=poisson.sf(29-q.trades[s],m[s]*np.arange(1,65))*(q.days[s]+np.arange(1,65)>=15); n=int(np.argmax(p>=.5))+1 if p[-1]>=.5 else 65
    c[s]="READY" if q.ready[s] else "SOON" if n<=9 else "ON THE WAY" if n<=23 else "SLOW" if n<=64 else "STUCK"
R["var_own"]=[cnt(pd.Series(c)),int((pd.Series(c)!=st["class"]).sum())]
stuck=st[st["class"]=="STUCK"]; R["stuck_missing"]=stuck.missing_leg.value_counts().to_dict(); R["stuck_median"]=[float(stuck.seated_days.median()),float(stuck.trades.median())]
R["daysonly_class"]=st[st.missing_leg=="days only"]["class"].value_counts().to_dict()
R["track_counts_match"]=bool((st.seated_days==q.days).all() and (st.trades==q.trades).all())
# ---- T4 exemptions
src=(H.parents[3]/"mcf/report/footrace.py").read_text(); adm=re.findall(r'"([^"]+)"',re.search(r"ADMITTED_1120 = \((.*?)\)",src,re.S)[1])
L=q.index.isin(adm); rare=(q.sig/q.days<.5)
def rec(g):
    d=g.groupby("date").r.agg(["sum","mean"]); o=d["sum"].sort_values(ascending=False,kind="stable").index
    a=g[g.date!=o[0]].r; b=g[~g.date.isin(o[:2])].r; tot=g.r.sum()
    return dict(n=len(g),d=len(d),avg=g.r.mean(),wo=a.mean() if len(a) else 0,wo2=b.mean() if len(b) else np.nan,t=tstat(d["mean"]),share=d["sum"].max()/tot if tot>0 else np.nan,l10=d["sum"].tail(10).sum(),big=(d["sum"]>=10).sum(),bigs=d["sum"][d["sum"]>=10].sum(),l5=d["sum"].tail(5).sum(),tot=tot)
rr=pd.DataFrame({s:rec(g) for s,g in T.groupby("setup")}).T.reindex(q.index)
R["exit"]=dict(listed=int(L.sum()),listed_ready=int((L&q.ready).sum()),listed_not_seated=[a for a in adm if a not in q.index],rare=int((rare&~L).sum()),rare_ready=int((rare&~L&q.ready).sum()),rare_and_listed=int((rare&L).sum()),nosig=int((rare&~L&(q.sig==0)).sum()),
 rest=int((~L&~rare).sum()),rest_ready=int((~L&~rare&q.ready).sum()),wb_young=int((q.index.str.contains("-WB")&(q.days<15)).sum()),
 meet=q.index[q.ready&~L&~rare&(rr.avg<=0)&(rr.wo<=0)&(rr.t<=-1.5)].tolist())
inH=np.array(["primary" in a for a in q.seats]); comp=((rr.n/rr.d>=15)&(rr.big>=3)&(rr.bigs>=40)).values
cov=~inH&~comp; ok=(q.td>=20)&(q.trades>=150)
R["retire"]=dict(H=int(inH.sum()),compass=q.index[comp].tolist(),compass_in_H=int((comp&inH).sum()),cov=int(cov.sum()),counts=q.index[cov&ok].tolist(),meet=q.index[cov&ok&(rr.wo<=-.1)&(rr.l10<=0)].tolist())
b=[0]*4
for i,s in enumerate(q.index):
    if not cov[i] or ok[s]: continue
    x=f3(real,s,64,[9,i]); p=((x.cumsum(1)+q.trades[s]>=150)&((x>0).cumsum(1)+q.td[s]>=20)).mean(0); n=int(np.argmax(p>=.5))+1 if p[-1]>=.5 else 65
    b[0 if n<=9 else 1 if n<=23 else 2 if n<=64 else 3]+=1
R["retire_forecast"]=b
# ---- crossers
def cross(cut):
    o=[]; rs=S[(S.seat_inferred==0)&(S.date<=cut)]
    for s,g in T[T.date<=cut].groupby("setup"):
        d=np.sort(rs[rs.setup==s].date.unique())
        if len(d)<15 or len(g)<30: continue
        n=g.groupby("date").size().cumsum(); dt=n.index[n>=30][0]; x=max(d[14],dt)
        if x<"2026-12-02": continue
        at=set(rs[(rs.setup==s)&(rs.date==x)].account); fin=set(rs[(rs.setup==s)&(rs.date==cut)].account)
        k=rec(g[g.date<=x]); la=g[g.date>x]
        o.append(dict(setup=s,x=x,test=bool(at-{"graveyard"}),at="+".join(sorted(at)),out="testing" if fin-{"graveyard"} else "GY" if fin else "gone",later=len(la),laterR=la.r.sum(),**k))
    return pd.DataFrame(o)
def summ(c):
    g=pd.concat([T[(T.setup==s)&(T.date<=x)] for s,x in zip(c.setup,c.x)]); k=rec(g); z=rec(g[g.date!="2026-11-25"])
    return dict(n=len(c),pos=int((c.avg>0).sum()),wo=int((c.wo>0).sum()),wo2=int((c.wo2>0).sum()),t15=int((c.t<=-1.5).sum()),tmax=round(c.t.max(),2),oneday_pos=int((c.share>=.5).sum()),pooled=[round(k[a],3) for a in ("avg","wo","wo2","t")],no1125=[round(z["avg"],3),round(z["t"],2)],trades=len(g),later=int(c.later.sum()),later_avg=round(c.laterR.sum()/max(1,c.later.sum()),3))
C=cross(CUT); X=C[C.test]
# equal-weight per setup and without the single largest negative day
R["cross"]=dict(all=len(C),testing=len(X),blank_at=C[C["at"]==""].setup.tolist(),out=X.out.value_counts().to_dict(),summary=summ(X),stay=summ(X[X.out=="testing"]),left=summ(X[X.out!="testing"]))
C2=cross("2026-12-23"); R["cross_wo1224"]=[summ(C2[C2.test]),int(table("2026-12-23").ready.sum())]
R["mean_of_setup_avgs"]=round(X["avg"].mean(),3)
tc=pd.read_csv(H.parent/"t4_rules/crossers.csv").set_index("setup"); C=C.set_index("setup"); j=C.join(tc,rsuffix="_t",how="outer")
R["crosser_diffs"]=dict(names=int(j.x.isna().sum()+j.crossed.isna().sum()),date=int((j.x!=j.crossed).sum()),avg=int(((j["avg"]-j.avg_r).abs()>.0006).sum()),t=int(((j.t-j.day_t).abs()>.006).sum()))
xx=X.set_index("setup"); em=(xx.t<=-1.5)&(xx["avg"]<=0)&(xx.wo<=0); R["exit_shape_at_cross"]=int(em.sum())
R["exit_shape_fate"]=xx[em].out.value_counts().to_dict()
R["left_when_crossed"]={"median_sessions_in_window_left":float(np.median([sum(d>a for d in cal) for a in X.x]))}
R["crossed_by_date"]=X.groupby("x").out.value_counts().unstack(fill_value=0).to_dict("index")
R["configs_tried"]=0
# ---- ledger: what happened / known exits on 12-28
led=[json.loads(l) for l in open("/home/user/MCF/research/ledger.jsonl")]; mv=[]
for e in led:
    ms=[m for m in (e.get("moves") or [])+(e.get("retired") or []) if isinstance(m,str)]
    if str(e.get("effective"))>="2026-12-02":
        for m in ms: mv.append((e["effective"],e["id"],m[:230]))
M=pd.DataFrame(mv,columns=["eff","id","m"]); M["setup"]=M.m.str.split(":").str[0]; M.to_csv(H/"moves.csv",index=False)
fut=M[(M.eff>CUT)]; R["future_moves_ids"]=fut.groupby(["eff","id"]).size().reset_index().astype(str).values.tolist()
g=fut[fut.setup.isin(q.index)&fut.m.str.contains("Graveyard|retire",case=False)]; R["seated_leaving_after_1224"]={r.setup:[st["class"][r.setup],r.m[:200]] for r in g.itertuples()}
lv=X[X.out!="testing"]; f={}
for r in lv.itertuples():
    z=M[(M.setup==r.setup)&(M.eff>r.x)&(M.eff<=CUT)].sort_values("eff"); f[r.setup]=[r.x,r.out]+z.m.tolist()+z.eff.tolist()
R["leavers"]=f
json.dump(R,open(H/"results.json","w"),indent=1,default=lambda v:v.item() if hasattr(v,"item") else str(v)); print(json.dumps(R,indent=0,default=lambda v:v.item() if hasattr(v,"item") else str(v)))
