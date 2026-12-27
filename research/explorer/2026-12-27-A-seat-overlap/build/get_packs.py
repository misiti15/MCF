import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-MCF/630e0a8d-4458-5d31-b89a-f7bbba9fb157/scratchpad/w')
from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
import types
src=open(sys.path[0]+'/fetch_packs.py').read().replace('Path(__file__).resolve().parents[3]','Path("/home/user/MCF")')
F=types.ModuleType('F'); exec(compile(src,'F','exec'),F.__dict__); sys.modules['F']=F
M={'2025-12','2026-01','2026-02','2026-03','2026-07','2026-08','2026-09'}
st=Path(sys.path[0]+'/stage'); st.mkdir(exist_ok=True)
syms=set(open('/home/user/MCF/research/lab_symbols.txt').read().split())
def go(a): return F.one(a)
if __name__=='__main__':
    A=F.assets(); J=[(d,t,n,st,syms) for d,(t,n) in A.items() if d[:7] in M and d<='2026-09-15']
    print(len(J),flush=True)
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(go,J): print(r,flush=True)
    F.consolidate(st,syms)
