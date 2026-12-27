"""Educational only — not financial advice. A13 verifier: code/config trees at the job commits; own config overlay diff."""
import subprocess,pandas as pd,yaml,collections,copy,json
G="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad/v15/h.git"
g=lambda *a: subprocess.run(["git","-C",G,*a],capture_output=True,text=True)
j=pd.read_csv("../t1_settings/live_jobs.csv",comment="#")
trees=["mcf/execution","mcf/strategies","mcf/data","mcf/rotation.py","mcf/config.py","mcf/cli.py","mcf/backtest","config",".github/workflows/trade.yml","mcf/costs.py","pyproject.toml","docs/live/arena_resources.json","research/generated",'mcf']
T={}
for s in j.sha.unique():
    r=g("ls-tree",s,*trees); T[s]={l.split("\t")[1]:l.split()[2] for l in r.stdout.splitlines()}
print("shas",len(T),"missing",[s[:8] for s,v in T.items() if not v])
bad=0;n=0
for (d,k),x in j.groupby(["day","k"]):
    n+=1
    if x.sha.nunique()>1:
        for t in trees:
            if len({T[s].get(t) for s in x.sha.unique()})>1: print(d,k,t,x.groupby("sha").acct.apply(list).to_dict()); bad+=1
print("slots",n,"multi-sha slots",(j.groupby(["day","k"]).sha.nunique()>1).sum(),"tree diffs",bad, "accts per slot",j.groupby(["day","k"]).acct.nunique().value_counts().to_dict())
for d,x in j.groupby("day"):
    ss=list(dict.fromkeys(x.sort_values("k").sha)); dif=[t for t in trees if len({T[s].get(t) for s in ss})>1]
    if dif: print("within day",d,dif)
# config overlay diff
A=["gen","primary","testing","testing2","explore1","livelab","testingd","testinge","testingf"]
def fl(d,p=''):
    o={}
    for k,v in d.items():
        if isinstance(v,dict) and v:o.update(fl(v,p+k+'.'))
        else:o[p+k]=v
    return o
def mg(b,o):
    b=dict(b)
    for k,v in (o or {}).items(): b[k]=mg(b[k],v) if isinstance(v,dict) and isinstance(b.get(k),dict) else v
    return b
c=collections.Counter(); ex={}; memo={}
for s in j.sha.unique():
    day=j[j.sha==s].day.iloc[0]
    base=yaml.load(g("show",f"{s}:config/default.yaml").stdout,Loader=yaml.CSafeLoader); base.pop("strategies",0)
    L={}
    for a in A:
        o=yaml.load(g("show",f"{s}:config/account_{a}.yaml").stdout,Loader=yaml.CSafeLoader); o.pop("strategies",0); L[a]=fl(mg(base,o))
    for a in A[1:]:
        for k in set(L["gen"])|set(L[a]):
            u,w=L["gen"].get(k,"<abs>"),L[a].get(k,"<abs>")
            if u!=w: c[k]+=1; ex.setdefault(k,(day,str(u)[:60],str(w)[:60],set()))[3].add((day))
for k,m in c.most_common(): print(m,k,ex[k][:3],min(ex[k][3]),max(ex[k][3]))
