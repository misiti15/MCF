"""a4_hier_bayes model library. Hierarchical Bayes vetting score. Educational only - not financial advice."""
import re, numpy as np, pandas as pd
from math import erf, sqrt
S='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared'
MECH=['flow','fail','gap','vwap','revert','mom']
SRC=['bt18_bt_avg','bt1104_avg','rp2y_avg','pl_par_avg','bt18_bt_recent']

def load_features():
    f=pd.read_csv(S+'/features.csv')
    pre=f.prefix.astype(str)
    alpha=pre.str.extract(r'^([A-Za-z]+)')[0].fillna(pre)
    f['L_fg']=np.where(f.pl_fgroup.notna(),f.pl_fgroup,np.where(f.is_gen==1,'GEN',alpha))
    f['L_fam']=np.where(f.pl_family.notna(),f.pl_family,pre)
    f['L_fam']=f['L_fg'].astype(str)+'/'+f['L_fam'].astype(str)
    f['L_grp']=f['L_fam']+'/'+f.group.astype(str)
    def mech(r):
        for m in MECH:
            v=r.get('pl_mech_'+m)
            if v==1 or v is True or v=='True': return m
        return 'unk' if pd.isna(r.get('pl_family')) else 'none'
    f['L_mech']=f.apply(mech,axis=1)
    return f

def daily_from_lots(lots):
    d=lots.groupby(['strategy','date']).r.agg(['count','sum']).reset_index()
    return d

def record_stats(d, cutoff=None):
    """per-setup record mean R/trade and day-clustered se, optionally only days < cutoff."""
    if cutoff is not None: d=d[d.date<cutoff]
    g=d.groupby('strategy')
    n=g['count'].sum(); t=g['sum'].sum(); D=g.size()
    m=t/n
    dd=d.join(m.rename('m'),on='strategy')
    resid=(dd['sum']-dd['m']*dd['count'])**2
    v=resid.groupby(dd.strategy).sum()/n**2*D/np.maximum(D-1,1)
    se=np.sqrt(np.maximum(v,0.05**2*0+ (0.6**2)/n))  # floor: trade-level sd ~0.6
    return pd.DataFrame({'y':m,'se':se,'n':n,'D':D})

def hier_prior(ref, feats_ref, targets, taus, tau_s=0.10, min_days=3):
    """Nested normal-normal shrinkage side -> fg -> fam -> grp (+ crossed mech). Returns prior mean & var per target."""
    r=ref.join(feats_ref.set_index('setup')[['side','L_fg','L_fam','L_grp','L_mech']],how='inner')
    r=r[r.D>=min_days]
    out_m=pd.Series(0.0,index=targets.setup.values); out_v=pd.Series(0.0,index=targets.setup.values)
    if len(r)==0:
        return out_m-0.12, out_v+tau_s**2+0.06**2
    w=1/(r.se**2+tau_s**2)
    side_m=(r.y*w).groupby(r.side).sum()/w.groupby(r.side).sum()
    glob=(r.y*w).sum()/w.sum()
    base=r.side.map(side_m).fillna(glob); res=r.y-base
    pm=targets.side.map(side_m).fillna(glob).values.astype(float)
    pv=np.zeros(len(targets))
    for lvl,key in (('fg','L_fg'),('fam','L_fam'),('grp','L_grp'),('mech','L_mech')):
        tau=taus.get(lvl,0)
        if tau<=0: continue
        # effect estimate per level value (within side for fg/mech)
        kk=(r.side+'|'+r[key]) if lvl in ('fg','mech') else r[key]
        vv=r.se**2+tau_s**2
        num=(res/vv).groupby(kk).sum(); den=(1/vv).groupby(kk).sum()
        eff=num/(den+1/tau**2); evar=1/(den+1/tau**2)
        res=res-kk.map(eff)
        tk=(targets.side+'|'+targets[key]) if lvl in ('fg','mech') else targets[key]
        e=tk.map(eff); ev=tk.map(evar)
        pm=pm+e.fillna(0).values; pv=pv+ev.fillna(tau**2).values
    return pd.Series(pm,index=targets.setup.values), pd.Series(pv+tau_s**2,index=targets.setup.values)

def src_design(F, srcs):
    X=[]; names=[]
    for s in srcs:
        for sd in ('short','long'):
            v=F[s].where(F.side==sd)
            X.append(v.fillna(np.nan)); names.append(f'{s}|{sd}')
    return pd.concat(X,axis=1,keys=names)

def fit_sources(F_tr, resid, w, srcs, lam):
    """Weighted ridge on hierarchy residuals; each source centred within side on its own available rows;
    missing -> 0. Returns coefs + centres."""
    if not srcs: return None
    X=src_design(F_tr,srcs); cent=X.mean(); sc=X.std().replace(0,1).fillna(1)
    Z=((X-cent)/sc).fillna(0).values; W=w.values
    A=Z.T@(Z*W[:,None])+lam*np.eye(Z.shape[1]); b=Z.T@(W*resid.values)
    beta=np.linalg.solve(A,b)
    return dict(beta=beta,cent=cent,sc=sc,srcs=srcs,cols=list(X.columns))

def apply_sources(F, model):
    if model is None: return np.zeros(len(F))
    X=src_design(F,model['srcs']); Z=((X-model['cent'])/model['sc']).fillna(0).values
    return Z@model['beta']

def Phi(z): return 0.5*(1+np.vectorize(erf)(np.asarray(z)/sqrt(2)))

def live_update(F, mu0, v0, k, Wwin, sd_day, drift):
    """Early live (first k active days) update + mechanical inclusion of those days in the window.
    Live mean precision = 1/(sd_day^2/k + drift^2) (drift = epoch/regime variance that live days do not average out)."""
    if k==0:
        return mu0, v0, np.zeros(len(F))
    n=F[f'e{k}_n'].values.astype(float); a=F[f'e{k}_avg'].values.astype(float)
    tps=F[f'e{k}_tps'].values.astype(float)
    ok=~np.isnan(a)
    lv=sd_day**2/k+drift**2
    B=np.where(ok, v0/(v0+lv), 0.0)
    mu=np.where(ok, mu0+B*(np.nan_to_num(a)-mu0), mu0); vpost=np.where(ok,(1-B)*v0,v0)
    # window prediction: first k days known exactly, rest predicted
    nrest=np.where(ok, tps*(Wwin-k), 1.0)
    win=np.where(ok, (np.nan_to_num(a)*np.nan_to_num(n)+mu*nrest)/(np.nan_to_num(n)+nrest), mu)
    frac=np.where(ok, nrest/(np.nan_to_num(n)+nrest), 1.0)
    return win, vpost*frac**2, B
