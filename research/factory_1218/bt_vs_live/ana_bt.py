import pandas as pd, numpy as np, sys, glob, json
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/bt_vs_live'
sys.path.insert(0,W); from ana_lib import *
L=pd.read_csv(W+'/live_per_setup.csv')
lt=pd.read_parquet(W+'/live_trades.parquet')
se={}
for s,g in lt.groupby('strategy'):
    d=g.groupby('date').r.sum(); n=len(g); k=len(d)
    se[s]= (d.std(ddof=1)*np.sqrt(k)/n) if k>=3 else g.r.std()/np.sqrt(n)   # SE of avg R, day-clustered
L['live_se']=L.setup.map(se)
inv=pd.read_csv(W+'/setups.csv')
B=pd.concat(pd.read_parquet(p) for p in sorted(glob.glob(W+'/bt/sig_*.parquet')))
B['date']=B.date.astype(str); B=B[B.date<='2026-10-05']
LOCK=('2024-11-01','2025-02-28'); assert not B.date.between(*LOCK).any()
months=sorted(B.date.str[:7].unique()); print('bt months',len(months),months[0],months[-1],'trades',len(B))
nsess=B.date.nunique()
rows=[]
for s,g in B.groupby('setup'):
    d=g.groupby('date').r.agg(['sum','size']); n=len(g); k=len(d); tot=g.r.sum()
    bd=d['sum'].idxmax()
    tr=g[g.date<='2025-12-31'].r; va=g[g.date>'2025-12-31'].r
    h1=g[g.date<'2025-10-01'].r; h2=g[g.date>='2025-10-01'].r
    rec=g[g.date>='2026-07-01'].r
    rows.append(dict(setup=s,bt_n=n,bt_days=k,bt_avg=tot/n,bt_t=(d['sum'].mean()/(d['sum'].std(ddof=1)/np.sqrt(k))) if k>=3 else np.nan,
      bt_wo_best=(tot-d.loc[bd,'sum'])/(n-d.loc[bd,'size']) if n>d.loc[bd,'size'] else np.nan,
      bt_best_share=d['sum'].max()/tot if tot>0 else np.nan,
      bt_train=tr.mean(),bt_valid=va.mean(),bt_agree=int(tr.mean()>0 and va.mean()>0),bt_tv_min=min(tr.mean(),va.mean()),
      bt_h1=h1.mean(),bt_h2=h2.mean(),bt_recent=rec.mean(),bt_cost=g.cost.mean(),bt_avg_2xcost=tot/n-g.cost.mean(),
      bt_per_day=n/nsess,bt_green=(d['sum']>0).mean(),bt_win=(g.r>0).mean(),bt_target_share=(g.kind==2).mean()))
BT=pd.DataFrame(rows); BT.to_csv(W+'/bt_per_setup.csv',index=False)
D=L.merge(BT,on='setup').merge(inv[['setup','geom','refire']],on='setup',how='left')
D['tod']=pd.cut(D.entry_hhmm_med,[0,1030,1200,1400,2400],labels=['09:50-10:30','10:30-12:00','12:00-14:00','14:00+'])
D['freq']=pd.qcut(D.live_per_day,3,labels=['low','mid','high'])
D['bt_shrunk']=D.bt_n/(D.bt_n+150)*D.bt_avg+150/(D.bt_n+150)*(-0.10)
D['haircut']=D.live_avg-D.bt_avg
D.to_csv(W+'/bt_vs_live.csv',index=False)
res={}
print(HDR)
for c,lab in [('bt_avg','2-year backtest avg R (rerun 12-18)'),('bt_valid','  VALID 2026-01..10-05 only'),('bt_train','  TRAIN 2024-10..2025-12 only'),('bt_recent','  last ~3 months 07..10-05'),('bt_wo_best','  avg R w/o best day'),('bt_avg_2xcost','  avg R at 2x costs')]:
    o=summary(D,c,lab); res[c]=o; print(fmt(o))
print('\nnon-graveyard-dominated only (gy_share<0.5):'); print(fmt(summary(D[D.gy_share<0.5],'bt_avg','bt avg, live mostly outside GY')))
print(fmt(summary(D[D.live_n>=100],'bt_avg','bt avg, live n>=100')))
feats=['bt_avg','bt_t','bt_train','bt_valid','bt_agree','bt_tv_min','bt_wo_best','bt_best_share','bt_h1','bt_h2','bt_recent','bt_cost','bt_avg_2xcost','bt_n','bt_per_day','bt_green','bt_win','bt_target_share','bt_shrunk']
F=[]
for f in feats:
    x=D[f].to_numpy(float)
    F.append(dict(feature=f,rho_avg=spear(x,D.live_avg.to_numpy(float)),ci=tuple(np.round(boot(lambda q: spear(q[f].to_numpy(float),q.live_avg.to_numpy(float)),D,1000),3)),
       rho_wo=spear(x,D.live_wo_best.to_numpy(float)),rho_dayt=spear(x,D.live_day_t.to_numpy(float))))
F=pd.DataFrame(F); print(F.round(3).to_string()); F.to_csv(W+'/bt_features.csv',index=False)
# haircut breakdowns
def brk(col):
    g=D.groupby(col,observed=True)
    return g.apply(lambda q: pd.Series({'setups':len(q),'bt_avg':q.bt_avg.mean(),'live_avg':q.live_avg.mean(),'haircut':q.haircut.mean(),
        'haircut_ci':tuple(np.round(boot(lambda z: z.haircut.mean(),q,1000),3)) if len(q)>=5 else '',
        'rho':spear(q.bt_avg.to_numpy(float),q.live_avg.to_numpy(float)) if len(q)>=8 else np.nan,'live_pos':(q.live_avg>0).mean()}),include_groups=False)
