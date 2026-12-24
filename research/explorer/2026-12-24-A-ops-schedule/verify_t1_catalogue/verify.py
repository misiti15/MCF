"""Independent recount of T1. usage: verify.py <scratchpad> (raw/*.json, v1/*.tsv from GitHub GETs)"""
import json,sys,csv,glob,re,collections as C
from datetime import datetime as D,timedelta as TD
S=sys.argv[1]; V=S+'/v1/'
ET=lambda z:D.strptime(z,'%Y-%m-%dT%H:%M:%SZ')-TD(hours=5)
days=[f'2026-12-{d:02d}' for d in range(1,24) if D(2026,12,d).weekday()<5]
at=lambda d,h:D.fromisoformat(d+' '+(h if len(h)>5 else h+':00'))
R={x['id']:x for x in json.load(open(S+'/raw/runs.json'))}
J={x['run_id']:x['jobs'] for x in json.load(open(S+'/raw/jobs.json'))}
def trig(r): return {'schedule':'cron','workflow_run':'chained'}.get(r['event'],'bot' if r['actor']=='github-actions[bot]' else 'user')
W=C.defaultdict(list)
for i,r in R.items():
    r['c']=ET(r['created_at']); r['t']=trig(r); r['jobs']=J.get(i,[])
    if r['c']>=D(2026,12,1): W[r['name']].append(r)
for w in W.values(): w.sort(key=lambda r:r['c'])
def step(j,pre,ok=('success',)):
    for n,c,s,e in j['steps']:
        if n.startswith(pre) and c in ok and s: return ET(s),(ET(e) if e else None)
out={}
def P(k,v): out[k]=v; print(k,':',v)
# --- trade start
AC=dict(zip('H G A B C D E F GEN GY'.split(),'primary testing testing2 explore1 livelab testingd testinge testingf gen graveyard'.split()))
fp={}
for a,d,t,*_ in json.load(open(S+'/raw/polls.json')):
    x=at(d,t); fp[(d,a)]=min(fp.get((d,a),x),x)
tj=C.defaultdict(list)
for r in W['trade']:
    for j in r['jobs']:
        if j['name'].startswith('session'):
            s=step(j,'Trade',('success','failure','cancelled',None))
            if s: tj[j['name'][9:-1]].append((s[0],ET(j['completed_at']) if j['completed_at'] else None,r))
srv=C.Counter()
for d in days:
    f=[fp[(d,a)] for a in AC]; last=max(f)
    who=C.Counter()
    for a,k in AC.items():
        c=[x for x in tj[k] if x[0]<=fp[(d,a)] and x[0].date()==fp[(d,a)].date()]
        s=c[-1]; who[s[2]['t'],s[2]['c'].strftime('%H:%M:%S'),]+=1
        b='ontime' if fp[(d,a)]<=at(d,'09:31') else 'late_ok' if fp[(d,a)]<=at(d,'09:50') else 'late'
        srv[b,s[2]['t']]+=1
    ts=max(x[0] for k in AC.values() for x in tj[k] if x[0].date()==last.date() and x[0]<=last)
    # successor: another trade run created before the first job of the day stops
    lead=[]
    for k in AC.values():
        c=sorted([x for x in tj[k] if x[0].date()==last.date()],key=lambda x:x[0]); 
        nxt=[r['c'] for r in W['trade'] if r['c']>c[0][2]['c'] and r['c'].date()==last.date() and r['id']!=c[0][2]['id']]
        # successor that really ran
        ran=c[1][2]['c'] if len(c)>1 else None
        lead.append((c[0][1]-ran).total_seconds()/60 if ran else None)
    P('trade '+d,[min(f).strftime('%H:%M:%S'),last.strftime('%H:%M:%S'),dict(who),'last Trade step',ts.strftime('%H:%M:%S'),'min lead',None if None in lead else round(min(lead),1)])
P('trade starts',dict(srv))
g=lambda n:[r for r in W[n]]
fnd=lambda n,d,pre,lo,hi,ok=('success',):[(s[0],r['t'],r['c'],r['id'],s[1]) for r in W[n] for j in r['jobs'] for s in [step(j,pre,ok)] if s and at(d,lo)<=s[0]<=at(d,hi)]
fm=lambda x:x.strftime('%m-%d %H:%M:%S')
# guard
srvd=0;tot=0;gs=[]
for d in days:
    g_=fnd('session-guard',d,'Guard','08:40','15:30'); gs+=[fm(x[0]) for x in g_]
    for k in range(41):
        s=at(d,'08:43')+TD(minutes=10*k); tot+=1; srvd+=any(s<=x[0]<=s+TD(minutes=10) for x in g_)
