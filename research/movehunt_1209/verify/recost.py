import pandas as pd, numpy as np, json
B='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/'
exec(open(B+'verify/recompute.py').read().split("cache={}")[0])  # reuse F, st, sp
P=pd.read_csv(B+'pack/precursors.csv.gz',usecols=['symbol','date','atr_d','close','etb_rate','earn_event'])
P['date']=P.date.astype(str)
DN={'t1s1':1,'t1s05':0.5,'t05s1':1,'eods1':1,'eods2':2}
out={}
cache={}
for name,f,col,key in F:
    if f not in cache: cache[f]=pd.read_csv(B+f,low_memory=False)
    x=cache[f]; x=x[x[col]==key].copy() if col else x.copy()
    x['date']=x.date.astype(str); x['split']=x.date.map(sp)
    g=(key or f).split('|')[-1].split('-')[-1] if key else f.split('-')[-1].split('.')[0]
    if key and key.endswith(('-long','-short')): g=key.split('-')[-2]
    if key and key.startswith(('S1','S2','S3','S4')): g='t1s1'
    dn=DN[g]
    x=x.merge(P,on=['symbol','date'],how='left')
    R=0.25*x.atr_d
    stop=x.r< -0.9*dn
    extra=np.where(stop,(np.maximum(0.02,4e-4*x.close)-0.02)/R,0)
    x['r_lr8']=x.r-np.nan_to_num(extra)
    x['r_stress']=x.r_lr8-np.where(stop,0.10,0)   # skeptic: +0.10R slip on every stop (fast moves)
    res={'geom':g,'stop_frac':round(stop.mean(),2),'miss_px':int(x.close.isna().sum()),'mean_extra_lr8':round(np.nanmean(extra),4)}
    for s in ['FIT','VALIDATE','LIVE_OOS']:
        y=x[x.split==s]
        res[s]={'avg':round(y.r.mean(),3),'lr8':round(y.r_lr8.mean(),3),'stress':round(y.r_stress.mean(),3)}
    y=x[x.split.isin(['FIT','VALIDATE'])]
    res['FIT+VAL']={'avg':round(y.r.mean(),3),'lr8':round(y.r_lr8.mean(),3),'stress':round(y.r_stress.mean(),3),
                    'lr8_wo_best':st(y.assign(r=y.r_lr8))['wo_best'],'lr8_daymean':st(y.assign(r=y.r_lr8))['daymean']}
    if 'short' in name.lower() or name in('EARN S1S','EARN S2S','EARN S3S','EARN S4S','LD2','LD4','SE-2','SE-4','SX1 short','SX2 short'):
        res['etb_rate_lt1']=round((x.etb_rate<1).mean(),2); res['etb_rate_med']=float(x.etb_rate.median())
    res['earn_event_share']=round(x.earn_event.fillna(False).astype(bool).mean(),2)
    out[name]=res; print(name,json.dumps(res))
json.dump(out,open(B+'verify/recost.json','w'),indent=1)
