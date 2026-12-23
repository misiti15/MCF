import pandas as pd,sys,re,json
sys.path.insert(0,'_code')
from mcf.research.shadow_calib import family_of
T=pd.read_parquet('_all_live.parquet')
def macro(s):
    f=family_of(s)
    for p in ['CWT14','CWT12','CWT13','L3','GEN','NM','LIQ','ULT']:
        if f.startswith(p): return p
    if f.startswith('RW'): return 'RW'
    if f.startswith('MF'): return 'MF'
    if f.startswith('NS'): return 'NS'
    if f.startswith('ST'): return 'ST'
    if f.startswith('heat_fade'): return 'heat_fade'
    if f.startswith('exhaustion'): return 'exhaustion'
    return f
def stats(x):
    d=x.groupby('date')['r'].sum(); best=d.idxmax()
    rest=x[x.date!=best]
    return pd.Series({'sessions':x.date.nunique(),'trades':len(x),'avg_r':x.r.mean(),'total_r':x.r.sum(),
      'avg_r_wo_best_day':rest.r.mean() if len(rest) else float('nan'),'best_day_share':d.max()/x.r.sum() if x.r.sum()>0 else float('nan'),
      'side':'long' if x.side.mean()>0 else 'short','accounts':','.join(sorted(set(x.account))),
      'first_day':x.date.min(),'last_day':x.date.max(),
      'replay_window_days':x.date[(x.date>='2026-11-17')&(x.date<='2026-12-17')&(x.account!='graveyard')].nunique(),
      'replay_window_trades':int(((x.date>='2026-11-17')&(x.date<='2026-12-17')&(x.account!='graveyard')).sum()),
      'shadow_window_days':x.date[(x.date>='2026-11-17')].nunique()})
s=T.groupby('setup').apply(stats)
s['family']=[family_of(x) for x in s.index]; s['macro']=[macro(x) for x in s.index]
s=s[s.sessions>=15]
s['score']=s.sessions.rank(pct=True)+s.trades.rank(pct=True)
s=s.sort_values('score',ascending=False)
cap={'CWT14':4,'RW':4,'L3':2,'heat_fade':2,'MF':3,'NS':2,'GEN':3,'ST':2,'CWT12':1,'CWT13':1,'exhaustion':1,'LIQ':1,'NM':1,'ULT':1,'intraday_momentum':1}
pick=[];cnt={};roots=set()
for name,r in s.iterrows():
    root=re.sub(r'-(FD|WB\d+|RQa-\d+)$','',re.sub(r'-WB\d+$','',name))
    if root in roots: continue
    if r.replay_window_days<6 or r.replay_window_trades<20: continue
    c=cnt.get(r.macro,0)
    if c>=cap.get(r.macro,1): continue
    pick.append(name);cnt[r.macro]=c+1;roots.add(root)
    if len(pick)==24: break
for name,r in s.iterrows():
    if len(pick)>=24: break
    root=re.sub(r'-(FD|WB\d+|RQa-\d+)$','',re.sub(r'-WB\d+$','',name))
    if name in pick or root in roots or r.replay_window_days<6 or r.replay_window_trades<20: continue
    pick.append(name);roots.add(root);cnt[r.macro]=cnt.get(r.macro,0)+1
P=s.loc[pick].drop(columns='score')
P.index.name='setup'
P.to_csv('setups.csv')
pd.set_option('display.width',300);pd.set_option('display.max_colwidth',60)
print(P[['sessions','trades','avg_r','avg_r_wo_best_day','side','macro','accounts','replay_window_days','replay_window_trades']].round(3).to_string())
print(cnt, (P.side=='long').sum())
