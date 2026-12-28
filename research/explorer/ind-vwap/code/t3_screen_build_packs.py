import sys,types; S=sys.argv[1]; W=S+'/screen'; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
import pandas as pd
src=open('/home/user/ie/research/gen_pool_1222/code/fetch_packs.py').read().replace('Path(__file__).resolve().parents[3]','Path("%s/w")'%W)
F=types.ModuleType('F'); exec(compile(src,'F','exec'),F.__dict__)
M=set(sys.argv[2].split(',')); st=Path(W+'/stage'); syms=set(open(W+'/w/research/lab_symbols.txt').read().split())
def go(a):
    d,(t,n)=a; o=st/f'{d}.zst'
    if o.exists(): return d,'have'
    r=F.one((d,t,n,st,syms))
    if r[1]=='FAILED': return r
    f=st/f'{d}.parquet'; pd.read_parquet(f).to_parquet(o,index=False,compression='zstd',row_group_size=20000); f.unlink(); return r
A=[(d,v) for d,v in F.assets().items() if d[:7] in M and d<='2026-09-15']; assert not any('2024-11-01'<=d<='2025-02-28' for d,_ in A); print(len(A),flush=True)
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,A): print(*r,flush=True)
print('DONE')
