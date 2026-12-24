# Educational only. Independent recompute of T3 (own slot expansion, own FIFO matcher).
import json,datetime as D,statistics as S,collections as C,random,bisect
R='/tmp/claude-0/-home-user-MCF/97712e3b-2813-5d1c-a216-a305a07e7acf/scratchpad/raw/'
runs=json.load(open(R+'runs.json')); ET=D.timedelta(hours=5)
P=lambda s:D.datetime.fromisoformat(s.replace('Z',''))
# (cron, first-active UTC)
L={'trade':[('35,55 12,13 * * 1-5',0),('15 14-20 * * 1-5',0)],'session-guard':[('3-53/10 12-20 * * 1-5',0)],
'watchdog':[('5-55/10 13-20 * * 1-5',0,1794436153),('5-55/10 13-21 * * 1-5',1794436153)],
'borrow-record':[('8 13,14 * * 1-5',1793743225),('18 15-21 * * 1-5',1795759507)],
'compass':[('45 13 * * 1-5',1794229642),('0,15,30,45 14-20 * * 1-5',1794229642),('0 21 * * 1-5',1794229642),('30 22 * * 1-5',1795040063)],
'discover':[('17 14 * * 6',0)],'eod':[('25 20,21 * * 1-5',0)],'hunch':[('40 13,14 * * 1-5',1793841246),('10 15-20 * * 1-5',1793841246)],
'longhold':[(c,0) for c in ('20 22,23 * * 1-5','10 23 * * 1-5','10 0 * * 2-6','50 12,13 * * 1-5','45 13,14 * * 1-5','0 15 * * 6','35 14-19 * * 1-5')],
'options-watch':[(c,1796229738) for c in ('45 13,14 * * 1-5','0,15,30,45 14-16 * * 1-5','0 17 * * 1-5','20 20,21 * * 1-5')],
'primary-candidates':[('55 21 * * 1-5',1796239442)],'store-bars':[('40 21 * * 1-5',1794863253)],'tags1':[('47 23 * * 1-5',1795269951)]}
def f(x,lo,hi):
    o=set()
    for p in x.split(','):
        p,_,st=p.partition('/'); a,_,b=p.partition('-')
        if a=='*':a,b=lo,hi
        o|=set(range(int(a),int(b or a)+1,int(st or 1)))
    return o
slots=[] # (utc, wf, line)
ep=D.datetime(1970,1,1)
for w,ls in L.items():
    for l in ls:
        m,h,_,_,d=l[0].split(); m=f(m,0,59);h=f(h,0,23);d=f(d,0,6)
        a=ep+D.timedelta(seconds=l[1]); b=ep+D.timedelta(seconds=l[2]) if len(l)>2 else D.datetime(2027,1,1)
        key='5-55/10 13-21 * * 1-5' if w=='watchdog' else l[0]
        t=D.datetime(2026,11,2)
        while t<D.datetime(2026,12,25):
            if (t.weekday()+1)%7 in d:
                for hh in h:
                    for mm in m:
                        s=t.replace(hour=hh,minute=mm)
                        if a<=s<b: slots.append((s,w,key))
            t+=D.timedelta(days=1)
slots.sort()
E=lambda t:t-ET
due=[s for s in slots if D.date(2026,11,2)<=E(s[0]).date()<=D.date(2026,12,23)]
sr=sorted((P(r['created_at']),r['name'],r['id']) for r in runs if r['event']=='schedule')
per=lambda t:'a' if E(t).date()<D.date(2026,11,5) else 'b' if E(t).date()<D.date(2026,12,1) else 'c'
print('due',len(due),C.Counter(per(s[0]) for s in due),'runs',len(sr))
# FIFO one waiting fire
by=C.defaultdict(list)
for s in slots: by[s[1],s[2]].append(s[0])
ptr={k:0 for k in by}; M=[]; bad=[]
for t,w,i in sr:
    c=[(by[k][ptr[k]],k) for k in by if k[0]==w and ptr[k]<len(by[k]) and by[k][ptr[k]]<=t]
    if not c: bad.append((w,str(E(t))));continue
    s,k=min(c); M.append((s,t,w,k[1],i)); ptr[k]=bisect.bisect_right(by[k],t)
