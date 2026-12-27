"""Educational only — not financial advice. A13 amendment item 6 (skeptic ran it; the tracks had left it out). Live signal-day in the home account against Shadow signal-day in Testing A's lane. Never pooled. argv1 = Testing A journal.db"""
import sqlite3,sys,json,pandas as pd,io,contextlib
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import recount as rc
s=rc.s; c=sqlite3.connect(sys.argv[1])
x=pd.read_sql("select day,strategy,symbol,status,info from signals where run_id=3 and day between '2026-12-02' and '2026-12-22'",c)
m=x[x.status=='shadow_session']; lane={(a,b) for a,b,i in zip(m.day,m.strategy,m['info']) if json.loads(i).get('mode')=='only'}
q=x[x.status!='shadow_session']; sh=set(zip(q.day,q.strategy))
y=s[[k in lane for k in zip(s.date,s.setup)]].copy(); y['shadow']=[k in sh for k in zip(y.date,y.setup)]
R={'note':'Educational only — not financial advice. Live against Shadow, never pooled','sessions':int(y.date.nunique()),'lane_slots_all':len(lane)}
for g,n in((True,'gen'),(False,'testing_A_H')):
    z=y[y.G==g]; R[n]=dict(setup_days=len(z),setups=int(z.setup.nunique()),both=int((z.sd&z.shadow).sum()),live_only=int((z.sd&~z.shadow).sum()),shadow_only=int((~z.sd&z.shadow).sum()),neither=int((~z.sd&~z.shadow).sum()),shadow_sig_with_trigger=int((z.shadow&z.td).sum()),live_only_list=z[z.sd&~z.shadow][['date','account','setup']].astype(str).values.tolist(),shadow_only_list=z[~z.sd&z.shadow][['date','account','setup']].astype(str).values.tolist())
print(json.dumps(R,indent=1)); json.dump(R,open(__file__.replace('item6.py','item6.json'),'w'),indent=1)
