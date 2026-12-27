"""A16 verify T5: why two quoted parent records differ (cost basis), and how often NM-HL-T75 still crosses if unknown signals are stopped like known ones.
usage: parents.py <scratchpad dir> <graveyard journal.db or ''> <out dir>. Educational only - not financial advice."""
import sys, glob, json, sqlite3, itertools, pandas as pd
from mcf.costs import cost_r, cost_r_lr8; from mcf.config import load_config
B,G,O=sys.argv[1:4]; P=[]
for f in glob.glob(B+"/data/mcf-data*/journal.db")+([G] if G else []):
    P.append(pd.read_sql("select * from trades where run_id=1 and exit_time is not null",sqlite3.connect(f"file:{f}?mode=ro",uri=True)))
P=pd.concat(P,ignore_index=True); P["date"]=P.date.str[:10]; P["booked"]=cost_r(P); P["lr8"]=cost_r_lr8(P,load_config()); out={}
for z in [s for s in P.strategy.unique() if (s.startswith("GEN-261022-05") or s=="RW6-ns2-up3-short-FD") and "-WB" not in s and "PYR" not in s]:
    g=P[(P.strategy==z)&(P.date<="2026-12-16")]
    for b in ("booked","lr8"):
        d=g.groupby("date")[b].agg(["sum","size"]); w=d["sum"].idxmax(); out[z[:30]+"|"+b]=[len(g),round(g[b].mean(),4),round((g[b].sum()-d["sum"][w])/(len(g)-d["size"][w]),4)]
r=[.43631,.49822,-.36167,.55322]; pr=0; T,n=-13.4951,106; k=.353
for c in itertools.product((0,1),repeat=4):
    if (T+sum(a*b for a,b in zip(c,r)))/(n+sum(c)+20)>-.10: pr+=k**sum(c)*(1-k)**(4-sum(c))
out["NM_HL_prob_crossing_when_35.3pct_pass"]=round(pr,3)
q=json.load(open(O+"/results.json")); q["parents"]=out; json.dump(q,open(O+"/results.json","w"),indent=1); print(out)
