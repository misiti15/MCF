"""Independent check of T5 (Live, ARENA 12-02..12-22). Educational only - not financial advice. Research only."""
import json, os, re, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(H)
s=pd.read_csv(B+"/data/setup_sessions.csv.gz",low_memory=False); t=pd.read_csv(B+"/data/trades.csv.gz",low_memory=False)
s=s[(s.date>="2026-12-02")&(s.account!="graveyard")&(s.seat_inferred==0)]; t=t[(t.date>="2026-12-02")&(t.account!="graveyard")].copy()
def side(k):
    x=re.findall(r"(?:^|[-_])(long|short)(?=$|[-_])",k); return x[-1] if x else "both"
def fam(k,f):
    if not k.startswith("GEN"): return f
    w=[x for x in k.split("-") if x in("OPEN","AM","LAM","MID","LUNCH","PM","LATE")]; return f"GEN {w[0] if w else 'NA'} {side(k)}"
s=s.assign(fam=[fam(a,b) for a,b in zip(s.setup,s.family)]); fm=s.drop_duplicates("setup").set_index("setup").fam
O={}; O["basic"]=dict(sess=s.date.nunique(),seats=len(s),active=int(s.active.sum()),trades=len(t),active_setups=s[s.active==1].setup.nunique(),
  dup_setup_date=int(s.duplicated(["setup","date"]).sum()),dates_mismatch=int((t.entry_time.str[:10]!=t.date).sum()))
nd=s.date.nunique(); a=s[s.active==1].assign(m=lambda d:d.r/d.trades)
S=s.groupby("fam").agg(seats=("seated","size"),act=("active","sum"),n=("setup","nunique")); S["m"]=S.act/nd; S["raw"]=S.act/S.seats
def pairs(P,minc=5):
    C=P.corr(min_periods=minc); N=P.notna().astype(int); N=N.T@N; v=C.to_numpy(); i,j=np.triu_indices(len(C),1); k=~np.isnan(v[i,j]); c=C.columns.to_numpy()
    d=pd.DataFrame(dict(a=c[i[k]],b=c[j[k]],r=v[i[k],j[k]],n=N.to_numpy()[i[k],j[k]])); d["fa"]=d.a.map(fm); d["fb"]=d.b.map(fm); d["same"]=d.fa==d.fb; return d
def de_tab(d,floor=True,minp=3,S=S):
    w=d[d.same]; pool=max(0,w.r.mean()); g=w.groupby("fa").r.agg(["mean","size"]).reindex(S.index)
    rho=g["mean"].where(g["size"]>=minp,pool); rho=rho.clip(lower=0) if floor else rho
    x=S.assign(rho=rho,pairs=g["size"].fillna(0),DE=1+(S.m-1).clip(lower=0)*rho); x["eff"]=x.raw/x.DE; return x
def summ(d,x):
    e=x[x.seats>=10]; b=e[e.n>=3]; sp=lambda z:round(z.raw.rank().corr(z.eff.rank()),3)
    return dict(pairs=int(d.same.sum()),within=round(d[d.same].r.mean(),3),med=round(d[d.same].r.median(),3),between=round(d[~d.same].r.mean(),3),nb=int((~d.same).sum()),DE=round(x.act.sum()/(x.act/x.DE).sum(),3),eff=round((x.act/x.DE).sum(),1),
      DE_3plus=round(b.act.sum()/(b.act/b.DE).sum(),3),act_3plus=int(b.act.sum()),sp_all=sp(e),n_all=len(e),sp_big=sp(b),n_big=len(b),top_eff=b.eff.nlargest(4).round(3).to_dict(),top_raw=b.raw.nlargest(4).round(3).to_dict())
