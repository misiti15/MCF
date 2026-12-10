import sys; sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/scripts')
from score import stats, load
import pandas as pd, numpy as np
X = load(True)
X.to_pickle('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/vA_X.pkl')
print(X.shape, X.sim_split.value_counts().to_dict())
print('date range', X.groupby('sim_split').date.agg(['min','max']))
L = X[X.side>0]
for sp in ('FIT','VALIDATE','LIVE'):
    g=L[L.sim_split==sp]; print(sp, 'tod<950 share', (g.tod<950).mean(), 'tod==950', (g.tod==950).mean(), 'or nan', g.or_range_atr.isna().mean())
lv = pd.read_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/pack/live_trades.csv.gz', low_memory=False)
print([c for c in lv.columns if 'time' in c or 'ts' in c][:20])
