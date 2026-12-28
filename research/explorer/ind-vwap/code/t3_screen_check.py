import pandas as pd,numpy as np,glob,os
S="/tmp/claude-0/-home-user-MCF/a3db7355-2583-5b8a-b6fb-4b4827fd46c3/scratchpad/"
t=pd.concat([pd.read_parquet(f) for f in glob.glob(S+'screen/ck/*.sig')]); have={os.path.basename(f)[:-8] for f in glob.glob(S+'bars1/*.parquet')}
q=t[t.symbol.isin(have)&t.geom.isin(['t05s1','t1s1','t1s05','hold'])].sample(400,random_state=1); G={'t05s1':(.5,1),'t1s1':(1,1),'t1s05':(1,.5),'hold':(99,1)}; o=[]
for r in q.itertuples():
    b=pd.read_parquet(S+f'bars1/{r.symbol}.parquet'); b=b.tz_convert('America/New_York') if b.index.tz is not None else b; d=b[b.index.strftime('%Y-%m-%d')==r.date]; m=d.index.hour*60+d.index.minute; d=d[(m>=570)&(m<960)]; m=np.asarray(d.index.hour*60+d.index.minute); T=r.tod//100*60+r.tod%100
    p=d[m<T]; tp=(p.high+p.low+p.close)/3; w=np.average(tp,weights=p.volume); sd=np.sqrt(np.average((tp-w)**2,weights=p.volume)); e=p.close.iloc[-1]-w; atr=e/r.v_datr
    R=.25*atr; up,dn=G[r.geom]; c=p.close.iloc[-1]; f=d[(m>=T)&(m<955)]; x=None
    for h,l in zip(f.high,f.low):
        if (l<=c-dn*R if r.side==1 else h>=c+dn*R): x=-dn;break
        if (h>=c+up*R if r.side==1 else l<=c-up*R): x=up;break
    if x is None: x=r.side*(f.close.iloc[-1]-c)/R
    o.append((r.v_sd,np.clip(e/sd,-8,8),r.r,x))
o=np.array(o); print('v_sd max diff',np.nanmax(abs(o[:,0]-o[:,1])),np.nanmedian(abs(o[:,0]-o[:,1])),'corr',np.corrcoef(o[:,0],o[:,1])[0,1]); ok=np.isfinite(o).all(1); print('R corr vs own 1-min path',np.corrcoef(o[ok,2],o[ok,3])[0,1],'mean gross-net',(o[ok,3]-o[ok,2]).mean(),(o[ok,3]-o[ok,2]>.6).mean(),(o[ok,3]-o[ok,2]<-.1).mean())
# independent slope: within-setup demeaning by dummies, v_sd USES
R=pd.read_csv('/home/user/ie/research/explorer/ind-vwap/results/t3_live_rules.csv').set_index('setup').group; u=t[t.setup.map(R)=='USES'].copy(); u['x']=u.v_sd*u.side; u=u[u.groupby('setup').r.transform('size')>=20]
z=u.groupby('setup').x.transform(lambda s:(s-s.mean())/s.std()).clip(-5,5); z-=z.groupby(u.setup).transform('mean'); print('slope',(z*u.r).sum()/(z*z).sum(),len(u))
rng=np.random.default_rng(0); D=pd.DataFrame(dict(n=(z*u.r),d=z*z,date=u.date)).groupby('date').sum().to_numpy(); bs=[(lambda k:D[k,0].sum()/D[k,1].sum())(rng.integers(0,len(D),len(D))) for _ in range(4000)]; print('boot CI',np.percentile(bs,[2.5,97.5]))
s=pd.read_csv('live_setups.csv').setup.unique(); print('not run',len(set(s)-set(t.setup)),'live-only')
