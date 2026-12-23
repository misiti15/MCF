import sys,time,cProfile,pstats
sys.path.insert(0,'/home/user/MCF')
from mcf.research.generator import data as D, screen as S
t=time.time(); P=D.load(workers=1, months=sys.argv[1].split(','), log=lambda *a:None); print("load",time.time()-t, P.n)
q=S.quantile_table(P,seed=20261201)
specs,rej=S.generate(q,int(sys.argv[2]),20261201,set(),set())
t=time.time(); res=S.screen(P,specs,workers=1); print("screen 1 worker",time.time()-t, len(res))
pr=cProfile.Profile(); pr.enable(); [S.evaluate(P,s) for s in specs[:200]]; pr.disable()
pstats.Stats(pr).sort_stats('tottime').print_stats(25)
