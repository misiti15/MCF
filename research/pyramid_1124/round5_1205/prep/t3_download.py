"""Round 5 lane 5 T3 prep (copied from round 4, 2 workers, T3 dates 2020-10-01..2022-12-30): rebuild the T2 window (2023-01-03..2024-09-13, warm-up from 2022-10-03) bars for the retained
484-name list used by every earlier T2 (ultimate_1119 round5 symbols_retained.txt) + UVXY/VXX/TLT/GLD for lane A.
Wraps research/history2y/download.py unchanged except OUT / STOP_UTC (the T2 data in this container was lost).
Hard guard: end <= 2024-09-14T00:00Z so the locked block 2024-11-01..2025-02-28 is never requested.
GET-only Alpaca SIP; keys from env, never printed. Educational only - not financial advice."""
import sys, time
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "research" / "history2y")); sys.path.insert(0, str(ROOT))
import download as D
OUT = Path(sys.argv[1]); D.OUT = OUT
D.STOP_UTC = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
if __name__ == "__main__":
    syms = (HERE / "t2_symbols.txt").read_text().split()
    OUT.mkdir(parents=True, exist_ok=True)
    args = {"start": "2020-10-01T00:00:00Z", "end": "2022-12-31T00:00:00Z"}
    assert args["end"] <= "2022-12-31T00:00:00Z"
    t0, failed, done = time.time(), [], 0
    with Pool(2, initializer=D._init, initargs=(args,)) as pool:
        for sym, st, n in pool.imap_unordered(D.fetch, syms):
            done += 1
            if st not in ("ok", "skip"): failed.append(f"{sym}\t{st}")
            if done % 50 == 0: print(done, sym, st, n, f"{time.time()-t0:.0f}s", flush=True)
    (OUT / "failed.txt").write_text("\n".join(failed) + "\n")
    print("finished", done, "failed", len(failed), f"{time.time()-t0:.0f}s", flush=True)
