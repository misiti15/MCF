"""(needs <W>/priors_v2 = a build with gap_bars switched off; deleted after this run) Quality of the rebuilt priors: against the 20-day dollar volume and price live wrote into universe.csv that morning, and against the plain
fastval recipe (holes not filled; <W>/priors_v2). -> priors_check.json   Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
W = Path(sys.argv[1]); sys.path.insert(0, str(W / "wt")); IN = json.loads((W / "inputs.json").read_text()); R = {}
for f in sorted((W / "priors").glob("2026-??-??.pkl")):
    d = f.stem; p = pickle.loads(f.read_bytes()); v = pickle.loads((W / "priors_v2" / f.name).read_bytes()); prev = max(x.tail5.index[-1].date() for x in p.values() if x.tail5 is not None and len(x.tail5))
    u = pd.read_csv(W / "universe" / IN[d]["universe"]["primary"]["file"], keep_default_na=False).set_index("symbol"); k = [s for s in u.index if s in p]
    a = pd.Series({s: p[s].adv for s in k}) / u.adv[k].astype(float); c = pd.Series({s: p[s].prev_close for s in k}) / u.price[k].astype(float); at = pd.Series({s: p[s].atr for s in k}) / u.atr[k].astype(float)
    def stale(q): return sum(x.tail5 is None or not len(x.tail5) or x.tail5.index[-1].date() != prev for x in q.values())
    vd = [s for s in p if s in v and p[s].avg_cum is not None and (v[s].avg_cum is None or abs(v[s].avg_cum[60] / p[s].avg_cum[60] - 1) > .1 if p[s].avg_cum[60] > 0 else False)]
    R[d] = {"symbols": len(p), "prev_close_equals_live_pct": round(100 * float(((c - 1).abs() < 1e-3).mean()), 2), "adv_within_1pct_of_live_pct": round(100 * float(((a - 1).abs() < .01).mean()), 2), "atr_ratio_median": round(float(at.median()), 3), "prev_close_off_over_5pct": int(((c - 1).abs() > .05).sum()),
            "stale_or_no_5min_tail": {"plain recipe": stale(v), "gap-filled": stale(p)}, "no_volume_profile": {"plain recipe": sum(x.avg_cum is None for x in v.values()), "gap-filled": sum(x.avg_cum is None for x in p.values())}, "names_10:30_volume_profile_moves_over_10pct": len(vd)}
    print(d, R[d])
Path("priors_check.json").write_text(json.dumps(R, indent=1))