fam=D.family.where(D.family.isin(D.family.value_counts()[lambda v:v>=4].index),'other')
D['fam']=fam
out={}
for col in ['fam','side','tod','freq','geom']:
    t=brk(col); out[col]=t; print('\n==',col); print(t.round(3).to_string())
pd.concat(out).to_csv(W+'/bt_haircut_breakdown.csv')
# hit table by bt bucket
D['bt_bucket']=pd.cut(D.bt_avg,[-9,-0.10,-0.05,0,0.05,9],labels=['<=-0.10','-0.10..-0.05','-0.05..0','0..+0.05','>+0.05'])
hb=D.groupby('bt_bucket',observed=True).apply(lambda q: pd.Series({'setups':len(q),'live_trades':q.live_n.sum(),'bt_avg':q.bt_avg.mean(),'live_avg_mean':q.live_avg.mean(),
   'live_avg_tradew':np.average(q.live_avg,weights=q.live_n),'live_pos':(q.live_avg>0).mean(),'live_wo_pos':(q.live_wo_best>0).mean(),
   'c3bar2_shrunk_pos':((q.live_n/(q.live_n+150)*q.live_avg+150/(q.live_n+150)*-0.10)>0).mean()}),include_groups=False)
print(hb.round(3).to_string()); hb.to_csv(W+'/bt_bucket_table.csv')
# calibrated mapping: random-effects meta-regression live = a + b*bt + u (tau^2) + e (se^2)
def remeta(x,y,s2):
    X=np.c_[np.ones_like(x),x]; tau2=0.01
    for _ in range(500):
        w=1/(s2+tau2); beta=np.linalg.solve(X.T@(X*w[:,None]),X.T@(w*y)); r=y-X@beta
        t_new=max(0.0,np.sum(w**2*(r**2-s2))/np.sum(w**2))
        if abs(t_new-tau2)<1e-10: break
        tau2=0.5*tau2+0.5*t_new
    cov=np.linalg.inv(X.T@(X*(1/(s2+tau2))[:,None]))
    return beta,cov,tau2
m=D.dropna(subset=['bt_avg','live_avg','live_se'])
x=m.bt_avg.to_numpy(float); y=m.live_avg.to_numpy(float); s2=m.live_se.to_numpy(float)**2
beta,cov,tau2=remeta(x,y,s2)
bb=[]
for _ in range(1000):
    i=RNG.integers(0,len(m),len(m)); b_,_,_=remeta(x[i],y[i],s2[i]); bb.append(b_)
bb=np.array(bb)
print('\nmapping: live = %.4f + %.3f*bt ; tau(true setup spread)=%.3f'%(beta[0],beta[1],np.sqrt(tau2)), 'boot CI a',np.percentile(bb[:,0],[2.5,97.5]).round(3),'b',np.percentile(bb[:,1],[2.5,97.5]).round(3))
grid=[-0.15,-0.10,-0.05,0.0,0.05,0.10,0.15,0.20]
MAP=[]
for g_ in grid:
    mu=beta[0]+beta[1]*g_; sef=np.sqrt(np.array([1,g_])@cov@np.array([1,g_])); sd=np.sqrt(sef**2+tau2)
    pp=1-stats.norm.cdf(0,mu,sd)
    MAP.append(dict(bt_avg=g_,expected_live_avg=mu,fit_se=sef,pred_sd=sd,lo80=mu-1.2816*sd,hi80=mu+1.2816*sd,p_true_live_pos=pp,
        boot_mu_lo=np.percentile(bb[:,0]+bb[:,1]*g_,2.5),boot_mu_hi=np.percentile(bb[:,0]+bb[:,1]*g_,97.5)))
MAP=pd.DataFrame(MAP); print(MAP.round(3).to_string()); MAP.to_csv(W+'/bt_to_live_mapping.csv',index=False)
json.dump(dict(a=beta[0],b=beta[1],tau=float(np.sqrt(tau2)),a_ci=list(np.percentile(bb[:,0],[2.5,97.5])),b_ci=list(np.percentile(bb[:,1],[2.5,97.5])),n=len(m)),open(W+'/mapping.json','w'),indent=1)
# same mapping, side-specific intercept
for sd_ in ['long','short']:
    q=m[m.side==sd_]; b2,c2,t2=remeta(q.bt_avg.to_numpy(float),q.live_avg.to_numpy(float),q.live_se.to_numpy(float)**2)
    print(sd_, len(q), 'a=%.3f b=%.3f tau=%.3f'%(b2[0],b2[1],np.sqrt(t2)))
print('live mean se',m.live_se.median(),'raw sd live_avg',m.live_avg.std())

for sd_ in ['long','short']:
    q=D[D.side==sd_]; print(sd_,'rho',round(spear(q.bt_avg.to_numpy(float),q.live_avg.to_numpy(float)),3),boot(lambda z: spear(z.bt_avg.to_numpy(float),z.live_avg.to_numpy(float)),q,1000),
      'rho 2xcost',round(spear(q.bt_avg_2xcost.to_numpy(float),q.live_avg.to_numpy(float)),3),'hit bt>0',(q[q.bt_avg>0].live_avg>0).mean(),(q.bt_avg>0).sum(),'base',(q.live_avg>0).mean())
