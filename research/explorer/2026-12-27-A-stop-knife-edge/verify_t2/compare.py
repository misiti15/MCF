"""Row-by-row comparison with t2_sim plus stress checks [added]. Educational only - not financial advice."""
import json, sys, numpy as np, pandas as pd
import indep as I
D=I.D; S=D+"/../"; K=["account","date","setup"]; T2=I.O+"/../t2_sim/"
r=pd.read_pickle(S+"vt2_r.pkl"); r2=pd.read_pickle(S+"vt2_r2.pkl"); l=pd.read_pickle(S+"vt2_l.pkl"); s5=pd.read_pickle(S+"vt2_s5.pkl"); out={}
d=pd.read_csv(T2+"days.csv.gz"); dn=pd.read_csv(T2+"days_nounknown.csv.gz")
print("rows",len(d),d.groupby(K).ngroups,"dups",d.duplicated(K+["version"]).sum(), "nounk setup-days",dn.groupby(K).ngroups)
def cmp(a,b,nm):
    z=a.merge(b,on=K+["version"],how="left"); assert z.e.notna().all()
    n1=a.version.nunique(); o=dict(rows=len(z),latch=int((z.latch_i!=z.e).sum()),removed=int((z.n_removed!=z.removed).sum()),added=int((z.n_added!=z.added).sum()),unc=int((z.n_added_no_yard!=z.unc).sum()),
      total=int((~np.isclose(z.total_r,z.total.astype(float),atol=2e-4,equal_nan=True)).sum()),live=int((~np.isclose(z.live_total_r,z.live_total,atol=2e-4)).sum())); print(nm,o); 
    bad=z[(z.latch_i!=z.e)|(z.n_removed!=z.removed)|(z.n_added!=z.added)]; print(bad[K+["version","latch_i","e","n_removed","removed","n_added","added"]].head(12).to_string()); return o
out["days_rowdiff"]=cmp(d[d.version!="S5"],r,"wide"); out["nounk_rowdiff"]=cmp(dn[dn.version!="S5"],r2,"nounk")
c=pd.read_csv(T2+"changed_lots.csv"); A=set(zip(c.account,c.version,c.change,c.signal_id)[:] if False else zip(c.account[c.version!="S5"],c.version[c.version!="S5"],c.change[c.version!="S5"],c.signal_id[c.version!="S5"])); B=set(zip(l.account,l.version,l.what,l.sid.astype(int)))
print("lots theirs",len(A),"mine",len(B),"sym diff",len(A^B)); out["lots_symdiff"]=[len(A),len(B),len(A^B)]
z=d[d.version=="S5"].merge(s5,on=K); w=z[(z.latch_i!=z.e)|(z.n_removed!=z.rem)|(z.n_added!=z["add"])]; print("S5 diffs"); print(w[K+["latch_i","e","n_removed","rem","n_added","add","vmin"]].to_string())
# largest widths
for a,dd,st in [("gen","2026-12-10","GEN-261021-02"),("testing2","2026-12-10","NM-AR-AM-gapdown-capit")]:
    q=r[(r.account==a)&(r.date==dd)&r.setup.str.startswith(st)]; e=int(q[q.version=="R0"].e.iloc[0]); T=I.PT[(a,dd)]; print(st,"latch",e,T[e],"gap before",(T[e]-T[e-1]).total_seconds(),q[["version","e","removed","added","total"]].values.tolist())
    tr=I.XG[(a,dd,q.setup.iloc[0])]; g=I.s[(I.s.account==a)&(I.s.day==dd)&(I.s.strategy==q.setup.iloc[0])&(I.s.status=="submitted")]; print(g.groupby("i").size().to_dict(),len(tr)); print(I.PG[(a,dd,q.setup.iloc[0])].query(f"i>={e-3} and i<={e+1}")[["i","t","closed","open","nlots"]].to_string())
    ext=pd.to_datetime(tr.exit_time,utc=True,format="ISO8601"); print("exits before latch poll",(ext<=T[e]).sum(), ext.min(), tr.r_lr8.sum())