left=[(k,str(E(by[k][ptr[k]]))) for k in by if ptr[k]<len(by[k]) and E(by[k][ptr[k]]).date()<=D.date(2026,12,23)]
print('unmatched',bad,'left',left)
lag=lambda m:(m[1]-m[0]).total_seconds()/3600
def q(x): x=sorted(x);return dict(n=len(x),med=round(S.median(x),2),p10=round(x[int(.1*len(x))],2),p90=round(x[int(.9*len(x))],2),max=round(x[-1],2))
G=C.defaultdict(list)
for m in M: G[per(m[0])].append(lag(m)); 
for k in G: print(k,q(G[k]))
dec=[m for m in M if per(m[0])=='c']; dd=lambda m:E(m[0]).date()
print('Dec1',q([lag(m) for m in dec if dd(m).day<=15]),'Dec2',q([lag(m) for m in dec if dd(m).day>15]), 'slots',sum(per(s[0])=='c' and E(s[0]).day<=15 for s in due))
# bounds: shortest = nearest earlier slot distinct; in-order from the oldest slots of same session dropped
sh=C.defaultdict(list)
ws=C.defaultdict(list)
for s in due: ws[s[1]].append(s[0])
for t,w,i in sr:
    j=bisect.bisect_right(ws[w],t)-1
    if j>=0: sh[per(ws[w][j])].append((t-ws[w][j]).total_seconds()/3600)
print('nearest-earlier (reuse allowed)',{k:q(v) for k,v in sh.items()})
for w in('store-bars','primary-candidates','tags1','discover'):print(w,q([lag(m) for m in dec if m[2]==w]),sum(s[1]==w and per(s[0])=='c' for s in due))
# frequency
fr=C.Counter();ls=C.Counter();got=C.Counter()
for s in due:
    if per(s[0])=='c': ls[s[1],s[2],E(s[0]).date()]+=1
for m in dec: got[m[2],m[3],dd(m)]+=1
A=C.defaultdict(lambda:[0,0,0])
for k,n in ls.items(): a=A[n];a[0]+=1;a[1]+=n;a[2]+=got[k]
print('freq',{n:(a,round(a[2]/a[0],2)) for n,a in sorted(A.items())})
z=[k for k in ls if not got[k]];print('line sessions',len(ls),'zero',len(z),C.Counter(str(k[2]) for k in z))
# landings actually per calendar ET day for dense lines
print('guard/watchdog landings per ET day',{w:len([1 for t,x,i in sr if x==w and E(t).date()>=D.date(2026,12,1)and E(t).date()<=D.date(2026,12,23)])for w in('session-guard','watchdog')})
# variance: eta2
def eta(MM):
    g=C.defaultdict(list)
    for m in MM:g[dd(m)].append(lag(m))
    a=[x for v in g.values() for x in v];mu=S.mean(a)
    return sum(len(v)*(S.mean(v)-mu)**2 for v in g.values())/sum((x-mu)**2 for x in a)
pl=[m for m in M if m[0]>=D.datetime(2026,11,5,5)]
wk=[m for m in pl if dd(m).weekday()<5]
print('between-session share: all',round(eta([m for m in M if dd(m).weekday()<5]),3),'11-05+',round(eta(wk),3),'Dec',round(eta(dec),3),'Dec16+',round(eta([m for m in dec if dd(m).day>15]),3),'11-05..30',round(eta([m for m in wk if per(m[0])=='b']),3))
# bootstrap
random.seed(7);g=C.defaultdict(list)
for m in dec:
    g[dd(m)].append(lag(m))
