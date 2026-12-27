"""T1/B1: differences between gen and Testing A-H in the frozen setups files, 17 sessions. Educational only — not financial advice."""
import json,os,sys,collections
S=os.environ.get("A11_S","/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad")
A=["primary","testing","testing2","explore1","livelab","testingd","testinge","testingf"]
days=sorted(f[:10] for f in os.listdir(f"{S}/live/gen/setups"))
def fl(d,p=''):
    o={}
    for k,v in d.items():
        if isinstance(v,dict) and v: o.update(fl(v,p+k+'.'))
        else: o[p+k]=v
    return o
diff=collections.defaultdict(lambda: collections.defaultdict(list)); blocks=collections.defaultdict(lambda: collections.defaultdict(list)); seat={}
rot=[]
for d in days:
    s={a:json.load(open(f"{S}/live/{a}/setups/{d}.json")) for a in A+['gen']}
    f={a:fl({k:v for k,v in x.items() if k not in('strategies','rotation')}) for a,x in s.items()}
    for a in A:
        for k in set(f[a])|set(f['gen']):
            if k=='live.setup_order': continue
            x,y=f['gen'].get(k,'<absent>'),f[a].get(k,'<absent>')
            if x!=y: diff[k][(str(x),str(y))].append((d,a))
    for a,x in s.items():
        r=x['rotation']
        rot.append(dict(day=d,acct=a,benched=r.get('benched'),away=r.get('away'),guests=r.get('guests'),family=r.get('family_benched'),caps_off=r.get('family_caps_off'),n=sum(bool(v.get('enabled')) for v in x['strategies'].values()),keys=sorted(r),prio=len((r.get('priority') or {}).get('first') or [])))
        for k,v in x['strategies'].items():
            if v.get('enabled'):
                seat.setdefault((d,k),[]).append(a)
                blocks[k][json.dumps({q:w for q,w in sorted(v.items())},sort_keys=True)].append((d,a))
print('== live/universe/exits/shorts differences gen vs each Testing')
for k,v in diff.items():
    for (x,y),l in v.items(): print(k,'gen=',x[:50],'other=',y[:50],len(l),'account-days', sorted({d for d,_ in l})[:3], sorted({a for _,a in l}))
print('== twice seated',[ (k,v) for k,v in seat.items() if len(v)>1])
print('== rotation')
for r in rot:
    if r['benched'] or r['away'] or r['guests'] or r['family']: print(r)
print(collections.Counter((r['acct'],json.dumps(r['caps_off'])) for r in rot)); print(collections.Counter(tuple(r['keys']) for r in rot))
g={k:v for k,v in blocks.items() if k.startswith('GEN-')}
print('GEN setups',len(g),'with >1 block version')
for k,v in g.items():
    if len(v)>1:
        b=[json.loads(x) for x in v]; ks={q for x in b for q in x if any(x.get(q,'<a>')!=y.get(q,'<a>') for y in b)}
        print(' ',k,{q:[(x.get(q,'<a>')) for x in b] for q in ks},[ (l[0],l[-1]) for l in v.values()])
c=collections.Counter()
for k,v in g.items():
    for b in v:
        x=json.loads(b); c[('refire',str(x.get('refire','<absent>')))]+=1
        for q in x: 
            c[('key',q)]+=1
print(c)
for a in A+['gen']: print(a,[r['n'] for r in rot if r['acct']==a])
json.dump({"note":"Educational only — not financial advice","diffs":{k:[{"gen":x,"other":y,"account_days":len(l)} for (x,y),l in v.items()] for k,v in diff.items()}},open(os.path.dirname(os.path.abspath(__file__))+'/frozen_diff.json','w'),indent=1)
