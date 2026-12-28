"""KH-03 costs skeptic, step 1. Educational only - not financial advice.

(a) Independent re-computation of the T1 / T2 trade forms of the three frozen cells straight from the reduced
    1-minute bars (bars/<day>.npz) with the cost formulas written out in common.py, compared with the builder's
    columns (t1_gross_R, t1_R_lr8, t1_R_strict, t2_*).
(b) Break-even: before-cost result per trade in bp and R, the cost charged, and the largest round-trip cost at which
    the form would still be >= 0.
Bar study ("KH-03 bar-return event study with costs"); robustness check only.
Usage: python 01_reproduce_breakeven.py [dev|holdout]
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from common import FROZEN, NMIN, bars, cell_rows, fmt, load, lr8_entry, lr8_fees, lr8_mkt_exit, lr8_stop_exit, \
    strict_total, tstats

split = sys.argv[1] if len(sys.argv) > 1 else "holdout"
rows, shocks = load(split), load(split, "shocks")
pd.set_option("display.width", 250)


def recompute(r: pd.DataFrame, h: int, hedge: str) -> pd.DataFrame:
    """T1 (stop at 1R on 1-minute highs / lows from the entry bar, stop first, gap -> bar open, time exit at the last
    bar starting <= entry + h - 1) and T2 (no stop, b_T x the trigger fund on the other side) from raw bars."""
    out = []
    for (day, ), g in r.groupby(["session"]):
        B = bars(day)
        iT = B["ix"][hedge]
        for x in g.itertuples():
            i = B["ix"][x.symbol]
            m = int(x.m_e)
            O, H, L, C = B["O"][i], B["H"][i], B["L"][i], B["C"][i]
            fe = O[m]
            one_r = 0.25 * x.atr14
            stop = fe - x.side * one_r
            k = m + h - 1
            # time exit: last actual bar starting <= k
            j = k
            while j >= m and not np.isfinite(C[j]):
                j -= 1
            fh = C[j]
            stopped, fill = False, np.nan
            for q in range(m, min(k, NMIN - 1) + 1):
                if not np.isfinite(C[q]):
                    continue
                if (x.side > 0 and L[q] <= stop) or (x.side < 0 and H[q] >= stop):
                    stopped = True
                    fill = min(O[q], stop) if x.side > 0 else max(O[q], stop)
                    break
            px_out = fill if stopped else fh
            gross = x.side * (px_out - fe)
            fees = lr8_fees(fe, day)
            c_lr8 = lr8_entry(fe) + fees + (lr8_stop_exit(fill) if stopped else lr8_mkt_exit(fe))
            c_str = strict_total(fe) + (lr8_stop_exit(fill) if stopped else 0.0)
            # T2
            tq = k
            Tc, To = B["C"][iT], B["O"][iT]
            while tq >= 0 and not np.isfinite(Tc[tq]):
                tq -= 1
            te = To[m] if np.isfinite(To[m]) else x.T_e
            g2 = x.side * ((fh - fe) - x.bT * fe * (Tc[tq] / te - 1.0))
            hs = x.bT * fe / te
            c2_str = strict_total(fe) + hs * strict_total(te)
            c2_lr8 = (lr8_entry(fe) + fees + lr8_mkt_exit(fe)) + hs * (lr8_entry(te) + lr8_fees(te, day) + lr8_mkt_exit(te))
            out.append((x.Index, fe, gross / one_r, (gross - c_lr8) / one_r, (gross - c_str) / one_r, stopped,
                        g2 / one_r, (g2 - c2_lr8) / one_r, (g2 - c2_str) / one_r, gross / fe * 1e4,
                        c_lr8 / fe * 1e4, c_str / fe * 1e4, one_r / fe * 1e4, g2 / fe * 1e4, c2_lr8 / fe * 1e4,
                        c2_str / fe * 1e4))
    cols = ["sk_fe", "sk_t1_gross_R", "sk_t1_R_lr8", "sk_t1_R_strict", "sk_stopped", "sk_t2_gross_R", "sk_t2_R_lr8",
            "sk_t2_R_strict", "t1_gross_bp", "t1_lr8_bp", "t1_strict_bp", "one_r_bp", "t2_gross_bp", "t2_lr8_bp",
            "t2_strict_bp"]
    return r.join(pd.DataFrame([o[1:] for o in out], index=[o[0] for o in out], columns=cols))


print(f"=== KH-03 costs skeptic, step 1, split = {split} (bar study, robustness check) ===")
for key, (d, sset, h, minf) in FROZEN.items():
    r = cell_rows(rows, shocks, d, sset, h, minf)
    hedge = "ETHA" if d.startswith("ETHA") else "IBIT"
    r = recompute(r, h, hedge)
    print(f"\n##### {key}: {d}, set {sset}, hold {h} min, rows {len(r)}, sessions {r.session.nunique()}")
    # (a) agreement with the builder's columns
    for a, b in (("sk_t1_gross_R", f"t1_gross_R_{h}"), ("sk_t1_R_lr8", f"t1_R_lr8_{h}"),
                 ("sk_t1_R_strict", f"t1_R_strict_{h}"), ("sk_t2_gross_R", f"t2_gross_R_{h}"),
                 ("sk_t2_R_lr8", f"t2_R_lr8_{h}"), ("sk_t2_R_strict", f"t2_R_strict_{h}")):
        dlt = (r[a] - r[b]).abs()
        print(f"  check {a:<16} vs builder {b:<16}: max |diff| {dlt.max():.2e}  rows differing > 1e-6: {(dlt > 1e-6).sum()}")
    print(f"  stopped flag mismatches: {(r.sk_stopped != r[f't1_stopped_{h}'].astype(bool)).sum()};  stop rate "
          f"{100 * r.sk_stopped.mean():.1f}%;  1R median {r.one_r_bp.median():.0f} bp of price "
          f"(p10 {r.one_r_bp.quantile(.1):.0f}, p90 {r.one_r_bp.quantile(.9):.0f})")
    # (b) forms
    forms = {"T1-long": ("t1", r[r.side > 0]), "T1-short ETB": ("t1", r[(r.side < 0) & r.etb]),
             "T2 pair both": ("t2", r), "T2 long": ("t2", r[r.side > 0]),
             "T2 short ETB": ("t2", r[(r.side < 0) & r.etb])}
    for name, (f, x) in forms.items():
        print(f"  --- {name}")
        for lab, col in (("before costs R", f"sk_{f}_gross_R"), ("after LR8 R", f"sk_{f}_R_lr8"),
                         ("after LR8-strict R", f"sk_{f}_R_strict")):
            print(f"      {lab:<20} {fmt(tstats(x, col))}")
        gb = tstats(x, f"{f}_gross_bp")
        print(f"      before costs, bp     {fmt(gb, 2)}")
        print(f"      cost charged, bp: LR8 {x[f'{f}_lr8_bp'].mean():.1f}, LR8-strict {x[f'{f}_strict_bp'].mean():.1f}"
              f"  -> break-even round-trip cost {max(gb['avg'], 0):.1f} bp; cost / before-cost move: "
              + (f"LR8 {x[f'{f}_lr8_bp'].mean() / gb['avg']:.1f}x, strict {x[f'{f}_strict_bp'].mean() / gb['avg']:.1f}x"
                 if gb["avg"] > 0 else "move <= 0"))
    # by group, T1 both sides (shorts on ETB names) and the per-trade cost
    x = r[(r.side > 0) | r.etb]
    print("  --- by group, T1 (long all + short easy-to-borrow), before-cost bp vs cost bp")
    for gname, gg in x.groupby("group"):
        gb = tstats(gg, "t1_gross_bp")
        print(f"      {gname:<4} n {gb['n']:>5}/{gb['sessions']:>3}  before costs {gb['avg']:+6.2f} bp (day t {gb['day_t']:+.2f}, "
              f"w/o best {gb['wo_best']:+.2f}, w/o top2 {gb['wo_top2']:+.2f})  LR8 {gg.t1_lr8_bp.mean():5.1f} bp  "
              f"strict {gg.t1_strict_bp.mean():5.1f} bp  median price ${gg.sk_fe.median():.2f}")
    r.to_parquet(f"/home/user/kh03-scratch/skeptic_costs_{split}_{d}_{sset}_{h}.parquet")