P('guard',(srvd,tot,gs))
# watchdog
okc=0;blind=C.Counter();caps={};sess=0;bl=C.Counter(); nocap={}
for d in days:
    bot=[r for r in W['watchdog'] if r['c'].date()==at(d,'09:00').date() and r['t']=='bot']
    b=sorted(r['c'] for r in bot); caps[d]=(len(b),b[-1].strftime('%H:%M') if b else None); allok=True;mx=0
    for a in AC.values():
        t=sorted(s[0] for r in W['watchdog'] for j in r['jobs'] if j['name']==f'watch ({a})' for s in [step(j,'Watchdog')] if s and at(d,'09:35')<=s[0]<=at(d,'16:05:59'))
        p=[at(d,'09:35')]+t+[at(d,'16:05')]
        gaps=[((y-x).total_seconds()/60,x,y) for x,y in zip(p,p[1:]) if (y-x).total_seconds()>1200]
        if not gaps: okc+=1
        else: allok=False
        bl[d]+=sum(q[0] for q in gaps)/10; mx=max([mx]+[q[0] for q in gaps])
        c45=b[44] if len(b)>=45 else None
        if c45: blind[d]+=sum(q[0] for q in gaps if q[2]>c45+TD(minutes=8))/10
    sess+=allok; print(d,caps[d],'45th',b[44].strftime('%H:%M') if len(b)>44 else None,'gap>20 min/acct',round(bl[d]),'after cap',round(blind[d]),'max',round(mx))
P('watchdog ok acct-sess',(okc,sess,'capped before 16:05:',sum(v[0]>=45 for v in caps.values()),'blind total',round(sum(bl.values())),'after 45th dispatch',round(sum(blind.values()))))
# borrow
rd=lambda b:[l.rstrip('\n').split('\t') for l in open(V+f'c_{b}.tsv')]
bo={l[1][-10:]:ET(l[0]) for l in rd('mcf-data-borrow')}
P('borrow',{d:(fm(bo[d]) if d in bo else None) for d in days})
once=C.Counter(); det=C.defaultdict(dict)
for d in days:
    det['borrow'][d]=None
    x=min(fnd('hunch',d,'Shadow loop','09:00','16:00',('success','failure','cancelled',None)))
    det['hunch'][d]=(x[0]<=at(d,'09:50'),x[1],fm(x[0]),'created '+fm(x[2]))
    # compass cond
for l in rd('mcf-data-compass'):
    m=re.match(r'compass cond stats (\S+)',l[1])
    if m and m[1] in days:
        t=ET(l[0]); d=m[1]
        runs=[(s[0],r['t'],r['c']) for r in W['compass'] for j in r['jobs'] for s in [step(j,'Nightly')] if s and s[0]-TD(seconds=2)<=t<=(s[1] or s[0])+TD(seconds=2)]
        wf=fnd('compass',d,'Nightly','16:00','19:00')
        det['compass_after'][d]=(t<=at(d,'19:00'),runs[0][1] if runs else 'outside',fm(t),'wf runs by 19:00:',[(fm(q[0]),q[1]) for q in wf])
as_={l.split('\t')[0][5:15]:l.split('\t') for l in open(V+'assets.tsv') if l.startswith('1min')}
for d in days:
    t=ET(as_[d][1]); mb=int(as_[d][2])/1e6
    run=[(r['t'],fm(r['c'])) for r in W['store-bars'] for j in r['jobs'] for s in [step(j,'Build and')] if s and s[0]<=t<=s[1]+TD(seconds=5)]
    det['store'][d]=(at(d,'16:00')<=t<=at(d,'19:00'),run[0][0] if run else 'outside',fm(t),round(mb,1),run)
    for nm,wf,pre,hi in(('tags','tags1','Save tags','19:47'),('primcand','primary-candidates','Save','19:00')):
        q=fnd(wf,d,pre,'15:55','23:59'); 
        det[nm][d]=(bool(q) and q[0][0]<=at(d,hi),q[0][1] if q else None,[(fm(z[0]),z[1],'created '+fm(z[2])) for z in q])
    q=fnd('longhold',d,'Plan / mark','16:30','23:59')
    det['lh_eve'][d]=(bool(q) and q[0][0]<=at(d,'19:20'),q[0][1] if q else None,[(fm(z[0]),z[1]) for z in q][:3],len(q))
