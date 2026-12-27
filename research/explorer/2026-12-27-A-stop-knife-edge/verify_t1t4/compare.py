"""After own.py: row-by-row comparison with the tracks' files, causes of differences, stress tests. usage: compare.py <data> <vtmp>. Educational only - not financial advice."""
import sys,json,gzip,glob,collections,numpy as np,pandas as pd
D,T=sys.argv[1:3]; K=["account","date","setup"]; o={}
U=pd.read_pickle(T+"/U.pkl"); d=pd.read_csv("../t1_census/days.csv").rename(columns={"strategy":"setup"}); m=U.merge(d,on=K,how="outer",suffixes=("","_t"),indicator=True)
o["T1_rows"]={"keys":m._merge.value_counts().to_dict(),"low":float((m.low-m.low_t).abs().max()),"lowM":float((m.lowM-m.lowM_t).abs().max()),"dayR":float((m.R-m.day_r).abs().max()),"noticed":int((m.ref!=m.noticed).sum()),"latched":int(((m.low<=-2)&~m.ref&m.e.notna()).ne(m.latent_latched).sum())}
p=pd.read_parquet(D+"/paths.parquet"); x=pd.read_parquet(D+"/trades.parquet").rename(columns={"strategy":"setup"}); s=pd.read_parquet(D+"/signals.parquet").rename(columns={"day":"date","strategy":"setup"})
pk=set(map(tuple,p[K].drop_duplicates().values)); tk=set(map(tuple,U[K].values)); o["path_keys_without_trades"]=len(pk-tk); o["trade_keys_without_path"]=[list(k) for k in tk-pk]
# closed R in the record vs own cumulative r_lr8 (cost basis): every recorded closed value must be a prefix sum of the day's trades
x["xt"]=pd.to_datetime(x.exit_time,utc=True,format="ISO8601"); x=x.sort_values("xt"); bad=0;tot=0;ex=[]
ps={k:np.r_[0,v.r_lr8.cumsum().values] for k,v in x.groupby(K)}
c=p[K+["closed"]].drop_duplicates()
for a,b,k,v in c.values:
    z=ps.get((a,b,k)); tot+=1
    if z is None or np.abs(z-v).min()>.006: bad+=1; ex.append(0 if z is None else round(float(np.abs(z-v).min()),3))
o["closed_values_not_a_prefix_sum"]=[bad,tot,sorted(ex)[-5:]]
# repeats, timing split
C=U.low<=-2; o["refusal_before_or_at_touch"]=[int((U.ft==U.x_t).sum()),int((U.ft<U.x_t).sum()),U[(U.ft<U.x_t)|(U.ref&~C)][K+["low","lowM"]].round(2).values.tolist()]
q=pd.read_parquet(T+"/vpolls.parquet").sort_values(["account","date","t"]).reset_index(drop=True); q["i"]=q.groupby(["account","date"]).cumcount()
s["t"]=pd.to_datetime(s.ts,utc=True,format="ISO8601").dt.floor("s").astype(q.t.dtype); s=s.merge(q[["account","t","i"]],on=["account","t"]); tr=s[s.status=="submitted"].merge(U[K+["x","e","ref","low"]],on=K); a=tr[tr.i>tr.x].drop_duplicates(K); o["touch_then_trade"]=[int(a.ref.sum()),int((~a.ref&a.e.notna()).sum()),int(a.e.isna().sum())]
P=p.merge(q[["account","t","i"]],on=["account","t"]); P["ah"]=(P.account!="gen")&(P.date>"2026-12-02"); P["V"]=P.closed+np.where(P.ah,P.open,0)
f15=P[P.V<=-1.5].groupby(K).i.min().rename("i15").reset_index(); z=tr.merge(f15,on=K); o["near_miss_traded_again"]=len(z[(z.i>z.i15)&(z.low>-2)].drop_duplicates(K))
w=(U.low>-2.5)&(U.low<=-1.5); o["by_account"]=(U[w].groupby("account").size().astype(str)+"/"+U.groupby("account").size().astype(str)).to_dict(); y=100*w.groupby(U.date).mean(); o["by_date"]=[y.idxmin(),round(y.min(),1),y.idxmax(),round(y.max(),1)]
o["leave"]=[round(100*w[~U.date.isin(["2026-12-02","2026-12-15"])].mean(),1),round(100*w[U.date!="2026-12-24"].mean(),1)]
n=((U.low>-2)&(U.low<=-1.5)).values; rng=np.random.default_rng(1); si=pd.factorize(U.setup)[0]; gi=[np.flatnonzero(U.date.values==t) for t in U.date.unique()]
h=np.array([(np.bincount(si[np.concatenate([rng.choice(g,n[g].sum(),replace=False) for g in gi])])>=2).sum() for _ in range(3000)]); o["shuffle"]=[*np.quantile(h,[.05,.5,.95]),round((h>=14).mean(),3)]
# busy-aware shuffle [added]: shuffle inside session x activity class
A=U.groupby("setup").n.mean().reindex(U.setup).values; cl=np.digitize(A,[3,6,10],right=True); gi=[g for t in U.date.unique() for b in range(4) if len(g:=np.flatnonzero((U.date.values==t)&(cl==b)))]
h=np.array([(np.bincount(si[np.concatenate([rng.choice(g,n[g].sum(),replace=False) for g in gi])])>=2).sum() for _ in range(3000)]); o["shuffle_by_activity"]=[*np.quantile(h,[.05,.5,.95]),round((h>=14).mean(),3)]
# ---- T4 raw re-read for lots with "left", and lateness
J=[]
for a in U.account.unique():
    r=f"{D}/mcf-data" if a=="primary" else f"{D}/mcf-data-{a}"
    if a=="gen": continue
    for fn in glob.glob(r+"/polls/2026-12-*/*.gz"):
        dt=fn.split("/")[-2]
        if not "2026-12-03"<=dt<="2026-12-24": continue
        for l in gzip.open(fn,"rt"):
            j=json.loads(l); late={y for v in (j.get("late") or {}).values() for y in v}; by=collections.defaultdict(list)
            for sy,k,sd,en,la,rr,left in j["mtm"]["pos"]: by[k].append((sy,en,left,rr if rr is not None else 0.0))
            for k,v in by.items(): J.append((a,dt,j["t"],k,str(sorted((y[0],y[2]) for y in v)),str(sorted((y[0],y[1]) for y in v)),str(sorted(y[0] for y in v)),any(y[0] in late for y in v),v))
