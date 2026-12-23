import sys,time,cProfile,pstats
sys.path.insert(0,'/home/user/MCF'); sys.path.insert(1,sys.argv[2])
from mcf.research.generator import data as D, screen as S
import fastscreen2 as F2
def main():
    P=D.load(workers=1, months=sys.argv[1].split(','), log=lambda *a:None)
    q=S.quantile_table(P,seed=20261201); specs,_=S.generate(q,300,20261201,set(),set())
    F2.prebuild(P); F2.install(); [S.evaluate(P,s) for s in specs[:5]]
    pr=cProfile.Profile(); pr.enable(); [S.evaluate(P,s) for s in specs]; pr.disable()
    pstats.Stats(pr).sort_stats('tottime').print_stats(14)
if __name__=='__main__': main()