P=a.pivot(index="date",columns="setup",values="m"); d=pairs(P); x=de_tab(d); O["base"]=summ(d,x)
w=d[d.same].assign(sa=lambda z:z.a.map(side),sb=lambda z:z.b.map(side)); w["sideeq"]=w.sa==w.sb
O["pairs_by_family"]={k:dict(n=len(g),mean=round(g.r.mean(),2),setups=len(set(g.a)|set(g.b)),same_side_n=int(g.sideeq.sum()),same_side_mean=round(g[g.sideeq].r.mean(),2),opp_side_mean=round(g[~g.sideeq].r.mean(),2),r=g.r.round(2).tolist(),common=g.n.tolist()) for k,g in w.groupby("fa")}
O["within_same_side"]=[int(w.sideeq.sum()),round(w[w.sideeq].r.mean(),3)]; O["within_other_side"]=[int((~w.sideeq).sum()),round(w[~w.sideeq].r.mean(),3)]
O["within_equal_weight_families"]=round(w.groupby("fa").r.mean().mean(),3)
# sensitivities
sens={}
for c in (4,6,7,8): q=pairs(P,c); sens[f"min_common_{c}"]=summ(q,de_tab(q))
q=pairs(a.pivot(index="date",columns="setup",values="r")); sens["daily_total_R"]=summ(q,de_tab(q))
q=pairs(P.rank()); sens["rank(spearman)_pairs"]=summ(q,de_tab(q))
sens["pooled_rho_everywhere"]=summ(d,de_tab(d,minp=999))
q=pairs(P.sub(P.mean(axis=1),axis=0)); sens["day_demeaned"]=summ(q,de_tab(q))
q=pairs(P.drop("2026-12-02")); sens["corr_without_1202"]=summ(q,de_tab(q))
fs={k:fm[k]+"|"+side(k) for k in fm.index}  # family x side
fm0=fm.copy(); S0=S.copy(); fm=pd.Series(fs); s2=s.assign(fam=s.setup.map(fm)); S2=s2.groupby("fam").agg(seats=("seated","size"),act=("active","sum"),n=("setup","nunique")); S2["m"]=S2.act/nd; S2["raw"]=S2.act/S2.seats
q=pairs(P); sens["family_x_side"]=summ(q,de_tab(q,S=S2)); fm=fm0
O["sens"]=sens
# per-day m (crowding exact): sum_d m_d/(1+(m_d-1)rho)
md=a.assign(fam=a.setup.map(fm)).groupby(["fam","date"]).size().unstack(fill_value=0); O["per_day_m_DE"]=round(a.shape[0]/sum((v/(1+np.maximum(v-1,0)*x.rho[f])).sum() for f,v in md.iterrows()),3)
# bootstrap, unfloored, own code; distinct-day guard
rng=np.random.default_rng(1223); V=P.to_numpy(); L=P.shape[1]; cols=P.columns.to_numpy(); ix={c:i for i,c in enumerate(cols)}
I=d.a.map(ix).to_numpy(); J=d.b.map(ix).to_numpy(); sm=d.same.to_numpy(); both=~np.isnan(V[:,I])&~np.isnan(V[:,J]); XA=np.where(both,V[:,I],0); XB=np.where(both,V[:,J],0)
fams=S.index.to_numpy(); fc=pd.Series(range(len(fams)),index=fams)[fm[cols].to_numpy()].to_numpy(); own=(np.bincount(fc[I][sm],minlength=len(fams))>=3)
se=s.pivot_table(index="date",columns="fam",values="seated",aggfunc="sum",fill_value=0)[fams].to_numpy(float); ac=s.pivot_table(index="date",columns="fam",values="active",aggfunc="sum",fill_value=0)[fams].to_numpy(float)
bigm=((S.seats>=10)&(S.n>=3)).to_numpy(); bi=np.flatnonzero(bigm)
def boot(resamp,guard,D=4000):
    out=[];rk=[];des=[]
    for _ in range(D):
        c=np.bincount(rng.integers(0,nd,nd),minlength=nd).astype(float); W=both*c[:,None]; n=W.sum(0); dist=((c>0)[:,None]&both).sum(0)
        ma,mb=(W*XA).sum(0)/n,(W*XB).sum(0)/n; va=(W*XA**2).sum(0)/n-ma**2; vb=(W*XB**2).sum(0)/n-mb**2
        r=((W*XA*XB).sum(0)/n-ma*mb)/np.sqrt(va*vb); ok=(dist>=guard)&(va>1e-9)&(vb>1e-9)&np.isfinite(r); pw=ok.astype(float)
        if resamp: u=np.bincount(rng.integers(0,L,L),minlength=L); pw=pw*u[I]*u[J]
        r=np.where(ok,r,0); wi=(r*pw)[sm].sum()/pw[sm].sum() if pw[sm].sum() else np.nan; bt=(r*pw)[~sm].sum()/pw[~sm].sum()
        f=fc[I][sm]; dn=np.bincount(f,pw[sm],len(fams)); nu=np.bincount(f,(r*pw)[sm],len(fams)); rho=np.where(own&(dn>0),nu/np.where(dn>0,dn,1),wi).clip(0)
        A=c@ac; SS=c@se; m=A/nd; DE=1+np.maximum(m-1,0)*rho; ra=A/SS; ef=ra/DE
        rb,eb=pd.Series(ra[bi]).rank(ascending=False),pd.Series(ef[bi]).rank(ascending=False)
        out.append([wi,bt,wi-bt,A.sum()/(A/DE).sum(),rb.corr(eb)]); rk.append(np.r_[rb,eb]); des.append(DE[bi])
    z=np.array(out); q=lambda k:[round(float(v),3) for v in np.nanpercentile(z[:,k],[2.5,97.5])]
    rk=np.array(rk); h=len(bi); nm=list(fams[bi]); de=np.array(des)
    return dict(within=q(0),share_within_le0=round(float(np.mean(z[:,0]<=0)),4),between=q(1),diff=q(2),share_diff_le0=round(float(np.mean(z[:,2]<=0)),4),DE=q(3),sp_big=q(4),
      ranks={k:dict(raw=np.nanpercentile(rk[:,nm.index(k)],[2.5,97.5]).tolist(),eff=np.nanpercentile(rk[:,h+nm.index(k)],[2.5,97.5]).tolist(),DE=np.nanpercentile(de[:,nm.index(k)],[2.5,97.5]).round(2).tolist()) for k in ("RW3","RW5","L3","SR","CWT09")})
