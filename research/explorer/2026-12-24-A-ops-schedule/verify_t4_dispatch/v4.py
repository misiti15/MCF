from base import *
import gzip,sys
# all-days totals
m=0;n=0;emp=collections.Counter();em=0
# own "empty": every job has only bookkeeping steps: no non-skipped step beyond window/keys/setup; judged by a work step list
WORK={'trade':['Trade'],'watchdog':['Watchdog (mode','Hunch start check'],'hunch':['Shadow loop'],'session-guard':['Guard ('],'borrow-record':['Record (read-only'],'compass':['Record the compass','Nightly conditional'],
'options-watch':['Run ('],'longhold':['Plan','Mark','Submit'],'eod':['Build and email'],'store-bars':['Build and upload'],'primary-candidates':['Build docs'],'tags1':['Tag fresh'],'discover':['Mine'],}
cx=collections.Counter();tw=collections.Counter()
for r in Wall:
    js=J.get(r['id'])
    if js is None: continue
    tw[r['name']]+=1
    d=sum((t(j['completed_at'])-t(j['started_at'])).total_seconds()/60 for j in js if j['steps'] and j['started_at'] and j['completed_at']); m+=d
    n+=1
    if not any(j['steps'] for j in js): cx['never ran']+=1; continue
    w=any(s[0].startswith(p) and s[1] not in('skipped',None) for j in js for s in j['steps'] for p in WORK.get(r['name'],['']))
    if r['name'] not in WORK: continue
    if not w: emp[r['name']]+=1; em+=d
print('runs',n,'min',round(m),'empty',sum(emp.values()),round(em),emp,cx,tw)
# waits
for lab,f in(('watch only',lambda x:x.startswith('watch (')),('all',lambda x:True)):
    v=[(t(j['started_at'])-t(j['created_at'])).total_seconds() for r in W if r['name']=='watchdog' and r['c'].strftime('%H:%M')<'16:06' and r['c'].strftime('%H:%M')>='09:30' for j in J.get(r['id'],[]) if j['steps'] and f(j['name'])]
    print(lab,S(v))
# per account first polls and sends
P={}
for a,d,h,*_ in polls: P[d,a]=min(P.get((d,a),'99'),h)
for d in days: 
    v=[P[d,a] for a in AC.values()]; print(d,min(v),max(v),end=' | ')
# per-account watchdog gaps
print()
G=collections.Counter();mx=collections.defaultdict(float);tt=collections.Counter()
for d in days:
  for a in AC:
    z=datetime.strptime(d,'%Y-%m-%d'); A=z+timedelta(hours=9,minutes=35);B=z+timedelta(hours=16,minutes=5)
    x=[t(s[2]) for r in W if r['name']=='watchdog' and r['d']==d for j in J.get(r['id'],[]) if j['name']==f'watch ({a})' for s in j['steps'] if s[0].startswith('Watchdog (mode') and s[1]=='success']
    p=[A]+sorted(y for y in x if A<=y<=B)+[B]
    g=[(v-u).total_seconds()/60 for u,v in zip(p,p[1:])]; g=[y for y in g if y>20]
    if g: G[d]+=1; tt[a]+=sum(g)
print('accts with gap>20 per day',dict(G)); print({k:round(v) for k,v in tt.items()})
# slow bot dispatches
for r in W:
    js=[j for j in J.get(r['id'],[]) if j['steps']]
    if trig(r)in('bot','workflow_run') and js:
        s=(min(t(j['started_at']) for j in js)-r['c']).total_seconds()
        if s>50 and not (r['name']=='trade'): print(r['name'],trig(r),r['c'],s,end='; ')
print()
# all relays Nov
nj=json.load(gzip.open('../t4_dispatch/nov_trade_jobs.json.gz')); print(type(nj),len(nj)); 
it=nj if isinstance(nj,list) else [dict(run_id=int(k),jobs=v) for k,v in nj.items()]
for x in it: J.setdefault(x['run_id'],x['jobs'])
for r in runs:
    if r['name']!='trade' or r['d']>='2026-12-01': continue
    js=J.get(r['id']); s=[j for j in js or [] if j['name'].startswith('session') and j['steps']]
    st=sorted(t(j['started_at']) for j in s);en=sorted(t(j['completed_at']) for j in s)
    k=sum(1 for j in s for q_ in j['steps'] if q_[0]=='Trade' and q_[1] not in('skipped',None))
    if trig(r)=='bot' or k: print(r['d'],r['c'].strftime('%H:%M:%S'),trig(r),r['conclusion'],'jobs' if js is not None else 'NOJOBS',len(s),'trade',k,[z.strftime('%H:%M:%S') for z in (st[:1]+st[-1:]+en[:1]+en[-1:])])
