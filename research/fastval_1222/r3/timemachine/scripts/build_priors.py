"""Capsule priors: the live prep's build_priors (unchanged) on the session's own release packs (1day pack + 24 days of
1-minute packs). usage: build_priors.py DAY... Educational only - not financial advice."""
import os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
os.environ.setdefault("MCF_REPLAY_STORE", str(HERE / "tmstore")); os.environ["MCF_REPLAY_PACKS"] = "0"
sys.path.insert(0, str(HERE / "wt")); os.chdir(HERE / "wt")
from mcf.replay import store
for d in sys.argv[1:]:
    t = time.time()
    u = sorted(set(store.pack_meta(store.pack_path(d)).get("universe") or []) | {"SPY", "QQQ"})
    p = store.build_priors_for(d, u, exact_symbols=[], tag="live")
    print(d, len(u), len(p), round(time.time() - t), "s", flush=True)
