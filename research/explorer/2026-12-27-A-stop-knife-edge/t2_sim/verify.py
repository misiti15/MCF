"""A16 T2 cross-check: latch polls recomputed by joins, without sim.py. Educational only - not financial advice."""
import pandas as pd,numpy as np
D="/tmp/claude-0/-home-user-MCF/489e6e9e-3102-50b2-8dee-df5f315b49a9/scratchpad/data/"
r=pd.read_csv('days.csv.gz');K=['account','date','setup']
w=r.pivot_table(index=K,columns='version',values='latch_i');a=w[['R0','S5']]
print('S5 latch vs R0: same',(a.R0==a.S5).sum(),'diff',(a.R0!=a.S5).sum());print(a[a.R0!=a.S5].to_string()[:3500])
c=pd.read_csv('changed_lots.csv')
print(c[(c.setup.str.startswith('GEN-261021-02-BarRng'))&(c.date=='2026-12-10')].to_string()[:3500])
z=r[r.version.isin(['R0','S1-','S1+','S2-','S2+','S3-','S3+'])&(r.covered==1)&(r.knife==1)].groupby(K).total_r.agg(['min','max',np.ptp]).sort_values('ptp').tail(12);print(z)
q=r[(r.version=='R0')].set_index(K).loc[z.index][['latch_et','vmin','live_total_r','live_n']];print(q)
# independent: closed-form latch per version from raw parquet, no added-trade feed, via merge
p=pd.read_parquet(D+'paths.parquet');s=pd.read_parquet(D+'signals.parquet');q=pd.read_parquet(D+'polls.parquet').sort_values(['account','t']);q['i']=q.groupby(['account','date']).cumcount()
s['t']=pd.to_datetime(s.ts,utc=True,format='ISO8601').dt.floor('s').astype(p.t.dtype);s=s.rename(columns={'day':'date'}).merge(q[['account','date','t','i']],on=['account','date','t'])
bad=('burst brake','not shortable','split-tape','position mismatch','missed','same setup','shorts disabled','halted','price below minimum','daily loss limit','scaled loss limit','shock-v','before ')
rs=s.reason.fillna('');rc=s[~rs.str.startswith(bad)][['account','date','i']].drop_duplicates().assign(rc=True)
p=p.merge(q[['account','date','t','i']],on=['account','date','t']).merge(rc,on=['account','date','i'],how='left');p['rc']=p.rc.eq(True)
p['v']=np.where((p.account!='gen')&(p.date>'2026-12-02'),p.closed+p.open,p.closed);p=p.rename(columns={'strategy':'setup'})
s=s.rename(columns={'strategy':'setup'});L=s[(s.status=='submitted')|rs.str.startswith('setup daily loss limit')];L=L.assign(ref=L.reason.fillna('').str.startswith('setup daily'))
tr=pd.read_parquet(D+'trades.parquet')[['account','broker_order_id']].drop_duplicates();L=L.merge(tr.assign(tr=1),on=['account','broker_order_id'],how='left')
print('submitted without trade',(~L.ref&L.tr.isna()).sum())
for v,d in {'S2-':-.1,'S3-':-.25,'S4-':-.5,'S2+':.1,'S3+':.25,'S4+':.5}.items():
    e=p[((p.v+d<=-2)&p.rc)|(p.closed+d<=-2)].groupby(K).i.min().rename('e')
    m=L.merge(e.reset_index(),on=K,how='left');m['e']=m.e.fillna(1e9)
    print(v,'removed days',m[~m.ref&(m.i>=m.e)&m.tr.notna()].groupby(K).ngroups,'lots',(~m.ref&(m.i>=m.e)&m.tr.notna()).sum(),'raw released signals (no feed)',(m.ref&(m.i<m.e)).sum(),'sim',r[r.version==v][['n_removed','n_added','n_released_masked','n_released_notrade','n_released_repeat']].sum().tolist())
