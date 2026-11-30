"""TP1-REWORK-1130: bench10 candidate lots (engine unchanged, research/ultimate_1119/top10/bench10.py) for the gap-down
short family (every base setup the bench can run, each with its live config block from its home account) plus
NM-ETF-late-dip-di-long (needed only for the Primary book sim). Stages: sig1 | walk1 | t2.
Usage (repo root): python research/tp1_rework_1130/tp_bench.py WORK STAGE [POOL]. Locked block 2024-11-01..2025-02-28 is
never read (bench10 guards: lib refuses it, pyarrow filters + asserts). Educational only - not financial advice."""
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research/ultimate_1119/top10"))
import bench10 as B  # noqa: E402

B.SETUPS = [("L3-gap-slope-fromopen-FD", "default.yaml", "primary"),
            ("RW3-gapdn-rsi5pop-flowsell-short-FD", "default.yaml", "primary"),
            ("RW5-heat30-flowsell-rsi5pop-gapdn-short-FD", "default.yaml", "primary"),
            ("NM-ETF-late-dip-di-long", "default.yaml", "primary"),
            ("L3-gap-slope-lowdist-FD", "account_testing.yaml", "testing"),
            ("L3-gap-slope-rsi5hi-FD", "account_testing.yaml", "testing"),
            ("RW1-gapdn-bounce-flowsell-short-FD", "account_testing.yaml", "testing"),
            ("RW7-gapdn-bounce-early-short-FD", "account_testingf.yaml", "testingf"),
            ("RW3S-gapdn-flowsell-short-FD", "account_graveyard.yaml", "graveyard"),
            ("NM-MF3-qqqdn-gapdn-FD", "account_testing2.yaml", "testing2")]

if __name__ == "__main__":
    W, stage = Path(sys.argv[1]), sys.argv[2]
    npool = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    W.mkdir(parents=True, exist_ok=True)
    if stage == "inv":
        for x in B.inventory():
            print(x)
    elif stage == "sig1":
        import research.history2y.lib as lib
        lib.DATA = B.DATA
        ms = [m for m in lib.months() if m not in B.LOCKED_MONTHS and not (W / f"sig1_{m}.parquet").exists()]
        with Pool(npool) as p:
            for r in p.imap_unordered(B.month_job, [(m, str(W)) for m in ms]):
                print(r, flush=True)
    elif stage == "walk1":
        B.walk1(W)
    elif stage == "t2":
        B.t2(W)
