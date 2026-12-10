import sys, yaml, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/scout/code')
from mcf.analytics.robust import day_t
P='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2'
D=P+'/../dd1209/data'; CODE=P+'/../dd1209/scout/code'
u=pd.read_csv(D+'/top20_union.csv'); t=pd.read_csv(D+'/trades_live.csv.gz')
names=yaml.safe_load(open(CODE+'/config/setup_names.yaml'))
cfg={}
import glob, os
for f in sorted(glob.glob(CODE+'/config/*.yaml')):
    y=yaml.safe_load(open(f)) or {}
    for k,v in (y.get('strategies') or {}).items():
        if isinstance(v,dict): cfg.setdefault(k,[]).append((os.path.basename(f), v))
asg=pd.read_csv(D+'/assignments_timeline.csv.gz')
def fam(s):
    for p in ['GEN-POD','GEN','NM-RWN','NM-RWR','NM-ETF','NM-MF','CWT09','CWT14','L3','RW3','RW5','RW7','ST3','ST5','ST7','NS1','NS4','NS5','ULT-05','MF4','orb20']:
        if s.startswith(p): return p
    return s.split('-')[0]
x=t[t.dup_first & t.setup.isin(u.setup) & (t.source=='Live')]
rows=[]
for _,r in u.iterrows():
    s=r.setup; g=x[x.setup==s]; day=g.groupby('date').r_lr8.sum()
    n=len(g); tot=g.r_lr8.sum()
    if n:
        b=day.idxmax(); wob=g[g.date!=b].r_lr8.mean() if (g.date!=b).any() else np.nan
        top2=day.nlargest(2).index; wo2=g[~g.date.isin(top2)].r_lr8.mean() if day.size>=3 else np.nan
        dt=day_t(g.groupby('date').r_lr8.mean().to_numpy()) if day.size>2 else np.nan
    else: b=None; wob=wo2=dt=np.nan
    side=(names.get(s) or {}).get('side') or ('short' if s.endswith('short') or '-short' in s else 'long' if s.endswith('long') else '')
    if not side and n: side='long' if (g.side>0).mean()>.5 else 'short'
    cf=cfg.get(s,[]); mod=next((v.get('module') for _,v in cf if v.get('module')),None)
    accts=sorted(set(g.account_label))
    hist_acct=';'.join(sorted(set(asg.loc[asg.setup==s,'account'])))
    rows.append(dict(setup=s, display_name=(names.get(s) or {}).get('name',''), side=side, family=fam(s),
        accounts_now=r.now_accounts, accounts_traded_live=';'.join(accts), accounts_assigned_since_1015=hist_acct,
        in_card_top20=r.in_card_top20, in_board_top20=r.in_board_top20, card_peak_rank=r.card_peak_rank, board_peak_rank=r.board_peak_rank,
        board_days_in_top20=r.board_days_in_top20, gy_origin=r.gy_origin, first_live_date=r.first_live_date,
        live_trades=n, live_sessions=day.size, live_total_r=round(tot,3), live_avg_r=round(tot/n,4) if n else np.nan,
        live_avg_r_wo_best_day=round(wob,4), live_best_day=b, live_best_day_share=round(day.max()/tot,3) if n and tot>0 else np.nan,
        live_avg_r_wo_top2=round(wo2,4), live_day_t=round(dt,2) if dt==dt else np.nan,
        THEN_trades=r.THEN_trades, THEN_avg_r=r.THEN_avg_r, THEN_avg_r_wo_best=r.THEN_avg_r_wo_best, NOW_trades=r.NOW_trades, NOW_avg_r=r.NOW_avg_r, NOW_avg_r_wo_best=r.NOW_avg_r_wo_best,
        module=mod, spec_source=';'.join(f for f,_ in cf)))
o=pd.DataFrame(rows)
o.to_csv(P+'/scripts/setups_base.csv', index=False); print(o[['setup','live_trades','live_avg_r','live_avg_r_wo_best_day','THEN_avg_r','NOW_avg_r']].to_string())
