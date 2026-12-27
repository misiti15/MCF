"""Educational only — not financial advice. A13 verifier: does pinning let a name past the universe floors? (Live universe files)"""
import json,pandas as pd,sys,os
sys.path.insert(0,"/home/user/MCF")
from mcf.backtest.engine import pinned_symbols
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"
A=["gen","primary","testing","testing2","explore1","livelab","testingd","testinge","testingf"]
n=miss=0;low={}
for a in A:
    for f in sorted(os.listdir(f"{S}/live/{a}/setups")):
        d=f[:-5]
        if d<"2026-12-02":continue
        n+=1;p=pinned_symbols(json.load(open(f"{S}/live/{a}/setups/{f}")));u=pd.read_csv(f"{S}/uni/{a}_{d}.csv.gz").set_index("symbol")
        miss+=bool(p-set(u.index));x=u.reindex(sorted(p&set(u.index)))
        low.setdefault(a,[set(),9]);low[a][0]|=p;low[a][1]=min(low[a][1],x.atr_pct.min() if len(x) else 9)
print(n,"missing",miss);print({a:(sorted(v[0]),round(float(v[1]),2)) for a,v in low.items()})
