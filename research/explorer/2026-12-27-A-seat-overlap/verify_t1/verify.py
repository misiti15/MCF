"""Independent check of A14 T1. Educational only - not financial advice. Own code; track files read only for comparison."""
import os;os.environ["OPENBLAS_NUM_THREADS"]="2"
import sys,re,json,numpy as np,pandas as pd
W,T,V=sys.argv[1:4]; R={}
tr=pd.read_csv(f"{W}/trades.csv.gz",low_memory=False); ss=pd.read_csv(f"{W}/setup_sessions.csv.gz",low_memory=False)
meta=pd.read_csv(f"{W}/meta.csv",keep_default_na=False).set_index("setup"); sig=pd.read_parquet(f"{W}/sig.parquet"); pq=pd.read_parquet(f"{W}/pairs.parquet")
first=ss.groupby("setup").date.min()
R["first_mismatch"]=int((first.reindex(meta.index)!=meta["first"]).sum())
R["traded_before_first"]=int((tr.groupby("setup").date.min().reindex(meta.index).fillna("9")<meta["first"]).sum())
# features from sig, matrix form
names=list(meta.index); ix={s:i for i,s in enumerate(names)}; N=len(names)
sig["d"]=sig.date.astype(str).str[:10]; R["sig_months"]=sorted(sig.d.str[:7].unique()); R["sig_max_date"]=sig.d.max()
code=pd.factorize(sig.symbol.astype(str)+"|"+sig.d)[0]; si=sig.setup.map(ix).to_numpy()
B=np.zeros((N,code.max()+1),np.float32); B[si,code]=1; n=B.sum(1); I=B@B.T; ov=I/np.maximum(np.minimum.outer(n,n),1); del B
side=meta.side.to_numpy(float); SS=np.outer(side,side)
def pear(D):  # D days x setups, returns r, n (pairwise complete)
    m=np.isfinite(D).astype(float); X=np.where(m>0,D,0.); c=m.T@m; sx=X.T@m; sxx=(X*X).T@m; sxy=X.T@X
    with np.errstate(all="ignore"):
        vx=sxx/c-(sx/c)**2; r=(sxy/c-(sx/c)*(sx/c).T)/np.sqrt(vx*vx.T); r[(vx<1e-12)|(vx.T<1e-12)]=np.nan
    return r,c
dm=sig.groupby(["d","setup"]).r.mean().unstack().reindex(columns=names).to_numpy(); r2,c2=pear(dm)
X1=SS*ov; X2=np.where((c2>=5)&np.isfinite(r2),r2*c2/(c2+10),0.)
raw={"open","close","high","low","volume","atr_d","adv20",""}
def tok(s):
    t=set(meta.cols[s].split("+"))-raw
    if s[:3] in("CWT","LIQ"): p=s.split("-"); t|={p[0],p[0]+":"+"-".join(p[1:3])}
    return t
