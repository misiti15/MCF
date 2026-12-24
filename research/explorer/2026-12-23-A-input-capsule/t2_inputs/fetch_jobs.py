import json,subprocess,pandas as pd,os
from concurrent.futures import ThreadPoolExecutor
D=pd.read_csv('trade_runs.csv'); D=D[D['min']>5]
def get(i):
    f=f'jobs/{i}.json'
    if not os.path.exists(f):
        r=subprocess.run(['gh','api',f'repos/misiti15/MCF/actions/runs/{i}/jobs?per_page=50&filter=all'],capture_output=True,text=True)
        if r.returncode: print(i,r.stderr[:100]); return
        open(f,'w').write(r.stdout)
with ThreadPoolExecutor(3) as e: list(e.map(get,D.id))
rows=[]
for i,sha in zip(D.id,D.sha):
    try: d=json.load(open(f'jobs/{i}.json'))
    except Exception: continue
    for j in d['jobs']:
        st={s['name']:s for s in j.get('steps') or []}
        t=st.get('Trade') or {}; p=st.get('Pre-market prep (universe + priors)') or {}; sv=st.get("Save today's priors") or {}
        rows.append(dict(run=i,job=j['id'],name=j['name'],concl=j['conclusion'],sha=sha[:9],jstart=j['started_at'],jend=j['completed_at'],tstart=t.get('started_at'),tend=t.get('completed_at'),tconcl=t.get('conclusion'),prep=p.get('conclusion'),prep_s=p.get('started_at'),prep_e=p.get('completed_at')))
J=pd.DataFrame(rows)
for c in ('jstart','jend','tstart','tend','prep_s','prep_e'): J[c]=pd.to_datetime(J[c]).dt.tz_convert('America/New_York')
J.to_csv('trade_jobs.csv',index=False)
T=J[(J.tconcl.notna())&(J.tconcl!='skipped')].copy(); T['day']=T.tstart.dt.date.astype(str); T['acc']=T.name.str.extract(r'\((\w+)\)')
T=T.sort_values(['acc','tstart']); print(len(T), T.tconcl.value_counts().to_dict(), T.prep.value_counts().to_dict())
g=T.groupby('day').agg(jobs=('job','size'),accts=('acc','nunique'),shas=('sha',lambda x:list(dict.fromkeys(x))),first=('tstart',lambda x:x.min().strftime('%H:%M')),last_first=('tstart','min'),preps=('prep',lambda x:(x=='success').sum()))
print(g.drop(columns='last_first').to_string())
