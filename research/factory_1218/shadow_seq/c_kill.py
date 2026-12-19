import pandas as pd, numpy as np
D=pd.read_csv('b_sequential_rows.csv')
rules={
 'avg<0':lambda g:g.simple<0,
 'avg<-0.10':lambda g:g.simple<-0.10,
 'avg<-0.25':lambda g:g.simple<-0.25,
 'c3shrunk<-0.10':lambda g:g.c3<-0.10,
 'eb_cl<-0.10':lambda g:g.eb_cl<-0.10,
 'dayt<=-1.5':lambda g:g.day_t<=-1.5,
 'footrace(avg<=0&exbest<=0&dayt<=-1.5)':lambda g:(g.simple<=0)&(g.ex_best<=0)&(g.day_t<=-1.5),
 'avg<-0.10&dayt<=-2':lambda g:(g.simple<-0.10)&(g.day_t<=-2),
}
out=[]
for (mode,k,H),g in D.groupby(['mode','k','H']):
    if len(g)<30 or (mode=='trades' and H!=100) : continue
    win=g.fut>0; amz=g.fut>=0.10
    for name,f in rules.items():
        fire=f(g).fillna(False)
        nf=fire.sum()
        out.append(dict(mode=mode,k=k,H=H,setups=len(g),rule=name,fired=int(nf),fire_rate=round(nf/len(g),2),
          right_pct=round((~win[fire]).mean(),3) if nf else np.nan,
          false_kills=int((fire&win).sum()),winners=int(win.sum()),winners_killed_pct=round((fire&win).sum()/max(1,win.sum()),3),
          amazing=int(amz.sum()),amazing_killed=int((fire&amz).sum()),
          base_neg_rate=round((~win).mean(),3),
          fired_future_avg=round(g.fut[fire].mean(),3) if nf else np.nan, kept_future_avg=round(g.fut[~fire].mean(),3)))
R=pd.DataFrame(out); R.to_csv('c_kill_rules.csv',index=False)
pd.set_option('display.width',250); print(R.to_string(index=False))
