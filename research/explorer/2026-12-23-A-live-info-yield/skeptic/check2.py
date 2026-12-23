"""PROJECTION sensitivity of effective active days (skeptic, added)."""
import io,contextlib,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()): import check as c
import numpy as np
f=lambda r:(c.eff(c.m+c.add,r),c.eff(c.m+c.mix*c.rt,r),c.eff(c.m,r))
for r in (0,.02,.05,.08,.1,.15,.2,.252,.35):
    a,b_,n=f(r); print("common rho",r,"best3 %.1f mix %.1f now %.1f diff/now %.1f%%"%(a,b_,n,100*(a-b_)/n))
# scale own rhos down
o=c.rho
for k in (1,.75,.5,.25,.1):
    c.rho=lambda q:k*o(q); a,b_,n=f(None); print("own rho x",k,"best3 %.1f mix %.1f now %.1f diff/now %.1f%%"%(a,b_,n,100*(a-b_)/n))
print({q:round(o(q),3) for q in c.top+c.gen3}, c.add[c.top].round(1).to_dict(), c.m[c.top].round(1).to_dict())
# choose on the 40 seats placed on idle singles: is the mix rate of new setups (31 in HOLD) the right base?
