"""Educational only - not financial advice. Pre-ARENA blocked entries by band, own code."""
import sys,json,os
import pandas as pd,numpy as np
W=sys.argv[1];s=pd.read_csv(W+'/setup_sessions.csv.gz',low_memory=False);f=s.groupby('setup').date.min();s=s[(s.account!='graveyard')&s.setup.map(f).lt('2026-12-07')]
traded=set(pd.read_csv(W+'/trades.csv.gz',low_memory=False).query("account!='graveyard'").setup);s=s[s.setup.isin(traded)]
p=pd.read_parquet(W+'/pairs.parquet');p=p[(p.n_a>=30)&(p.n_b>=30)][['a','b','same_side','overlap']];p=pd.concat([p,p.rename(columns={'a':'b','b':'a'})])
out={}
for nm,side,col,lo,hi in(('already',1,'sig_already_in_symbol','2026-10-06','2026-10-13'),('twin',1,'sig_twin','2026-10-20','2026-11-10'),('opposite',-1,'sig_opposite_side','2026-10-13','2026-12-04')):
    x=s[(s.date>=lo)&(s.date<=hi)];m=x[['date','account','setup']].merge(x[['date','account','setup']],on=['date','account']).merge(p[p.same_side==side],left_on=['setup_x','setup_y'],right_on=['a','b'])
    t=m.groupby(['date','account','setup_x']).overlap.max().rename('o').reset_index().rename(columns={'setup_x':'setup'});x=x.merge(t);x['band']=pd.cut(x.o,[-1,.2,.4,.6,9]).astype(str)
    g=x.groupby('band').agg(sig=('signals','sum'),bl=(col,'sum'),setups=('setup','nunique'));g['pct']=(100*g.bl/g.sig).round(2);out[nm]=g.to_dict('index')
    if nm=='already':y=x[x.date!='2026-10-12'].groupby('band').agg(sig=('signals','sum'),bl=(col,'sum'));out['already_without_1012']=y.to_dict('index')
json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/results3.json','w'),indent=1);[print(k,v) for k,v in out.items()]
