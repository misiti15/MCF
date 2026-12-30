"""I5 / T3 2-year screen, LAB-UNIVERSE mode only (not needed for the pre-registered 200-name screen): the repo's public release packs (GitHub, no Alpaca call) -> SCREEN_DIR/stage/<day>.zst,
lab universe, RTH only. One block at a time keeps the disk low: run block b1, build its frames, delete stage/, then b2.
usage: t3_screen_build_packs.py SCREEN_DIR b1|b2      (b1 = 2025-12..2026-03, b2 = 2026-07..2026-09-15; about 14 MB per session to download, about 8 MB kept)
The download logic is research/gen_pool_1222/code/fetch_packs.py of the research branch (FETCH_PACKS=path to that file), unchanged. Educational only - not financial advice."""
import os, sys, types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import screen_env as SE  # noqa: E402
X, BLK = Path(sys.argv[1]), sys.argv[2]; a, z, _, _ = SE.BLOCKS[BLK]; st = X / "stage"; st.mkdir(parents=True, exist_ok=True)
fp = os.environ.get("FETCH_PACKS", str(Path(__file__).resolve().parents[3] / "gen_pool_1222" / "code" / "fetch_packs.py")); F = types.ModuleType("F"); exec(compile(open(fp).read().replace("Path(__file__).resolve().parents[3]", f'Path("{SE.ROOT}")'), "F", "exec"), F.__dict__)
syms = set(SE.lab())
def go(j):
    d, (t, n) = j; o = st / f"{d}.zst"
    if o.exists(): return d, "have"
    r = F.one((d, t, n, st, syms))
    if r[1] == "FAILED": return r
    f = st / f"{d}.parquet"; pd.read_parquet(f).to_parquet(o, index=False, compression="zstd", row_group_size=20000); f.unlink(); return r
A = [(d, v) for d, v in F.assets().items() if a <= d <= z]; assert not any("2024-11-01" <= d <= "2025-02-28" for d, _ in A); print(len(A), "sessions", flush=True)
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go, A): print(*r, flush=True)
print("DONE")
