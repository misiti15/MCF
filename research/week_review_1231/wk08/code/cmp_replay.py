"""WK-08 item 1: Live (journal run 1) vs same-days Session replay (mcf/replay live runner, livecal params_v2, full live
universe, stored bars; engine of research/replay_prelive/run.py, the four setups pooled in one host account, Testing C) for the four new
seats, sessions 2026-12-28..2026-12-31. Educational only - not financial advice."""
import os
import json, glob, sys
import pandas as pd, numpy as np
import res, seats
ST=os.environ.get('MCF_REPLAY_STORE', 'data/replay')
DAYS=['2026-12-28','2026-12-29','2026-12-30','2026-12-31']
def bar(x):
    try: return json.loads(x or '{}').get('bar_time')
    except Exception: return None
rows=[]; det=[]
for sid,a in seats.SEATS.items():
    ls=res.sig(a,DAYS[0],DAYS[-1]); ls=ls[ls.strategy.str.startswith(sid)].copy(); ls['bar']=ls['info'].map(bar)
    lt=seats.trades(a,DAYS[0],DAYS[-1]); lt=lt[lt.strategy.str.startswith(sid)].copy()
    for d in DAYS:
        R=glob.glob(f'{ST}/runs/prelive/WK08-DEFECT/livelab/{d}' if sid=='GEN-261221-18' else f'{ST}/runs/prelive/WK08-POOLED/livelab/{d}')   # the short: own-account replay (the pooled host's small account halt blocked it on 12-30/31)
        if not R or not glob.glob(R[0]+'/stats.json'):
            rows.append(dict(setup=sid,account=a,day=d,status='replay missing')); continue
        rs=pd.read_csv(R[0]+'/signals.csv.gz'); rs=rs[(rs.run_id==1)&rs.strategy.str.startswith(sid)].copy() if len(rs) else rs
        rs['bar']=rs['info'].map(bar) if len(rs) else []
        rt=pd.read_csv(R[0]+'/trades.csv.gz'); rt=rt[(rt.run_id==1)&rt.strategy.str.startswith(sid)].copy() if len(rt) else rt
        L=ls[ls.day==d]; Lt=lt[lt.date.str[:10]==d]
        lk=set(zip(L.symbol,L.bar)); rk=set(zip(rs.symbol,rs.bar)) if len(rs) else set()
        lsub=set(zip(L[L.status=='submitted'].symbol,L[L.status=='submitted'].bar)); rsub=set(zip(rs[rs.status=='submitted'].symbol,rs[rs.status=='submitted'].bar)) if len(rs) else set()
        both=lk&rk
        # same symbol, different bar
        lsym=set(L.symbol); rsym=set(rs.symbol) if len(rs) else set()
        m=Lt.merge(rt,on='symbol',suffixes=('_l','_r')) if len(Lt) and len(rt) else pd.DataFrame()
        rr=None
        if len(rt):
            rt=rt.copy(); rt['date']=d
        rows.append(dict(setup=sid,account=a,day=d,live_signals=len(lk),replay_signals=len(rk),same_symbol_and_bar=len(both),
            live_only=len(lk-rk),replay_only=len(rk-lk),same_symbol_other_bar=len((lsym&rsym))-len({s for s,_ in both}),
            live_entries=len(lsub),replay_entries=len(rsub),entries_both=len(lsub&rsub),
            live_R=round(float(Lt.r_multiple.sum()),2) if len(Lt) else 0.0, replay_R_booked=round(float(rt.r_multiple.sum()),2) if len(rt) else 0.0,
            matched_trades=len(m),
            entry_diff_r_med=round(float(((m.entry_l-m.entry_r)*m.side_l/(m.entry_r-m.stop_r).abs()).median()),3) if len(m) else None,
            stop_same=round(float((abs(m.stop_l-m.stop_r)<0.006).mean()),2) if len(m) else None,
            r_diff_mean=round(float((m.r_raw-m.r_multiple_r).mean()),3) if len(m) else None,
            exit_same=round(float((m.exit_reason_l==m.exit_reason_r).mean()),2) if len(m) else None))
        for s,b in sorted(lk-rk): det.append(dict(setup=sid,day=d,symbol=s,bar=b,where='live only',status=L[(L.symbol==s)&(L.bar==b)].status.iloc[0],reason=L[(L.symbol==s)&(L.bar==b)].reason.iloc[0]))
        for s,b in sorted(rk-lk): det.append(dict(setup=sid,day=d,symbol=s,bar=b,where='replay only',status=rs[(rs.symbol==s)&(rs.bar==b)].status.iloc[0],reason=rs[(rs.symbol==s)&(rs.bar==b)].reason.iloc[0]))
o=pd.DataFrame(rows); o.to_csv('live_vs_replay.csv',index=False); pd.DataFrame(det).to_csv('live_vs_replay_diffs.csv',index=False)
pd.set_option('display.width',250)
print(o.drop(columns=['account']).to_string(index=False))
print(pd.DataFrame(det).to_string(index=False)[:5000])
