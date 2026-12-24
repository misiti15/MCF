from base import *
import gzip,math
a=json.load(open('../t4_dispatch/results.json'))
print('author empties',{k:(v.get('empty_runs'),v.get('empty_min')) for k,v in a['runner_minutes']['by_workflow'].items()})
print('author by_trigger',a['by_trigger']); print({k:a['caps'][k] for k in ('2026-12-07',)})
print('watchdog wait author',a['concurrency']['watchdog_job_runner_wait_all'])
# options-watch
c=collections.Counter()
for r in Wall:
    if r['name']!='options-watch': continue
    for j in J.get(r['id'],[]):
        st={s[0]:s for s in j['steps']}; rn=[s for n,s in st.items() if n.startswith('Run (')]
        c[(trig(r),rn[0][1] if rn else None,st.get('Save state',[0,None])[1])]+=1
print('options-watch',c)
def ub(k,n):
    lo,hi=0,1
    for _ in range(60):
        m=(lo+hi)/2
        if sum(math.comb(n,i)*m**i*(1-m)**(n-i) for i in range(k+1))>.05: lo=m
        else: hi=m
    return round(lo,4)
print('ub 0/10,0/16,0/24,0/30,1/17,2/17',[ub(*x) for x in((0,10),(0,16),(0,24),(0,30),(1,17),(2,17))])
# queue definition: any job of the run, vs earlier RUN of same wf still running, busy only for same-name
iv=collections.defaultdict(list)
for r in Wall:
    for j in J.get(r['id'],[]):
        if j['steps']: iv[r['name'],j['name']].append((t(j['started_at']),t(j['completed_at']),r['id']))
v=collections.defaultdict(list);fs=[]
for r in Wall:
    js=[j for j in J.get(r['id'],[]) if j['steps']]
    if not js: continue
    b=any(x<=r['c']<y and i!=r['id'] for j in J[r['id']] for x,y,i in iv[r['name'],j['name']])
    m=[j for j in js if j['name'] not in('eod-start','hunch-start')]
    for lab,z in(('allj',js),('main',m)):
        if z and not b: v[trig(r),lab].append((min(t(j['started_at']) for j in z)-r['c']).total_seconds())
for k,x in v.items():
    y=sorted(x); print(k,S(x),'nearest-rank p90/p99',y[math.ceil(.9*len(y))-1],y[math.ceil(.99*len(y))-1])
# hits by day of job checkout failure any workflow
for r in Wall:
    for j in J.get(r['id'],[]):
        if j['conclusion'] in('failure','startup_failure'): print(r['c'],r['name'],trig(r),j['name'],[s[0] for s in j['steps'] if s[1]=='failure'])
r2=[r for r in W if r['name']=='watchdog' and r['d']=='2026-12-02']; x=[r['c'] for r in r2 if trig(r)=='bot']
print('12-02 wd sends', [z.strftime('%H:%M') for z in x][:20],'first <8min', next(b for a_,b in zip(x,x[1:]) if (b-a_).total_seconds()<420), 'others', [(r['c'],trig(r)) for r in r2 if trig(r)!='bot'])
for d in days: 
    y=[r['c'] for r in W if r['name']=='watchdog' and r['d']==d and trig(r)=='bot']; print(d,sum((q_-p).total_seconds()<480 for p,q_ in zip(y,y[1:])),end=' ')
print(); print('Nov hunch bot',collections.Counter(str(r['conclusion']) for r in runs if r['name']=='hunch' and r['d']<'2026-12-01' and trig(r)=='bot'))
nj=json.load(gzip.open('../t4_dispatch/nov_trade_jobs.json.gz'))
for r in runs:
    if r['name']=='trade' and r['d']=='2026-11-11' and str(r['id']) in nj: print(r['id'],r['c'],trig(r),[(j['name'],j['conclusion'],j['started_at'],j['completed_at'],[s[0] for s in j['steps'] if s[1]=='failure']) for j in nj[str(r['id'])]])
