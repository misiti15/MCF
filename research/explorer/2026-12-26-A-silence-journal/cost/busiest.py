"""B5 step 1: seats x names per account-day (which account is busiest) and Live poll work time from the recorded poll logs.
Work of poll i = start of poll i+1 - start of poll i - the runner's own wait max(1, 60 - second + 3) (runner.run). Offline recompute."""
import sys,json,gzip,pickle,statistics as st,numpy as np
S='/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad'; sys.path.insert(0,S+'/run')
import os; os.chdir(S+'/run')
from mcf.replay import harness,livecal,store
from mcf.strategies.setups import build_strategies
G={}                                   # account:day pairs; only these 14 have a frozen line-up on this machine
for x in sys.argv[1].split(','): G.setdefault(x.split(':')[1],[]).append(x.split(':')[0])
out=[]
for d in G:
    pri=None
    p=f'data/replay/priors/{d}.live.pkl.gz'
    try: pri=pickle.load(gzip.open(p))
    except Exception as e: print(d,e)
    if isinstance(pri,dict) and 'priors' in pri: pri=pri['priors']
    if isinstance(pri,tuple): pri=pri[-1]
    for a in G[d]:
        try:
            cfg=harness.account_config(a,d,as_live=True); ss=build_strategies(cfg)
        except Exception as e: print(a,d,repr(e)[:200]); continue
        lab=[s for s in ss if hasattr(s,'decision_bucket')]
        sn=0; used=set()
        if pri:
            for s in lab:
                k=[x for x,q in pri.items() if q.adv>=s.min_adv and (s.symbols is None or x in s.symbols)]
                sn+=len(k); used|=set(k)
        P=livecal.poll_log(harness.data_branch(a),d); w=[]
        for i in range(len(P)-1):
            t=P[i][0]; g=(P[i+1][0]-t).total_seconds(); w.append(g-max(1,60-t.second+3))
        w=np.array(w); v=w[w>0]
        out.append(dict(account=a,day=d,seats=len(ss),lab=len(lab),names=len(pri or ()),lab_seats_x_names=len(lab)*len(pri or ()),lab_seat_name_pairs=sn,names_used=len(used),polls=len(P),
          work_median_s=round(float(np.median(w)),1) if len(w) else None,work_p95_s=round(float(np.percentile(w,95)),1) if len(w) else None,fetch_median_s=round(float(np.median([p[1] for p in P])),2) if P else None))
        print(out[-1],flush=True)
json.dump(out,open(sys.argv[2],'w'),indent=0)
