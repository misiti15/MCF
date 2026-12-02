"""ROUND 6 data job: fixed random sample of 40 full sessions per split (seed 6), point-in-time universe (30 stocks +
SPY + QQQ), Alpaca SIP trades + quotes GET -> 390 one-minute rows per symbol-day (tick.aggregate); raw ticks never
stored. Output: one small .npy per symbol-day in a scratch cache dir (argv[1]); resumable.
FIT = 2024-10 + 2025-03..09; CHECK = 2025-10-01..2026-11-27; T2 = 2023-01..2024-09. Locked 2024-11-01..2025-02-28
never requested. NYSE half days excluded. Educational only - not financial advice."""
import json, os, sys, time, concurrent.futures as cf
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, requests
sys.path.insert(0, str(Path(__file__).parent))
import tick

HERE = Path(__file__).parent
HALF = {"2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-07-02"}
RANGES = {"FIT": [("2024-10-01", "2024-10-31"), ("2025-03-01", "2025-09-30")],
          "CHECK": [("2025-10-01", "2026-11-27")], "T2": [("2023-01-01", "2024-09-30")]}


def sessions(a, b):
    r = requests.get("https://data.alpaca.markets/v2/stocks/bars", headers=tick.H,
                     params={"symbols": "SPY", "timeframe": "1Day", "start": a, "end": b, "limit": 10000, "feed": "sip"})
    r.raise_for_status()
    return [x["t"][:10] for x in r.json()["bars"]["SPY"]]


def sample_days():
    out = {}
    rng = np.random.default_rng(6)
    for sp, rr in RANGES.items():
        d = sorted(x for a, b in rr for x in sessions(a, b) if x not in HALF and not ("2024-11-01" <= x <= "2025-02-28"))
        out[sp] = sorted(rng.choice(d, 40, replace=False).tolist())
        out[sp + "_n_sessions"] = len(d)
    return out


def job(args):
    cache, sp, sym, day = args
    f = Path(cache) / f"{sp}_{sym}_{day}.npy"
    if f.exists():
        return 0
    with cf.ThreadPoolExecutor(40) as ex:
        r = tick.fetch_day(sym, day, ex)
    df = tick.aggregate(*r)
    np.save(f, df.to_numpy(np.float32))
    return len(r[1]) + len(r[3])


if __name__ == "__main__":
    cache = Path(sys.argv[1]); cache.mkdir(parents=True, exist_ok=True)
    dp = HERE / "out/days.json"
    if not dp.exists():
        json.dump(sample_days(), open(dp, "w"), indent=1)
    days = json.load(open(dp)); uni = json.load(open(HERE / "out/universe.json"))
    order = sys.argv[2].split(",") if len(sys.argv) > 2 else ["FIT", "CHECK", "T2"]
    for sp in order:
        jobs = [(str(cache), sp, s, d) for d in days[sp] for s in uni[sp]["context"] + uni[sp]["stocks"]]
        t0 = time.time(); n = 0
        with Pool(3, maxtasksperchild=20) as p:
            for i, k in enumerate(p.imap_unordered(job, jobs)):
                n += k
                if i % 100 == 0:
                    print(sp, i, len(jobs), f"{n/1e6:.0f}M recs", f"{time.time()-t0:.0f}s", flush=True)
        print(sp, "done", f"{time.time()-t0:.0f}s", flush=True)