J=pd.DataFrame(J,columns="account date et setup sl se ss late v".split())
g=U[U.ah][K+["e"]].merge(q[["account","date","t","et","i"]],on=["account","date"]).merge(P[K+["i","closed","open","nlots","V"]],on=K+["i"],how="left").merge(J,on=K+["et"],how="left")
g[["closed","open","nlots","V"]]=g[["closed","open","nlots","V"]].fillna(0); g[["sl","se","ss"]]=g[["sl","se","ss"]].fillna(""); g=g.sort_values(K+["i"]).reset_index(drop=True); G=g.groupby(K)
nx={c:G[c].shift(-1) for c in ("V","closed","t","sl","se","ss")}; g["dV"]=(nx["V"]-g.V).abs(); g["gap"]=(nx["t"]-g.t).dt.total_seconds(); cs=(nx["closed"]-g.closed).abs()<1e-9
N=g.V.between(-2.5,-1.5)&(g.gap<=90)&g.dV.notna(); sm=N&cs&(nx["sl"]==g.sl); alt=N&cs&(nx["se"]==g.se)
ds=lambda v:[len(v),round(v.median(),3),round(v.quantile(.9),3),round(v.quantile(.95),3)]+[round(100*(v>c).mean(),1) for c in (.1,.25,.5)]
o["same_left"]=ds(g.dV[sm]); o["same_left_setup_days"]=len(g[sm].drop_duplicates(K)); o["same_entry_price"]=ds(g.dV[alt]); o["rest_left"]=ds(g.dV[N&~sm]); pre=g.e.isna()|(g.i<g.e); o["same_prelatch"]=ds(g.dV[sm&pre]); pre1=g.e.isna()|(g.i+1<=g.e); o["same_open>=1"]=ds(g.dV[sm&(g.nlots>0)])
diff=sm&~alt; o["same_left_not_same_entry"]=[int(diff.sum()),"median change",round(g.dV[diff].median(),3)]; o["same_entry_not_left"]=int((alt&~sm).sum())
b=g[sm]; dl=b.date.unique(); B={t:b.dV[b.date==t].values for t in dl}; r2=np.random.default_rng(16); bs=np.array([np.quantile(np.concatenate([B[t] for t in r2.choice(dl,len(dl))]),[.5,.9]) for _ in range(1000)]); o["p90_session_bootstrap"]=[*np.quantile(bs[:,1],[.025,.975]).round(3),"share>0.25",round((bs[:,1]>.25).mean(),3),"median range",*np.quantile(bs[:,0],[.025,.975]).round(3)]
o["p90_by_date_over_.25"]=[int(sum(np.quantile(v,.9)>.25 for v in B.values())),len(B)]
nl=g[g.V.between(-2.5,-1.5)]; o["near_line"]=[len(nl),"late share of held",round(100*nl[nl.nlots>0].late.eq(True).mean(),1)]
# steps into the latch
g["pV"]=G.V.shift(); L=g[g.i==g.e].merge(U[K+["ref"]],on=K); L=L[L.ref]; L["st"]=(L.pV-L.V).abs(); o["AH_step"]={n:[int(k.sum()),round(L.st[k].median(),3)] for n,k in (("6-10",L.nlots.between(6,10)),("11+",L.nlots>10))}
P2=U[K].merge(q[["account","date","i"]],on=["account","date"]).merge(P[K+["i","V"]],on=K+["i"],how="left").fillna({"V":0}).sort_values(K+["i"]); P2["st"]=(P2.groupby(K).V.shift()-P2.V).abs(); l2=P2.merge(U[U.ref][K+["e"]],on=K); l2=l2[l2.i==l2.e].st; o["last_step_all"]=[len(l2),round(l2.median(),3)]+[round(100*(l2>c).mean(),1) for c in (.1,.25,.5)]
# booking gap: own V* - V (match exited lots to marks by symbol + nearest entry)
X={k:v for k,v in x.groupby(K)}; E=[]
for r in nl.itertuples():
    t=X[(r.account,r.date,r.setup)]; ex_=t[t.xt<=r.t]; miss=ex_.r_lr8.sum()-r.closed
    if abs(miss)>.01 and isinstance(r.v,list):
        op=t[(t.xt>r.t)&(pd.to_datetime(t.entry_time,utc=True,format="ISO8601")<=r.t)]; pool=[(a,b) for a,b in zip(op.symbol,op.entry)]
        for sy,en,lf,rr in r.v:
            c_=[z for z in pool if z[0]==sy]
            if c_: pool.remove(min(c_,key=lambda z:abs(z[1]-en)))
            elif (ex_.symbol==sy).any(): miss-=rr
    E.append(miss)
