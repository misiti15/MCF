"""Skeptic check (added by verifier): SPRT / CS with per-session variance s2*k*(1+(k-1)rho) instead of flat D~8."""
import json, numpy as np
from math import log, sqrt
import seq
from seq import *
from score import metrics
fit=set(SP["by_setup"]["fit"]); test=set(SP["by_setup"]["test"])
trf=tr[tr.setup.isin(fit)]; H=hyper(trf)
d=trf.assign(dev=trf.r-trf.groupby('setup').r.transform('mean')).groupby(['setup','date']).dev.size()
mw=float((d**2).sum()/d.sum()); rho=(H['D']-1)/(mw-1); s2=H['s2']
print('rho fit',rho,'s2',s2)
tl=timelines(tr,ss)
def run(mu0,mu1,a,kind='sprt'):
    res={}
    for st,rows in tl.items():
        L=0;S=n=act=0;Vn=0;kill=clear=None
        for i,(dd,s,k) in enumerate(rows):
            if k>0:
                Vk=s2*k*(1+(k-1)*rho); act+=1; S+=s;n+=k;Vn+=Vk
                L+=k*(mu1-mu0)/Vk*(s-k*(mu0+mu1)/2)
            if not(act>=3 and n>=8): continue
            if kind=='sprt':
                if L>=log(0.8/a): kill=i;break
                if L<=log(0.2/(1-a)): clear=i;break
            else:
                rh=s2*(1+(4-1)*rho)*100
                bnd=sqrt(2*(Vn+rh)*log(sqrt((Vn+rh)/rh)/a))
                if (S+bnd)/n<0: kill=i;break
        res[st]=dict(kill=kill,clear=clear,kill_date=rows[kill][0] if kill is not None else None,
          kill_active=sum(1 for r in rows[:kill+1] if r[2]>0) if kill is not None else None)
    return res
out={}
for nm,(m0,m1,a,kd) in {'F2a':(0.05,-0.10,0.05,'sprt'),'F2b':(0.05,-0.10,0.10,'sprt'),'F2c':(0,-0.15,0.05,'sprt'),'F2d':(0,-0.15,0.10,'sprt'),'F4a':(0,0,0.05,'cs'),'F4b':(0,0,0.10,'cs')}.items():
    r=run(m0,m1,a,kd)
    out[nm]={'fit':metrics(r,sorted(fit),tl),'test':metrics(r,sorted(test),tl)}
    for p in ['fit','test']:
        x=out[nm][p]; f=x.get('fwd') or {}
        print(nm,p,x['bad_killed_before_reps'],x['nonbad_killed'],x['good_killed'],x['n_killed_all'],x.get('kill_active_median'),f.get('killed'),f.get('kept'),f.get('ci95'))
json.dump(out,open('sprt_fix.json','w'),indent=1,default=str)
