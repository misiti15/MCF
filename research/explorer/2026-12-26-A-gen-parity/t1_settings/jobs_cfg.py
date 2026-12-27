"""T1/B1: commit, start time, prep/cache path and account/risk settings of every live trading job. Educational only — not financial advice."""
import json,os,sys,subprocess,collections
import pandas as pd
S=os.environ.get("A11_S","/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"); G=S+'/t1s_git'; H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,'/home/user/MCF')
git=lambda *a: subprocess.run(['git','-C',G,*a],capture_output=True,text=True)
J=json.load(open(S+'/t1s/jobs.json')); rows=[]
for j in J:
    if '(' not in j['name']: continue
    a=j['name'].split('(')[1].rstrip(')'); 
    if a=='graveyard': continue
    tr=j['steps'].get('Trade') or [None,None,None]
    if tr[0] in(None,'skipped') or not tr[1]: continue
    t=lambda x: pd.Timestamp(x).tz_convert('America/New_York')
    pre=j['steps'].get('Pre-market prep (universe + priors)') or [None]*3
    s=t(tr[1]); rows.append(dict(day=str(s.date()),acct=a,sha=j['sha'],trade_start=s,trade_end=t(tr[2]) if tr[2] else None,concl=tr[0],prep=pre[0],job=t(j['start'])))
d=pd.DataFrame(rows); d=d[(d.day>='2026-12-02')&(d.day<='2026-12-24')]
d['mins']=(d.trade_end-d.trade_start).dt.total_seconds()/60
d=d.sort_values(['day','acct','trade_start'])
print(len(d),'trade steps'); 
full=d[d.mins>5].copy(); full['k']=full.groupby(['day','acct']).cumcount()
print(full.pivot_table(index='day',columns='acct',values='trade_start',aggfunc=lambda x:' '.join(f'{v:%H:%M}' for v in x)).to_string())
# code trees that reach the runner
paths=['mcf/execution','mcf/strategies','mcf/rotation.py','mcf/config.py','mcf/data','mcf/backtest/engine.py','mcf/cli.py','mcf/research/setup_lab.py','mcf/research/heat.py','mcf/features.py','config','research/reps2/fastlane','mcf/costs.py','docs/live/arena_resources.json','.github/workflows/trade.yml']
T={sh:{p:git('rev-parse',f'{sh}:{p}').stdout.strip()[:10] for p in paths} for sh in full.sha.unique()}
print(len(T),'commits; missing trees:',[s[:8] for s,v in T.items() if not all(v.values())])
full['sig']=[json.dumps(T[s]) for s in full.sha]
print('== days where accounts ran different relevant trees (same job order k)')
for (day,k),g in full.groupby(['day','k']):
    if g.sig.nunique()>1:
        ps=[p for p in paths if len({T[s][p] for s in g.sha})>1]; print(day,k,ps,{s[:8]:list(x.acct) for s,x in g.groupby('sha')})
print('== days where an account changed relevant trees between its jobs')
for (day,a),g in full.groupby(['day','acct']):
    if g.sig.nunique()>1: print(day,a,[p for p in paths if len({T[s][p] for s in g.sha})>1],[f'{t:%H:%M}' for t in g.trade_start])
# account / risk settings at each sha
import mcf.config as C
from pathlib import Path
acc=collections.defaultdict(list)
for (sh,a),g in full.groupby(['sha','acct']):
    cd=Path(f'{S}/t1s/cfg/{sh}'); 
    if not cd.exists():
        cd.mkdir(parents=True)
        for f in git('ls-tree','--name-only',sh,'config/').stdout.split():
            if f.endswith('.yaml'): (cd/os.path.basename(f)).write_text(git('show',f'{sh}:{f}').stdout)
    C.CONFIG_DIR=cd; os.environ['MCF_ACCOUNT']=a; c=C.load_config(asof=min(g.day))
    from mcf.execution import safety as sf
    r=c.get('risk') or {}; sh_=r.get('scaled_halt') or {}; ac=c['account']
    st=dict(fixed_halt=ac.get('max_daily_loss_r'),setup_latch=ac.get('max_setup_daily_loss_r'),latch_open=sf.latch_open_on(c),scaled=(sf.ScaledHalt(sh_,a).enabled,sh_.get('floor_per_setup'),sh_.get('cap_per_setup')),shock=sf.ShockV(r.get('shock_v'),a).enabled,shock_thr=[(r.get('shock_v')or{}).get(k) for k in('v1_floor_r','v1_frac_x','v2_floor_r','v2_frac_x')],costR=sf.cost_basis(c),risk_pct=ac['risk_per_trade_pct'],slots=ac['slots'],conc=ac['max_concurrent_positions'],per=ac['max_positions_per_strategy'],bpm=ac['buying_power_multiple'],trades=ac['max_trades_per_day'],minsh=ac.get('min_shares'),shadow=(c.get('shadow')or{}).get('enabled'),lane=bool(c.get('shadow_setups_from')),gates=c.get('gates'),session=c.get('session'),costs=c['costs'],feed=c['data']['feed'])
    for _,x in g.iterrows(): acc[json.dumps(st,default=str,sort_keys=True)].append((x.day,a))
print('== distinct account/risk settings',len(acc))
V=[(json.loads(k),v) for k,v in acc.items()]; base=V[0][0]
for s,v in V: print({q:w for q,w in s.items() if len({json.dumps(x[0][q],sort_keys=True) for x in V})>1}, 'days',min(v)[0],max(v)[0],sorted({a for _,a in v}))
print('common:',{q:w for q,w in base.items() if q not in('costs',) and len({json.dumps(x[0][q],sort_keys=True) for x in V})==1})
full.drop(columns='sig').to_csv(H+'/live_jobs.csv',index=False)
print(full.groupby(['k','prep']).size())
print(full.pivot_table(index='day',columns='acct',values='prep',aggfunc=lambda x:' '.join((v or '-')[:4] for v in x)).to_string())
