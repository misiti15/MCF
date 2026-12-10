import sys; sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/A1/code')
from a1lib import *
import pandas as pd, numpy as np
X=pd.read_pickle('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/vA_X.pkl')
L=X[X.side>0].copy()
def run(skipfn, label):
    res={}
    for sp in ('FIT','VALIDATE','LIVE'):
        G=L[L.sim_split==sp]; sk=skipfn(G)
        o,P=evaluate(G,sk,min_n=10 if sp=='LIVE' else 30)
        res[sp]=(o,P)
    return res
def verdict(res):
    f,_=res['FIT']; v,_=res['VALIDATE']; l,_=res['LIVE']
    fe = f is not None and f['kept_share']>=0.5 and f['gate_avg_r']>f['base_avg_r'] and f['gate_avg_r_wo_best_day']>f['base_avg_r_wo_best_day'] and f['improved']>=0.5*f['n_aff']
    if v is None: return fe,False,False
    c1 = v['gate_avg_r']>v['base_avg_r'] and v['gate_avg_r_wo_best_day']>v['base_avg_r_wo_best_day']
    c2 = v['improved']>=0.6*v['n_aff'] and v['worse_gt005']==0
    return fe,c1,c2
if __name__=='__main__':
    r=run(lambda G: skip(G,'R9','gt1.0'),'R9')
    for sp,(o,P) in r.items():
        print(sp, {k:o[k] for k in ['n_aff','kept_share','base_n','gate_n','base_avg_r','gate_avg_r','base_avg_r_wo_best_day','gate_avg_r_wo_best_day','gate_avg_r_wo_top2','base_day_t','gate_day_t','improved','worse','worse_gt005','sum_d_improved','sum_d_worse']})
        if sp!='FIT': print(P[['setup','n','removed_share','base_avg','gate_avg','d_avg','d_total']].to_string(index=False))
    print(verdict(r))
    G=L[L.sim_split=='LIVE']; sk=skip(G,'R9','gt1.0'); o,P=r['LIVE']; A=G[G.setup.isin(P.setup)]
    print('live CI', boot_ci(A,~sk.loc[A.index]))
    # removed rows stats VALIDATE
    G=L[L.sim_split=='VALIDATE']; sk=skip(G,'R9','gt1.0'); o,P=r['VALIDATE']; A=G[G.setup.isin(P.setup)]
    print('removed', stats(A[sk.loc[A.index]]), 'kept', stats(A[~sk.loc[A.index]]))
    print('VAL boot CI', boot_ci(A,~sk.loc[A.index],n=1000))
