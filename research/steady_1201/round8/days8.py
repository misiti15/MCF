"""ROUND 8 session sample: 40 random full sessions per split (seed 8), half days and the locked block excluded,
drawn from the Alpaca SPY daily calendar before any intraday data is read. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import r8lib as L

out = {}
for k, sp in enumerate(("FIT", "CHECK", "T2")):
    s = L.sessions(sp)
    rng = np.random.default_rng(8 + k)
    out[sp] = sorted(rng.choice(s, 40, replace=False).tolist())
    out[sp + "_pool"] = len(s)
    print(sp, len(s), out[sp][:3])
json.dump(out, open(L.HERE / "out/days.json", "w"), indent=1)
