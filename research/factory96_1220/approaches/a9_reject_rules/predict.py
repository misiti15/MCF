"""a9_reject_rules: asymmetric vetting. Reads shared/features.csv, writes predictions.csv next to this script.
REJECT_0 (pre-live): long AND 2-year backtest avg R w/o best day <= 0 -> BAD (0 live sessions)
REJECT_5 (5 live sessions): day-clustered t of the first 5 live sessions <= -1.0 -> BAD
ACCEPT_5: short AND e5 avg > 0.2 AND e5 w/o best > 0.1 -> GOOD (did NOT survive CV; low trust)
otherwise MIXED = undecided -> keep live testing. Educational only - not financial advice."""
import os, sys, json, pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from rules import tier
SH='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared'
P=json.load(open(os.path.join(H,'params.json')))['tiers']
f=pd.read_csv(os.path.join(SH,'features.csv')).set_index('setup')
t=tier(f)
lab={'REJECT_0':'BAD','REJECT_5':'BAD','ACCEPT_5':'GOOD','UNDECIDED':'MIXED'}
ek=sum(f[f'e{k}_n'].notna().astype(int) for k in range(1,6))
uses=ek.where(t!='REJECT_0',0).clip(0,5)
out=pd.DataFrame({'setup':f.index,'p_good':[P[x]['p_good_oof'] for x in t],'pred_label':[lab[x] for x in t],
    'pred_avg_r':[P[x]['pred_avg_r'] for x in t],'uses_live_sessions':uses.values.astype(int),'tier':t.values})
out.to_csv(os.path.join(H,'predictions.csv'),index=False)
print(out.tier.value_counts().to_dict())
