from base import *
NOJ={'setup-freeze','pages build and deployment'}
for lab,X in(('weekday sessions',W),('all days 12-01..23',Wall)):
    print(lab,len(X))
    for k in('bot','user','workflow_run','schedule'):
        x=[r for r in X if trig(r)==k and r['name'] not in NOJ]
        print(' ',k,len(x),collections.Counter(str(r['conclusion'])+'/'+r['status'] for r in x))
print('bot non success:')
for r in W:
    if trig(r) in('bot','user','workflow_run') and r['conclusion'] not in('success','cancelled','skipped') : print(' ',r['id'],r['name'],trig(r),r['created_at'],r['c'],r['status'],r['conclusion'],len(J.get(r['id'],[])),[ (j['name'],[s[0] for s in j['steps'] if s[1]=='failure']) for j in J.get(r['id'],[]) if j['conclusion']=='failure'][:3])
print('cancelled bot by wf',collections.Counter((r['name'],trig(r)) for r in W if r['conclusion']=='cancelled'))
# created -> first job start
R0=collections.defaultdict(list);R1=collections.defaultdict(list)
# not queued = no job of an earlier run of same workflow still running at creation with same job name
byw=collections.defaultdict(list)
for r in W:
    js=[j for j in J.get(r['id'],[]) if j['steps'] and j['started_at']]
    if js: byw[r['name']].append((r['c'],{j['name']:(t(j['started_at']),t(j['completed_at'])) for j in js},r))
for w,L in byw.items():
    for i,(c,js,r) in enumerate(L):
        s=min(v[0] for v in js.values()); w8=(s-c).total_seconds()
        f=min(js,key=lambda n:js[n][0])
        busy=any(any(b[0]<=s and b[1]>c+timedelta(seconds=0) for n,b in L[k][1].items()) for k in range(max(0,i-40),i))
        R0[trig(r)].append(w8)
        if not busy: R1[trig(r)].append(w8)
for k in R0: print('created->first job',k,'all',S(R0[k]),'notqueued',S(R1[k]))
print('=== watchdog')
def et(h): return h.strftime('%H:%M:%S')
tot=0;g20=0;late=0;cap=0;wait=[]
for d in days:
    b=[r for r in W if r['name']=='watchdog' and r['d']==d]; bot=[r for r in b if trig(r)=='bot']
    runs_=[]
    for r in b:
        ss=[t(s[2]) for j in J.get(r['id'],[]) if j['name'].startswith('watch') for s in j['steps'] if s[0].startswith('Watchdog (mode') and s[1]=='success']
        for j in J.get(r['id'],[]):
            if j['steps'] and j['started_at']: wait.append((t(j['started_at'])-t(j['created_at'])).total_seconds())
        if ss: runs_.append(min(ss))
        if ss and '15:58'<=et(max(ss))<='16:06': late+=1
    z=datetime.strptime(d,'%Y-%m-%d'); A=z+timedelta(hours=9,minutes=35);B=z+timedelta(hours=16,minutes=5)
    pts=[A]+sorted(x for x in runs_ if A<=x<=B)+[B]
    g=[((y-x).total_seconds()/60,et(x),et(y)) for x,y in zip(pts,pts[1:])]
    big=[(round(a),x,y) for a,x,y in g if a>20]; tot+=sum(a for a,x,y in g if a>20); g20+=bool(big)
    print(d,'bot',len(bot),'45th',et(bot[44]['c']) if len(bot)>44 else None,'last bot',et(bot[-1]['c']) if bot else None,'last check',et(pts[-2]),'gaps>20',big)
print('sessions gap>20',g20,round(tot),'late checks',late); print('watchdog wait',S(wait))
for w in('trade','hunch','eod','watchdog'): print(w,collections.Counter(collections.Counter(r['d'] for r in W if r['name']==w and trig(r)=='bot').values()))
print('=== concurrency / minutes / empty')
mins=collections.Counter();pk=[];at=[]
for d in days:
    ev=[]
    for r in runs:
        if abs((r['c']-datetime.strptime(d,'%Y-%m-%d')).total_seconds())>2*86400: continue
        for j in J.get(r['id'],[]):
            if j['steps'] and j['started_at'] and j['completed_at']:
                a,b=t(j['started_at']),t(j['completed_at'])
                if a.strftime('%Y-%m-%d')==d and b>a: ev+= [(a,1),(b,-1)]
    ev.sort(key=lambda x:(x[0],x[1])); c=0;m=0;T=0;last=None
    for x,k in ev:
        if c>=20: T+=(x-last).total_seconds()
        c+=k;last=x;m=max(m,c)
    pk.append(m);at.append(round(T/60,1))
print('peak',pk,'min>=20',at,'med',q(at,.5))
nj=0;emp=collections.Counter();em=0
MAIN={'trade':'Trade'}
sig=collections.Counter()
for r in W:
    if r['id'] not in J: continue
    for j in J[r['id']]:
        if j['steps'] and j['started_at'] and j['completed_at']: mins[r['name']]+=(t(j['completed_at'])-t(j['started_at'])).total_seconds()/60
    if any(j['steps'] for j in J[r['id']]): nj+=1
print('runs with jobs',nj,'runs in J',sum(r['id'] in J for r in W));print('min',round(sum(mins.values())),{k:round(v) for k,v in mins.items()})
