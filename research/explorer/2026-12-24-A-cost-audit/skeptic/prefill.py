"""GET-only: NBBO from 2 s before to 0 s at the paper fill, random sample of testing market exits and stops"""
import sys, json, pandas as pd
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; sys.path.insert(0,S+"/rb/research/explorer/2026-12-24-A-cost-audit")
import pull_events as P
t=pd.read_parquet(S+"/data/table.parquet",columns=["acct","id","symbol","exit_time","exit_kind","usable","testing"])
t=t[t.usable&t.testing]; k=t[t.exit_kind.isin(["flatten","timestop","spy_exit"])].sample(1500,random_state=7)
def f(r):
    try: return dict(acct=r.acct,id=int(r.id),**P.nbbo(r.symbol,P.ts(r.exit_time)-pd.Timedelta("2s")))
    except Exception as e: return dict(acct=r.acct,id=int(r.id),err=type(e).__name__)
with ThreadPoolExecutor(32) as ex: o=list(ex.map(f,k.itertuples()))
json.dump(o,open(S+"/tmp_skeptic/prefill.json","w")); print(len(o),sum("err" in x for x in o),sum(bool(x.get("trunc")) for x in o))