O["boot_sessions"]=boot(0,3); O["boot_sessions_setups"]=boot(1,3); O["boot_sessions_setups_guard5"]=boot(1,5)
# duplicates
t["fam"]=t.setup.map(fm); t["ts"]=pd.to_datetime(t.entry_time); t["sec"]=(t.ts-t.ts.dt.normalize()).dt.total_seconds(); t=t.reset_index(drop=True)
f1=np.zeros(len(t),bool); f2=f1.copy(); f3=f1.copy(); sg=f1.copy()
for _,g in t.groupby(["date","symbol","side"]):
    if len(g)<2: continue
    q=g.sec.to_numpy(); st=g.setup.to_numpy(); ff=g.fam.to_numpy(); dt=q[:,None]-q[None]; dif=st[:,None]!=st[None]
    e=dif&((dt>0)|((dt==0)&(st[None]<st[:,None]))); k=e&(dt<=600); same=ff[:,None]==ff[None]
    f1[g.index]=k.any(1); f2[g.index]=(k&same).any(1); f3[g.index]=e.any(1)
t["dup"],t["dups"]=f1,f2
by=t.groupby("date").dup.agg(["sum","size"]); W=rng.multinomial(nd,np.ones(nd)/nd,10000)
g=t.groupby(["setup","date"]).dup.all()
nf=t[t.date!="2026-12-02"]
O["dup"]=dict(share=round(f1.mean(),4),ci=np.percentile(W@by["sum"]/(W@by["size"]),[2.5,97.5]).round(4).tolist(),same_fam=round(f2.mean(),4),anytime=round(f3.mean(),4),day_all_dup=round(g.mean(),4),
  by_day=(by["sum"]/by["size"]).round(3).to_dict(),n_day=by["size"].to_dict(),without_1202=round(nf.dup.mean(),4),session_median=round((by["sum"]/by["size"]).median(),4),day1202_share_of_dups=round(by["sum"].iloc[0]/by["sum"].sum(),3),
  fam={k:dict(n=int((t.fam==k).sum()),dup=round(t[t.fam==k].dup.mean(),3),same=round(t[t.fam==k].dups.mean(),3),no1202=round(nf[nf.fam==k].dup.mean(),3),setup_day_dedup=round(t[t.fam==k].groupby(["setup","date"]).dup.mean().mean(),3)) for k in ["RW3","RW5","L3","SR","CWT09","ULT","GEN PM short"]})
