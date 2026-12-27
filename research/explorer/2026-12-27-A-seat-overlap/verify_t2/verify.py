"""Educational only - not financial advice. Independent re-check of A14 T2. python verify.py <work>"""
import sys,json,re,os
import numpy as np,pandas as pd
W=sys.argv[1];O=os.path.dirname(os.path.abspath(__file__));rng=np.random.default_rng(99);N=1000;out={}
t=pd.read_csv(W+'/trades.csv.gz',low_memory=False);t=t[t.account!='graveyard']
ss=pd.read_csv(W+'/setup_sessions.csv.gz',low_memory=False);f=ss.groupby('setup').date.min();old=set(f.index[f<'2026-12-07']);t=t[t.setup.isin(old)]
g=t.groupby(['setup','date']).r.mean().unstack();S=list(g.index);pos={s:i for i,s in enumerate(S)};G=g.to_numpy();dates=np.array(g.columns)
sd=t.groupby('setup').side.mean().reindex(S).pipe(lambda x:np.where(x>=0,1,-1))
p=pd.read_parquet(W+'/pairs.parquet');low=set(p.a[p.n_a<30])|set(p.b[p.n_b<30]);p=p[~p.a.isin(low)&~p.b.isin(low)]
root=lambda s:re.sub(r'(-WB\d+|-FD|-RQ[^-]*)+$','',s)
nodes=sorted(set(S)|set(p.a)|set(p.b));lab={s:i for i,s in enumerate(nodes)};adj={s:set() for s in nodes}
byroot={}
for s in nodes:byroot.setdefault(root(s),[]).append(s)
for l in byroot.values():
    for x in l[1:]:adj[l[0]].add(x);adj[x].add(l[0])
for a,b in p[(p.overlap>.6)&(p.same_side==1)][['a','b']].values:adj[a].add(b);adj[b].add(a)
comp={}
for s in nodes:
    if s in comp:continue
    st=[s];comp[s]=s
    while st:
        for y in adj[st.pop()]:
            if y not in comp:comp[y]=s;st.append(y)
cname=np.array([comp[s] for s in S]);cu,cid=np.unique(cname,return_inverse=True)
def pc(I,J,mask,wt=None):
    m=np.isfinite(G[I])&np.isfinite(G[J])&mask;w=m.astype(float) if wt is None else m*wt;n=m.sum(1);sw=w.sum(1)
    x=np.nan_to_num(G[I]);y=np.nan_to_num(G[J])
    with np.errstate(all='ignore'):
        x=x-((w*x).sum(1)/sw)[:,None];y=y-((w*y).sum(1)/sw)[:,None];r=(w*x*y).sum(1)/np.sqrt((w*x*x).sum(1)*(w*y*y).sum(1))
    r[~np.isfinite(r)]=np.nan;return np.clip(r,-.95,.95),n
def wcor(x,y,w):
    x=x-np.average(x,weights=w);y=y-np.average(y,weights=w);return (w*x*y).sum()/np.sqrt((w*x*x).sum()*(w*y*y).sum())
def dem(z,w,s):
    z=z.copy()
    for k in(1,-1):
        if (s==k).any():z[s==k]-=np.average(z[s==k],weights=w[s==k])
    return z
q=lambda v:[round(float(x),3) for x in np.nanpercentile(v,[2.5,97.5])]
def two(I,J,m1,m2,a,b,sess=300):
    r1,n1=pc(I,J,m1);r2,n2=pc(I,J,m2);k=(n1>=a)&(n2>=b)&np.isfinite(r1)&np.isfinite(r2);I,J,r1,r2,n1,n2=[v[k] for v in(I,J,r1,r2,n1,n2)]
    m1=np.broadcast_to(m1,(len(k),len(dates)))[k];m2=np.broadcast_to(m2,(len(k),len(dates)))[k]
    z1,z2=np.arctanh(r1),np.arctanh(r2);w=1/(1/(n1-3)+1/(n2-3));s=sd[I]*sd[J];cs=[];ca=[];ds=[];tau=[];da=[]
    for _ in range(N):
        e=rng.exponential(size=len(cu));u=w*e[cid[I]]*e[cid[J]];cs.append(wcor(z1,z2,u));ca.append(wcor(dem(z1,u,s),dem(z2,u,s),u));tau.append(np.average((z1-np.average(z1,weights=u))*(z2-np.average(z2,weights=u)),weights=u))
    ts=[]
    for _ in range(sess):
        e=rng.exponential(size=len(dates));y1=np.arctanh(pc(I,J,m1,e)[0]);y2=np.arctanh(pc(I,J,m2,e)[0]);ds.append(wcor(y1,y2,w));da.append(wcor(dem(y1,w,s),dem(y2,w,s),w))
    hi=r1>=.5;t0=np.average((z1-np.average(z1,weights=w))*(z2-np.average(z2,weights=w)),weights=w)
    A=min(q(cs)[0],q(ds)[0]);B=max(q(cs)[1],q(ds)[1])
    return dict(pairs=int(k.sum()),setups=len(set(I)|set(J)),clusters=len(set(cid[I])|set(cid[J])),r=round(wcor(z1,z2,w),3),setup=q(cs),sess=q(ds),side_adj=round(wcor(dem(z1,w,s),dem(z2,w,s),w),3),sa_setup=q(ca),sa_sess=q(da),hi=[int(hi.sum()),round(np.average(r1[hi],weights=n1[hi]-3),3),round(np.average(r2[hi],weights=n2[hi]-3),3)],tau=round(t0,4),tau_rng=q(tau),simple_unweighted=round(np.corrcoef(z1,z2)[0,1],3))
