"""WK-08 item 1, Live-side checks for the four new seats (journal run 1). Educational only - not financial advice."""
import os
import json, glob, sys
import pandas as pd, numpy as np
import res, seats
sys.path.insert(0,os.environ.get('WK08_CODE', '.'))
from mcf import features as F
def atr_asof(day):
    f=glob.glob(os.environ.get('MCF_REPLAY_STORE', 'data/replay') + f'/packs/**/1day-{day}.parquet',recursive=True)[0]
    d=pd.read_parquet(f); d['ts']=pd.to_datetime(d.ts,utc=True).dt.tz_convert('America/New_York')
    d=d[d.ts.dt.strftime('%Y-%m-%d')<day]
    out={}
    for s,g in d.groupby('symbol',observed=True):
        g=g.sort_values('ts').tail(30)
        if len(g)>=15: out[s]=float(F.atr(g).iloc[-1])
    return out
rows=[]
ATR={}
for sid,a in seats.SEATS.items():
    s=res.sig(a,'2026-12-21','2026-12-31'); s=s[s.strategy.str.startswith(sid)].copy()
    t=seats.trades(a,'2026-12-21','2026-12-31'); t=t[t.strategy.str.startswith(sid)].copy()
    s['bar']=s['info'].map(lambda x: json.loads(x or '{}').get('bar_time'))
    s['bar_age']=s['info'].map(lambda x: json.loads(x or '{}').get('bar_age_min'))
    sub=s[s.status=='submitted']
    for d in sorted(s.day.unique()):
        if d not in ATR: ATR[d]=atr_asof(d)
    sub=sub.assign(atr=[ATR[d].get(x,np.nan) for d,x in zip(sub.day,sub.symbol)])
    sub['stop_in_atr']=(sub.ref_price-sub.stop).abs()/sub.atr
    t['lag_s']=(pd.to_datetime(t.entry_time,utc=True)-pd.to_datetime(t.signal_time,utc=True)).dt.total_seconds()
    m=t.merge(sub[['day','symbol','ref_price','stop','bar']].rename(columns={'day':'date','stop':'sig_stop'}),on=['date','symbol'],how='left')
    m['slip_r']=(m.entry-m.ref_price)*m.side/(m.ref_price-m.sig_stop).abs()
    m['stop_dist_fill_r']=(m.entry-m.stop).abs()/(m.ref_price-m.sig_stop).abs()
    per_min=sub.groupby(['day','bar']).size()
    lo,hi={'OPEN':(950,1030),'AM':(950,1100),'PM':(1300,1500)}[[w for w in ('OPEN','AM','PM') if f'-{w}-' in s.strategy.iloc[0]][0]]
    rows.append(dict(setup=sid,account=a,sessions_seated=4 if sid.startswith('GEN-26122') and sid[4:10] in('261227',) else 8,
        days_with_signals=s.day.nunique(),signals=len(s),entries=len(sub),trades=len(t),
        bars_outside_window=int((~s.bar.astype(float).between(lo-41,hi)).sum()),first_bar=s.bar.min(),last_bar=s.bar.max(),
        bar_age_min_med=round(float(s.bar_age.median()),2),entry_lag_s_med=round(float(t.lag_s.median()),1),entry_lag_s_max=round(float(t.lag_s.max()),1),
        stop_in_atr_med=round(float(sub.stop_in_atr.median()),3),stop_in_atr_min=round(float(sub.stop_in_atr.min()),3),stop_in_atr_max=round(float(sub.stop_in_atr.max()),3),
        fill_stop_dist_r_med=round(float(m.stop_dist_fill_r.median()),3),
        slip_r_mean=round(float(m.slip_r.mean()),3),slip_r_med=round(float(m.slip_r.median()),3),slip_bps_mean=round(float(t.slip_bps.mean()),1),
        max_lots_one_bar=int(per_min.max()),lots_per_bar_mean=round(float(per_min.mean()),1),
        cost_r_avg=round(float((t.r_raw-t.r_multiple).mean()),3),avg_r=round(float(t.r_multiple.mean()),3),total_r=round(float(t.r_multiple.sum()),2),
        exits=dict(t.exit_reason.value_counts()),dup_symbol_day=int(sub.duplicated(['day','symbol']).sum())))
o=pd.DataFrame(rows); o.to_csv('live_checks.csv',index=False)
print(o.T.to_string())
