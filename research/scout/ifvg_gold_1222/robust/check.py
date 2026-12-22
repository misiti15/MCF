import sys; sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/robust')
from grid import *
tf=15; bt,bo,bh,bl,bc=bars(d,tf)
jc,C,dr,sw,bd,lim,i0,nev=find_events(bt,bo,bh,bl,bc,tf,t,sessd,0,64)
st=np.where(dr==-1,np.ceil(sw/TICK-1e-6)*TICK,np.floor(sw/TICK+1e-6)*TICK)
out=run_cfg(h,l,o,c,t,sessd,0,jc,C,dr,st,lim,i0,nev,1.0,0,False,1,0,False,False,True)
R,et,xt,dd_,ss,ok,risk,Rf,evq=out
f=lambda m: str(np.datetime64(int(m),'m'))
for s in [500,1500]:
    m=s*2
    print('session',f(sessd[s]*1440),'ev close',f(jc[s,0]),'dir',dr[s,0],'C',C[s,0],'stop',st[s,0],'lim',lim[s,0],'R',R[m],'entry',f(et[m]),'exit',f(xt[m]),'risk',risk[m])
    A=sessd[s]*1440-360
    k=np.searchsorted(bt,A)
    for q in range(k-2,k+8): print(f(bt[q]),bo[q],bh[q],bl[q],bc[q])
print('no-trade sessions', (~ok[0::2]).sum(), 'nev==0', (nev==0).sum())
