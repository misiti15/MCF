"""ROUND 6 data coverage from the 1-minute cache: per split, symbol-days present, NBBO updates and trade prints per
symbol-day (median, total), minutes with no quote update, median quoted spread. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from tick import COLS
C = {c: i for i, c in enumerate(COLS)}; HERE = Path(__file__).parent
cache = Path(sys.argv[1]); out = {}
days = json.load(open(HERE / "out/days.json")); uni = json.load(open(HERE / "out/universe.json"))
for sp in ("FIT", "CHECK", "T2"):
    rows = []
    for d in days[sp]:
        for s in uni[sp]["context"] + uni[sp]["stocks"]:
            f = cache / f"{sp}_{s}_{d}.npy"
            if not f.exists():
                rows.append({"sym": s, "ok": 0}); continue
            a = np.load(f)
            rows.append({"sym": s, "ok": 1, "nq": np.nansum(a[:, C["n_q"]]), "nt": np.nansum(a[:, C["n_t"]]),
                         "empty_min": int((np.nan_to_num(a[:, C["n_q"]]) == 0).sum()), "spr": np.nanmedian(a[:, C["spr_mean"]])})
    r = pd.DataFrame(rows); st = r[r.sym.isin(uni[sp]["stocks"])]
    out[sp] = {"symdays": int(r.ok.sum()), "expected": len(r), "quotes_total_M": round(r.nq.sum() / 1e6, 1),
               "trades_total_M": round(r.nt.sum() / 1e6, 1), "stock_median_quotes_per_day": int(st.nq.median()),
               "stock_median_trades_per_day": int(st.nt.median()), "SPY_median_quotes_per_day": int(r[r.sym == "SPY"].nq.median()),
               "minutes_without_quote_update_pct": round(100 * r.empty_min.sum() / (390 * r.ok.sum()), 3),
               "stock_median_spread_bps": round(float(st.spr.median()), 2)}
    print(sp, out[sp])
json.dump(out, open(HERE / "out/coverage.json", "w"), indent=1, default=float)
