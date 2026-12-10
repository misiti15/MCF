"""P2-B3 lever selection (pre-registered, deterministic). Reads ONLY the Live MFE/MAE/give-back profile (all Live
dup_first lots of each setup) + the setup's base geometry; writes configs.json and one <id>.md pre-registration per setup
BEFORE any variant is simulated. Educational only - not financial advice."""
import json, numpy as np, pandas as pd, datetime as dt
P='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2'; O=P+'/B3'
lv=pd.read_csv(P+'/pack/live_trades.csv.gz',low_memory=False); lv=lv[lv.dup_first==True]
bt=pd.read_csv(P+'/pack/bt_trades.csv.gz',usecols=['setup','side','gap_pct','geom','time_stop_min','tgt'],low_memory=False)
G={'t1s1':(1,1,0,0),'t05s1':(.5,1,0,0),'t1s05':(1,.5,0,0),'t05s05':(.5,.5,0,0),'hold':(0,1,0,0),'holdtr':(0,1,1,1)}
et=pd.to_datetime(lv.entry_time,utc=True,errors='coerce'); xt=pd.to_datetime(lv.exit_time,utc=True,errors='coerce')
lv['hold']=(xt-et).dt.total_seconds()/60
cfgs,prof={},{}
for s,b in bt.groupby('setup'):
    x=lv[lv.setup==s]; m=x.mfe_r; r=x.r_lr8; er=x.exit_reason.astype(str)
    geom=b.geom.iat[0]; tsm=float(b.time_stop_min.iat[0] or 0); side=int(b.side.iat[0])
    struct=geom not in G; has_tgt=(b.tgt.notna().mean()>.5) if struct else G[geom][0]>0
    up_b=G[geom][0] if not struct else None; trail_b=(not struct) and G[geom][2]>0
    gdsf=side==-1 and (b.gap_pct<0).mean()>=.9
    pr=dict(n=len(x),p_mfe1=(m>=1).mean(),gb1=((m>=1)&(r<.25)).sum()/max((m>=1).sum(),1),
            win_mae06=((r>0)&(x.mae_r<=-.6)).sum()/max((r>0).sum(),1),stop_share=(er=='stop').mean(),
            tgt_share=(er=='target').mean(),giveback=float((m-r)[m>=1].mean()) if (m>=1).any() else 0.0,
            hold_corr=float(np.corrcoef(x.hold.fillna(0),r)[0,1]) if len(x)>2 else 0.0)
    pr={k:round(float(v),3) for k,v in pr.items()}
    fired=[]
    if pr['p_mfe1']>=.20 and pr['gb1']>=.10: fired.append(('TRAIL','MFE>=1R on %.0f%% of lots and %.0f%% of those closed < +0.25R (give-back)'%(100*pr['p_mfe1'],100*pr['gb1'])))
    if pr['win_mae06']>=.20: fired.append(('STOP_WIDE','%.0f%% of winners dipped to <= -0.6R first (stop near winners\' path)'%(100*pr['win_mae06'])))
    if pr['stop_share']>=.35 and pr['win_mae06']<=.10: fired.append(('STOP_TIGHT','%.0f%% stop exits while only %.0f%% of winners dip <= -0.6R'%(100*pr['stop_share'],100*pr['win_mae06'])))
    if has_tgt and pr['tgt_share']>=.40: fired.append(('TGT','target-capped: %.0f%% of exits at target'%(100*pr['tgt_share'])))
    if (not has_tgt) and pr['giveback']>=.6: fired.append(('TGT','no target and mean give-back %.2fR on lots with MFE>=1R'%pr['giveback']))
    if pr['hold_corr']<=-.15: fired.append(('TIME','hold time vs R correlation %.2f (long holds lose)'%pr['hold_corr']))
    excluded=[]
    if gdsf:   # rule 26 STOP2 (3): earlier-exit tunes on gap-down short fades not re-proposed without a new mechanism
        for L in ('TRAIL','STOP_TIGHT','TIME'):
            if any(f[0]==L for f in fired): excluded.append(L)
        fired=[f for f in fired if f[0] not in ('TRAIL','STOP_TIGHT','TIME')]
    for fb in (['STOP_WIDE','TGT'] if gdsf else ['TIME','TGT','TRAIL','STOP_WIDE']):
        if len({f[0] for f in fired})>=2: break
        if fb not in {f[0] for f in fired}: fired.append((fb,'fallback (pre-registered order)'))
    levers=[]; 
    for f in fired:
        if f[0] not in [l[0] for l in levers]: levers.append(f)
    levers=levers[:2]
    def vals(L):
        if L=='STOP_WIDE': return [dict(k=v) for v in (1.25,1.5,2.0)]
        if L=='STOP_TIGHT': return [dict(k=v) for v in (0.6,0.75,0.9)]
        if L=='TIME':
            return [dict(tsm=v) for v in ((30,60,90) if tsm else (60,120,180))]
        if L=='TGT':
            if has_tgt:
                return [dict(tgt=('mult',v)) for v in ((1.5,2.0,'none') if gdsf else (0.75,1.5,2.0))]
            return [dict(tgt=('abs',v)) for v in (1.0,2.0,3.0)]
        if L=='TRAIL':
            if has_tgt and not struct:   # trail must start below the fixed target
                u=up_b; return [dict(trail=(round(a*u,3),round(c*u,3))) for a,c in ((.5,.5),(.25,.5),(.5,.75))]
            if trail_b: return [dict(trail=t) for t in ((.5,1.0),(1.0,1.5),(.75,.75))]
            return [dict(trail=t) for t in ((1.0,1.0),(.5,1.0),(1.0,1.5))]
    A=vals(levers[0][0]); Bv=vals(levers[1][0])
    cl=[]
    for i,a in enumerate(A): cl.append(dict(id=f'A{i+1}',**a))
    for j,c in enumerate(Bv): cl.append(dict(id=f'B{j+1}',**c))
    for i,a in enumerate(A):
        for j,c in enumerate(Bv): cl.append(dict(id=f'A{i+1}B{j+1}',**a,**c))
    cfgs[s]=dict(geom=geom,tsm=tsm,side=side,struct=struct,has_tgt=bool(has_tgt),gdsf=bool(gdsf),levers=[l[0] for l in levers],configs=cl)
    prof[s]=dict(profile=pr,levers=levers,excluded=excluded)
