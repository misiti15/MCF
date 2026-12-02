"""ROUND 8 execution simulation on real SIP quotes and trades (Alpaca GET only). One simulation per unique
(session, decision bar, symbol) candidate; both sides, the three fill rules (N / P / NL) and every hold of its set are
simulated on the same data (r8lib.simulate). Output: R8DATA/sim_SPLIT.parquet (one row per unique candidate).
Usage: python tick8.py SPLIT [N_LIMIT]. Educational only - not financial advice."""
import sys, time
import concurrent.futures as cf
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import r8lib as L

split = sys.argv[1]
c = pd.read_parquet(L.DATA / f"cand_{split}.parquet")
L.no_locked = None
u = c.assign(t5=c.i.isin(L.T5)).drop_duplicates(["day", "i", "sym"])[["day", "i", "sym", "t5"]]
u["set"] = np.where(u.t5, "T5", "F5")
if len(sys.argv) > 2:
    u = u.head(int(sys.argv[2]))
recs = u.to_dict("records")
t0 = time.time(); out = []; bad = 0
with cf.ThreadPoolExecutor(int(__import__("os").environ.get("R8THREADS", "48"))) as ex:
    futs = [ex.submit(L.simulate, r) for r in recs]
    for k, f in enumerate(cf.as_completed(futs)):
        try:
            out.append(f.result())
        except Exception as e:  # noqa: BLE001
            bad += 1; print("ERR", repr(e)[:200], flush=True)
        if k % 500 == 0:
            print(k, len(recs), round(time.time() - t0), "s", L.STATS, flush=True)
S = pd.DataFrame(out)
S.to_parquet(L.DATA / f"sim_{split}{'_test' if len(sys.argv) > 2 else ''}.parquet")
print("done", len(S), "errors", bad, round(time.time() - t0), "s", L.STATS)
