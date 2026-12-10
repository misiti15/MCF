import pandas as pd, numpy as np
PK='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/pack'
lv=pd.read_csv(PK+'/live_trades.csv.gz',low_memory=False); lv=lv[lv.dup_first==True]
bt=pd.read_csv(PK+'/bt_trades.csv.gz',usecols=['setup','geom','time_stop_min','sim_split','r_lr8','book_proxy_ok'],low_memory=False)
g=bt.groupby('setup').agg(geom=('geom','first'),tsm=('time_stop_min','first'),nbt=('r_lr8','size'))
et=pd.to_datetime(lv.entry_time,utc=True,errors='coerce'); xt=pd.to_datetime(lv.exit_time,utc=True,errors='coerce')
lv['hold']=(xt-et).dt.total_seconds()/60
rows=[]
for s,x in lv.groupby('setup'):
    m=x.mfe_r; r=x.r_lr8
    rows.append(dict(setup=s[:40],n=len(x),avg=r.mean().round(3),mfe_med=m.median().round(2),
      p_mfe05=(m>=.5).mean().round(2),p_mfe1=(m>=1).mean().round(2),p_mfe2=(m>=2).mean().round(2),
      gb1=((m>=1)&(r<.25)).sum()/max((m>=1).sum(),1),gb05=((m>=.5)&(r<0)).sum()/max((m>=.5).sum(),1),
      giveback=round((m-r)[m>=1].mean(),2), mae_med=x.mae_r.median().round(2),
      winMAE6=((r>0)&(x.mae_r<=-.6)).sum()/max((r>0).sum(),1),
      stop=(x.exit_reason.astype(str).str.contains('stop')).mean().round(2),
      tgt=(x.exit_reason.astype(str).str.contains('target|tgt')).mean().round(2),
      hold_med=x.hold.median().round(0), r_hold_corr=round(np.corrcoef(x.hold.fillna(0),r)[0,1],2),
      top_reason=x.exit_reason.astype(str).value_counts().index[0]))
P=pd.DataFrame(rows)
full=pd.Series({k:k for k in g.index})
P['geom']=[g.geom.get(next((k for k in g.index if k.startswith(s)),None),'?') if True else '' for s in P.setup]
P['tsm']=[g.tsm.get(next((k for k in g.index if k.startswith(s)),None),np.nan) for s in P.setup]
pd.set_option('display.width',300); pd.set_option('display.max_columns',40)
P[['gb1','gb05','winMAE6']]=P[['gb1','gb05','winMAE6']].round(2)
print(P.to_string(index=False))
print(lv.exit_reason.value_counts().head(20))
