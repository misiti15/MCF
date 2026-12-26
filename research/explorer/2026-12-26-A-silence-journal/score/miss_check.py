"""Amendment 3: name-polls whose Live bar count (poll log `miss`) differs from what the replay hands the runner (pack bars, late names cut). Offline recompute. Educational only - not financial advice."""
import sys, json, gzip, subprocess; from pathlib import Path
S = "/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"; sys.path.insert(0, S + "/run"); sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, pandas as pd
from mcf.replay import harness, store
DAYS = [("explore1", "2026-12-04"), ("testingf", "2026-12-03"), ("testinge", "2026-12-09"), ("testing", "2026-12-10"), ("testing2", "2026-12-11"), ("gen", "2026-12-16"), ("testingd", "2026-12-18"), ("livelab", "2026-12-24"), ("explore1", "2026-12-14"), ("testingf", "2026-12-23"), ("testinge", "2026-12-24"), ("testing", "2026-12-08")]
out = {}
for a, d in DAYS:
    cfg = harness.account_config(a, d, as_live=True); br = harness.data_branch(a); bars, pri, _ = harness.session_inputs(cfg, d, universe="live", branch=br)
    o = pd.Timestamp(f"{d} 09:30", tz="America/New_York").value // 60_000_000_000
    m = {s: b.index.as_unit("ns").asi8 // 60_000_000_000 - o for s, b in bars.items() if s in pri}
    g = lambda *x: subprocess.run(["git", "-C", str(store.ROOT), *x], capture_output=True).stdout
    R = [json.loads(l) for f in sorted(g("ls-tree", "-r", "--name-only", br, f"polls/{d}").decode().split()) for l in gzip.decompress(g("show", f"{br}:{f}")).decode().splitlines()]
    n = tot = fewer = 0; names = set(); worst = {}
    for x in R:
        cut = int(x["t"][:2]) * 60 + int(x["t"][3:5]) - 570
        if cut <= 0 or not x["exp"]: continue
        late = {s: int(h[:2]) * 60 + int(h[2:]) - 570 for h, l in x["late"].items() for s in l}; k = 0
        for q, l in x["miss"].items():
            for s in l:
                if s not in m: continue
                have = int(np.searchsorted(m[s], min(cut, late.get(s, 9999) + 1)))
                if have != x["exp"] - int(q): k += 1; names.add(s); fewer += have > x["exp"] - int(q)
        n += k; tot += sum(s in m for s in bars); worst[x["t"]] = k
    w = max(worst, key=worst.get)
    out[f"{a} {d}"] = {"polls": len(R), "name_polls": tot, "differ": n, "differ_pct": round(100 * n / tot, 3), "live_had_fewer_bars": fewer, "names_touched": len(names), "worst_poll": [w, worst[w]]}
    print(a, d, out[f"{a} {d}"], flush=True)
json.dump({"note": "Offline recompute; only names Live listed in `miss` are compared. Educational only - not financial advice.", "days": out}, open(Path(__file__).parent / "miss_check.json", "w"), indent=1)
