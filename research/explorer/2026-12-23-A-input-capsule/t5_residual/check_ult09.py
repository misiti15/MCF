import sys,os,glob
S=sys.argv[1]; os.environ["KA_ROOT"]=f"{S}/eng/roots/cap"; os.environ["KA_NET"]="0"
sys.path.insert(0,f"{S}/rb/research/explorer/2026-12-23-A-input-capsule/t4_replay/scripts")
import engine as E, numpy as np, pandas as pd
from mcf.strategies.lab_context import add_context
F=E.F; n="ULT-09-failed-vwap-reclaim-short"; a,d="explore1","2026-12-15"; E.set_day(d); dd=pd.Timestamp(d).date()
cfg=F.lone_cfg(a,dd,n); pri=F.full_priors(dd); syms=F.universe(cfg,dd,E.H.data_branch(a),pri); st=[s for s in F.SS.build_strategies(cfg) if s.name==n][0]
df,idx=F.frame_cache(dd); cols=[c for c in df.columns if c not in ("symbol","ts")]
peers=E.store.load_day(dd,["QQQ","SPY"]); ip={k:pri[k] for k in ("SPY","QQQ")}; hits=[]
fr=[]
for s in sorted(syms):
    if s not in idx or pri[s].adv<st.min_adv: continue
    g=df.iloc[slice(*idx[s])]; f=g[cols].astype("float64"); f.index=pd.DatetimeIndex(g.ts); f=add_context(f,peers,st.context,ip); m=np.asarray(st.mod.mask(f),bool); fr.append(f)
    if m.any(): hits.append((s,f.tod[m].astype(int).tolist()))
print("per-symbol hits",len(hits),hits)
w=np.asarray(st.mod.mask(pd.concat(fr)),bool); print("stacked hits",int(w.sum()))
