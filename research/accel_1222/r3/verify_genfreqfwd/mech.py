import pandas as pd, numpy as np, sys
from scipy.stats import spearmanr
A=sys.argv[1]
ss=pd.read_csv(A+'/truth/setup_sessions.csv'); ss=ss[ss.date<='2026-12-21']
sd=ss.groupby(['setup','date']).agg(seated=('seated','max'),active=('active','max')).reset_index(); sd=sd[sd.seated==1]
gs=pd.read_csv(A+'/r2/activerate/gen_screen.csv').set_index('setup')
first=sd.groupby('setup').date.min()
new=first[(first>='2026-11-15')&first.index.str.startswith('GEN')&first.index.isin(gs.index)]
rows=[]
for s in new.index:
    g=sd[sd.setup==s].sort_values('date').head(20)
    if len(g)>=7: rows.append((s,len(g),g.active.mean(),gs.loc[s,'screen_day_rate']+0.0339,gs.loc[s,'window'],gs.loc[s,'side']))
D=pd.DataFrame(rows,columns=['s','S','rate','P','w','side'])
print(len(D), spearmanr(D.P,D.rate).correlation, np.polyfit(D.P,D.rate,1)[0])
# label overlap: share of these setups' seat-sessions inside arena window used for offset
lab=sd[sd.setup.isin(D.s)]
print('share of label dates >= 12-02', (lab.date>='2026-12-02').mean())
# sensitivity: offset estimated only pre-ARENA (-0.034) -> bias
for off in [0.0339,-0.0342]:
    P=D.P-0.0339+off; print('off',off,'bias',(P-D.rate).mean(),'MAE',(P-D.rate).abs().mean())
