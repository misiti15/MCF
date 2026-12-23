"""Verifier check: EB normal-normal with per-session variance s2*k*(1+(k-1)rho), tau2 from cluster-robust MoM on fit."""
import json
from math import sqrt
from seq import *
from score import metrics
fit=set(SP["by_setup"]["fit"]); test=set(SP["by_setup"]["test"]); tl=timelines(tr,ss)
s2=0.7117; rho=0.1659; m=-0.1367
out={}
for t2 in [0.0075,0.0166]:
  for p in [0.10,0.20]:
    res={}
    for st,rows in tl.items():
        S=n=act=0;Vn=0;kill=None
        for i,(d,s,k) in enumerate(rows):
            if k>0: act+=1;S+=s;n+=k;Vn+=s2*k*(1+(k-1)*rho)
            if not(act>=3 and n>=8): continue
            v=Vn/n**2; xb=S/n
            pv=1/(1/t2+1/v); pm=pv*(m/t2+xb/v)
            if Phi(pm/sqrt(pv))<p: kill=i;break
        res[st]=dict(kill=kill,clear=None,kill_date=rows[kill][0] if kill is not None else None,
           kill_active=sum(1 for r in rows[:kill+1] if r[2]>0) if kill is not None else None)
    nm=f"tau2={t2}_p={p}"; out[nm]={q:metrics(res,sorted(P),tl) for q,P in [('fit',fit),('test',test)]}
    for q in ['fit','test']:
        x=out[nm][q]; f=x.get('fwd') or {}
        print(nm,q,x['bad_killed_before_reps'],x['nonbad_killed'],x['good_killed'],x['n_killed_all'],x.get('kill_active_median'),x['bad_seatdays_saved_vs_reps_total'],f.get('killed'),f.get('kept'),f.get('ci95'))
json.dump(out,open('eb_fix.json','w'),indent=1,default=str)
