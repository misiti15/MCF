"""KH-03 stats skeptic, step 7: the rows HOLDOUT.md keeps as 'salvage' (treasury names at 5 minutes; cell 7 with /
without a SPY 2-sigma minute), tested as differences and by name. Educational only - not financial advice.
Bar study (2-year history bars / Live session bars), not Live trades. ROBUSTNESS CHECKS, post-hoc, never finalists.

Usage: python s7_salvage_rows.py > out_s7.txt
"""
import numpy as np
import pandas as pd
from scipy import stats as st

from sk_lib import FROZEN, MINF, SETS, day_t, events, fmt, load, reg

rows = load("rows", None)
for split in ("dev", "holdout"):
    r_ = rows[rows.split == split]
    print(f"\n===== {split.upper()}")
    # cell 7: with vs without a SPY 2-sigma minute, as a difference of day means
    d, sset, h = FROZEN["c7"]
    rr = r_[(r_.def_id == d) & (r_.delay == 2)]
    spy2 = set(rr[(rr.spy_z_t.abs() >= 2) | (rr.spy_z_tm1.abs() >= 2)].event_id)
    ev = events(r_, d, SETS[sset], h, MINF[sset])
    a = ev[ev.event_id.isin(spy2)].groupby("session").v.mean()
    b = ev[~ev.event_id.isin(spy2)].groupby("session").v.mean()
    w = st.ttest_ind(a, b, equal_var=False)
    print(f" cell 7: with a SPY 2-sigma minute {a.mean():+.2f} ({len(a)} sessions) vs bitcoin-only {b.mean():+.2f} ({len(b)}): difference {a.mean() - b.mean():+.2f} bp, Welch t {w.statistic:+.2f}")
    print("   bitcoin-only shocks (no SPY 2-sigma minute):", fmt(reg(ev[~ev.event_id.isin(spy2)])))
    for hh in (5, 15, 30):
        e2 = events(r_, d, SETS[sset], hh, MINF[sset])
        print(f"   cell-7 events at {hh:2d} minutes (robustness): all {fmt(reg(e2))}")
        print(f"                              bitcoin-only: {fmt(reg(e2[~e2.event_id.isin(spy2)]))}")
    # treasury names at P0 events, 5 minutes
    d0 = "IBIT_1m_K3"
    r0 = r_[(r_.def_id == d0) & (r_.delay == 2)]
    spy2p = set(r0[(r0.spy_z_t.abs() >= 2) | (r0.spy_z_tm1.abs() >= 2)].event_id)
    tre = events(r_, d0, SETS["TRE"], 5, 2)
    print(" treasury group (MSTR, BMNR, SBET; min 2), P0 shocks, 5 minutes:", fmt(reg(tre)))
    print("   with a SPY 2-sigma minute:", fmt(reg(tre[tre.event_id.isin(spy2p)])))
    print("   bitcoin-only:             ", fmt(reg(tre[~tre.event_id.isin(spy2p)])))
    for sym in SETS["TRE"]:
        x = r0[(r0.symbol == sym) & r0.valid_5.astype(bool)].rename(columns={"H_bp_5": "v"})
        if len(x):
            print(f"   {sym}: {fmt(reg(x))} | cost LR8-strict {x.cost_strict_bp.mean():.1f} bp, LR8 {x.cost_lr8_bp.mean():.1f} bp | raw carry {reg(x.rename(columns={'v': 'h', 'raw_bp_5': 'v'}))['avg']:+.2f}")

# ---- full rows for the leave-one-month-out and sub-period cuts quoted in SKEPTIC_STATS.md
print("\n===== full rows for cuts quoted in the report")
for split, key, drop in (("holdout", "c7", "2026-07"), ("dev", "c7", "2026-01"), ("holdout", "c22", "2026-07"), ("dev", "c22", "2025-08")):
    d, sset, h = FROZEN[key]
    ev = events(rows[rows.split == split], d, SETS[sset], h, MINF[sset])
    print(f" {split.upper()} {key} without {drop}: {fmt(reg(ev[ev.session.str[:7] != drop]))}")
ev = events(rows[rows.split == "holdout"], *[FROZEN["c7"][0], SETS["STK"], 5, 3])
for lab, sub in (("2026-06..2026-09 (bitcoin -20, +7, +25, +6 %)", ev[ev.session < "2026-10-01"]), ("2026-10..2026-12 (bitcoin -8, -24, -19 %)", ev[ev.session >= "2026-10-01"])):
    print(f" HOLDOUT c7 {lab}: {fmt(reg(sub))}")
