import sys,time,cProfile,pstats
sys.path.insert(0,'/home/user/MCF')
from mcf.research.generator import data as D
m=sys.argv[1]
t=time.time(); D.build_month(m); print("warm(numba compile incl)",time.time()-t)
pr=cProfile.Profile(); t=time.time(); pr.enable(); r=D.build_month(m); pr.disable(); print("build",m,time.time()-t,len(r['tod']))
pstats.Stats(pr).sort_stats('cumulative').print_stats(35)
