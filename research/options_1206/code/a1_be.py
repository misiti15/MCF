"""A1 extra: break-even stock move and option leverage for long 0.50-delta options on the live trades. Educational only - not financial advice."""
import sys, json
import pandas as pd, numpy as np
P = pd.read_parquet(sys.argv[1])
s = P[P.dirn == "sig"].copy()
out = {}
for e in ["0D", "W", "M"]:
    y = s[(s["shape"] == "L50") & (s.exp_b == e)].dropna(subset=["ret1.5", "ret0.0"]).copy()
    y["up"] = (y.S_x / y.S_e - 1) * np.sign(y.side) * 100
    bb = np.polyfit(y.up, y["ret1.5"] * 100, 1); bg = np.polyfit(y.up, y["ret0.0"] * 100, 1)
    out[e] = dict(n=int(len(y)), median_move_pct=round(float(y.up.median()), 3), mean_move_pct=round(float(y.up.mean()), 3),
                  option_pct_per_1pct_stock=round(float(bb[0]), 1), breakeven_move_pct_x1_5=round(float(-bb[1] / bb[0]), 3),
                  breakeven_move_pct_gross=round(float(-bg[1] / bg[0]), 3), stock_went_trade_way_pct=round(float((y.up > 0).mean() * 100), 1),
                  median_premium_pct_of_stock=round(float((y.prem / y.S_e).median() * 100), 2))
print(json.dumps(out, indent=1)); json.dump(out, open(sys.argv[2], "w"), indent=1)
