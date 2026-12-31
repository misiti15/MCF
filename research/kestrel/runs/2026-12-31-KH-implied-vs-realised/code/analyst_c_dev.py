#!/usr/bin/env python3
"""KH-09 analyst C, DEV-only extras.  Educational only — not financial advice.

(1) Independent rebuild of A1 on DEV-score (PREREG section 8): X, the im_atr tercile and the matcher are
    recomputed here from raw columns (s0, s_close, IM, im_atr), not read from the builder's X / controls.
(2) Post-hoc cuts of lane C, each LABELLED post-hoc and counted; none can be a finalist.
Opens *_dev files only.  Bar study (2-year history bars + Alpaca option bars on DEV); engine "KH-09 option-bar
straddle event study with the options_1206 cost model".
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import holdout_C as H  # noqa: E402

S = sys.argv[1] if len(sys.argv) > 1 else "/home/user/kh09-scratch"
OUT = os.path.join(HERE, "..", "results")
rd = lambda stem, cols=None: pd.read_parquet(os.path.join(S, f"{stem}_dev.parquet"), columns=cols)  # noqa: E731

# ------------------------------------------------------------------ (1) A1 rebuild
o = rd("opt09", ["session", "symbol", "dev_part", "in_E950", "flag", "unflag", "optv", "D", "IM", "im_atr", "s0"])
oc = rd("outcomes09", ["session", "symbol", "s_close", "X", "y"])
o = o[(o.dev_part == "score") & o.optv & o.in_E950].merge(oc, on=["session", "symbol"], how="left")
assert o.session.max() <= "2026-05-21" and o.session.min() >= "2025-09-09"
o["X_me"] = np.minimum(np.abs(o.s_close / o.s0 - 1.0) / o.IM, 5.0) - 1.0
o["db"] = np.where(o.D == 0, "0", np.where(o.D <= 2, "1-2", "3+"))
pr = o.groupby("session").im_atr.transform(lambda v: (v.rank(method="average") - 0.5) / max(v.notna().sum(), 1)).fillna(0.5)
o["t3"] = np.minimum((pr * 3).astype(int), 2)
o["ln"] = np.log(o.IM)
rows = []
for _, g in o.groupby(["session", "db", "t3"], sort=False):
    ev, pool = g[g.flag], g[g.unflag].sort_values("symbol")
    if not len(ev) or not len(pool):
        continue
    pv, px = pool.ln.to_numpy(), pool.X_me.to_numpy()
    for e in ev.itertuples(index=False):
        j = np.argsort(np.abs(pv - e.ln), kind="stable")[:3]
        rows.append((e.session, e.symbol, e.X_me, float(np.nanmean(px[j]))))
a1 = pd.DataFrame(rows, columns=["session", "symbol", "x", "ctrl"])
a1["diff"] = a1.x - a1.ctrl
a1k, left = H.min_names(a1, 3)
r = H.stats(a1k, "diff", "A1 rebuilt by analyst C (X flagged - X controls, R1, cap 5, >= 3 names)", "check", count=False)
H.stats(a1k, "x", "A4 level rebuilt: mean X of flagged names", "check", count=False)
H.stats(a1k, "ctrl", "control level: mean X of controls", "check", count=False)
print(f"A1 rebuild: flagged valid {int(o.flag.sum())}, with a control {len(a1)}, sessions left out (< 3) {left}; "
      f"max |X_me - builder X| = {np.nanmax(np.abs(o.X_me - o.X)):.2e}")

# ------------------------------------------------------------------ (2) post-hoc lane C
fz = json.load(open(H.FROZEN))
t = rd("trades09")
t = t[(t.dev_part == "score") & t.in_E950].copy()
t["x_short_cm"] = -t.x_ret_gross - (t.x_ret_gross - t.x_ret_cm)
ctr = H.rebuild_trade_controls(t, fz)
c1 = t[t.flag & t.abc & t.x_ok].merge(oc[["session", "symbol", "y"]], on=["session", "symbol"], how="left")
P = "post-hoc"
H.stats(c1[c1.x_kind == "print"], "x_ret_cm", "PH1 C1, both exit legs printed (no parity / intrinsic)", P)
H.stats(c1[c1.D.between(1, 2)], "x_ret_cm", "PH2 C1, expiry in 1-2 sessions", P)
H.stats(c1[c1.D >= 3], "x_ret_cm", "PH3 C1, expiry in 3+ sessions", P)
H.stats(c1[c1.common], "x_ret_cm", "PH4 C1, class-known common stocks only", P)
H.stats(c1[c1.y == True], "x_ret_cm", "PH5 HINDSIGHT ceiling: C1 trades that became catalogue movers", P)  # noqa: E712
H.stats(c1[c1.y == True], "x_ret_gross", "   PH5 before costs", "level", count=False)  # noqa: E712
H.stats(c1[c1.y != True], "x_ret_cm", "   PH5 complement: C1 trades that did not", "level", count=False)  # noqa: E712
for lo, hi in ((1, 10), (11, 25), (26, 50)):
    H.stats(c1[c1["rank"].between(lo, hi)], "x_ret_cm", f"PH6 C1, rank {lo}-{hi}", P)
d5 = H.diff_frame(c1, ctr, t, "x_ret_cm")
d5["w"] = d5["diff"].clip(-100, 100)
H.stats(d5, "w", "PH7 C5-all with each difference clipped at +/-100 points", P)
c1["x_w"] = c1.x_ret_cm.clip(upper=200)
H.stats(c1, "x_w", "PH8 C1 with each trade capped at +200%", P)
# diagnostics (counts / price checks, not return configurations)
v = c1[c1.valid].merge(rd("opt09", ["session", "symbol", "P"]), on=["session", "symbol"], how="left")
drift = (v.e_call + v.e_put) / v.P - 1.0
print(f"diagnostic: entry premium (09:51-09:59 vw) vs the 09:50 straddle P: median {100 * drift.median():+.2f}%, "
      f"mean {100 * drift.mean():+.2f}%, n {len(v)}; entry minute median call {c1.m_e_call.median():.0f} "
      f"put {c1.m_e_put.median():.0f} (minutes after 09:30)")
print(f"diagnostic: half spread (cost model, x1.5) median {100 * c1.half_spread_cm.median():.2f}% of price; "
      f"entry premium median ${(c1.e_call + c1.e_put).median():.2f}; names {c1.symbol.nunique()}; "
      f"top 10 names share of trades {c1.symbol.value_counts().head(10).sum() / len(c1):.0%}; "
      f"lists {c1['list'].value_counts().to_dict()}")
print("top names:", c1.symbol.value_counts().head(12).to_dict())
gross, cost = c1.groupby("session").x_ret_gross.mean().mean(), (c1.x_ret_gross - c1.x_ret_cm).groupby(c1.session).mean().mean()
print(f"break-even: C1 gross {gross:+.2f}% against a cost of {cost:.2f}% at the 1.5 x line -> the trade is at zero "
      f"only if the whole round trip costs {gross:.2f}% of premium = {1.5 * gross / cost:.2f} x the table spread "
      f"(fee ignored)")
res = pd.DataFrame(H.ROWS)
cols = ["row", "kind", "n", "sessions", "mean", "wo_best_day", "wo_top2_days", "best_day_share", "day_t", "carry_t",
        "worst_day", "green_days", "pooled_mean", "pooled_median", "win_share"]
pd.set_option("display.width", 250, "display.max_colwidth", 90)
print(res[cols].to_string(index=False, float_format=lambda x: f"{x:.3f}"))
print("post-hoc configurations here:", H.N_CONFIG.get("post-hoc", 0))
res[cols].to_csv(os.path.join(OUT, "C_dev_posthoc_rows.csv"), index=False)

# ------------------------------------------------------------------ bridge to lane A (post-hoc, counted 1)
n0 = len(H.ROWS)
tx = t.merge(oc[["session", "symbol", "X"]], on=["session", "symbol"], how="left")
ev = tx[tx.flag & tx.abc & tx.x_ok & tx.optv]
dX = H.diff_frame(ev, ctr, tx, "X")
H.stats(dX, "diff", "PH9 bridge: X (realised / implied - 1), C1 trades - their trade controls, all sessions", "post-hoc")
H.stats(dX, "X", "   PH9 flagged level X", "level", count=False)
H.stats(dX, "ctrl", "   PH9 control level X", "level", count=False)
for lab, m in (("D = 0", ev.D == 0), ("D >= 1", ev.D >= 1)):
    H.stats(H.diff_frame(ev[m], ctr, tx, "x_ret_gross"), "diff", f"   PH9 C5-all before costs, {lab}", "level", count=False)
    H.stats(H.diff_frame(ev[m], ctr, tx, "X"), "diff", f"   PH9 X difference, {lab}", "level", count=False)
r2 = pd.DataFrame(H.ROWS[n0:])
print(r2[cols].to_string(index=False, float_format=lambda x: f"{x:.3f}"))
print("post-hoc configurations in this file, total:", H.N_CONFIG.get("post-hoc", 0))
pd.DataFrame(H.ROWS)[cols].to_csv(os.path.join(OUT, "C_dev_posthoc_rows.csv"), index=False)
