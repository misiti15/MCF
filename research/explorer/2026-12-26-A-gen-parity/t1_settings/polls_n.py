"""T1/B1: watchlist size, poll cadence and start per account-day from the Live poll logs; pinned names per account. Educational only — not financial advice."""
import os,sys,json,gzip,glob
import pandas as pd, numpy as np
S=os.environ.get("A11_S","/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"); H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,'/home/user/MCF')
from mcf.backtest.engine import pinned_symbols
A=["gen","primary","testing","testing2","explore1","livelab","testingd","testinge","testingf"]; rows=[]
J=pd.read_csv(H+'/live_jobs.csv',parse_dates=['trade_start'])
for a in A:
    for d in sorted(os.listdir(f'{S}/polls/{a}/polls')):
        R=[json.loads(l) for p in sorted(glob.glob(f'{S}/polls/{a}/polls/{d}/*.gz')) for l in gzip.open(p,'rt')]
        for r in R: r.pop('mtm',None); r.pop('miss',None)
        R=[r for r in R if '09:30'<=r['t']]; R.sort(key=lambda r:r['t'])
        t=np.array([int(r['t'][:2])*3600+int(r['t'][3:5])*60+int(r['t'][6:]) for r in R]); n=[r['n'] for r in R]
        js=J[(J.day==d)&(J.acct==a)].sort_values('trade_start'); hand=None
        if len(js)>1: hand=js.trade_start.iloc[1].strftime('%H:%M:%S')
        n1={r['n'] for r in R if not hand or r['t']<hand}; n2={r['n'] for r in R if hand and r['t']>=hand}
        u=pd.read_csv(f'{S}/uni/{a}_{d}.csv.gz'); e=set(json.load(open(f'{S}/live/{a}/earnings/{d}.json'))['symbols'])
        sn=json.load(open(f'{S}/live/{a}/setups/{d}.json')); pin=pinned_symbols(sn)
        us=set(u.symbol); m=(t>=9*3600+50*60)&(t<=(12.9 if d=='2026-12-24' else 15.92)*3600)
        g=np.diff(t[m]) if m.sum()>1 else np.array([0])
        rows.append(dict(day=d,acct=a,first=R[0]['t'],hand=hand,polls=int(m.sum()),gap_med=float(np.median(g)),gap_max=int(g.max()),gaps_gt120=int((g>120).sum()),stale=sum(bool(r['stale']) for r in R),n1=sorted(n1),n2=sorted(n2),uni=len(us),uni_less_earn=len(us-e),pins=sorted(pin),pins_missing=sorted(pin-us),ms=float(np.median([r['ms'] for r in R]))))
d=pd.DataFrame(rows); d.to_csv(H+'/polls_by_account_day.csv',index=False)
pd.set_option('display.width',250); 
for c in['first','polls','gap_max','gaps_gt120','stale','ms']: print('==',c); print(d.pivot(index='day',columns='acct',values=c).to_string())
print('== watchlist n (job1/job2) and universe less earnings'); d['s']=[f"{x.n1}/{x.n2}:{x.uni_less_earn}" for x in d.itertuples()]
print(d.pivot(index='day',columns='acct',values='s').to_string())
print(d.groupby('acct').pins.apply(lambda s:sorted({x for q in s for x in q}))); print('pins missing',d[d.pins_missing.str.len()>0][['day','acct','pins_missing']].to_string())
