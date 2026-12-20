"""a5_ml_classifier shared helpers: feature matrix + aux labels (TRAIN lots only)."""
import numpy as np, pandas as pd
S='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared'

def wo_best(g):
    d=g.groupby('date')['r'].agg(['sum','count'])
    if len(d)<2: return np.nan
    b=d['sum'].idxmax(); d=d.drop(b)
    return d['sum'].sum()/d['count'].sum()

def aux_labels(wmax=30, nmin=15):
    """TRAIN setups only, from live_lots_open (TRAIN = full record). Window = first min(N,wmax) active days."""
    sp=pd.read_csv(S+'/split.csv'); tr=set(sp.loc[sp.split=='TRAIN','setup'])
    l=pd.read_parquet(S+'/live_lots_open.parquet',columns=['strategy','date','r'])
    l=l[l.strategy.isin(tr)]
    rows=[]
    for s,g in l.groupby('strategy'):
        days=sorted(g.date.unique())
        if len(days)<nmin: continue
        W=min(len(days),wmax); win=g[g.date.isin(days[:W])]; fwd=win[win.date.isin(days[5:W])]
        rows.append(dict(setup=s,aux_days=W,aux_avg=win.r.mean(),aux_wob=wo_best(win),fwd_avg=fwd.r.mean(),fwd_n=len(fwd)))
    a=pd.DataFrame(rows); a['aux_good']=(a.aux_wob>0).astype(int); return a

def last_k(f,col):
    """value of e{k}_col for the largest k<=5 available (point-in-time early-live)."""
    out=pd.Series(np.nan,index=f.index); kk=pd.Series(0,index=f.index)
    for k in range(1,6):
        c=f'e{k}_{col}'
        if c in f:
            m=f[c].notna() & f[f'e{k}_n'].notna()
            out[m]=f.loc[m,c]; kk[m]=k
    return out,kk

def build_X(f, fs):
    X=pd.DataFrame(index=f.index)
    X['short']=(f.side=='short').astype(float)
    X['is_fd']=f.is_fd.astype(float); X['is_gen']=f.is_gen.astype(float)
    # backtest / replay priors (missing -> 0 = neutral-ish, plus indicator)
    X['bt_avg']=f.bt18_bt_avg.clip(-0.5,0.5); X['bt_t']=f.bt18_bt_t.clip(-6,6)
    X['bt_wob']=f.bt18_bt_wo_best.clip(-0.5,0.5)
    X['bt_have']=f.bt18_bt_avg.notna().astype(float)
    X['rp_avg']=f.rp2y_avg.clip(-0.6,0.6); X['rp_have']=f.rp2y_avg.notna().astype(float)
    X['bt1104']=f.bt1104_avg.clip(-0.5,0.5)
    X['par_avg']=f.pl_par_avg.clip(-0.5,0.5)
    # deflation: screen t minus expected max t from n tries (sqrt(2 ln N)); GEN only
    nt=f.pl_scr_ntried.clip(lower=1)
    X['defl_t']=(f.pl_scr_t-np.sqrt(2*np.log(nt))).clip(-6,6)
    X['short_bt']=X.short*X.bt_avg.fillna(0)
    k=pd.Series(0,index=f.index)
    if fs in ('E5','E3'):
        kmax=5 if fs=='E5' else 3
        g=f.copy()
        for kk in range(kmax+1,6):
            for c in [c for c in f.columns if c.startswith(f'e{kk}_')]: g[c]=np.nan
        for col in ['avg','wo_best','gross_avg','cost_r','win','tps','green','day_t']:
            v,k=last_k(g,col); X['e_'+col]=v
        X['e_tps']=np.log1p(X.e_tps)
        X['e_avg']=X.e_avg.clip(-1,1); X['e_wo_best']=X.e_wo_best.clip(-1,1); X['e_gross_avg']=X.e_gross_avg.clip(-1,1)
        X['e_day_t']=X.e_day_t.clip(-5,5)
        X['e_cost_r']=X.e_cost_r.clip(-0.5,0.5)
    return X,k