I,J=np.triu_indices(len(S),1);E=dates<='2026-12-04';L=dates>='2026-12-07'
out['D1']=two(I,J,E,L,5,5)
c=np.isfinite(G[I])&np.isfinite(G[J])&E;o=np.cumsum(c,1)*c;h=out['split']=two(I,J,o%2==1,c&(o%2==0),5,5,120)
# common-day position alternation: random halves instead
def rel(tau,n):
    x,y=rng.standard_normal((2,30000,n));x-=x.mean(1)[:,None];y-=y.mean(1)[:,None];v=np.arctanh(np.clip((x*y).sum(1)/np.sqrt((x*x).sum(1)*(y*y).sum(1)),-.95,.95)).var();return round(tau/(tau+v),3)
h['rel']={n:[rel(max(x,0),n) for x in(h['tau'],h['tau_rng'][0],h['tau_rng'][1])] for n in(5,8,14,20,40)};h['best']={n:[round(x**.5,2) for x in v] for n,v in h['rel'].items()}
rs=[]
for _ in range(40):
    u=np.where(c,rng.random(c.shape),9);rk=u.argsort(1).argsort(1);n=c.sum(1);a=c&(rk<(n[:,None]+1)//2);r1,n1=pc(I,J,a);r2,n2=pc(I,J,c&~a);k=(n>=10)&(n2>=5)&np.isfinite(r1)&np.isfinite(r2);rs.append(wcor(np.arctanh(r1[k]),np.arctanh(r2[k]),n[k]-6.))
out['split_random_halves']=[round(np.mean(rs),3),q(rs)]
# D2
p=p[p.a.isin(pos)&p.b.isin(pos)].reset_index(drop=True);I=p.a.map(pos).values;J=p.b.map(pos).values;ov=p.overlap.values;s=p.same_side.values
days={d:i for i,d in enumerate(dates)};sets={}
for (a,d),v in t.groupby(['setup','date']).symbol:sets[(pos[a],days[d])]=frozenset(v)
tw=np.array([root(a)==root(b) for a,b in zip(p.a,p.b)])
gen=np.array([a.startswith('GEN') or b.startswith('GEN') for a,b in zip(p.a,p.b)])
B=[('0-20',-1,.2),('20-40',.2,.4),('40-60',.4,.6),('60+',.6,9)]
IB={};
def inter(rows,per):
    dd=np.where(per)[0];a=np.zeros((len(rows),len(dates)));b=a.copy()
    for x,k in enumerate(rows):
        for d in dd:
            A=sets.get((I[k],d));C=sets.get((J[k],d))
            if A and C:a[x,d]=len(A&C);b[x,d]=min(len(A),len(C))
    return a,b
def d2(per,side):
    r,n=pc(I,J,per);res={};bt={}
    for nm,lo,hi in B:
        k=np.where((n>=5)&np.isfinite(r)&(s==side)&(ov>lo)&(ov<=hi))[0]
        if len(k)<3:res[nm]=len(k);continue
        w=n[k]-3.;a,b=inter(k,per);A,BB=a.sum(1),b.sum(1);ci,cj=cid[I[k]],cid[J[k]];rr=r[k];x1=[];x2=[]
        r0=np.random.default_rng(5)
        for _ in range(N):
            e=r0.exponential(size=len(cu));u=e[ci]*e[cj];x1.append((u*w*rr).sum()/(u*w).sum());x2.append((u*A).sum()/(u*BB).sum())
        y1=[];y2=[];r0=np.random.default_rng(6)
        for _ in range(200):
            e=r0.exponential(size=len(dates));y1.append(np.average(np.nan_to_num(pc(I[k],J[k],per,e)[0]),weights=w));y2.append((a@e).sum()/(b@e).sum())
        d=dict(pairs=len(k),clusters=len(set(ci)|set(cj)),gen=int(gen[k].sum()),r=round(np.average(rr,weights=w),3),r_rng=[min(q(x1)[0],q(y1)[0]),max(q(x1)[1],q(y1)[1])],share=round(A.sum()/BB.sum(),3),share_rng=[min(q(x2)[0],q(y2)[0]),max(q(x2)[1],q(y2)[1])],share_median_pair=round(float(np.median(A/BB)),3),r_no_twins=round(np.average(rr[~tw[k]],weights=w[~tw[k]]),3) if (~tw[k]).any() else None)
        if nm in('60+','40-60') and side==1:
            cl=pd.DataFrame(dict(c=np.where(ci==cj,cu[ci],'x-'+cu[ci]+'/'+cu[cj]),wr=w*rr,w=w,A=A,B=BB)).groupby('c').sum();cl['r']=cl.wr/cl.w;cl['sh']=cl.A/cl.B
            loo=[((cl.wr.sum()-x.wr)/(cl.w.sum()-x.w),(cl.A.sum()-x.A)/(cl.B.sum()-x.B)) for x in cl.itertuples()]
            ld=[np.nanmean(np.average(np.nan_to_num(pc(I[k],J[k],per&(np.arange(len(dates))!=q_))[0]),weights=w)) for q_ in np.where(per)[0]]
            d.update(equal_cluster_r=round(cl.r.mean(),3),equal_cluster_share=round(cl.sh.mean(),3),loo_r=[round(min(x[0] for x in loo),3),round(max(x[0] for x in loo),3)],loo_share=[round(min(x[1] for x in loo),3),round(max(x[1] for x in loo),3)],loo_day_r=[round(min(ld),3),round(max(ld),3)],top_weight=round(cl.w.max()/cl.w.sum(),2),pairs_no_dead_r=int((rr>=.5).sum()))
        res[nm]=d;bt[nm]=(x1,x2,y1,y2)
    for u,v in(('20-40','40-60'),('40-60','60+')):
        if u in bt and v in bt:
            D=[np.subtract(bt[v][i],bt[u][i]) for i in range(4)];res[f'step {u}->{v}']=dict(r=round(res[v]['r']-res[u]['r'],3),r_rng=[min(q(D[0])[0],q(D[2])[0]),max(q(D[0])[1],q(D[2])[1])],share=round(res[v]['share']-res[u]['share'],3),share_rng=[min(q(D[1])[0],q(D[3])[0]),max(q(D[1])[1],q(D[3])[1])])
    return res
AR=dates>='2026-12-02'
for nm,per in(('main',E),('arena',AR)):
    for sidev in(1,-1):out[f'D2_{nm}_{"same" if sidev==1 else "opp"}']=d2(per,sidev)
# detector
r,n=pc(I,J,E);k=np.where(n>=5)[0];a,b=inter(k,E);A,BB=a.sum(1),b.sum(1);ok=BB>=20;k=k[ok];sh=(A/np.where(BB>0,BB,1))[ok];sm=s[k]==1
out['detector']={c:[int((sm&(ov[k]>c)).sum()),int((sm&(ov[k]>c)&(sh>=.6)).sum()),int((sm&(sh>=.6)).sum())] for c in(.2,.3,.4,.5,.6,.7,.8)};out['ov_vs_share']=[round(np.corrcoef(ov[k],sh)[0,1],3),len(k),'same side',round(np.corrcoef(ov[k][sm],sh[sm])[0,1],3)]
m=sm&(ov[k]>.6)&(sh<.6);out['flagged_not_dup_share']=sorted(np.round(sh[m],2).tolist())
out['live_share_at_50pct']={c:[int((sm&(ov[k]>c)&(sh>=.5)).sum()),int((sm&(sh>=.5)).sum())] for c in(.4,.5,.6)}
x=(s==-1)&(ov>.6);out['opp60_pairs_any_days']=int(x.sum());out['opp60_n']=n[x].tolist()
b=pd.read_csv(W+'/signals_arena.csv.gz',low_memory=False);b=b[b.account!='graveyard'];out['arena_signals']=len(b);out['bucket']=b.bucket.value_counts().to_dict()
z=ss[(ss.account!='graveyard')&ss.setup.isin(old)];z=z[z.date<='2026-10-13'];out['already']=z.groupby('date').sig_already_in_symbol.sum().to_dict()
json.dump(out,open(O+'/results.json','w'),indent=1,default=str);print(json.dumps(out,default=str,indent=None).replace('"D','\n"D'))
