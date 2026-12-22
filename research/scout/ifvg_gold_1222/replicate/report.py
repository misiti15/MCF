import pandas as pd,numpy as np
from stats import st,tab
pd.set_option('display.width',200); pd.set_option('display.float_format',lambda x:f'{x:.3f}')
allv={}
for v in ['P0','V1','V2','V3','V4','V5']:
    d=pd.read_pickle(f'trades_{v}.pkl'); tr=d[d.skip.isna()&d.R.notna()]
    allv[v]=st(tr.R); allv[v]['skips']=dict(d.skip.value_counts())
    allv[v]['exits']=dict(tr.ex.value_counts())
print(pd.DataFrame(allv).T)
d=pd.read_pickle('trades_P0.pkl'); t=d[d.skip.isna()&d.R.notna()].copy().sort_values('sess')
t['year']=t.sess.dt.year; t['q']=t.sess.dt.to_period('Q'); t['m']=t.sess.dt.to_period('M')
t['wd']=t.sess.dt.day_name().str[:3]; t['side_']=t.side.map({1:'long',-1:'short'})
t['gap_atr']=t.gap/t.atr; t['risk_atr']=t.risk/t.atr
print('\nYEAR');print(tab(t,'year','year'))
print('\nQUARTER');print(tab(t,'q','q')[['n','avgR','win','pf','totR']])
print('\nOct-Dec 2025/2026');print(tab(t[t.sess.dt.month>=10],'m','m'))
print('\nSIDE');print(tab(t,'side_','side'))
print('\nWEEKDAY');print(tab(t,'wd','wd'))
for c,bins in [('gap',[0,0.5,1,2,4,1e9]),('gap_atr',[0,.02,.05,.1,.2,9]),('risk',[0,3,5,8,12,20,1e9]),('risk_atr',[0,.1,.15,.2,.3,.5,9]),('mins',[0,30,60,120,240,480,1e9])]:
    t[c+'_b']=pd.cut(t[c],bins); print('\n',c);print(tab(t,c+'_b',c)[['n','avgR','wo1','t','win','pf','totR']])
h=len(t)//2; print('\nHALVES'); print(pd.DataFrame([st(t.R.iloc[:h]),st(t.R.iloc[h:])],index=[f'H1 to {t.sess.iloc[h-1].date()}','H2']))
# rolling 6-month windows (half-year buckets)
t['h6']=t.sess.dt.year.astype(str)+np.where(t.sess.dt.month<=6,'H1','H2')
print('\n6-MONTH');print(tab(t,'h6','h6')[['n','avgR','wo1','t','win','pf','totR','maxDD']])
rs=t.set_index('sess').R.rolling('182D').mean()
print('\nrolling 182D avgR: min %.3f max %.3f, share of windows >0: %.2f'%(rs.iloc[30:].min(),rs.iloc[30:].max(),(rs.iloc[30:]>0).mean()))
print('\nexits',t.ex.value_counts().to_dict(),' median risk $',t.risk.median(),' median mins',t.mins.median())
t.to_csv('trades_P0.csv',index=False)