br={'H':'mcf-data','G':'mcf-data-testing','A':'mcf-data-testing2','B':'mcf-data-explore1','C':'mcf-data-livelab','D':'mcf-data-testingd','E':'mcf-data-testinge','F':'mcf-data-testingf','GEN':'mcf-data-gen','GY':'mcf-data-graveyard'}
eo=C.Counter();ed=C.defaultdict(set);early=[];dup=0
for a,b in br.items():
    cs=sorted(ET(l[0]) for l in rd(b) if l[1]=='EOD report')
    for d in days:
        c=[x for x in cs if at(d,'15:45')<=x<=at(d,'23:59')]
        r=[r_ for r_ in W['eod'] for j in r_['jobs'] if AC[a] in j['name'] for s in [step(j,'Save the report')] if s and s[0]<=c[0]<=s[1]+TD(seconds=3)] if c else []
        eo[bool(c) and c[0]<=at(d,'16:45'),r[0]['t'] if r else None]+=1; dup+=max(0,len(c)-1)
        if r: ed[d].add(r[0]['t'])
        e=[x[1] for x in tj[AC[a]] if x[1] and x[1].date()==at(d,'09:00').date()]
        if c and c[0]<max(e): early.append((d,a,fm(c[0]),fm(max(e))))
P('eod',(dict(eo),'extra',dup,'before last trade job completed',len(early),early[:12]))
for d in days: det['eod'][d]=(True,'/'.join(ed[d]))
for k,v in det.items():
    if k=='borrow':continue
    print('==',k,sum(bool(x[0]) for x in v.values()),'of',len(v),dict(C.Counter(x[1] for x in v.values() if x[0])))
    if k!='eod':
        for d,x in v.items(): print('  ',d,x)
# compass marks
cm=C.Counter();by=C.Counter()
for d in days:
    try: rows={r['T']:r for r in csv.DictReader(open(V+f'comp/{d}.csv'))}
    except FileNotFoundError: rows={}
    for k in range(25):
        T=(at(d,'09:45')+TD(minutes=15*k)).strftime('%H:%M'); r=rows.get(T)
        if not r: cm['missing']+=1; by[d]+=1; continue
        late=(D.strptime(r['computed_at'][:16],'%Y-%m-%d %H:%M')-at(d,T)).total_seconds()/60
        q='le15' if late<=15 else 'gt15'; cm[q,'bf' if r['backfilled'] in('1','True','true','1.0') else 'live']+=1
P('compass marks',(dict(cm),dict(by)))
# options
ow=[];ALL=[]
for r in W['options-watch']:
    for j in r['jobs']:
        s=step(j,'Run (market',('success','failure')); sv=step(j,'Save state',('success',))
        if s: 
            ALL.append((s[0],r['t'],bool(sv)))
            if s[0].strftime('%Y-%m-%d') in days and D.strptime('09:44','%H:%M').time()<=s[0].time()<=D.strptime('12:05','%H:%M').time(): ow.append((fm(s[0]),r['t'],bool(sv),r['id']))
P('options in window',(len(ow),C.Counter((x[1],x[2]) for x in ow),len({x[0][:5] for x in ow}),sorted({x[0][:5] for x in ow})))
json.dump([x[3] for x in ow],open(V+'ow_ids.json','w'))
P('options out of window saved runs',C.Counter((x[1],x[2]) for x in ALL))
# burst
for n in('trade','watchdog','hunch','eod','options-watch','longhold','compass'):
    x=[r['c'] for r in W[n] if r['event']=='workflow_dispatch' and r['c']<D(2026,12,24)]; P('disp<2min '+n,sum((b-a).total_seconds()<120 for a,b in zip(x,x[1:])))
x=[(fm(r['c']),r['conclusion'],len(r['jobs']),r['t'],sum(len(j['steps']) for j in r['jobs'])) for r in W['trade'] if at('2026-12-02','14:00')<=r['c']<=at('2026-12-02','14:30')]; P('trade burst 12-02',x)
for n in W: 
    rr=[r for r in W[n] if r['c']<D(2026,12,24)]
    if n in('trade','hunch','compass','options-watch','eod','session-guard','borrow-record','watchdog'):print('runs',n,len(rr))
for n,p in(('trade','Trade'),('hunch','Shadow loop'),('compass','Record the'),('borrow-record','Record'),('session-guard','Guard')):
    rr=[r for r in W[n] if r['c']<D(2026,12,24)]
    u=[r for r in rr if any(step(j,p,('success','failure','cancelled',None)) for j in r['jobs'])]; nost=[r for r in rr if not any(j['steps'] for j in r['jobs'])]
    print('empty',n,len(rr),'worked',len(u),'no steps',len(nost),'empty',len(rr)-len(u)-len(nost))
