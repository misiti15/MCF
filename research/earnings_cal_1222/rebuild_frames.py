"""earnings_cal_1222 step 5 prep (run after 16:05 ET): rebuild the lab frames for the news-covered window with the repo's
OWN pipeline, written to a scratch directory (nothing under research/history2y is touched).
  download: research/history2y/download.py fetch() (Alpaca SIP 1-minute bars, GET only, split-adjusted, RTH)
  frames:   research/history2y/build_frames.py one_chunk() (1-minute -> 5-minute -> mcf.research.setup_lab.build, adv20)
Only the module paths (cache / output) and the old download stop time are re-pointed; the code is unchanged.
    python research/earnings_cal_1222/rebuild_frames.py <scratch> download [--workers 2]
    python research/earnings_cal_1222/rebuild_frames.py <scratch> build [--workers 3]
Bars 2026-02-17..2026-12-21 (warm-up for daily ATR / adv20 / 20-day volume before the 2026-05-01 scoring start); the
locked block 2024-11-01..2025-02-28 is outside this range. Educational only - not financial advice."""
import sys
import time
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research" / "history2y"))
import build_frames as bf  # noqa: E402
import download as dl  # noqa: E402

START, END = "2026-02-17", "2026-12-22"


def main():
    S = Path(sys.argv[1]); mode = sys.argv[2]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
    cache = S / "cache_hist"
    syms = (ROOT / "research" / "lab_symbols.txt").read_text().split()
    if "--only" in sys.argv:                      # smoke test on a few symbols
        syms = sys.argv[sys.argv.index("--only") + 1].split(",")
    if mode == "download":
        dl.OUT = cache; dl.STOP_UTC = datetime(2027, 1, 1, tzinfo=timezone.utc)
        (cache / "1Min").mkdir(parents=True, exist_ok=True)
        args = {"start": f"{START}T00:00:00Z", "end": f"{END}T00:00:00Z"}
        t0, bad = time.time(), []
        with Pool(workers, initializer=dl._init, initargs=(args,)) as p:
            for i, (sym, st, n) in enumerate(p.imap_unordered(dl.fetch, syms), 1):
                if st not in ("ok", "skip"):
                    bad.append(f"{sym}\t{st}")
                if i % 50 == 0:
                    print(f"{i}/{len(syms)} ({time.time() - t0:.0f}s)", flush=True)
        (cache / "failed.txt").write_text("\n".join(bad) + "\n")
        print(f"download done, {len(bad)} not ok", flush=True)
    elif mode == "build":
        bf.CACHE = cache; bf.DATA = S / "hist"
        (bf.DATA / "daily_parts").mkdir(parents=True, exist_ok=True)
        have = bf.BarStore(cache).symbols()
        jobs = [(i // 40, have[i:i + 40]) for i in range(0, len(have), 40)]
        with Pool(workers) as p:
            for k, n in p.imap_unordered(bf.one_chunk, jobs):
                print(f"chunk {k}: {n} rows", flush=True)
        d = pd.concat([pd.read_parquet(x) for x in sorted((bf.DATA / "daily_parts").glob("*.parquet"))])
        d.to_parquet(bf.DATA / "daily.parquet", index=False)
        print("frames built", flush=True)


if __name__ == "__main__":
    main()
