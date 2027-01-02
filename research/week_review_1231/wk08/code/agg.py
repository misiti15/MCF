"""WK-08 item 1 summary per setup: Live vs same-days Session replay. Educational only - not financial advice."""
import os
import json, glob, sys
import pandas as pd, numpy as np
import res, seats
ST=os.environ.get('MCF_REPLAY_STORE', 'data/replay')
DAYS=['2026-12-28','2026-12-29','2026-12-30','2026-12-31']
def bar(x):
    try: return json.loads(x or '{}').get('bar_time')
    except Exception: return None
def rdir(sid,d):
    # the short setup is read from its own-account replay (the pooled host's small account halt blocked it on 12-30/31)
    return f'{ST}/runs/prelive/WK08-DEFECT/livelab/{d}' if sid=='GEN-261221-18' else f'{ST}/runs/prelive/WK08-POOLED/livelab/{d}'
out=[]
for sid,a in seats.SEATS.items():
    ls=res.sig(a,DAYS[0],DAYS[-1]); ls=ls[ls.strategy.str.startswith(sid)].copy(); ls['bar']=ls['info'].map(bar)
    lt=seats.trades(a,DAYS[0],DAYS[-1]); lt=lt[lt.strategy.str.startswith(sid)].copy(); lt['day']=lt.date.str[:10]
    RS=[];RT=[]
    for d in DAYS:
        R=rdir(sid,d)
        x=pd.read_csv(R+'/signals.csv.gz'); x=x[(x.run_id==1)&x.strategy.str.startswith(sid)].copy(); x['bar']=x['info'].map(bar); x['day']=d; RS.append(x)
        t=pd.read_csv(R+'/trades.csv.gz'); t=t[(t.run_id==1)&t.strategy.str.startswith(sid)].copy(); t['day']=d; RT.append(t)
    rs=pd.concat(RS); rt=pd.concat(RT)
    lk=set(zip(ls.day,ls.symbol,ls.bar)); rk=set(zip(rs.day,rs.symbol,rs.bar))
    le=ls[ls.status=='submitted']; re_=rs[rs.status=='submitted']
    lek=set(zip(le.day,le.symbol,le.bar)); rek=set(zip(re_.day,re_.symbol,re_.bar))
    m=lt.merge(rt,on=['day','symbol'],suffixes=('_l','_r'))
    risk=(m.entry_r-m.stop_r).abs()
    lo=ls[(ls.status!='submitted')]; lonly=lek-rek; ronly=rek-lek
    why_l=ls[[k in ronly for k in zip(ls.day,ls.symbol,ls.bar)]].reason.str.replace(r'[0-9.]+R? > [0-9.]+R?','',regex=True).str.replace(r'[0-9.]+','#',regex=True).value_counts().to_dict()
    why_r=rs[[k in lonly for k in zip(rs.day,rs.symbol,rs.bar)]].reason.str.replace(r'[0-9.]+R? > [0-9.]+R?','',regex=True).str.replace(r'[0-9.]+','#',regex=True).value_counts().to_dict()
    out.append(dict(setup=sid,account=a,live_signals=len(lk),replay_signals=len(rk),signals_same_symbol_bar=len(lk&rk),
        live_entries=len(lek),replay_entries=len(rek),entries_in_both=len(lek&rek),live_only_entries=len(lonly),replay_only_entries=len(ronly),
        live_skipped_replay_entered_why_live=why_l,replay_skipped_live_entered_why_replay=why_r,
        matched_trades=len(m),stop_identical=int((abs(m.stop_l-m.stop_r)<0.006).sum()),
        entry_diff_r_mean=round(float(((m.entry_l-m.entry_r)*m.side_l/risk).mean()),3),entry_diff_r_med=round(float(((m.entry_l-m.entry_r)*m.side_l/risk).median()),3),
        exit_reason_same=int((m.exit_reason_l==m.exit_reason_r).sum()),
        live_raw_r_matched=round(float(m.r_raw.sum()),2),live_lr8_r_matched=round(float(m.r_multiple_l.sum()),2),replay_r_matched=round(float(m.r_multiple_r.sum()),2),
        live_r_after_lr8_all=round(float(lt.r_multiple.sum()),2),live_lots=len(lt),replay_r_all=round(float(rt.r_multiple.sum()),2),replay_lots=len(rt),
        live_max_entries_one_bar=int(le.groupby(['day','bar']).size().max()) if len(le) else 0,replay_max_entries_one_bar=int(re_.groupby(['day','bar']).size().max()) if len(re_) else 0))
o=pd.DataFrame(out); o.to_csv('item1_summary.csv',index=False)
print(o.T.to_string())
