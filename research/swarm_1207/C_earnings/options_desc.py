"""Lane C descriptive options angle (not a counted pattern): realized report-day move vs the name's typical report move,
and how often the post-report days clear the options_hold_1206 chooser break-even (0.50 delta). Educational only."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import swarmlib as S
OUT = S.SCR / "C_earnings"
a = pd.read_parquet(OUT / "cpanel.parquet", columns=["win", "f_d1_atr", "f_d3_atr", "mfe_d1_atr", "mae_d1_atr"])
r = pd.read_parquet(OUT / "reports.parquet")
r["win"] = S.window_of(r.rdate)
i = r._i.to_numpy()
r["f_d1"] = a.f_d1_atr.to_numpy()[i]; r["f_d3"] = a.f_d3_atr.to_numpy()[i]
base = a[a.win != "OUT"]
res = {}
for w in ("T3", "T2", "X"):
    d = r[r.win == w].dropna(subset=["react_atr"])
    ratio = d.react_atr.abs() / d.typ_move
    b = base[base.win == w]
    o = {"reports": int(len(d)), "median_abs_react_atr": round(float(d.react_atr.abs().median()), 2),
         "share_abs_react_ge_1atr": round(float((d.react_atr.abs() >= 1).mean()), 3),
         "share_abs_react_ge_2atr": round(float((d.react_atr.abs() >= 2).mean()), 3),
         "share_react_ge_typical": round(float((ratio >= 1).mean()), 3),
         "share_react_ge_2x_typical": round(float((ratio >= 2).mean()), 3),
         "share_react_le_half_typical": round(float((ratio <= 0.5).mean()), 3),
         "corr_abs_react_vs_typical": round(float(np.corrcoef(d.react_atr.abs()[ratio.notna()], d.typ_move[ratio.notna()])[0, 1]), 3)}
    for H, col, bcol in ((1, "f_d1", "f_d1_atr"), (3, "f_d3", "f_d3_atr")):
        for exp in (3, 7):
            be = S.option_breakeven("A", 0.5, H, exp)
            if be is None:
                continue
            o[f"post_report_H{H}_{exp}dte_be_atr"] = be
            o[f"post_report_H{H}_{exp}dte_share_absmove_clear_be"] = round(float((d[col].abs() >= be).mean()), 3)
            o[f"all_days_H{H}_{exp}dte_share_absmove_clear_be"] = round(float((b[bcol].abs() >= be).mean()), 3)
    res[w] = o
p = HERE / "options_desc.json"
json.dump({"note": "descriptive, not a counted pattern; abs move = either direction (an option buyer still needs the direction); break-evens from options_hold_1206 chooser group A 0.50 delta; Educational only - not financial advice", "windows": res}, open(p, "w"), indent=1)
print(json.dumps(res, indent=1))
