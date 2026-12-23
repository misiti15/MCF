import sys,time,cProfile,pstats,io
sys.path.insert(0,'/home/user/MCF')
from mcf.research.generator import data as D, screen as S
def main():
    P=D.load(workers=1, months=['2025-06'], log=lambda *a:None)
    pr=cProfile.Profile(); t=time.time(); pr.enable(); ex,sk=S.existing_keys(P, ('2025-06','2026-03'), log=print); pr.disable()
    print("existing_keys s",round(time.time()-t,1),"setups",len(ex),"skipped",len(sk))
    pstats.Stats(pr).sort_stats('cumulative').print_stats(18)
if __name__=='__main__': main()
