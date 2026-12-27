"""Educational only — not financial advice. A13 verifier: own diff of the frozen setup files (Live inputs)."""
import json,os,collections,sys
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"
A=["gen","primary","testing","testing2","explore1","livelab","testingd","testinge","testingf"]
days=sorted(f[:-5] for f in os.listdir(f"{S}/live/gen/setups") if f>="2026-12-02")
D={(a,d):json.load(open(f"{S}/live/{a}/setups/{d}.json")) for a in A for d in days}
x=D["gen",days[0]]
def sh(v): return str(v)[:160]
print(len(days),{k:(type(v).__name__,len(v) if hasattr(v,'__len__') else v) for k,v in x.items()})
def fl(d,p=''):
    o={}
    for k,v in d.items():
        if isinstance(v,dict) and v:o.update(fl(v,p+k+'.'))
        else:o[p+k]=v
    return o
c=collections.Counter();vals={};ncmp=0
skip=[k for k,v in x.items() if k in('setups','strategies')]
for d in days:
    g=fl({k:v for k,v in D["gen",d].items() if k not in skip})
    for a in A[1:]:
        ncmp+=1
        o=fl({k:v for k,v in D[a,d].items() if k not in skip})
        for k in set(g)|set(o):
            if g.get(k,'<abs>')!=o.get(k,'<abs>'): c[k]+=1; vals.setdefault(k,(sh(g.get(k,'<abs>')),sh(o.get(k,'<abs>')),a,d))
print(ncmp)
for k,n in c.most_common(): print(n,k,vals[k])
