"""Full-universe test of the served maths, late in the day too: python check_cache.py CHECKOUT ACCOUNT DAY
1) breadth and SPY / QQQ columns served for a poll whose names arrived late (random cuts, about 5% of names) = the live context_table;
2) `n` random (name, 5-minute bar): frame and every lab mask rebuilt by the real code from the cut bars = the served prefix.
Session replay inputs. Educational only - not financial advice."""
import sys, time
import rig
rig.use(sys.argv[1]); a, d = sys.argv[2:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 16
import numpy as np, pandas as pd
from mcf.strategies import lab_context as LC
cfg, bars, pri, notes = rig.inputs(a, d)
rng = np.random.default_rng(12)
out = {}


def hook(r, feed, cached, **k):
    c = cached
    cols = ("spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap")
    for hm in ("09:55", "11:03", "12:40", "14:25", "15:00"):
        cut = pd.Timestamp(f"{d} {hm}", tz="America/New_York"); peers = {}
        for s, b in feed.bars.items():
            n = int(np.searchsorted(feed.ns[s], cut.value)) - (int(rng.integers(1, 9)) if rng.random() < .05 else 0)
            if n > 0:
                x = b.iloc[:n]; c.on_slice(s, n, x); peers[s] = x
        served = c.context_table(peers, cols)
        real_resample = c._resample
        from mcf.data import bars as B
        keep = B.resample; B.resample = real_resample; LC._CACHE.clear()
        try:
            ref = c._table(peers, cols)
        finally:
            B.resample = keep; LC._CACHE.clear()
        done = ref.index[ref.index + pd.Timedelta(minutes=5) <= cut]
        x, y = served.reindex(done), ref.reindex(done)
        out[hm] = {"bars": len(done), "values differing": int((~((x == y) | (x.isna() & y.isna()))).to_numpy().sum())}
        print(hm, out[hm], flush=True)
    r.run = lambda **k: None                 # no session: only the maths is tested here


res = rig.run_day(a, d, "cached", hook=hook, given=(cfg, bars, pri, notes), check=N)
print(a, d, "selfcheck", {k: v for k, v in res["rig"]["selfcheck"].items()})
