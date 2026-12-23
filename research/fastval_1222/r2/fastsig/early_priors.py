"""Priors for the earlier window (11-10..11-16) in a private store (estore): the live prep's build_priors over the
session's pack universe, daily bars from Alpaca (fetched read-only into estore/daily.parquet), 5-minute history from
the local 1-minute packs (from 10-26 only: profiles shorter than live for the first days; labelled).
Educational only - not financial advice."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["MCF_REPLAY_STORE"] = HERE + "/estore"; os.environ["MCF_REPLAY_PACKS"] = "0"
sys.path.insert(0, HERE + "/wt"); os.chdir(HERE + "/wt")
from mcf.replay import store
for d in sys.argv[1:]:
    t = time.time()
    u = sorted(set(store.pack_meta(store.pack_path(d)).get("universe") or []) | {"SPY", "QQQ"})
    p = store.build_priors_for(d, u, exact_symbols=[], tag="live")
    print(d, len(u), len(p), round(time.time() - t), "s", flush=True)
