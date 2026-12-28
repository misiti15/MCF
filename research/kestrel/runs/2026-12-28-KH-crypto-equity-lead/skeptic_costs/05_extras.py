"""KH-03 costs skeptic, step 5: smaller checks. Educational only - not financial advice.
Bar study + "Alpaca SIP quotes sample"; robustness checks on the frozen cells only.

 A. Time-stamp cross-check from the quotes: NBBO mid at the entry instant vs the study's t+2 open print, per DST
    regime (a one-minute or one-hour stamp error would show as a large gap).
 B. Share of sampled entries the live runner's own gates would skip (live.max_spread_bps = 30).
 C. Holdout-period spreads applied to the DEV rows of the frozen cells (rough: bp offsets by name measured on
    2026-06..12 quotes, applied to 2025-03..2026-05 trades) - only to see whether the DEV rows that were positive
    on plain LR8 survive a quote-crossing fill.
 D. Recently listed names: easy-to-borrow short rows within 60 sessions of a name's first pack day (the borrow
    flag is a December 2026 snapshot).
 E. Cost tiers (row D17) re-drawn with the measured round trip.
"""
from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd

from common import FROZEN, S, cell_rows, fmt, load, lr8_entry, lr8_fees, lr8_mkt_exit, lr8_stop_exit, tstats

pd.set_option("display.width", 250)
Q = pd.read_parquet(f"{S}/skeptic_quotes_prevailing.parquet")
hr, hs_ = load("holdout"), load("holdout", "shocks")
r2 = hr[hr.delay == 2][["event_id", "symbol", "F_e", "side", "m_e", "t", "session"]]
q = Q[Q.leg == "entry"].merge(r2, on=["event_id", "symbol", "session", "t"], how="inner")
q["mid"] = (q.bid + q.ask) / 2
q["dev_bp"] = (q.mid / q.F_e - 1) * 1e4
q["dst"] = np.where((q.session < "2026-11-01"), "EDT (to 2026-10-30)", "EST (from 2026-11-02)")
print("=== A. NBBO mid at the entry instant vs the t+2 open print (bp) ===")
print(q.groupby("dst").dev_bp.agg(n="size", mean="mean", mean_abs=lambda x: x.abs().mean(), p99_abs=lambda x: x.abs().quantile(.99),
                                  max_abs=lambda x: x.abs().max()).round(2).to_string())
print("   for scale: the median |1-minute return| of these names is about 15-25 bp; a one-minute stamp slip would show "
      "a mean |gap| of that size, an hour's slip far more.")

print("\n=== B. sampled entry quotes wider than the live gate (30 bp) ===")
e = Q[(Q.leg == "entry") & ~Q.symbol.isin(["IBIT", "ETHA"])]
print(f"  all followers: {100 * (e.spread_bp > 30).mean():.1f}% of {len(e)} entry quotes; by name (>= 2%):")
w = e.groupby("symbol").spread_bp.apply(lambda x: 100 * (x > 30).mean()).round(1)
print("  " + ", ".join(f"{k} {v}%" for k, v in w[w >= 2].sort_values(ascending=False).items()))

# per-name mean offsets (bp) from the direct sample, all three cells pooled
off = []
for key, (d, sset, h, minf) in FROZEN.items():
    r = cell_rows(hr, hs_, d, sset, h, minf)
    r = r[r.m_e == r.t + 2]
    qq = Q[Q.cell == key]
    qe = qq[qq.leg == "entry"].set_index(["event_id", "symbol"])
    qx = qq[qq.leg == "exit"].set_index(["event_id", "symbol"])
    idx = pd.MultiIndex.from_arrays([r.event_id, r.symbol])
    s = r.side.to_numpy()
    eo = s * (np.where(s > 0, qe.ask.reindex(idx), qe.bid.reindex(idx)) - r.F_e) / r.F_e * 1e4
    xo = s * (r[f"F_{h}"] - np.where(s > 0, qx.bid.reindex(idx), qx.ask.reindex(idx))) / r.F_e * 1e4
    off.append(pd.DataFrame({"symbol": r.symbol.to_numpy(), "eo": eo.to_numpy(), "xo": xo.to_numpy()}))
off = pd.concat(off).dropna()
nm = off.groupby("symbol").agg(eo=("eo", "mean"), xo=("xo", "mean"), n=("eo", "size"))
nm["round_trip_cross_bp"] = nm.eo + nm.xo
print("\n=== per-name measured quote-crossing offsets, bp of price (entry vs the open print, exit vs the close print) ===")
print(nm.round(2).sort_values("round_trip_cross_bp").to_string())
nm.round(3).to_csv("out/05_offsets_by_name.csv")

