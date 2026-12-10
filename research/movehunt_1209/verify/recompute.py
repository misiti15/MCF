import pandas as pd, numpy as np, json, sys
B='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/'
sp=lambda d: "FIT" if d<"2025-09-01" else ("VALIDATE" if d<="2026-10-31" else "LIVE_OOS")
def load(f,col,key):
    x=pd.read_csv(B+f,low_memory=False); 
    if col: x=x[x[col]==key]
    x['date']=x.date.astype(str); x['split']=x.date.map(sp); return x
def st(x):
    if not len(x): return dict(n=0)
    d=x.groupby('date').r.agg(['sum','mean','size']); tot=x.r.sum()
    best=d['sum'].idxmax(); top2=d['sum'].nlargest(2).index
    dm=d['mean']; t=dm.mean()/(dm.std(ddof=1)/np.sqrt(len(d))) if len(d)>2 else np.nan
    # pooled cluster t
    mu=x.r.mean(); se=np.sqrt(((d['sum']-d['size']*mu)**2).sum())/len(x); 
    return dict(n=len(x),days=len(d),avg=round(mu,3),wo_best=round(x[x.date!=best].r.mean(),3),
      share=round(d['sum'].max()/tot,2) if tot>0 else None, wo_top2=round(x[~x.date.isin(top2)].r.mean(),3),
      daymean=round(dm.mean(),3), day_t=round(t,2), pooled_ct=round(mu/se,2) if se>0 else None,
      top5day_n=int(d['size'].nlargest(5).sum()), med_trades_day=float(d['size'].median()),
      shrunk=round(len(x)/(len(x)+150)*mu+150/(len(x)+150)*-0.10,3))
F=[('EARN S1L','earn-catalyst/grid1_trades.csv.gz','cfg','S1-G3-D0.25-L'),
('EARN S1S','earn-catalyst/grid1_trades.csv.gz','cfg','S1-G3-D0.5-S'),
('EARN S2L','earn-catalyst/grid1_trades.csv.gz','cfg','S2-G5-F2-L'),
('EARN S2S','earn-catalyst/grid1_trades.csv.gz','cfg','S2-G5-F2-S'),
('EARN S3L','earn-catalyst/grid1_trades.csv.gz','cfg','S3-T1130-with-L'),
('EARN S3S','earn-catalyst/grid1_trades.csv.gz','cfg','S3-T1030-any-S'),
('EARN S4L','earn-catalyst/grid1_trades.csv.gz','cfg','S4-X8-pb-L'),
('EARN S4S','earn-catalyst/grid1_trades.csv.gz','cfg','S4-X8-early-S'),
('OD-B short','open-drive/trades.csv.gz','key','OD-B|short|F2.0|S1|t1s1'),
('OD-C long','open-drive/trades.csv.gz','key','OD-C|long|P2|E1130|t1s1'),
('OD-D short earn','open-drive/trades.csv.gz','key','OD-D|short|earn|t1s05'),
('SX1 short','sector-index/trades.csv.gz','cfg','SX1-E0.5-L0.5-t1s1-short'),
('SX2 short','sector-index/trades.csv.gz','cfg','SX2-E0.5-G0.75-t1s1-short'),
('SX3 B','sector-index/trades.csv.gz','cfg','SX3-M1.0-B-t1s1-long'),
('SX3 A','sector-index/trades.csv.gz','cfg','SX3-M1.0-A-t1s1-long'),
('SX4 V1.5 short','sector-index/trades.csv.gz','cfg','SX4-K1.0-V1.5-t1s1-short'),
('SX4 V2.5 short','sector-index/trades.csv.gz','cfg','SX4-K1.0-V2.5-t1s1-short'),
('LD2','late-day/trades_LD2-short-A1.5-V0.5-w1400-eods2.csv.gz',None,None),
('LD3','late-day/trades_LD3-r5d8-V0.0-M0.5-eods2.csv.gz',None,None),
('LD4','late-day/trades_LD4-short-A1.5-w1500-eods2.csv.gz',None,None),
('SE-2','short-etb/trades.csv.gz','key','SE-2|V1.5|E1300|t1s05'),
('SE-4','short-etb/trades.csv.gz','key','SE-4|V2.0|E1300|t05s1')]
cache={}; out={}
for name,f,col,key in F:
    if f not in cache: cache[f]=pd.read_csv(B+f,low_memory=False)
    x=cache[f]; x=x[x[col]==key].copy() if col else x.copy()
    x['date']=x.date.astype(str); x['split']=x.date.map(sp)
    locked=x.date.between('2024-11-01','2025-02-28').sum()
    dup=x.duplicated(['date','symbol']).sum()
    early=(x.tod<950).sum() if 'tod' in x else None
    res={'locked_rows':int(locked),'dup_symday':int(dup),'pre950':int(early) if early is not None else None}
    for s in ['FIT','VALIDATE','LIVE_OOS']: res[s]=st(x[x.split==s])
    res['FIT+VAL']=st(x[x.split.isin(['FIT','VALIDATE'])])
    out[name]=res
    print(name, json.dumps(res))
json.dump(out,open(B+'verify/recompute.json','w'),indent=1)
