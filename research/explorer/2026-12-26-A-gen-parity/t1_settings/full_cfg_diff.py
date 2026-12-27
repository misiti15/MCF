"""T1/B1: every flattened config key (setup blocks out) that differs gen vs Testing A-H at the commit each job really ran, plus late-start exposure. Educational only — not financial advice."""
import os,sys,json,collections,glob
from pathlib import Path
import pandas as pd
S=os.environ.get("A11_S","/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"); H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,'/home/user/MCF')
import mcf.config as C
A=["primary","testing","testing2","explore1","livelab","testingd","testinge","testingf"]
def fl(d,p=''):
    o={}
    for k,v in d.items():
        if isinstance(v,dict) and v: o.update(fl(v,p+k+'.'))
        else: o[p+k]=json.dumps(v,default=str,sort_keys=True)
    return o
J=pd.read_csv(H+'/live_jobs.csv'); out=collections.defaultdict(set)
for sh,g in J.groupby('sha'):
    C.CONFIG_DIR=Path(f'{S}/t1s/cfg/{sh}'); F={}
    for a in A+['gen']:
        os.environ['MCF_ACCOUNT']=a; c=C.load_config(asof=min(g.day)); c.pop('strategies'); F[a]=fl(c)
    for a in A:
        for k in set(F[a])|set(F['gen']):
            if k in('live.setup_order','account_name'): continue
            x,y=F['gen'].get(k,'<absent>'),F[a].get(k,'<absent>')
            if x!=y: 
                for d in g.day.unique(): out[(k,x[:40],y[:60])].add((d,a))
for (k,x,y),v in sorted(out.items()): print(k,'gen=',x,'other=',y,'|',min(v)[0],'..',max(v)[0],len(v),'account-days',len({a for _,a in v}),'accounts')
pd.DataFrame([dict(key=k,gen=x,other=y,first=min(v)[0],last=max(v)[0],account_days=len(v),accounts=' '.join(sorted({a for _,a in v}))) for (k,x,y),v in sorted(out.items())]).to_csv(H+'/config_diff.csv',index=False)
# exposure to shared late starts
t=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(S+'/t2/traced_*.parquet'))]); t['date']=t.date.astype(str)
t=t[t.emit.astype(bool)&t.setup.str.startswith('GEN-')&(t.date<='2026-12-22')]; t['grp']=(t.account=='gen').map({True:'gen',False:'Testing A-H'}); t['bf']=t.cause.str.startswith('M2a')
print(t.groupby('grp').agg(emitted=('ok','size'),not_evaluated=('ok',lambda x:(~x.astype(bool)).sum()),before_first_poll=('bf','sum')).to_string())
p=pd.read_csv(H+'/polls_by_account_day.csv'); f=p[(p.day<='2026-12-22')]
print(f.assign(g=f.acct.eq('gen')).groupby('acct').agg(polls=('polls','sum'),gt120=('gaps_gt120','sum'),max=('gap_max','max'),days300=('gap_max',lambda x:(x>=300).sum()),late0950=('first',lambda x:(x>'09:50').sum()),late0935=('first',lambda x:(x>'09:31').sum())).to_string())
