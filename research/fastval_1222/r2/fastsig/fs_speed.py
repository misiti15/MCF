"""B4 speed, measured: ONE setup alone, one process, every session it has (as in the cover), sequential. Wall and CPU
seconds per setup-session, split into config / prefilter / inputs / runner. The per-session stores (frame store,
breadth table) are setup-independent and timed separately (cache_build.log). Educational only - not financial advice."""
import json
import sys
import time
from pathlib import Path

import pandas as pd

import fs_drive as D
import fs_lib as F

HERE = Path(__file__).resolve().parent
name = sys.argv[1]
T = [t for t in D.tasks({name})]
T.sort(key=lambda x: x[2])
seen = set(); T = [t for t in T if not (t[2] in seen or seen.add(t[2]))]   # one account per session
T = T[: int(sys.argv[2])] if len(sys.argv) > 2 else T
rows = []
t0 = time.time()
for n, a, d in T:
    st = F.run_one(n, a, d, out_dir=None)
    st.pop("res", None)
    rows.append({k: st.get(k) for k in ("setup", "account", "day", "symbols_run", "t_cfg", "t_prefilter", "t_inputs",
                                         "t_run", "wall", "cpu")} | {"kept": (st.get("prefilter") or {}).get("kept")})
df = pd.DataFrame(rows)
out = {"setup": name, "sessions": len(df), "total_wall_s": round(time.time() - t0, 1),
       "median_wall_s": float(df.wall.median()), "mean_wall_s": float(df.wall.mean()),
       "median_cpu_s": float(df.cpu.median()), "mean_cpu_s": float(df.cpu.mean()),
       "p90_wall_s": float(df.wall.quantile(0.9)),
       "projected_60_sessions_min_mean_wall": round(df.wall.mean() * 60 / 60, 1),
       "parts_mean_s": df[["t_cfg", "t_prefilter", "t_inputs", "t_run"]].mean().round(2).to_dict(),
       "rows": rows, "note": "Educational only - not financial advice."}
(HERE / "speed").mkdir(exist_ok=True)
(HERE / "speed" / f"{name[:40]}.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1, default=str))
