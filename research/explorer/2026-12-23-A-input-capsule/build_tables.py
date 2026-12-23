"""Shared tables: live decision quotes, signals, trades (run 1) for all accounts, 2026-11-17..12-23. Educational only - not financial advice."""
import gzip,json,sqlite3,subprocess,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
S=Path(sys.argv[1]); R='/home/user/MCF'
BR={"mcf-data":"primary","mcf-data-testing":"testing","mcf-data-testing2":"testing2","mcf-data-gen":"gen","mcf-data-livelab":"livelab","mcf-data-explore1":"explore1","mcf-data-testingd":"testingd","mcf-data-testinge":"testinge","mcf-data-testingf":"testingf","mcf-data-graveyard":"graveyard"}
def git(*a): return subprocess.run(['git','-C',R,*a],capture_output=True,check=True).stdout
def one(kv):
    b,acc=kv; Q=[]; P=[]
    for f in git('ls-tree','-r','--name-only',f'origin/{b}','quotes','polls').decode().split():
        if f.split('/')[1]<'2026-11-17': continue
        try: txt=gzip.decompress(git('show',f'origin/{b}:{f}')).decode()
        except Exception as e: print('bad',b,f,e); continue
        for l in txt.splitlines():
            try: x=json.loads(l)
            except ValueError: continue
            if f.startswith('quotes'): Q.append({**x,'account':acc,'file':f})
            else: P.append({'account':acc,'day':f.split('/')[1],'file':f,**{k:x.get(k) for k in ('t','ms','lms','n','got','fresh','lm','exp')},'keys':','.join(x)})
    db=S/'tables'/f'{acc}.db'; db.write_bytes(git('show',f'origin/{b}:journal.db'))
    c=sqlite3.connect(db)
    T=pd.read_sql("select * from trades where date>='2026-11-17'",c).assign(account=acc)
    G=pd.read_sql("select * from signals where run_id=1",c).assign(account=acc)
    return acc,pd.DataFrame(Q),pd.DataFrame(P),T,G
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: r=list(e.map(one,BR.items()))
    for i,n in ((1,'quotes'),(2,'polls'),(3,'trades'),(4,'signals')):
        d=pd.concat([x[i] for x in r],ignore_index=True)
        for c in d.columns:
            if d[c].dtype==object: d[c]=d[c].map(lambda v:None if v is None or v!=v else str(v)) if d[c].map(type).nunique()>2 else d[c]
        d.to_parquet(S/'tables'/f'{n}.parquet'); print(n,len(d),list(d.columns))
