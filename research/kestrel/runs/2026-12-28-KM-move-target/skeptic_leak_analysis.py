import sys, json, numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0,'research/kestrel/model'); sys.path.insert(0,'research/kestrel/runs/2026-12-28-KM-move-target')
from train import tstat
S='/tmp/claude-0/-home-user-MCF/aae3b514-eaf8-5218-9d5c-ec02694358a8/scratchpad/skl/'
T=pd.read_parquet(S+'bars.parquet'); P0=pd.read_parquet(S+'oos.parquet')
Q=T.loc[P0.index].copy(); Q['m']=P0['mhat60_sk'].values
def pds(P,s,y,minn=20):
    o=[spearmanr(g[s],g[y]).correlation for _,g in P[[s,y,'date']].dropna().groupby('date') if len(g)>=minn and g[s].nunique()>1 and g[y].nunique()>1]
    o=np.array(o); return f"{o.mean():+.4f} t {tstat(o):+.2f} n {len(o)}"
def dm(P,y):
    d=P.dropna(subset=[y]).groupby('date')[y].agg(['sum','size','mean']).sort_values('sum',ascending=False)
    return f"mean {d['sum'].sum()/d['size'].sum():+.4f} day_t {tstat(d['mean']):+.2f} wo_best {d['sum'].iloc[1:].sum()/d['size'].iloc[1:].sum():+.4f} wo_top2 {d['sum'].iloc[2:].sum()/d['size'].iloc[2:].sum():+.4f} n {int(d['size'].sum())}"
print('== (d) decomposition of the mean signed move, OOS (ATR units)')
for y in ['move60_atr','mv_ref_to_fill','mv_lastclose_to_fill','mv_fill_to_next_open','mv60_from_next_open','mv60_from_last_close','mv60_from_ref','move30_atr']:
    print(y, dm(Q,y)); 
print('all 57 sessions:')
for y in ['move60_atr','mv_ref_to_fill','mv_lastclose_to_fill','mv_fill_to_next_open','mv60_from_next_open','mv60_from_ref']:
    print(y, dm(T,y))
print('== (d) registered score mhat60 vs each piece (per-session Spearman)')
for y in ['move60_atr','mv_ref_to_fill','mv_lastclose_to_fill','mv_fill_to_next_open','mv60_from_next_open','mv60_from_last_close','mv60_from_ref']:
    print(y, pds(Q,'m',y))
print('== (d) univariate features vs target pieces')
for f in ['dist_vwap_atr','from_open_atr','range_pos','or_pos','spy_vs_open','spy_vs_0950','spread_bps','stop_cost_r','stop_atr']:
    print(f, '| move60:',pds(Q,f,'move60_atr'),'| next_open:',pds(Q,f,'mv60_from_next_open'),'| ref->fill:',pds(Q,f,'mv_ref_to_fill'),'| fill->nextopen:',pds(Q,f,'mv_fill_to_next_open'))
# fill-noise feature: (entry - last_close) signed
Q['slip_feat']=Q['mv_lastclose_to_fill']
print('signed (fill - last close)/ATR vs move60:',pds(Q,'slip_feat','move60_atr'),' vs next-open-based:',pds(Q,'slip_feat','mv60_from_next_open'))
print('signed (fill - ref)/ATR vs move60:',pds(Q,'mv_ref_to_fill','move60_atr'),' vs next-open-based:',pds(Q,'mv_ref_to_fill','mv60_from_next_open'))
# fills outside entry bar
e=Q.entry/Q.px_factor
print('== (c) crossed lots (feature bar closed between decision and fill): OOS n',int(Q.sk_crossed.sum()),' P1 without them:',pds(Q[~Q.sk_crossed],'m','move60_atr'))
print('lag>120s share',(Q.sk_lag_s>120).mean(),' P1 lag<=60s:',pds(Q[Q.sk_lag_s<=60],'m','move60_atr'),' lag>60s:',pds(Q[Q.sk_lag_s>60],'m','move60_atr'))
print('corr size ref->fill: |.| median ATR',Q.mv_ref_to_fill.abs().median(),' mean',Q.mv_ref_to_fill.mean(), 'std',Q.mv_ref_to_fill.std(), 'std move60',Q.move60_atr.std())
print('== (e) duplicates')
Q['lab']=Q.label_bar_end60.astype(str)
g=Q.groupby(['symbol','date','side','lab']).size()
print('lots',len(Q),'distinct symbol-date-side-labelbar',len(g),'share of lots sharing a label bar with another same-side lot',(g[g>1].sum()/len(Q)))
print('symbol-days',Q.groupby(['symbol','date']).ngroups,'symbol-day-side',Q.groupby(['symbol','date','side']).ngroups,'max lots in one symbol-day',Q.groupby(['symbol','date']).size().max())
Q['b30']=Q.entry_time.dt.floor('30min')
f1=Q.sort_values('entry_time').drop_duplicates(['symbol','date','b30'])
f2=Q.sort_values('entry_time').drop_duplicates(['symbol','date','b30','side'])
f3=Q.sort_values('entry_time').drop_duplicates(['symbol','date'])
print('first lot per symbol-session-30min bucket: n',len(f1),pds(f1,'m','move60_atr'),'| vs r:',pds(f1,'m','r'))
print('first lot per symbol-session-30min-side: n',len(f2),pds(f2,'m','move60_atr'))
print('first lot per symbol-day: n',len(f3),pds(f3,'m','move60_atr'))
c=Q.groupby(['symbol','date','b30','side'],as_index=False).agg(m=('m','mean'),move60_atr=('move60_atr','mean'),r=('r','mean'))
print('mean per symbol-session-30min-side bucket: n',len(c),pds(c,'m','move60_atr'),'| vs r:',pds(c,'m','r'))
for seed in range(5):
    fr=Q.sample(frac=1,random_state=seed).drop_duplicates(['symbol','date','b30'])
    print('  random lot per bucket seed',seed,pds(fr,'m','move60_atr'))
