"""B25 step 1: lab frames + context tables + head/tail rows from the rebuilt 1-minute cache, all inside the scratch
export of the code base (trunk decafa46d), with the repo's own builders unchanged:
  research/history2y/build_frames.py --context      (frames, daily table, lab context; locked block never present)
  research/gen_pool_1222/code/headtail.py <trunk>   (research/bdi/cwt/test_b/prep.one: 15:05-15:55 tail rows)
Then (--drop-cache) removes the 1-minute cache except SPY / QQQ to keep the disk use down.
Educational only - not financial advice.

    PYTHONPATH=<scratch>/pylib python b1_frames.py --trunk <scratch>/trunk [--workers 4] [--drop-cache]
"""
import argparse, os, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--trunk", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--drop-cache", action="store_true")
    a = ap.parse_args()
    trunk = Path(a.trunk).resolve()
    assert REPO not in trunk.parents
    env = dict(os.environ)
    env.pop("MCF_HIST_ALLOW_LOCKED", None)                      # never
    env["PYTHONPATH"] = os.pathsep.join([str(trunk)] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
    t0 = time.time()
    subprocess.run([sys.executable, str(trunk / "research/history2y/build_frames.py"), "--context", "--workers",
                    str(a.workers)], check=True, cwd=trunk, env=env)
    print("frames + context", round(time.time() - t0), "s", flush=True)
    assert not (trunk / "research/history2y/data/locked").exists(), "locked frames must not exist"
    t1 = time.time()
    subprocess.run([sys.executable, str(REPO / "research/gen_pool_1222/code/headtail.py"), str(trunk)], check=True,
                   cwd=trunk, env=env)
    print("headtail", round(time.time() - t1), "s", flush=True)
    if a.drop_cache:
        for p in (trunk / "data/cache_hist/1Min").glob("*.parquet"):
            if p.stem not in ("SPY", "QQQ"):
                p.unlink()
        print("1-minute cache dropped (SPY, QQQ kept)", flush=True)