hi=t.groupby("fam").dup.agg(["mean","size"]); O["dup"]["top_fams_n50"]=hi[hi["size"]>=50]["mean"].nlargest(8).round(3).to_dict()
O["eff_table_3plus"]=x[(x.seats>=10)&(x.n>=3)].round(3).sort_values("raw",ascending=False).reset_index().to_dict("records")
json.dump(O,open(H+"/results.json","w"),indent=1,default=lambda o:o.item() if hasattr(o,"item") else str(o)); print(json.dumps(O,default=lambda o:o.item() if hasattr(o,"item") else str(o)).replace('}, "','},\n"'))
# ---- extra: overlap that crosses family labels, leave-one-family-out, half windows, next-seat, null
X={}; cr=d[~d.same].assign(rw=lambda z:z.fa.str.startswith("RW")&z.fb.str.startswith("RW")); X["RWx-RWy_pairs"]=dict(n=int(cr.rw.sum()),mean=round(cr[cr.rw].r.mean(),3))
rr=cr[cr.fa.isin(["RW3","RW5"])&cr.fb.isin(["RW3","RW5"])]; X["RW3-RW5"]=dict(n=len(rr),mean=round(rr.r.mean(),3),r=rr.r.round(2).tolist())
X["between_excl_RW"]=round(cr[~cr.rw].r.mean(),4)
g2=cr.groupby([cr[["fa","fb"]].min(axis=1),cr[["fa","fb"]].max(axis=1)]).r.agg(["size","mean"]); X["cross_family_top"]=[[*k,int(v["size"]),round(v["mean"],2)] for k,v in g2[g2["size"]>=3].nlargest(8,"mean").iterrows()]
fm1=fm.where(~fm.str.startswith("RW"),"RW*"); fm=fm1; S3=s.assign(fam=s.setup.map(fm)).groupby("fam").agg(seats=("seated","size"),act=("active","sum"),n=("setup","nunique")); S3["m"]=S3.act/nd; S3["raw"]=S3.act/S3.seats
q=pairs(P); z=de_tab(q,S=S3); X["RW_merged"]=dict(summ(q,z),RW=z.loc["RW*"].round(3).to_dict()); fm=fm0
X["leave_one_family_out_within"]={f:round(w[w.fa!=f].r.mean(),3) for f in w.fa.unique()}
for nme,lo,hi_ in (("A","2026-12-02","2026-12-11"),("HOLD","2026-12-14","2026-12-22")):
    q=pairs(P.loc[lo:hi_]); u=q[q.same]; X["half_"+nme]=dict(n=len(u),within=round(u.r.mean(),3),fam={f:[len(k),round(k.r.mean(),2)] for f,k in u.groupby("fa") if f in("RW3","RW5","L3","SR","CWT09")})
e=x[(x.seats>=10)&(x.n>=3)]; nx=np.where(e.m>=1,(1-e.rho)/e.DE**2,1)*e.raw; X["next_seat_sp"]=round(pd.Series(nx,index=e.index).rank().corr(e.raw.rank()),3)
def pdm(rho): return round(a.shape[0]/sum((v/(1+np.maximum(v-1,0)*rho[f])).sum() for f,v in md.iterrows()),3)
X["DE_rho_all_0.301_ICC"]={"mean_m":round(S.act.sum()/(S.act/(1+(S.m-1).clip(lower=0)*.301)).sum(),3)}
nul=[];nd2=[]
for _ in range(300):
    Z=P.copy()
    for c in Z: k=Z[c].notna(); Z.loc[k,c]=rng.permutation(Z.loc[k,c].to_numpy())
    zz=de_tab(pairs(Z)); nul.append((zz.act.sum()/(zz.act/zz.DE).sum(),summ(pairs(Z),zz)["sp_big"])); nd2.append(pdm(zz.rho))
nul=np.array(nul); X["null"]=dict(DE_mean=round(nul[:,0].mean(),3),p95=round(np.percentile(nul[:,0],95),3),sp_mean=round(nul[:,1].mean(),3),p_sp=round((nul[:,1]<=.818).mean(),3),per_day_DE_null=round(np.mean(nd2),3))
t["fdup_only_other"]=t.dup&~t.dups; X["dup_only_from_other_family_share_of_dups"]=round(t.fdup_only_other.sum()/t.dup.sum(),3)
dd=t[t.dup].groupby("fam").size().nlargest(4); X["dup_count_top_fams"]=(dd/t.dup.sum()).round(3).to_dict()
O["extra"]=X; json.dump(O,open(H+"/results.json","w"),indent=1,default=lambda o:o.item() if hasattr(o,"item") else str(o)); print("\nEXTRA",json.dumps(X,default=lambda o:o.item() if hasattr(o,"item") else str(o),indent=0))