TK=[tok(s) for s in names]; J=np.array([[len(a&b)/len(a|b) if a|b else 0 for b in TK] for a in TK])
mi=lambda v:(v//100*60+v%100).to_numpy(float); lo,hi=mi(meta.lo),mi(meta.hi)
wj=np.maximum(0,np.minimum.outer(hi,hi)-np.maximum.outer(lo,lo)+5)/(np.maximum.outer(hi,hi)-np.minimum.outer(lo,lo)+5)
X3=SS*J*wj; lab=(meta.label.to_numpy()[:,None]==meta.label.to_numpy()[None]).astype(float)
ia,ib=pq.a.map(ix).to_numpy(),pq.b.map(ix).to_numpy()
R["feature_maxdiff"]={"x1":float(abs(X1[ia,ib]-pq.x1).max()),"x2":float(abs(X2[ia,ib]-pq.x2).max()),"window":float(abs(wj[ia,ib]-pq.window_jac).max()),"label":float(abs(lab[ia,ib]-pq.label).max())}
# clusters
par=list(range(N))
def f(i):
    while par[i]!=i:i=par[i]
    return i
good=n>=30; base=[re.sub(r"(-WB\d+|-FD|-RQ.*)+$","",s) for s in names]; seen={}
for i,b in enumerate(base):
    if good[i]:
        if b in seen: par[f(i)]=f(seen[b])
        else: seen[b]=i
for i,j in zip(*np.where(np.triu(X1>.6,1))):
    if good[i] and good[j]: par[f(i)]=f(j)
CL=np.array([f(i) for i in range(N)])
new=(first.reindex(names)>="2026-12-07").to_numpy()
live=tr[tr.account!="graveyard"]
def day(l,h): return live[(live.date>=l)&(live.date<=h)].groupby(["date","setup"]).r.mean().unstack().reindex(columns=names).to_numpy()
FE={"Label":[lab],"Rule60":[(ov>.6)*1.],"Text":[X3],"Screen":[X1,X2],"Both":[X1,X2,X3],"SideOnly":[SS],"Side+Both[added]":[SS,X1,X2,X3]}
def ridge(X,z,w):
    w=w/w.mean(); m=np.average(X,axis=0,weights=w); s=np.sqrt(np.average((X-m)**2,axis=0,weights=w)); s[s<1e-12]=1; Z=(X-m)/s; zb=np.average(z,weights=w)
    b=np.linalg.solve((Z*w[:,None]).T@Z+np.eye(X.shape[1]),(Z*w[:,None]).T@(z-zb)); return zb,b,m,s
ap=lambda F,X:F[0]+((X-F[2])/F[3])@F[1]
def wc(p,z,w):
    w=w/w.sum(-1,keepdims=True);p=p-(w*p).sum(-1,keepdims=True);z=z-(w*z).sum(-1,keepdims=True);a=(w*p*z).sum(-1);v=(w*p*p).sum(-1);return a/np.sqrt(v*(w*z*z).sum(-1)),a/v
def dem(v,w,s):
    v,w=np.broadcast_arrays(v,w);o=v.copy()
    for k in(s>0,s<0): o[...,k]-=(w[...,k]*v[...,k]).sum(-1,keepdims=True)/w[...,k].sum(-1,keepdims=True)
    return o
sa=lambda p,z,w,s:wc(dem(p,w,s),dem(z,w,s),w)[0]
def pairs(D,mask):
    r,c=pear(D); i,j=np.where(np.triu(mask&(c>=5)&np.isfinite(r),1)); rr=np.clip(r[i,j],-.95,.95); return i,j,rr,c[i,j]
def cw(i,j,w,nb,rng): g=rng.exponential(size=(nb,N))[:,CL]; return g[:,i]*g[:,j]*w
def sesz(D,i,j,nb,rng):
    A,Bm=D[:,i],D[:,j]; m=np.isfinite(A)&np.isfinite(Bm); A=np.where(m,A,0);Bm=np.where(m,Bm,0); g=rng.exponential(size=(nb,len(D))); s=g@m; a=g@A/s;b=g@Bm/s
    v=(g@(A*A)/s-a*a)*(g@(Bm*Bm)/s-b*b); return np.arctanh(np.clip((g@(A*Bm)/s-a*b)/np.sqrt(np.maximum(v,1e-18)),-.95,.95))
q=lambda v:[round(float(x),3) for x in np.nanpercentile(v,[2.5,97.5])]
G=np.outer(good,good); rng=np.random.default_rng(99)
# ---- P1
D1=day("2026-10-06","2026-12-04"); i,j,r,c=pairs(D1,G&np.outer(~new,~new)); z=np.arctanh(r); w=c-3; s=SS[i,j]
used=np.unique(np.r_[i,j]); cl=np.unique(CL[used]); X={k:np.stack([m[i,j] for m in v],1) for k,v in FE.items()}
R["P1"]=dict(pairs=len(i),setups=len(used),clusters=len(cl),sessions=len(D1)); acc=[]; P={}
for sd in range(12):   # 12 different random fold draws
    gm=dict(zip(np.random.default_rng(sd).permutation(cl),np.arange(len(cl))%5)); ga=np.array([gm[x] for x in CL[i]]);gb=np.array([gm[x] for x in CL[j]]); pr={k:np.zeros(len(i)) for k in FE}
    for u in range(5):
        for v in range(u,5):
            te=((ga==u)&(gb==v))|((ga==v)&(gb==u)); t=~np.isin(ga,[u,v])&~np.isin(gb,[u,v])
            for k in FE:
                if te.any(): pr[k][te]=ap(ridge(X[k][t],z[t],w[t]),X[k][te])
    acc.append({**{k:float(wc(pr[k],z,w)[0]) for k in FE},"Both_sideadj":float(sa(pr["Both"],z,w,s))})
    if sd==0:P=pr
A=pd.DataFrame(acc); R["P1"]["score_over_12_fold_draws"]={k:[round(float(x),3) for x in(A[k].min(),A[k].median(),A[k].max())] for k in A}
R["P1"]["Both-SideOnly folds"]=[round(float(x),3) for x in np.sort(A.Both-A.SideOnly)]
own=pd.read_csv(f"{T}/p1_pairs.csv"); key={(a,b):k for k,(a,b) in enumerate(zip(own.a,own.b))}
o=own.iloc[[key[(names[a],names[b])] if (names[a],names[b]) in key else key[(names[b],names[a])] for a,b in zip(i,j)]].reset_index(drop=True)
R["P1"]["track_r_maxdiff"]=float(abs(o.r-r).max()); wb=cw(i,j,w,1000,rng); zs=np.vstack([sesz(D1,i,j,250,rng) for _ in range(4)]); out={}
for k in["Both","Label","Rule60","Text","Screen","SideOnly"]:
    p=o["p_"+k].to_numpy(); out[k]=dict(score=float(wc(p,z,w)[0]),cl=q(wc(p,z,wb)[0]),se=q(wc(p,zs,w)[0]))
pb=o.p_Both.to_numpy(); out["Both_sideadj"]=dict(score=float(sa(pb,z,w,s)),cl=q(sa(pb,z,wb,s)),se=q(sa(pb,zs,w,s)),slope=float(wc(pb,z,w)[1]))
for k in["Label","SideOnly"]: p=o["p_"+k].to_numpy(); out["Both-"+k]=dict(diff=out["Both"]["score"]-out[k]["score"],cl=q(wc(pb,z,wb)[0]-wc(p,z,wb)[0]),se=q(wc(pb,zs,w)[0]-wc(p,zs,w)[0]))
R["P1"]["track_predictions_rescored"]=out
p=P["Side+Both[added]"]; R["P1"]["Side+Both[added]_minus_SideOnly_seed0"]=dict(diff=float(wc(p,z,w)[0]-wc(P["SideOnly"],z,w)[0]),cl=q(wc(p,z,wb)[0]-wc(P["SideOnly"],z,wb)[0]))
av=lambda k:[int(k.sum()),round(float(np.average(r[k],weights=w[k])),3)]
R["P1"]["mean_r"]=dict(same=av(s>0),opp=av(s<0),family=av(lab[i,j]>0),ov60=av(ov[i,j]>.6))
sub={"no same-cluster pairs":CL[i]!=CL[j],"no overlap>0.2":ov[i,j]<=.2,"no WB/FD setups":np.array([not re.search(r"-WB\d|-FD",names[a]+names[b]) for a,b in zip(i,j)]),"no same family":lab[i,j]==0}
R["P1"]["subsets Both/SideOnly/sideadj"]={k:[int(m.sum())]+[round(float(x),3) for x in(wc(pb[m],z[m],w[m])[0],wc(o.p_SideOnly.to_numpy()[m],z[m],w[m])[0],sa(pb[m],z[m],w[m],s[m]))] for k,m in sub.items()}
m=CL[i]!=CL[j]; WB=cw(i,j,w,1000,rng)[:,m]; pp={k:o["p_"+k].to_numpy()[m] for k in("Both","Label","SideOnly")}; zm,wm,sm,zsm=z[m],w[m],s[m],zs[:,m]; g=lambda a,b,c:wc(a,b,c)[0]
R["P1"]["twin-free (added)"]=dict(pairs=int(m.sum()),twins=int((~m).sum()),twin_mean_r=av(~m),adj=[float(sa(pp["Both"],zm,wm,sm)),q(sa(pp["Both"],zm,WB,sm)),q(sa(pp["Both"],zsm,wm,sm))],**{"Both-"+k:[float(g(pp["Both"],zm,wm)-g(pp[k],zm,wm)),q(g(pp["Both"],zm,WB)-g(pp[k],zm,WB)),q(g(pp["Both"],zsm,wm)-g(pp[k],zsm,wm))] for k in("Label","SideOnly")})
fz=ridge(X["Both"],z,w); fs=ridge(X["SideOnly"],z,w); fsb=ridge(X["Side+Both[added]"],z,w); tf=json.load(open(f"{T}/frozen.json"))
R["frozen_mine"]=dict(a=fz[0],b=fz[1].tolist()); R["frozen_maxdiff"]=float(max(abs(fz[0]-tf["a"]),*abs(fz[1]-tf["b"])))
# ---- P2
PR=ap(fz,np.stack(FE["Both"],-1).reshape(-1,3)).reshape(N,N); D2=day("2026-12-07","2026-12-24"); i,j,r,c=pairs(D2,G&(new[:,None]|new[None])); z=np.arctanh(r);w=c-3;s=SS[i,j];p=PR[i,j]
def shuf(i,j,nb):
    u=np.unique(np.r_[i,j]); pm=np.tile(np.arange(N),(nb,1))
    for a in(0,1):
        for b in(-1,1):
            g=u[(new[u]==a)&(side[u]==b)]
            if len(g): pm[:,g]=g[rng.random((nb,len(g))).argsort(1)]
    return PR[pm[:,i],pm[:,j]]
def ev(m,nb=2000,D=D2):
    I,Jj,Z,Wt,Sd,p0=i[m],j[m],z[m],w[m],s[m],p[m]; wb=cw(I,Jj,Wt,nb,rng); zs=sesz(D,I,Jj,nb,rng); sh=shuf(I,Jj,nb); f1=lambda a,b,c_:wc(a,b,c_)[0]; f2=lambda a,b,c_:sa(a,b,c_,Sd); o={"pairs":len(I)}
    for k,g in(("raw",f1),("adj",f2)):
        v=float(g(p0,Z,Wt)); o[k]=dict(score=v,cl=q(g(p0,Z,wb)),se=q(g(p0,zs,Wt)),p=float((1+(g(sh,Z,Wt)>=v).sum())/(nb+1)))
    return o,wb,zs
al=np.ones(len(i),bool); e,wb,zs=ev(al); so=float(wc(s,z,w)[0]); fl=np.tanh(p)>=.2; nw=np.unique(np.r_[i[fl][new[i[fl]]],j[fl][new[j[fl]]]])
mm=lambda k,x=w:(x[...,k]*r[k]).sum(-1)/x[...,k].sum(-1)
R["P2"]=dict(**e,new=int(new[np.unique(np.r_[i,j])].sum()),n_days={int(a):int(b) for a,b in zip(*np.unique(c,return_counts=True))},slope=float(wc(p,z,w)[1]),slope_cl=q(wc(p,z,wb)[1]),slope_se=q(wc(p,zs,w)[1]),n6=ev(c>=6)[0],
 flagged=int(fl.sum()),flag_new=len(nw),flag_r=float(mm(fl)),rest=float(mm(~fl)),same_rest=float(mm(~fl&(s>0))),gap_cl=q(mm(fl,wb)-mm(~fl&(s>0),wb)),mean_same=float(mm(s>0)),mean_opp=float(mm(s<0)),
 max_ov=float(ov[i,j].max()),max_ov_same=float(X1[i,j].max()),same_cluster_pairs=[(names[a],names[b],round(float(x),2),round(float(y),2)) for a,b,x,y in zip(i,j,r,np.tanh(p)) if CL[a]==CL[b]])
R["P2"]["SideOnly[added]"]=dict(score=so,cl=q(wc(s,z,wb)[0]),se=q(wc(s,zs,w)[0]),both_minus_side=e["raw"]["score"]-so,diff_cl=q(wc(p,z,wb)[0]-wc(s,z,wb)[0]),diff_se=q(wc(p,zs,w)[0]-wc(s,zs,w)[0]))
R["P2"]["Side+Both frozen[added] score"]=float(wc(ap(fsb,np.stack([m[i,j] for m in FE["Side+Both[added]"]],1)),z,w)[0])
t2=pd.read_csv(f"{T}/p2_pairs.csv"); R["P2"]["track_pairs_pred_absdiff"]=float(abs(np.sort(t2.pred_z)-np.sort(p)).max()); R["P2"]["track_r_absdiff"]=float(abs(np.sort(t2.r)-np.sort(r)).max())
u=np.unique(np.r_[i,j]); R["P2"]["drop_one_new"]={names[k]:[int(((i!=k)&(j!=k)).sum()),round(float(wc(p[m],z[m],w[m])[0]),3),round(float(sa(p[m],z[m],w[m],s[m])),3)] for k in u if new[k] for m in[(i!=k)&(j!=k)]}
ds=sorted(live[(live.date>="2026-12-07")&(live.date<="2026-12-24")].date.unique()); dd={}
for k in range(len(ds)):
    r_,c_=pear(np.delete(D2,k,0)); a=r_[i,j]; cc=c_[i,j]; m=(cc>=4)&np.isfinite(a); zz=np.arctanh(np.clip(a[m],-.95,.95)); dd[ds[k]]=[round(float(wc(p[m],zz,w[m])[0]),3),round(float(sa(p[m],zz,w[m],s[m])),3),round(float(wc(s[m],zz,w[m])[0]),3)]
R["P2"]["drop_one_session raw/adj/sideonly"]=dd
# ---- power
uu={a:k for k,a in enumerate(u)}; ii=np.array([uu[a] for a in i]);jj=np.array([uu[a] for a in j]); Dm=np.isfinite(D2[:,u])
C=np.tanh(PR[np.ix_(u,u)]);np.fill_diagonal(C,1);cs=.1*SS[np.ix_(u,u)];np.fill_diagonal(cs,1)
def root(C): l,v=np.linalg.eigh(C); l=l.clip(0); b=(v*l)@v.T; d=np.sqrt(np.diag(b)); return (v*np.sqrt(l))/d[:,None]
R["power"]={}
for nm,Cc in(("P1 true",C),("no links",np.eye(len(u))),("side 10%",cs)):
    L=root(Cc);h=np.zeros(3);S_=400
    for _ in range(S_):
        d=(L@rng.standard_normal((len(u),len(D2)))).T; FD=np.full(D2.shape,np.nan); FD[:,u]=np.where(Dm,d,np.nan); rr=pear(FD[:,u])[0][ii,jj]; zz=np.arctanh(np.clip(rr,-.95,.95)); wb=cw(i,j,w,200,rng);zs=sesz(FD,i,j,200,rng);sh=shuf(i,j,200);k=[]
        for g in(lambda a,b,x:wc(a,b,x)[0],lambda a,b,x:sa(a,b,x,s)):
            v=g(p,zz,w);k.append(v>0 and min(np.percentile(g(p,zz,wb),2.5),np.percentile(g(p,zs,w),2.5))>0 and (1+(g(sh,zz,w)>=v).sum())/201<.05)
        h+=[k[0],k[1],k[0]and k[1]]
    R["power"][nm]=dict(zip(["raw","adj","B1"],(h/S_).round(3).tolist()))
json.dump(R,open(f"{V}/results.json","w"),indent=1,default=float); print(json.dumps(R,default=float,indent=None).replace('"P2"','\n"P2"').replace('"power"','\n"power"'))
