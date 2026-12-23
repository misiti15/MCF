import pandas as pd, numpy as np, json, math, sys
from scipy.stats import spearmanr
A=sys.argv[1]; F=A+'/r3/genfreqfwd'
ss=pd.read_csv(A+'/truth/setup_sessions.csv'); print('max date',ss.date.max())
ss=ss[ss.date<='2026-12-21']
gs=pd.read_csv(A+'/r2/activerate/gen_screen.csv'); print(gs.columns.tolist()[:30], len(gs))
sd=ss.groupby(['setup','date']).agg(seated=('seated','max'),active=('active','max')).reset_index(); sd=sd[sd.seated==1]
ar=sd[sd.date>='2026-12-02'].groupby('setup').agg(S=('active','size'),A=('active','sum')); ar['rate']=ar.A/ar.S
g=gs.merge(ar,left_on='setup',right_index=True); g=g[(g.S>=5)&g.screen_day_rate.notna()]
d=g.rate-g.screen_day_rate; print('OFFSET',np.median(d),len(g),d.mean())
# independent check of screen_day_rate = screen_days / sessions?
print(gs[['setup','screen_n','screen_days','screen_day_rate','screen_per_day']].head())
print('days/rate ratio', (gs.screen_days/gs.screen_day_rate).describe())
ga=sd[(sd.date>='2026-12-02')&sd.setup.str.startswith('GEN')]
print('all-GEN arena rate', ga.active.mean(), len(ga), ga.setup.nunique())
# pre-ARENA offset to show era sensitivity
pr=sd[sd.date<'2026-12-02'].groupby('setup').agg(S=('active','size'),A=('active','sum')); pr['rate']=pr.A/pr.S
h=gs.merge(pr,left_on='setup',right_index=True); h=h[h.S>=5]; print('pre-ARENA offset',np.median(h.rate-h.screen_day_rate),len(h))
# within-arena: Spearman screen_day_rate vs arena rate
print('spearman in-arena (S>=5)',spearmanr(g.screen_day_rate,g.rate).correlation, 'S>=7', spearmanr(g[g.S>=7].screen_day_rate,g[g.S>=7].rate).correlation)
# baseline vs predictor MAE in-sample
w=dict(zip(gs.setup,gs.window)); s=dict(zip(gs.setup,gs.side))
L=[json.loads(x) for x in open(F+'/ledger/genfreq-2026-12-22.jsonl')]
led=pd.DataFrame(L); print(led.cohort.value_counts().to_dict(), led.groupby('dr_src').P_rate.agg(['min','max','std','count']))
ex=led[led.cohort!='POOL'].merge(ar,left_on='candidate',right_index=True)
ex=ex[ex.S>=5]
print('EXIST/UNSEATED in-sample n',len(ex),'MAE P',(ex.P_rate-ex.rate).abs().mean(),'MAE Bfs',(ex.B_fs-ex.rate).abs().mean(),'MAE const .348',(0.348-ex.rate).abs().mean())
# check P_rate = dr+offset
print('max |P-(dr+off)|', (led.P_rate-(led.dr+led.offset).clip(.01,.99)).abs().max())
# MAP check
m=gs[gs.screen_day_rate.notna()&(gs.screen_per_day>0)]
lg=lambda p: np.log(np.clip(p,.005,.995)/(1-np.clip(p,.005,.995)))
c=np.polyfit(np.log(m.screen_per_day),lg(m.screen_day_rate),1); print('MAP b,a',c)
mp=1/(1+np.exp(-(c[1]+c[0]*np.log(m.screen_per_day)))); print('map spearman',spearmanr(mp,m.screen_day_rate).correlation)
# how informative is pool P_rate vs Bfs? correlation between pool P_rate and screen per_day
po=led[led.cohort=='POOL']; print('pool P_rate quantiles',po.P_rate.quantile([0,.1,.5,.9,1]).round(3).tolist(),'Bfs range',po.B_fs.min(),po.B_fs.max())
# would mapped predictor beat B_fs in-sample on gen_screen setups? use mapped dr for EXIST rows
ex2=gs.merge(ar,left_on='setup',right_index=True); ex2=ex2[ex2.S>=5]
ex2['Pm']=(1/(1+np.exp(-(c[1]+c[0]*np.log(ex2.screen_per_day.clip(lower=1e-6)))))+0.0339)
bf=dict(zip(led.candidate,led.B_fs)); ex2['B']=ex2.setup.map(bf)
e3=ex2.dropna(subset=['B'])
print('mapped-predictor in-sample n',len(e3),'spearman',spearmanr(e3.Pm,e3.rate).correlation,'MAE',(e3.Pm-e3.rate).abs().mean(),'MAE B',(e3.B-e3.rate).abs().mean())
