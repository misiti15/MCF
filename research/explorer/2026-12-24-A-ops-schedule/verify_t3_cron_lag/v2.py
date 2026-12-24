# Educational only. Attack checks on the FIFO matching, model file and midnight-UTC step.
import json,datetime as D,statistics as S,collections as C,bisect,random,io,contextlib
b=io.StringIO()
with contextlib.redirect_stdout(b): exec(open('v.py').read())
# run_number gaps
g=C.defaultdict(list)
for r in runs:g[r['path']].append(r['run_number'])
print('run_number gaps',{k.split('/')[-1]:max(v)-min(v)+1-len(set(v)) for k,v in g.items()})
print('zero lines',z)
print('single-line runs',C.Counter(m[2] for m in M if len(L[m[2]])==1 or m[2]=='watchdog'))
print('11-05',[(m[2],str(E(m[0]))[11:16],round(lag(m),2)) for m in pts if str(dd(m))=='2026-11-05'])
print('11-04 >1.5h',[(m[2],str(E(m[0]))[11:16],str(E(m[1])),round(lag(m),2)) for m in pts if str(dd(m))=='2026-11-04' and lag(m)>1.5])
# midnight step: lag(19:10 longhold)-lag(tags1 18:47)/(longhold 18:20)
A={}
for m in pl:
    if m[2]=='longhold' and m[3]=='10 0 * * 2-6':A.setdefault(dd(m),{})['m']=lag(m)
    if m[2]=='tags1':A.setdefault(dd(m),{})['t']=lag(m)
    if m[2]=='longhold' and E(m[0]).hour==18:A.setdefault(dd(m),{})['l']=lag(m)
x=[(str(d)[5:],round(v['m'],1),round(v.get('l',-1),1),round(v.get('t',-1),1)) for d,v in sorted(A.items()) if 'm' in v]
print('00:10UTC lag, 18:xx longhold, tags1',x)
st=[v['m']-v['t'] for v in A.values() if 'm' in v and 't' in v];print('step vs tags1',q(st),min(st)); st=[v['m']-v['l'] for v in A.values() if 'm' in v and 'l' in v];print('step vs 18:xx',q(st),min(st))
# within-session share explained after a smooth slot curve
for lo,hi in((D.date(2026,11,5),D.date(2026,11,30)),(D.date(2026,12,1),D.date(2026,12,15)),(D.date(2026,12,16),D.date(2026,12,23))):
    print('eta2',lo,hi,round(eta([m for m in wk if lo<=dd(m)<=hi]),3))
# forward simulation: other-workflow lag curve -> one waiting fire
def cur(w):
    o=[(m[0],lag(m)) for m in pts if m[2]!=w]; T=[a for a,_ in o]
    def h(s):
        j=bisect.bisect_left(T,s)
        if j==0:return o[0][1]
        if j==len(o):return o[-1][1]
        a,c=o[j-1],o[j];u=(s-a[0])/(c[0]-a[0]) if c[0]>a[0] else 0
        return a[1]*(1-u)+c[1]*u
    return h
pred=C.Counter();obs=C.Counter()
for k in by:
    h=cur(k[0]);t=None
    for s in by[k]:
        if t is None or s>t:
            t=s+D.timedelta(hours=h(s)); 
            if per(s)=='c' and E(s).date()<=D.date(2026,12,23) and E(s).weekday()<5:pred[k]+=1
for m in dec:
    if dd(m).weekday()<5:obs[m[2],m[3]]+=1
print('forward',sum(pred.values()),sum(obs.values()),{k:(pred[k],obs[k]) for k in pred if pred[k]!=obs[k]})
# placebo: jitter landings to see if matching rule can fail
for J0 in(1,3,6):
    U=Lf=0
    random.seed(1)
    for rep in range(20):
        s2=sorted((t+D.timedelta(hours=random.uniform(-J0,J0)),w) for t,w,i in sr);p={k:0 for k in by}
        for t,w in s2:
            c=[(by[k][p[k]],k) for k in by if k[0]==w and p[k]<len(by[k]) and by[k][p[k]]<=t]
            if not c:U+=1;continue
            s,k=min(c);p[k]=bisect.bisect_right(by[k],t)
        Lf+=sum(p[k]<len(by[k]) and E(by[k][p[k]]).date()<=D.date(2026,12,23) for k in by)
    print('placebo jitter h',J0,'unmatched/draw',U/20,'left',Lf/20)
# model file
cm=json.load(open('../t3_cron_lag/cron_model.json'));print(type(cm),list(cm)[:12])
sess=cm.get('sessions');it=sess if isinstance(sess,list) else list(sess.values());print(len(it),{k:str(v)[:300] for k,v in it[25].items()})
