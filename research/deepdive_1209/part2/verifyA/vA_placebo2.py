import sys; sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2')
from vA_r9 import *
feats=['gap_pct','atr_pct','adv20_usd','fr_volumeRatio','vwap_dist_pct','from_open_pct','stock_from0950_pct','spy_from0930_pct','qqq_from0930_pct','spy_from0950_pct','qqq_from0950_pct','spy_gap_pct','spy_or_range_pct','spy_rv20','qqq_rv20','fr_breadth','fr_breadth_open','fr_rsi','fr_rsi5','fr_heat','fr_momentum','fr_sma20_dist_pct','fr_sma50_dist_pct','fr_dist_hod_atr','fr_dist_lod_atr','fr_pricePosition','price','tod']
feats=[f for f in feats if f in L.columns and L[f].notna().mean()>0.5]
print(len(feats),feats)
F=L[L.sim_split=='FIT']
rng=np.random.default_rng(5); out=[]
for f in feats:
  for d in ('hi','lo'):
    for q in (0.10,):
        th=F[f].quantile(1-q if d=='hi' else q)
        fn=(lambda G,f=f,d=d,th=th: (G[f]>th if d=='hi' else G[f]<th).fillna(False))
        r=run(fn,'x'); v=r['VALIDATE'][0]
        out.append(dict(feat=f,dir=d,th=th,fit_elig=verdict(r)[0],c1=verdict(r)[1],c2=verdict(r)[2],
            v_kept=v['kept_share'] if v else None, v_d=(v['gate_avg_r']-v['base_avg_r']) if v else None, imp=v['improved'] if v else None,n=v['n_aff'] if v else None))
P=pd.DataFrame(out); P['val_pass']=P.c1&P.c2; P['full']=P.val_pass&P.fit_elig
P.to_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/vA_placebo_feat.csv',index=False)
pd.set_option('display.width',200); print(P.to_string(index=False))
print(P[['fit_elig','c1','c2','val_pass','full']].mean(), len(P)); print('given fit', P[P.fit_elig].val_pass.mean(), P.fit_elig.sum())
