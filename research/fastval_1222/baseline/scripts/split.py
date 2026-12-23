import pandas as pd, numpy as np, json
P=pd.read_csv('setups.csv')
rng=np.random.default_rng(20261222)
names=P.setup.tolist()
for it in range(100000):
    h=set(rng.choice(len(P),8,replace=False))
    H=P.iloc[sorted(h)]
    if (H.side=='long').sum()!=3 or (H.avg_r>0).sum()!=3: continue
    ok=True
    for m,g in P.groupby('macro'):
        k=H.macro.eq(m).sum()
        if k>len(g)/2: ok=False
    if not ok: continue
    share=H.replay_window_trades.sum()/P.replay_window_trades.sum()
    if not .25<=share<=.40: continue
    if H.trades.sum()/P.trades.sum()<.2: continue
    break
hold=H.setup.tolist(); cal=[n for n in names if n not in hold]
json.dump({"seed":20261222,"draw":it,"rule":"random 8 of 24, accepted when: 3 long, 3 with avg R>0, no family with more than half its members in hold-out, hold-out share of replay-window trades 25-40%, of all trades >= 20%. First accepted draw.",
 "calibration":cal,"holdout":hold,"note":"Nobody may tune, fit or select on the hold-out setups. Score hold-out once per method, after its PREREG."},open('split.json','w'),indent=1)
P['split']=np.where(P.setup.isin(hold),'holdout','calibration'); P.to_csv('setups.csv',index=False)
print(it); print(P[['setup','split','side','macro','sessions','trades','avg_r']].sort_values('split').to_string())
