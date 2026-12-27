"""Educational only - not financial advice. Follow-ups: is the jump at 60% or just band width; Generator pairs; account split; blocked entries."""
import sys,io,contextlib,os
D=os.path.dirname(os.path.abspath(__file__));src=open(D+'/verify.py').read().split("AR=dates>='2026-12-02'")[0].replace("N=1000","N=20")
exec(src);AR=dates>='2026-12-02';F={}
r,n=pc(I,J,E);k=np.where((n>=5)&np.isfinite(r)&(s==1))[0];a,b=inter(k,E);A,BB=a.sum(1),b.sum(1);w=n[k]-3.;o=ov[k];rr=r[k];ci,cj=cid[I[k]],cid[J[k]]
F['band_mean_overlap']={x[0]:round(o[(o>x[1])&(o<=x[2])].mean(),3) for x in B}
F['fine']={f'{int(l*100)}-{int(l*100)+10}':[int(m.sum()),len(set(ci[m])|set(cj[m])),round(o[m].mean(),2),round(A[m].sum()/BB[m].sum(),3),round(np.average(rr[m],weights=w[m]),3)] for l in np.arange(.2,1,.1) if (m:=(o>l+1e-9)&(o<=l+.1+1e-9)).any()}
# line in overlap plus a jump at 60% (above 20% overlap), cluster bootstrap
m=o>.2;X=np.c_[np.ones(m.sum()),o[m],o[m]>.6].astype(float)
def fit(y,ww):return np.linalg.solve((X*ww[:,None]).T@X,(X*ww[:,None]).T@y)
sh=A[m]/np.maximum(BB[m],1);u0=[];u1=[]
for _ in range(2000):
    e=rng.exponential(size=len(cu));u=e[ci[m]]*e[cj[m]];u0.append(fit(sh,u*BB[m]));u1.append(fit(rr[m],u*w[m]))
F['share_slope_jump']=[fit(sh,BB[m]*1.).round(3).tolist(),q(np.array(u0)[:,1]),q(np.array(u0)[:,2])];F['r_slope_jump']=[fit(rr[m],w[m]).round(3).tolist(),q(np.array(u1)[:,1]),q(np.array(u1)[:,2])]
# step 40-60 -> 60+ r with 10,000 draws, setup resampling
hi,lo=o>.6,(o>.4)&(o<=.6);v=[]
for _ in range(10000):
    e=rng.exponential(size=len(cu));u=e[ci]*e[cj]*w;v.append(np.average(rr[hi],weights=u[hi])-np.average(rr[lo],weights=u[lo]))
F['r_step_10000']=q(v)
# Generator pairs above 60%
g=(ov>.6)&gen&(s==1);ra,na=pc(I,J,AR);x=np.where(g)[0];F['gen_60plus']=[(p.a[i],p.b[i],round(ov[i],3),int(n[i]),int(na[i]),str(f[p.a[i]]),str(f[p.b[i]])) for i in x]
# account split
z=ss[(ss.account!='graveyard')&ss.setup.isin(pos)];mem={}
for (d,ac),l in z.groupby(['date','account']).setup:
    for y in l:mem.setdefault(y,set()).add((d,ac))
def ev(i,c,lo,hi_):return any(lo<=d<=hi_ for d,_ in mem.get(p.a[i],set())&mem.get(p.b[i],set()))
sh_=np.array([ev(i,0,'2026-10-06','2026-12-04') for i in k])
for nm,mm in(('60+',hi),('40-60',lo)):
    F['acct '+nm]={str(t_):[int((mm&(sh_==t_)).sum()),len(set(ci[mm&(sh_==t_)])),round(np.average(rr[mm&(sh_==t_)],weights=w[mm&(sh_==t_)]),3)] for t_ in(False,True)}
# opposite-side blocks
bb=pd.read_csv(W+'/signals_arena.csv.gz',low_memory=False);bb=bb[(bb.account!='graveyard')&(bb.bucket=='opposite_side')]
H=pd.read_csv(W+'/trades.csv.gz',low_memory=False);H=H[H.account!='graveyard'];om={}
for x_,y_,z_ in zip(p.a,p.b,ov):om[(x_,y_)]=om[(y_,x_)]=z_
ct={};who=[]
for e in bb.itertuples():
    h=set(H[(H.account==e.account)&(H.date==e.date)&(H.symbol==e.symbol)&(H.side==-e.side)&(H.entry_time<=e.ts)&(H.exit_time>=e.ts)].setup)-{e.setup}
    if not h:c_='none'
    elif e.setup not in old or not h<=old:c_='new'
    else:
        l=[om[(e.setup,y)] for y in h if (e.setup,y) in om];c_='noscreen' if not l else next(t_[0] for t_ in B if t_[1]<max(l)<=t_[2])
        if c_=='20-40':who.append((e.date,e.symbol,e.setup,sorted(h)))
    ct[c_]=ct.get(c_,0)+1
F['opp_blocks']=ct;F['opp_20_40_events']=who
rule=[(i) for i in k[hi&(BB>=20)] ];mm=hi&(BB>=20)&(A/np.maximum(BB,1)>=.6);F['dup_pairs_clusters']=[int(mm.sum()),len(set(ci[mm]))]
json.dump(F,open(D+'/results2.json','w'),indent=1,default=str)
for a_,b_ in F.items():print(a_,b_)
