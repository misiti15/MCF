"""WB-U-1217 copy of wb_top25_1216 verify.py (spec parent may be the superset module). Module / stub parity: each copy's written module + config stub, run through the same raw-hit step on one open
month, must give the same qualifying bars as the scored spec (parent hits + gates / window / min_adv). Educational only."""
import json, sys, yaml
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import wbcore as W, evalx as E
PR = json.load(open(sys.argv[1])); WT = Path(sys.argv[2]); MONTHS = (sys.argv[3] if len(sys.argv) > 3 else "2026-09,2026-12").split(",")
import research.history2y.lib as lib
lib.DATA = W.B.DATA
E.set_ctx950()
bad = 0; n = 0
for month in MONTHS:
    f = lib.load_month(month, context=True)
    f = f[[c for c in f.columns if not c.startswith(("win_", "r_long", "r_short"))]]
    f["symbol"] = f["symbol"].astype(str); f["date"] = f["date"].astype(str)
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    fx = W.B.with_head(f, W.B.head_rows_t1(month, f))
    H = pd.read_parquet(W.SP / "raw" / f"raw_{month}.parquet")
    H["setup"] = H.setup.astype(str)
    for p, r in PR.items():
        for c in r["copies"]:
            y = yaml.safe_load(open(WT / c["config"]))["strategies"][c["id"]]
            y = dict(y); y["module"] = str(WT / y["module"])
            inv = W.inventory({c["id"]: y})[-1:]
            mods = {c["id"]: W.load_mod(c["id"], y["module"])}
            o = W.raw_hits(f, fx, inv, mods)
            got = set(zip(o.symbol, o.date, o.tod)) if len(o) else set()
            sp = dict(c["spec"]); par = sp.pop("parent")
            x = H[H.setup == par]
            if sp.get("min_adv"):
                x = x[x.adv20.fillna(0) >= sp["min_adv"]]
            if sp.get("gates"):
                x = x[E.gate_mask(x, [tuple(g) for g in sp["gates"]])]
            if sp.get("window"):
                x = x[(x.tod >= sp["window"][0]) & (x.tod <= sp["window"][1])]
            want = set(zip(x.symbol, x.date, x.tod))
            ok = got == want
            n += 1; bad += (not ok)
            geo = (y.get("geom"), y.get("r_atr_frac"), y.get("refire"), y.get("refire_cooldown"), y.get("time_stop_min"), y.get("time_stop_min_r"), y.get("spy_exit_pct"), y.get("trail_r"), y.get("trail_after_r"))
            print("OK " if ok else "BAD", month, c["id"][-70:], len(got), len(want), len(got - want), len(want - got), geo, flush=True)
print("verified", n, "mismatch", bad)
