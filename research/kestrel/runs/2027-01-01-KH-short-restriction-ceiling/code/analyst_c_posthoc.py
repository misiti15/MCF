# Educational only — not financial advice
"""KH-16 analyst C — POST HOC rows (counted, never finalists) and an independent recompute of C1. DEV only.

PH1  paper R of the top-50 RDN950 rows that ARE restricted at the entry (common, undated etb, valid trade): the
     PREREG's C-T1 already drops old-flag rows, so C-T3 on DEV holds almost no restricted rows; PH1 shows the size
     of the paper-only part that M4 is about. PH2 = the same rows not restricted (the comparison level).
Bar study, 2-year history bars, DEV 280 sessions; engine "bar study" (KH-04 bar-return event study with costs).
Usage: python analyst_c_posthoc.py --out <run>/analyst_c
"""
import argparse, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyst_c_capture as A

ap = argparse.ArgumentParser(); ap.add_argument("--panel", default="/home/user/kh16-scratch/panel")
ap.add_argument("--out", required=True); a = ap.parse_args()
nm, ses = A.load(a.panel)
good = ses[(ses.block == "dev") & (ses.scored.astype(str) == "True")].index
nm = nm[nm.session.isin(good)]
# --- independent recompute of C1 (plain group-by, no shared helper) ---
d = nm[(nm.rdn950_rk < 50) & (nm.dn950_rank <= 25) & nm.ref_ok & (nm.dn950_left_atr >= 0.25)]
g = d.groupby("session").r_e.mean() * 100
print("C1 recompute: names", len(d), "sessions", len(g), "mean %.3f pooled %.3f" % (g.mean(), 100 * d.r_e.mean()),
      "sessions with 0 lost", int((g == 0).sum()))
print("kh04f/rdn950 top-50 overlap:", int(((nm.rdn950_rk < 50) & (nm.kh04f_rk < 50)).sum()), "of", int((nm.rdn950_rk < 50).sum()),
      "| D950 in kh04f top50", int(((nm.kh04f_rk < 50) & (nm.dn950_rank <= 25)).sum()))
# --- PH1 / PH2 ---
t = nm[(nm.rdn950_rk < 50) & nm.common & nm.etb & nm.ts_valid.fillna(False).astype(bool) & nm.ref_ok]
rows = []
for name, dd in (("PH1 restricted at entry (paper only)", t[t.r_e]), ("PH2 not restricted at entry", t[~t.r_e])):
    for col, cl in (("ts_R_lr8", "LR8"), ("ts_R_strict", "LR8-strict"), ("ts_R_quote", "at the quote")):
        x = A.trade_stats(dd, col, name, cost=cl)
        x["stop_rate"] = float(dd.ts_stopped.astype(float).mean()); x["cost_lr8_R"] = float(dd.cost_lr8_R.mean())
        x["cost_quote_R"] = float(dd.cost_quote_R.mean())
        rows.append(x)
    print(name, dd.state.value_counts().to_dict())
# per-session difference PH1 - PH2 (sessions with both)
for col, cl in (("ts_R_lr8", "LR8"), ("ts_R_strict", "LR8-strict")):
    dl = (t[t.r_e].groupby("session")[col].mean() - t[~t.r_e].groupby("session")[col].mean()).dropna()
    x = A.sess_stats(dl, "PH1 - PH2 per session", n_items=int(t.r_e.sum()), cost=cl)
    rows.append({"row": x["row"], "cost": cl, "n": x["n"], "sessions": x["sessions"], "day_mean_R": x["mean"],
                 "avg_R_wo_best": x["wo_best"], "avg_R_wo_top2": x["wo_top2"], "day_t": x["day_t"],
                 "carry_t": x["carry_t"], "ci_lo": x["ci_lo"], "ci_hi": x["ci_hi"]})
T = A.save(rows, os.path.join(a.out, "dev_posthoc_rows.csv"))
pd.set_option("display.width", 250, "display.max_columns", 40, "display.float_format", lambda v: f"{v:.3f}")
print(T.to_string(index=False))
