import pandas as pd, numpy as np, statsmodels.formula.api as smf, sys
P=sys.argv[1]
ad=pd.read_csv(P+"/out/acct_day.csv").rename(columns={"C":"Y"})
DES=ad.day<"2026-12-08"; HO=(ad.day>="2026-12-08")&(ad.day<="2026-12-21")
for dec in (1,0):
  for nm,m in (("des",DES),("ho",HO),("all",DES|HO)):
    d=ad[(ad.dec==dec)&m]
    r=smf.wls("Y~N+C(account)+C(day)",d,weights=d.polls).fit(cov_type="cluster",cov_kwds={"groups":pd.factorize(d.day)[0]})
    print(dec,nm,len(d),round(r.params.N,3),r.conf_int().loc["N"].round(3).tolist())
# holdout without graveyard / gen
for ex in (["graveyard"],["gen"],["graveyard","gen"]):
  d=ad[(ad.dec==1)&HO&~ad.account.isin(ex)]
  r=smf.wls("Y~N+C(account)+C(day)",d,weights=d.polls).fit(cov_type="cluster",cov_kwds={"groups":pd.factorize(d.day)[0]})
  print("ho excl",ex,len(d),round(r.params.N,3),r.conf_int().loc["N"].round(3).tolist())
  d=ad[(ad.dec==1)&DES&~ad.account.isin(ex)]
  r=smf.wls("Y~N+C(account)+C(day)",d,weights=d.polls).fit(cov_type="cluster",cov_kwds={"groups":pd.factorize(d.day)[0]})
  print("des excl",ex,len(d),round(r.params.N,3),r.conf_int().loc["N"].round(3).tolist())
# graveyard holdout N and C
g=ad[(ad.dec==1)&HO&(ad.account=="graveyard")][["day","N","Y","polls"]]; print(g.to_string())