ks=[k for k in g if k.weekday()<5];b=sorted(S.median([x for _ in ks for x in g[random.choice(ks)]]) for _ in range(4000));print('CI',b[100],b[3899])
# order
MM=sorted(M,key=lambda m:m[1]);inv=sum(MM[i][0]>MM[i+1][0] for i in range(len(MM)-1));print('adjacent inversions',inv,len(MM)-1, 'inversions >10min',sum((MM[i][0]-MM[i+1][0]).total_seconds()>600 for i in range(len(MM)-1)))
print('neighbours landing <1 min apart',sum((MM[i+1][1]-MM[i][1]).total_seconds()<60 for i in range(len(MM)-1)))
# independent anchor test: guard and watchdog lag from rule vs anchors/other wf nearest slot
pts=sorted(M);er=C.defaultdict(list)
for m in pl:
    o=[n for n in pl if n[2]!=m[2] and abs((n[0]-m[0]).total_seconds())<5400]
    if o:
        n=min(o,key=lambda n:abs(n[0]-m[0])); er[m[2]].append(abs(lag(n)-lag(m)))
print('cross-wf err',{k:(len(v),round(S.median(v),2),round(sorted(v)[int(.9*len(v))],2)) for k,v in er.items()})
# earliest / under 2h
u=[(m[2],str(E(m[0])),round(lag(m),2)) for m in M if lag(m)<2 and m[0]>=D.datetime(2026,11,5,12)]
print('<2h after 11-05 07:00 ET',len(u),u)
# alternative: shortest nearest slot <2h? model-free check on single-slot wfs
print('min lag weekday since 11-06',min(lag(m) for m in M if D.date(2026,11,6)<=dd(m) and dd(m).weekday()<5))
# silences
def sil():
    o=[];T=[t for t,_,_ in sr]
    for a,b in zip(T,T[1:]):
        x=[s for s in due if a<s[0]<b]
        if x:o.append(((b-x[0][0]).total_seconds()/3600,len(x),str(E(a)),str(E(x[0][0])),str(E(b))))
    return sorted(o)[::-1][:6]
for x in sil():print(x)
# trading start
W={}
for t,w,i in sr:
    e=E(t)
    if D.date(2026,12,1)<=e.date()<=D.date(2026,12,23) and e.weekday()<5:
        h=e.hour*60+e.minute
        if w=='trade' and 480<=h<955:W.setdefault(('trade',str(e.date())),[]).append(e.strftime('%H:%M'))
        if (w=='session-guard' and 520<=h<930):W.setdefault(('guard',str(e.date())),[]).append(e.strftime('%H:%M'))
print(sorted(W.items()))
J={j['run_id']:j for j in json.load(open(R+'jobs.json'))}
n=k=0;ex=[]
for t,w,i in sr:
    if w=='trade' and D.date(2026,12,1)<=E(t).date()<=D.date(2026,12,23):
        n+=1;x=[1 for j in J.get(i,{'jobs':[]})['jobs'] for s in j['steps'] if s[0]=='Trade' and s[1] not in('skipped',None)]
        if x:k+=1;ex.append((str(E(t)),len(x)))
print('cron trade runs landing in Dec',n,'with Trade step',k,ex)
# weekday Nov
wd=C.defaultdict(list)
for m in wk:
    wd[per(m[0]),dd(m).weekday()].append(lag(m))
print({k:(len(v),round(S.median(v),2)) for k,v in sorted(wd.items())})
hr=C.defaultdict(list)
for m in wk:
    hr[per(m[0]),E(m[0]).hour].append(lag(m))
print({k:(len(v),round(S.median(v),2)) for k,v in sorted(hr.items())})
json.dump([[str(E(m[0])),str(E(m[1])),m[2],m[3],round(lag(m),3),m[4]] for m in M],open('matches.json','w'))
# session delay curve minute-mark residual: neighbours in slot time across marks
sm=C.defaultdict(list)
for i in range(1,len(pts)-1):
    a,m,c=pts[i-1],pts[i],pts[i+1]
    if dd(a)==dd(m)==dd(c) and a[0]<m[0]<c[0] and m in pl:
        w=(m[0]-a[0])/(c[0]-a[0]);r=lag(m)-(lag(a)*(1-w)+lag(c)*w)
        mm=m[0].minute;sm['q' if mm%15==0 else '5' if mm%5==0 else 'odd'].append(r)
print('minute resid',{k:(len(v),round(S.median(v),3)) for k,v in sm.items()})
