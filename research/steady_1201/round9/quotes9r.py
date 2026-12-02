"""ROUND 9: resumable runner for quotes9.py (added after the PREREG commit, fetch robustness only; rules unchanged).
The first CHECK run of quotes9.py died after ~150k quotes when one GET hit its retry limit under the 429 rate limit
(two splits were fetching at once) and nothing had been saved. This runner fetches the same quotes with the same
r9lib.quote_at (identical definition: newest valid NBBO with timestamp <= grid time + 2 s), saves every 20k-quote
chunk to R9DATA/qparts_SPLIT/ and resumes from the saved chunks, and retries a failed GET after a 30 s pause.
  python quotes9r.py SPLIT -> R9DATA/quotes_SPLIT.parquet. Educational only - not financial advice."""
import sys, time
import numpy as np, pandas as pd
import r9lib as L

_get = L.get


def patient_get(url, params):
    for att in range(30):
        try:
            return _get(url, params)
        except RuntimeError:
            time.sleep(30)
    raise RuntimeError(f"GET failed after patient retries {url}")


L.get = patient_get
sp = sys.argv[1]
P = pd.read_parquet(L.DATA / f"pool_{sp}.parquet")
pairs = sorted(set(zip(P.date, P.sym)))
tasks = [(d, s, g) for d, s in pairs for g in L.GRID]
part = L.DATA / f"qparts_{sp}"; part.mkdir(exist_ok=True)
print(len(pairs), "name-days", len(tasks), "quotes", flush=True)
t0 = time.time(); B = 20000


def one(x):
    d, s, g = x
    return L.quote_at(s, L.open_ns(d) + g * L.MINUTE + L.LAT)


for i in range(0, len(tasks), B):
    f = part / f"{i:08d}.parquet"
    if f.exists():
        continue
    ch = tasks[i:i + B]
    r = L.pmap(one, ch, 48)
    pd.DataFrame([(d, s, g, b, a) for (d, s, g), (b, a) in zip(ch, r)],
                 columns=["date", "sym", "g", "bid", "ask"]).to_parquet(f)
    print(i + len(ch), L.STATS, f"{time.time()-t0:.0f}s", flush=True)
Q = pd.concat([pd.read_parquet(f) for f in sorted(part.glob("*.parquet"))], ignore_index=True)
assert len(Q) == len(tasks)
Q["g"] = Q.g.astype(np.int16)
Q.to_parquet(L.DATA / f"quotes_{sp}.parquet")
print(sp, len(Q), "missing", int(Q.bid.isna().sum()), L.STATS, f"{time.time()-t0:.0f}s")