# mask: how often is a KNOWN spread masked? and expected B1 when unknowns are masked at that rate [added]
f=I.s[I.s.reason.str.startswith("setup daily loss limit")].drop_duplicates(["account","day","strategy","symbol","side"]).reset_index(drop=True); C=[I.cand(q,False) for q in f.itertuples()]
f=f.assign(st=[c[0] for c in C],why=[c[3] for c in C],unk=[c[4] for c in C]); 
f["opp"]=[(I.OPP.get((q.day,q.strategy,q.symbol,q.side)).opp_id if I.OPP.get((q.day,q.strategy,q.symbol,q.side)) else None) for q in f.itertuples()]
g=f[~f.why.str.startswith("key")].copy(); g["m"]=[I.MK[o][0] for o in g.opp]; g["u"]=[I.MK[o][1] for o in g.opp]; ct=pd.crosstab(g.m,g.u); print("mask x unknown (first refusals)\n",ct); kn=g[g.u==0]; rate=kn.m.mean(); print("masked share of known",rate,"share unknown of matched",g.u.mean(),"of all first refusals",g.u.sum()/len(f)); out["mask"]=dict(cross=ct.values.tolist(),known_masked_share=rate)
core=I.K if hasattr(I,"K") else K; cv=["R0","S1-","S1+","S2-","S2+","S3-","S3+"]
rem=set(map(tuple,r[r.version.isin(cv)&(r.removed>0)][K].values)); ad=l[(l.what=="added")&l.version.isin(cv)].drop_duplicates(["account","sid"])
rng=np.random.default_rng(16); pu=(ad.unk==1).values; keys=list(map(tuple,ad[K].values)); N=[]
for _ in range(2000):
    keep=~pu|(rng.random(len(ad))>=rate); N.append(len(rem|{k for k,h in zip(keys,keep) if h}))
print("[added] B1 days if each unknown is masked at the known rate:",np.quantile(N,[.05,.5,.95]),"P(<=108)",np.mean(np.array(N)<=108)); out["added_unknown_at_known_rate"]=dict(q=np.quantile(N,[.05,.5,.95]).tolist(),p_le_108=float(np.mean(np.array(N)<=108)))
need=[p for p in np.arange(0,1.001,.05) if np.median([len(rem|{k for k,h in zip(keys,~pu|(rng.random(len(ad))>=p)) if h}) for _ in range(300)])<=108]; print("[added] smallest masked share of unknowns that meets B1:",need[:1]); out["added_break_even_mask_share"]=float(need[0])
kd=lambda v:len(set(map(tuple,r[r.version.isin(v)&(r.changed==1)][K].values)))
out["added_core_without_S1+"]=kd([v for v in cv if v!="S1+"]); out["added_S2_S3_only"]=kd(["S2-","S2+","S3-","S3+"]); print("core w/o S1+",out["added_core_without_S1+"],"S2+S3 only",out["added_S2_S3_only"],"S1+ alone contributes",130-out["added_core_without_S1+"])
c0=r[r.version.isin(cv)]; w=c0.dropna(subset="total").groupby(K).total.agg(lambda z:z.max()-z.min()); k1=c0.groupby(K).changed.max(); u=c0.groupby(K).unc.sum(); w=w[k1==1]; u=u[k1==1]; print("knife days with uncovered",(u>0).sum(),"of them zero width",((u>0)&(w.abs()<1e-9)).sum(),"covered & zero",w[(u==0)&(w.abs()<1e-9)].index.tolist()); out["uncovered_knife"]=[int((u>0).sum()),int(((u>0)&(w.abs()<1e-9)).sum())]
# which version makes the width for the big days / S1- vs S2,S3
mk=r[r.version.isin(["R0","S2-","S2+","S3-","S3+"])].dropna(subset="total").groupby(K).total.agg(lambda z:z.max()-z.min()); print("width from R0+S2+S3 alone on the top days",[(i[0],i[1],i[2][:20],round(w[i],2),round(mk[i],2)) for i in w.sort_values(ascending=False).head(6).index])
# [added] S1 earlier on days where the stop could not have fired one poll earlier: the setup held nothing and had closed nothing then
s1=r[(r.version=="S1-")&(r.removed>0)]; imp=[]; half=[]
for q in s1.itertuples():
    k=(q.account,q.date,q.setup); g=I.PG.get(k); b=g[g.i==q.e]; live=I.XG[k]
    none=(len(b)==0) or (b.nlots.iloc[0]==0 and b.closed.iloc[0]==0); v=0. if len(b)==0 else float(b.closed.iloc[0]+(b.open.iloc[0] if q.account!="gen" and q.date>"2026-12-02" else 0))
    T=I.PT[k[:2]]; imp.append((*k,none,q.removed,len(live),round(v,2),(T[q.e+1]-T[q.e]).total_seconds()))
im=pd.DataFrame(imp,columns=K+["nothing_held","removed","n_live","V_at_S1minus","gap_s"]); print(im.to_string()); im.to_csv(I.O+"/s1_earlier_days.csv",index=False)
bad=set(map(tuple,im[im.nothing_held][K].values)); rr=c0[~((c0.version=="S1-")&c0[K].apply(tuple,axis=1).isin(bad))]
k2=rr.groupby(K).changed.max(); w2=rr.dropna(subset="total").groupby(K).total.agg(lambda z:z.max()-z.min())[k2==1]; print("without impossible S1-: knife",k2.sum(),"T2",w2.median(),w2.quantile(.9),w2.max()); out["added_without_impossible_S1-"]=dict(days=len(bad),knife=int(k2.sum()),T2=[w2.median(),w2.quantile(.9),w2.max()])
json.dump(out,open(I.O+"/compare.json","w"),indent=1,default=str)