# cluster-robust: within-session centered ranks, pooled slope
Z=Q.dropna(subset=['m','move60_atr']).copy()
Z['x']=Z.groupby('date')['m'].rank(pct=True)-0.5; Z['y']=Z.groupby('date')['move60_atr'].rank(pct=True)-0.5
Z['x']-=Z.groupby('date')['x'].transform('mean'); Z['y']-=Z.groupby('date')['y'].transform('mean')
beta=(Z.x*Z.y).sum()/(Z.x**2).sum(); Z['u']=Z.x*(Z.y-beta*Z.x); sxx=(Z.x**2).sum()
def se(keys):
    return np.sqrt((Z.groupby(keys)['u'].sum()**2).sum())/sxx
print(f'pooled within-session rank slope {beta:+.4f}; t iid {beta/(np.sqrt((Z.u**2).sum())/sxx):+.2f}; t cluster symbol-day {beta/se(["symbol","date"]):+.2f} (clusters {Z.groupby(["symbol","date"]).ngroups}); t cluster session {beta/se(["date"]):+.2f}; t cluster symbol {beta/se(["symbol"]):+.2f}')
# top decile gap (A: +0.018 ATR, t 1.88) with dedup
def gap(P,s,y):
    r=[]
    for d,g in P.dropna(subset=[s,y]).groupby('date'):
        if len(g)<20: continue
        th=g[s].quantile(.9); r.append(g[g[s]>=th][y].mean()-g[g[s]<th][y].mean())
    r=np.array(r); return f"{r.mean():+.4f} t {tstat(r):+.2f}"
print('top-decile gap all lots',gap(Q,'m','move60_atr'),' bucket-first',gap(f1,'m','move60_atr'),' vs next-open target',gap(Q,'m','mv60_from_next_open'),' bucket-first+next-open',gap(f1,'m','mv60_from_next_open'))
print('size check |m| vs |move| all',pds(Q.assign(am=Q.m.abs(),ay=Q.move60_atr.abs()),'am','ay'),' bucket-first',pds(f1.assign(am=f1.m.abs(),ay=f1.move60_atr.abs()),'am','ay'))
print('== (b) missingness, OOS: within-session mean diff (missing - present)')
FE=[c for c in ['tgt_r','stop_cost_r','spread_bps','setup_avg_prior','setup_last10_prior','fam_avg_prior','spy_vs_0950','or_pos','range_pos','gap_pct','ret5d_prior','rvol_so_far','dist_vwap_atr','from_open_atr','atr_pct_prior','log_adv']]
for f in FE:
    na=Q[f].isna()
    if na.sum()==0: print(f,'no NaN'); continue
    out={}
    for y in ['move60_atr','r']:
        d=[]
        for _,g in Q.groupby('date'):
            a,b=g.loc[g[f].isna(),y].dropna(),g.loc[g[f].notna(),y].dropna()
            if len(a)>=5 and len(b)>=5: d.append(a.mean()-b.mean())
        out[y]=f"{np.mean(d):+.4f} t {tstat(d):+.2f} sess {len(d)}" if len(d)>=3 else f"sessions {len(d)}"
    print(f,'NaN',int(na.sum()),f'({na.mean():.1%})',out)
Q['nmiss']=Q[[c for c in FE]].isna().sum(axis=1)
print('count of missing features vs move60:',pds(Q,'nmiss','move60_atr'),' vs r:',pds(Q,'nmiss','r'))
print('== (f) fold facts')
days=sorted(T.date.unique())
for s in range(21,len(days),5):
    print(s,'train last',days[s-2],'purged',days[s-1],'test',days[s],days[min(s+4,len(days)-1)], 'train max label end', T[T.date<=days[s-2]].label_bar_end60.max(), 'test min feat', T[T.date==days[s]].entry_time.min())
top_all=set(T.family.value_counts().index[:40]); tr0=T[T.date<=days[19]]; top_tr=set(tr0.family.value_counts().index[:40])
print('top-40 family set whole vs first-train only: differ',len(top_all^top_tr),' OOS rows in families whose coding depends on it',int(Q.family.isin(top_all^top_tr).sum()))
print('OOS lots in families unseen in fold-1 train', int((~Q.family.isin(set(tr0.family))).sum()))
# fills outside bar
print('== split_fix dist_vwap', Q[Q.split_fix==1].dist_vwap_atr.abs().median(), int(Q.split_fix.sum()))
print('P1 w/o split_fix lots', pds(Q[Q.split_fix==0],'m','move60_atr'))
print('unrepaired px ratio check: entry/last_close for split_fix=0: min/max', (T[T.split_fix==0].entry/T[T.split_fix==0].sk_last_close).min(), (T[T.split_fix==0].entry/T[T.split_fix==0].sk_last_close).max())
print('|move60_atr|>2:',int((T.move60_atr.abs()>2).sum()))