print("\n=== C. DEV rows of the frozen cells with holdout-period quote-crossing offsets (rough) ===")
dr, ds = load("dev"), load("dev", "shocks")
for key, (d, sset, h, minf) in FROZEN.items():
    r = cell_rows(dr, ds, d, sset, h, minf).copy()
    fe, one_r = r.F_e, r.one_r
    stopped = r[f"t1_stopped_{h}"].astype(bool)
    fees = np.array([lr8_fees(p, s) for p, s in zip(fe, r.session)])
    add = lr8_entry(fe) + fees + np.where(stopped, lr8_stop_exit(r.t1_fill.fillna(0)), lr8_mkt_exit(fe))
    cross = (r.symbol.map(nm.eo).fillna(nm.eo.mean()) + np.where(stopped, 0, r.symbol.map(nm.xo).fillna(nm.xo.mean()))) * fe / 1e4
    r["X1"] = (r[f"t1_gross_R_{h}"] * one_r - cross - add) / one_r
    for name, z in (("T1-long", r[r.side > 0]), ("T1-short easy-to-borrow", r[(r.side < 0) & r.etb])):
        print(f"  {key:<12} {name:<24} plain LR8      {fmt(tstats(z, f't1_R_lr8_{h}'))}")
        print(f"  {key:<12} {name:<24} LR8-strict     {fmt(tstats(z, f't1_R_strict_{h}'))}")
        print(f"  {key:<12} {name:<24} Q1 cross + LR8 {fmt(tstats(z, 'X1'))}")

print("\n=== D. easy-to-borrow short rows of recently listed names (first pack day = first day in daily/) ===")
first = {}
days = sorted(os.path.basename(f)[:10] for f in glob.glob(f"{S}/daily/*.parquet"))
names = sorted(set(sum([list(cell_rows(hr, hs_, *v).symbol.unique()) for v in FROZEN.values()], [])))
for dday in days:
    sy = set(pd.read_parquet(f"{S}/daily/{dday}.parquet", columns=["symbol"]).symbol)
    for n_ in names:
        if n_ in sy and n_ not in first:
            first[n_] = dday
    if len(first) == len(names):
        break
pos = {d_: i for i, d_ in enumerate(days)}
print("  first pack day:", {k: v for k, v in first.items() if v > days[0]})
for split, (rr, ss) in (("dev", (dr, ds)), ("holdout", (hr, hs_))):
    for key, (d, sset, h, minf) in FROZEN.items():
        r = cell_rows(rr, ss, d, sset, h, minf)
        sh = r[(r.side < 0) & r.etb]
        age = sh.session.map(pos) - sh.symbol.map(first).map(pos)
        new = (sh.symbol.map(first) > days[0]) & (age < 60)
        print(f"  {split:<8} {key:<12} easy-to-borrow short rows {len(sh)}: {100 * new.mean():.1f}% in a name's first 60 pack sessions "
              f"({', '.join(sorted(sh[new].symbol.unique())) or 'none'})")

print("\n=== E. cost tiers re-drawn with the measured round trip (holdout rows of P0; Q1 = crossing + plain LR8) ===")
d, sset, h, minf = FROZEN["P0 (cell 2)"]
r = cell_rows(hr, hs_, d, sset, h, minf).copy()
r["q1_bp"] = r.symbol.map(nm.round_trip_cross_bp) + r.cost_lr8_bp
t = r.groupby("symbol").agg(rows=("q1_bp", "size"), px=("F_e", "median"), strict_bp=("cost_strict_bp", "mean"),
                            low_tier_share=("cost_tier", lambda x: (x == "low").mean()), q1_bp=("q1_bp", "mean")).round(2)
print(t.sort_values("q1_bp").to_string())
print(f"  registered low tier: {(r.cost_tier == 'low').sum()} rows, charged {r[r.cost_tier == 'low'].cost_strict_bp.mean():.1f} bp, "
      f"measured {r[r.cost_tier == 'low'].q1_bp.mean():.1f} bp;  high tier: {(r.cost_tier == 'high').sum()} rows, charged "
      f"{r[r.cost_tier == 'high'].cost_strict_bp.mean():.1f} bp, measured {r[r.cost_tier == 'high'].q1_bp.mean():.1f} bp; "
      f"rows with a measured round trip <= 10 bp: {100 * (r.q1_bp <= 10).mean():.1f}%")
