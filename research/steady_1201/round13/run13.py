"""Round 13 trade regeneration: the round-5 bench (round5/bench.py, unchanged) and T2 builder (round5/t2build.py,
unchanged), pointed at round13/out/inventory.csv (today's assignments; identical covered set to round 5: 136 active
+ 31 Graveyard = 167 setups). Outputs go to scratch (/dev/shm), never committed.
    python run13.py open <outdir> [procs]      FIT + CHECK months (2-year frames; locked months never listed)
    python run13.py t2 <bars dir> <outdir> [procs]
Educational only - not financial advice."""
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round5"))
import bench  # noqa: E402

bench.HERE = HERE                     # inventory from round13/out
if __name__ == "__main__":
    if sys.argv[1] == "open":
        S = Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True)
        ms = [m for m in bench.lib.months() if m not in bench.lib.LOCKED_MONTHS and not (S / f"tr_{m}.parquet").exists()]
        assert not any("2024-11" <= m <= "2025-02" for m in ms)
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as p:
            for r in p.imap_unordered(bench.month_job, [(m, str(S)) for m in ms]):
                print(r[0], r[1], r[3], "errs:", r[2][:5], len(r[2]), flush=True)
    elif sys.argv[1] == "t2":
        import t2build
        t2build.HERE = HERE
        sys.argv = ["t2build.py", *sys.argv[2:]]
        exec(compile(open(HERE.parent / "round5" / "t2build.py").read().split('if __name__ == "__main__":')[1]
                     .replace("\n    ", "\n"), "t2main", "exec"), {**t2build.__dict__, "__name__": "t2main"})