nl=nl.assign(miss=E); fr=nl[nl.miss.abs()>.05]; o["booking"]=[len(fr),len(nl),round(100*len(fr)/len(nl),1),len(fr.drop_duplicates(K)),len(nl.drop_duplicates(K)),"median",round(fr.miss.abs().median(),3),"p90",round(fr.miss.abs().quantile(.9),3),"lower",round(100*(fr.miss<0).mean(),0)]
fk=set(map(tuple,fr[K+["i"]].values)); o["booking_fires"]=[sum(any((a,b,c,e-j) in fk for j in range(3)) for a,b,c,e in L[K+["e"]].values),len(L)]
# hand-over
H=q[(q.lms==0)&(q.i>0)][["account","date","i","t"]].rename(columns={"i":"hi","t":"ht"}); y=U.merge(H,on=["account","date"]); y=y[(y.e<y.hi)&~(y.fi<y.hi)]; yo=y[~(y.cl<y.hi)]; vv=yo.merge(P[K+["i","V"]],left_on=K+["hi"],right_on=K+["i"],how="left"); aft=tr.merge(yo[K+["hi"]],on=K)
o["handover_silent"]=[len(y),len(yo),int((~(vv.V<=-2)).sum()),int((aft.i>=aft.hi).sum())]; fz=U[U.ref].merge(H,on=["account","date"]); o["latched_within_5min"]=[int(((fz.e_t-fz.ht).dt.total_seconds().abs()<=300).sum()),"after",int(((fz.e>=fz.hi)&((fz.e_t-fz.ht).dt.total_seconds()<=300)).sum())]
gp=q.assign(g=q.groupby(["account","date"]).t.diff().dt.total_seconds()).merge(H,left_on=["account","date","i"],right_on=["account","date","hi"]).g; o["handover_gap"]=[gp.median(),gp.max()]
j=lambda v:v.item() if hasattr(v,"item") else str(v)
json.dump(o,open("compare.json","w"),indent=1,default=j); [print(k,json.dumps(v,default=j)) for k,v in o.items()]
