import sqlite3,sys,pandas as pd
sys.path.insert(0,'/home/user/MCF')
from mcf.costs import with_cost_r
NM={'mcf-data':'H','mcf-data-testing':'G','mcf-data-testing2':'A','mcf-data-explore1':'B','mcf-data-livelab':'C','mcf-data-testingd':'D','mcf-data-testinge':'E','mcf-data-testingf':'F','mcf-data-gen':'Gen'}
fs=[]
for b,a in NM.items():
    c=sqlite3.connect('jr/'+b+'.db')
    df=pd.read_sql("select * from trades where run_id=1 and exit_time is not null",c); df['acct']=a; fs.append(df)
df=with_cost_r(pd.concat(fs,ignore_index=True)); df=df[df.r_multiple.notna()].copy(); df['R']=df.r_multiple
df.to_pickle('t.pkl'); print(df.columns.tolist()); print(df.date.min(),df.date.max(),len(df))
