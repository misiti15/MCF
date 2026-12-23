import sys, numpy as np, pandas as pd
from scipy.stats import fisher_exact, mannwhitneyu
A='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel'
sys.path.insert(0,A+'/truth'); import truth
D=pd.read_pickle('D.pkl'); ss,tr=truth.load()
st=ss[(ss.account!='graveyard')&(ss.seated==1)].groupby('setup').agg(seat=('seated','size'),r_test=('r','sum'))
D=D.join(st,on='setup'); D[['seat','r_test']]=D[['seat','r_test']].fillna(0)
for part in ['fit','test']:
    d=D[D.part==part]
    print(part,'seats all',d.seat.sum(),'S2 refused',d.seat[d.S2].sum(),'BAD',d.seat[d.S2&d.bad].sum(),'notBAD',d.seat[d.S2&d.vd&~d.bad].sum(),'R refused',round(d.r_test[d.S2].sum(),1),'kept',round(d.r_test[~d.S2].sum(),1))
    s=d[d.trades>=30]; k=s.avg_r[~s.S2]; r=s.avg_r[s.S2]
    rng=np.random.default_rng(1); bs=[rng.choice(k.values,len(k)).mean()-rng.choice(r.values,len(r)).mean() for _ in range(5000)]
    print('  n30',len(s),'kept',len(k),round(k.mean(),4),'ref',len(r),round(r.mean(),4),'diff',round(k.mean()-r.mean(),4),np.percentile(bs,[2.5,97.5]).round(3),
          'median diff',round(k.median()-r.median(),4),'MWU p',round(mannwhitneyu(k,r,alternative='greater').pvalue,4))
    # trade-weighted / drop top kept
    print('  kept setups:',s[~s.S2][['setup','side','bt_avg','avg_r','trades','verdict']].sort_values('avg_r').to_string())
# shorts only: bt>0 vs bt<=0 vs missing
for part in ['fit','test','all']:
    d=D[D.vd&(D.side=='short')] if part=='all' else D[D.vd&(D.side=='short')&(D.part==part)]
    g=np.where(d.bt_avg.isna(),'NA',np.where(d.bt_avg>0,'pos','neg'))
    print(part, pd.crosstab(g,d.bad).to_dict())
# long side: missing bt for verdicted by missingness
d=D[D.vd]; print('bt missing vs bad (verdicted):',pd.crosstab(d.bt_avg.isna(),d.bad).to_dict())
print('verdicted setups w/o bt, trades:',d[d.bt_avg.isna()][['first_seat','reps_met_date']].describe().to_string() if False else d[d.bt_avg.isna()].reps_met_date.describe())
