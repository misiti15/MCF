import json,statistics as st
from datetime import datetime as D,timedelta as T
R='/tmp/claude-0/-home-user-MCF/97712e3b-2813-5d1c-a216-a305a07e7acf/scratchpad/raw/'
runs={r['id']:r for r in json.load(open(R+'runs.json'))}; jobs=json.load(open(R+'jobs.json'))
p=lambda s:D.fromisoformat(s.replace('Z','')) - T(hours=5) if s else None
S=[]; d=D(2026,12,1)
while d<=D(2026,12,23):
    if d.weekday()<5:S.append(d)
    d+=T(days=1)
wd=[];ev=[];tr={}
fails=[];n=0
for x in jobs:
    r=runs.get(x['run_id'])
    if not r: continue
    for j in x['jobs']:
        a,b=p(j['started_at']),p(j['completed_at'])
        if not j['steps'] or not a or not b: 
            continue
        n+=1
        if j['conclusion']=='failure': fails.append((r['name'],j['name'],str(a),[s[0] for s in j['steps'] if s[1]=='failure'][:1],(b-a).seconds))
        ev.append((a,b,r['name']))
        if r['name']=='watchdog' and j['name'].startswith('watch ('):
            for s in j['steps']:
                if s[0].startswith('Watchdog (mode') and s[1]=='success' and s[2]: wd.append((p(s[2])-p(r['created_at'])).total_seconds())
wd.sort();q=lambda v,f:v[int(f*(len(v)-1))]
print('watchdog created->check s n',len(wd),'med',q(wd,.5),'p10',q(wd,.1),'p90',q(wd,.9),'share>60',sum(w>60 for w in wd)/len(wd),'share >120',sum(w>120 for w in wd)/len(wd))
print('jobs',n,'failures',len(fails)); [print(f) for f in fails]
out=[]
for d in S:
    pts=[]
    for a,b,_ in ev:
        if a.date()==d.date(): pts+= [(a,1),(b,-1)]
    pts.sort(key=lambda z:(z[0],z[1])); c=0;last=None;m={}
    for t,k in pts:
        if last: m[c]=m.get(c,0)+(t-last).total_seconds()/60
        c+=k;last=t
    out.append((str(d.date()),max(m),round(sum(v for k,v in m.items() if k>=20),1),round(sum(v for k,v in m.items() if k>=19),1)))
print(*out,sep='\n'); print('med min at>=20',st.median(o[2] for o in out),'>=19',st.median(o[3] for o in out))
# waits
from collections import defaultdict
c=defaultdict(int)
for r in runs.values():
    if r['name']=='trade': c[p(r['created_at']).date()]+=1
# trade job starts & first job end
for d in S:
    e=sorted((a,b) for a,b,nm in ev if nm=='trade' and a.date()==d.date() and (b-a).seconds>3600)
    print(d.date(),'first start',e[0][0].time(),'first end',e[0][1].time(), 'n',len(e))
