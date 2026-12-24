from base import *
def acct(n): return n[n.find('(')+1:n.rfind(')')] if '(' in n else ''
bya=collections.defaultdict(list)
for r in W:
    if r['name']!='trade': continue
    for j in J.get(r['id'],[]):
        if not j['name'].startswith('session') or not j['steps']: continue
        tr=[x for x in j['steps'] if x[0]=='Trade' and x[1] not in('skipped',None) and x[2]]
        if tr: bya[r['d'],acct(j['name'])].append(dict(r=r,s=t(j['started_at']),e=t(j['completed_at']),tr=t(tr[0][2]),te=t(tr[0][3]),c=j['conclusion']))
P=collections.defaultdict(list)
for a,d,h,ms,lm,g,n in polls: P[d,a].append(datetime.strptime(d+' '+h,'%Y-%m-%d %H:%M:%S'))
gaps=[];ho=[];hot=[];n=0;bygd=collections.defaultdict(list);short=[]
fresh=[];fp=[]; rel=[]
for (d,a),L in bya.items():
    L.sort(key=lambda x:x['s']); n+=len(L)
    p=sorted(P[d,AC[a]])
    f=L[0]; fresh.append((f['tr']-f['r']['c']).total_seconds())
    k=[x for x in p if x>=f['tr']]
    if f['r']['c'].strftime('%H:%M')>='09:26' : fp.append((d,(k[0]-f['r']['c']).total_seconds()))
    A,B=L[0],L[1]
    x=(B['s']-A['e']).total_seconds(); ho.append((trig(B['r']),x))
    b=[z for z in p if z<=A['te']+timedelta(seconds=5)]; c=[z for z in p if z>=B['tr']]
    if b and c:
        g=(c[0]-b[-1]).total_seconds(); gaps.append(g); bygd[d,trig(B['r'])].append(g)
    # alt: largest gap in the window
    for A in L:
        if A['te'].strftime('%H:%M')<'15:55': short.append((A['e']-A['s']).total_seconds()/60)
print('trade jobs',n,'acct-days',len(bya),'concl',collections.Counter(x['c'] for L in bya.values() for x in L))
print('jobs ended before 15:55',S(short))
print('fresh created->Trade',S(fresh)); 
print('created->first poll all starts>=09:26',S([x for _,x in fp]),collections.Counter(d for d,_ in fp))
print('created->poll late starts after 09:30',S([x for d,x in fp if d!='x']))
for tt in('bot','user','schedule'): print('old end->new start',tt,S([x for a,x in ho if a==tt]))
print('poll gap',S(gaps)); 
for k,v in sorted(bygd.items()): print(k,min(v),max(v))
# HUNCH
print('=== hunch')
H=[r for r in W if r['name']=='hunch']; prev=None;L=[];hops=[]
for r in H:
    for j in J.get(r['id'],[]):
        for s in j['steps']:
            if s[0].startswith('Shadow loop') and s[1] not in('skipped',None): L.append((r,j,s))
L.sort(key=lambda x:x[1]['started_at'])
for a,b in zip(L,L[1:]):
    if a[0]['d']==b[0]['d'] and trig(b[0])=='bot':
        e=t(a[1]['completed_at']);s=t(b[1]['started_at']);le=t(a[2][3])
        hops.append((b[0]['d'],(s-e).total_seconds(),(b[0]['c']-le).total_seconds()))
for r in H: 
    j=J.get(r['id'],[]); 
    loop=[s for x in j for s in x['steps'] if s[0].startswith('Shadow loop') and s[1] not in('skipped',None)]
    print(r['d'],r['c'].strftime('%H:%M:%S'),trig(r),r['conclusion'],[(t(x['started_at']).strftime('%H:%M:%S'),t(x['completed_at']).strftime('%H:%M:%S')) for x in j if x['steps']],'LOOP' if loop else '-', [s[1] for s in loop])
print('hops',len(hops),len({h[0] for h in hops}),S([h[1] for h in hops]))
print('hunch bot total',sum(trig(r)=='bot' for r in H), 'per day',collections.Counter(collections.Counter(r['d'] for r in H if trig(r)=='bot').values()))
