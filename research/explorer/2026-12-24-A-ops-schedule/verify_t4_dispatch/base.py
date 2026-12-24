import json,collections
from datetime import datetime,timedelta
R='/tmp/claude-0/-home-user-MCF/97712e3b-2813-5d1c-a216-a305a07e7acf/scratchpad/raw/'
def t(s): return datetime.strptime(s,'%Y-%m-%dT%H:%M:%SZ')-timedelta(hours=5) if s else None
runs=json.load(open(R+'runs.json')); J={x['run_id']:x['jobs'] for x in json.load(open(R+'jobs.json'))}
polls=json.load(open(R+'polls.json'))
for r in runs: r['c']=t(r['created_at']); r['d']=r['c'].strftime('%Y-%m-%d')
runs.sort(key=lambda r:r['c'])
days=[f'2026-12-{d:02d}' for d in range(1,24) if datetime(2026,12,d).weekday()<5]
def trig(r):
    if r['event']=='workflow_dispatch': return 'bot' if r['actor']=='github-actions[bot]' else 'user'
    return r['event']
W=[r for r in runs if r['d'] in days]
Wall=[r for r in runs if '2026-12-01'<=r['d']<='2026-12-23']
AC=dict(primary='H',testing='G',testing2='A',explore1='B',livelab='C',testingd='D',testinge='E',testingf='F',gen='GEN',graveyard='GY')
def q(v,p):
    v=sorted(v); 
    if not v: return None
    i=(len(v)-1)*p; a=int(i); return round(v[a]+(v[min(a+1,len(v)-1)]-v[a])*(i-a),1)
def S(v): return dict(n=len(v),med=q(v,.5),p90=q(v,.9),p99=q(v,.99),max=max(v) if v else None)
