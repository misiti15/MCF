# Educational only. In-order bound, correlation, block bootstrap, model-file comparison.
import io,contextlib,itertools
with contextlib.redirect_stdout(io.StringIO()): exec(open('v.py').read())
# in-order: k-th run of workflow-session -> k-th slot
sd=C.defaultdict(list)
for s in due: sd[s[1],E(s[0]).date()].append(s[0])
rk=C.Counter();io_=C.defaultdict(list)
for m in sorted(M,key=lambda m:m[1]):
    k=(m[2],dd(m));io_[per(m[0])].append((m[1]-min(sd[k][rk[k]],m[0])).total_seconds()/3600);rk[k]+=1
print('in-order',{k:q(v) for k,v in io_.items()})
W=C.defaultdict(lambda:C.defaultdict(list))
for m in wk:W[m[2]][dd(m)].append(lag(m))
def sp(x,y):
    r=lambda v:[sorted(v).index(a) for a in v];return S.correlation(r(x),r(y))
def corr(lo,hi):
    o=[]
    for a,b in itertools.combinations(sorted(W),2):
        d=[x for x in W[a] if x in W[b] and lo<=x<=hi]
        if len(d)>=6:o.append((round(sp([S.median(W[a][x]) for x in d],[S.median(W[b][x]) for x in d]),3),a,b,len(d)))
    return len(o),min(o),round(S.median([x[0] for x in o]),3)
a=D.date
print('corr all',corr(a(2026,11,5),a(2026,12,23)),'nov',corr(a(2026,11,5),a(2026,11,30)),'dec1',corr(a(2026,12,1),a(2026,12,15)),'dec2',corr(a(2026,12,16),a(2026,12,23)))
ks=sorted(ks)
for B in(1,3,5):
    r=[]
    for _ in range(3000):
        x=[]
        while len(x)<17:
            i=random.randrange(17);x+=[ks[(i+j)%17] for j in range(B)]
        r.append(S.median([v for k in x[:17] for v in g[k]]))
    r.sort();print('block',B,round(r[75],1),round(r[2924],1))
print('per session med',{str(k)[5:]:round(S.median(v),1) for k,v in sorted(g.items())})
cm=json.load(open('../t3_cron_lag/cron_model.json'))['sessions'];mine=C.defaultdict(list);bd=0;n=0
for m in M: mine[str(dd(m)),m[2]+' | '+m[3]].append(round((E(m[1])-D.datetime.combine(dd(m),D.time())).total_seconds()/60,1))
for d,v in cm.items():
    for k,l in v['line_landings_for_session'].items():
        n+=1; x=sorted(mine.get((d,k),[]))
        if len(x)!=len(l) or any(abs(p-q_)>.2 for p,q_ in zip(x,sorted(l))): bd+=1;print('DIFF',d,k,l,x)
print('model lines',n,'diff',bd,'events',sum(len(v['events']) for v in cm.values()),'weekday runs',sum(E(t).weekday()<5 and E(t).date()<=a(2026,12,23) for t,_,_ in sr))
# order pairs across session
o=[(x,y) for x,y in itertools.combinations(sorted(wk),2) if 600<(y[0]-x[0]).total_seconds()<43200];print('slot-order pairs',len(o),sum(y[1]>=x[1] for x,y in o)/len(o))