json.dump(cfgs,open(O+'/configs.json','w'),indent=1)
BAR='''## Pass bar (fixed before any variant number exists)
- FIT (2-year backtest, 5-min lab engine, book-proxy rows, 2024-10 + 2025-03..08): pick ONE finalist = highest FIT avg R
  among the 15 configs with FIT avg R >= base + 0.01R AND FIT avg R w/o best day > base AND FIT worst day >= 1.10 x base
  worst day (not > 10% worse). None qualifies -> FAIL (no finalist, VALIDATE not run for this setup).
- VALIDATE (2025-09-01..2026-10-31, never used for fitting; only the frozen finalist + base are simulated):
  PASS = d avg R > 0 AND d avg R w/o best day > 0 AND worst day not > 10% worse AND Live not contradicting
  (Live + 5-min counterfactual exit: d avg R >= -0.02 or n < 20).
  NEAR = d avg R > 0 but exactly one of the other conditions misses (w/o best day within -0.005R, or worst day 10-20% worse,
  or Live contradicts); FAIL otherwise.
- Units: equal $ risk per trade (a stop-scaled copy is measured in its own stop distance, so a full stop = the same -R).
- Reported for every split: n, avg R, avg R w/o best day, best-day share, avg R w/o top-2 days, day-clustered t, worst day.
'''
now=dt.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')
for s,c in cfgs.items():
    p=prof[s]
    L=[f'# P2-B3 pre-registration: {s}',f'*Written {now} BEFORE any variant was simulated. Educational only - not financial advice.*','',
       f'Base: geom `{c["geom"]}`, time stop {c["tsm"] or "none"} min, side {"long" if c["side"]>0 else "short"}, struct stop {c["struct"]}, target {c["has_tgt"]}, gap-down short fade (STOP2 set) {c["gdsf"]}.','',
       '## Live profile used to pick the levers (all Live dup_first lots, 10-06..12-09; lever TYPE only, values fixed menu)',
       '| ' + ' | '.join(p['profile'].keys())+' |','|'+'---|'*len(p['profile']),'| '+' | '.join(str(v) for v in p['profile'].values())+' |','',
       '## Levers (<= 2 exit-side changes)']
    for l in p['levers']: L.append(f'- **{l[0]}**: {l[1]}')
    if p['excluded']: L.append(f'- Excluded by rule 26 STOP2 (earlier exits on gap-down short fades, no new mechanism offered): {", ".join(p["excluded"])}')
    L+=['','## Configurations (15, all counted)','| id | change |','|---|---|']
    for k in c['configs']: L.append('| %s | %s |'%(k['id'],', '.join(f'{a}={b}' for a,b in k.items() if a!='id')))
    L+=['','Lever meanings: k = stop distance x k (target price kept); tgt abs x = target at x base-R, mult m = target distance x m, none = no target; trail (trr, tra) = trail trr R behind the best price once MFE >= tra R (trr = tra is a breakeven-then-trail move); tsm = time stop in minutes (path cut).','',BAR]
    open(f'{O}/{s}.md','w').write('\n'.join(L)+'\n')
from collections import Counter
print(Counter(tuple(v['levers']) for v in cfgs.values())); print(sum(len(v['configs']) for v in cfgs.values()),'configs')
print({s:v['levers'] for s,v in cfgs.items() if v['gdsf']})
