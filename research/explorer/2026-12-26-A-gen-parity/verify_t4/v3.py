"""Verifier T4 part 3. Educational only — not financial advice"""
import pandas as pd,sys
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad";sys.path.insert(0,S)
from pop import d as P
P=P[P.gen&(P.date<="2026-12-22")];print("min_adv",P.b.map(lambda b:b.get("min_adv")).value_counts(dropna=False).to_dict())
x=pd.read_pickle(S+"/vt4_x.pkl");w=x[x.date.between("2026-12-02","2026-12-22")&(x.G|x.o)];sc=[c for c in w if c.startswith("sig_")]
print("S5 rows total sum vs signals mismatch",(w[sc].sum(axis=1)!=w.signals).sum(), "trades with signals 0",((w.trades>0)&(w.signals==0)).sum())
for G,z in w[w.sd&~w.act].groupby("G"):
    n=(z[sc]>0).sum(axis=1);print(G,len(z),"mixed",(n>1).sum(),z[n==1][sc].gt(0).sum().loc[lambda s:s>0].to_dict(),"mixed+halt",((n>1)&(z.sig_halted>0)).sum())
h=w[w.sig_halted>0];print(h.groupby(["account","date"]).agg(n=("act","size"),act=("act","sum"),rows=("sig_halted","sum")))
sg=pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz");sg=sg[sg.setup.str.startswith("GEN-")&(sg.date<="2026-12-22")&(sg.account!="graveyard")]
print("status",sg.status.value_counts().to_dict());a=set(map(tuple,sg[["date","account","setup"]].drop_duplicates().values));b=set(map(tuple,w[w.sd][["date","account","setup"]].values));print("raw signal days",len(a),"table",len(b),"sym diff",len(a^b))
