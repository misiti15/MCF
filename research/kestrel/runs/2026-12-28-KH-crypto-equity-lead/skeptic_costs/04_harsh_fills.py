"""KH-03 costs skeptic, step 4: quoted spreads at the entry / exit instants and the trade forms of the three frozen
cells re-costed with harsher, defensible fills. Educational only - not financial advice.

Sources (never mixed in one number without saying so):
  - bar study on the builder's HOLDOUT rows (2-year history bars to 2026-10-05, Live session bars after) for the
    trade path (entry print, stop, exit print) - "KH-03 bar-return event study with costs";
  - "Alpaca SIP quotes sample" (03_quotes_sample.py: seeded sample of holdout events, the NBBO at the entry instant
    = start of minute t+2 and at the exit instant = entry + hold) for where a market order would fill.
Not Live trades. ROBUSTNESS CHECK on the frozen cells only; nothing here is a new cell or a finalist.

Fill levels, per trade ($ per share, then / 1R where 1R = 0.25 x ATR14):
  M0  registered: entry = the t+2 open print, exit = the exit bar's close print, cost LR8-strict (reproduced).
  M0b registered, plain LR8 (reproduced).
  Q1  "LR8 on its real basis": entry at the far quote of the NBBO at the entry instant (ask for a buy, bid for a
      short), time exit at the near quote at the exit instant (bid for a sell, ask for a cover), THEN plain LR8 on
      top (entry 1 bp, market exit max(1 cent, 1 bp), stop exit max(2 cents, 4 bp), fees). Reason: LR8 was calibrated
      as an add-on to Alpaca paper fills, which already pay the quote (research/live_ready/NOTES.md "Paper already
      pays the quote"; mean entry slip +4.4 bp = the half-spread). A bar-open print carries no spread.
  Q2  "MCF shadow fills B": Q1 plus max(2 cents, 2.0 x 3.6 bp) at the entry and 3 bp more on a stop fill
      (config shadow.fill_profiles.B, the owner's deliberately conservative fill level).
  T2 pair: the trigger-fund leg crosses its own quote at both ends too (hedge shares = b_T x F_e / T_e).
"direct" rows use only trades whose own quotes were sampled; "extrapolated" rows apply each name's mean measured
offsets (bp of price) to EVERY holdout row of the cell.
Usage: python 04_harsh_fills.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import FROZEN, S, bars, cell_rows, fmt, load, lr8_entry, lr8_fees, lr8_mkt_exit, lr8_stop_exit, tstats

pd.set_option("display.width", 250)
rows, shocks = load("holdout"), load("holdout", "shocks")
Q = pd.read_parquet(f"{S}/skeptic_quotes_prevailing.parquet")
Q = Q[Q.age_s <= 10.5]
print("=== Alpaca SIP quotes sample: coverage ===")
print(Q.groupby(["cell", "leg"]).agg(events=("event_id", "nunique"), sessions=("session", "nunique"),
                                      symbol_quotes=("symbol", "size"), median_age_s=("age_s", "median"),
                                      max_pages=("pages", "max")).to_string())

# ------------------------------------------------------------------------------------------ 1. quoted spreads
print("\n=== 1. Quoted spread (NBBO, full width) at the ENTRY instant and at the EXIT instant, by name ===")
print("    (crossing once in and once out costs one full spread; LR8-strict / LR8 = what the study charged, mean bp)")
st = rows[(rows.delay == 2) & rows.def_id.isin(["IBIT_1m_K3", "IBIT_1m_K4", "ETHA_1m_K3"])].groupby("symbol").agg(
    strict_bp=("cost_strict_bp", "mean"), lr8_bp=("cost_lr8_bp", "mean"), px=("F_e", "median"))
e = Q[Q.leg == "entry"].groupby("symbol").agg(n_entry=("spread_bp", "size"), spread_bp_mean=("spread_bp", "mean"),
                                              spread_bp_med=("spread_bp", "median"), spread_bp_p90=("spread_bp", lambda x: x.quantile(.9)),
                                              spread_c_med=("spread_c", "median"), ask_sz_med=("ask_sz", "median"))
x = Q[Q.leg == "exit"].groupby("symbol").agg(exit_spread_bp_mean=("spread_bp", "mean"), exit_spread_bp_med=("spread_bp", "median"))
tab = e.join(x).join(st)
tab["true_LR8_basis_bp"] = (tab.spread_bp_mean + tab.exit_spread_bp_mean) / 2 + tab.lr8_bp
tab["strict_minus_true"] = tab.strict_bp - tab.true_LR8_basis_bp
print(tab.round(2).sort_values("px").to_string())
tab.round(3).to_csv("out/04_spreads_by_name.csv")

# ------------------------------------------------------------------------------------------ 2. re-costed forms
res_lines = []
for key, (d, sset, h, minf) in FROZEN.items():
    hedge = "ETHA" if d.startswith("ETHA") else "IBIT"
    r = cell_rows(rows, shocks, d, sset, h, minf)
    r = r[r.m_e == r.t + 2].copy()
    one_r, fe, side = r.one_r, r.F_e, r.side
    stopped = r[f"t1_stopped_{h}"].astype(bool)
    fh = r[f"F_{h}"]
    fees = np.array([lr8_fees(p, s) for p, s in zip(fe, r.session)])
    lr8_add = lr8_entry(fe) + fees + np.where(stopped, lr8_stop_exit(r.t1_fill.fillna(0)), lr8_mkt_exit(fe))
    gross1 = r[f"t1_gross_R_{h}"] * one_r                                  # $ per share, stop included
    gross2 = r[f"t2_gross_R_{h}"] * one_r
    hs = r.bT * fe / r.T_e
    te = r.T_e
    lr8_hedge = hs * (lr8_entry(te) + np.array([lr8_fees(p, s) for p, s in zip(te, r.session)]) + lr8_mkt_exit(te))
    # --- quotes of the sampled events (entry and exit) for followers and the hedge fund
    q = Q[(Q.cell == key)]
    qe = q[q.leg == "entry"].set_index(["event_id", "symbol"])[["bid", "ask", "spread_bp"]]
    qx = q[q.leg == "exit"].set_index(["event_id", "symbol"])[["bid", "ask", "spread_bp"]]
    idx = pd.MultiIndex.from_arrays([r.event_id, r.symbol])
    hidx = pd.MultiIndex.from_arrays([r.event_id, [hedge] * len(r)])
    eb, ea = qe.bid.reindex(idx).to_numpy(), qe.ask.reindex(idx).to_numpy()
    xb, xa = qx.bid.reindex(idx).to_numpy(), qx.ask.reindex(idx).to_numpy()
    heb, hea = qe.bid.reindex(hidx).to_numpy(), qe.ask.reindex(hidx).to_numpy()
    hxb, hxa = qx.bid.reindex(hidx).to_numpy(), qx.ask.reindex(hidx).to_numpy()
    s = side.to_numpy()
    r["entry_off"] = s * (np.where(s > 0, ea, eb) - fe)                    # > 0 = worse than the bar-open print
    r["exit_off"] = s * (fh - np.where(s > 0, xb, xa))                     # > 0 = worse than the exit close print
    r["entry_off_bp"], r["exit_off_bp"] = r.entry_off / fe * 1e4, r.exit_off / fe * 1e4
    # hedge leg is on the other side: a long follower shorts the fund at its bid and covers at its ask
    th = r[f"T_{h}"]
    r["h_entry_off"] = hs * (-s) * (np.where(s > 0, heb, hea) - te)
    r["h_exit_off"] = hs * (-s) * (th - np.where(s > 0, hxa, hxb))
    b_extra = np.maximum(0.02, 2.0 * 3.6e-4 * fe)                          # fills B entry extra
    b_stop = np.where(stopped, 3e-4 * fe, 0.0)
    has = r.entry_off.notna() & (r.exit_off.notna() | stopped)
    xo = np.where(stopped, 0.0, r.exit_off)                                # a stopped trade exits at the stop
    r["Q1_t1"] = (gross1 - r.entry_off - xo - lr8_add) / one_r
    r["Q2_t1"] = (gross1 - r.entry_off - xo - lr8_add - b_extra - b_stop) / one_r
    lr8_add_ns = lr8_entry(fe) + fees + lr8_mkt_exit(fe)
    r["Q1_t2"] = (gross2 - r.entry_off - r.exit_off - r.h_entry_off - r.h_exit_off - lr8_add_ns - lr8_hedge) / one_r
    r["Q2_t2"] = r.Q1_t2 - (b_extra + hs * np.maximum(0.02, 2.0 * 3.6e-4 * te)) / one_r
    d1 = r[has]
    print(f"\n##### {key}: {d}, {sset}, {h} min. Holdout rows {len(r)}; with their own sampled quotes {len(d1)} "
          f"on {d1.event_id.nunique()} events / {d1.session.nunique()} sessions")
    print(f"  measured vs the study's prints (bp of price, mean): entry fill worse than the t+2 open by "
          f"{d1.entry_off_bp.mean():+.2f} (median {d1.entry_off_bp.median():+.2f}); exit worse than the exit close by "
          f"{d1.exit_off_bp.mean():+.2f} (median {d1.exit_off_bp.median():+.2f}); quoted spread at entry "
          f"{qe.spread_bp.reindex(idx)[has.to_numpy()].mean():.2f} bp, at exit {qx.spread_bp.reindex(idx)[has.to_numpy()].mean():.2f} bp")
    print(f"  cost per trade on these rows, bp: LR8 {d1.cost_lr8_bp.mean():.1f}; LR8-strict {d1.cost_strict_bp.mean():.1f}; "
          f"Q1 (quote crossing + LR8) {(d1.entry_off_bp + d1.exit_off_bp.fillna(0) + d1.cost_lr8_bp).mean():.1f}; "
          f"Q2 (fills B) {(d1.entry_off_bp + d1.exit_off_bp.fillna(0) + d1.cost_lr8_bp + (np.maximum(0.02, 7.2e-4 * d1.F_e) / d1.F_e * 1e4)).mean():.1f}")
    forms = {"T1-long": ("t1", lambda z: z.side > 0), "T1-short easy-to-borrow": ("t1", lambda z: (z.side < 0) & z.etb),
             "T2 pair both sides": ("t2", lambda z: z.side != 0)}
    print("  --- DIRECT (sampled trades only)")
    for name, (f, sel) in forms.items():
        z = d1[sel(d1)]
        if f == "t2":
            z = z[z.Q1_t2.notna()]
        for lab, col in (("M0b plain LR8 (registered)", f"{f}_R_lr8_{h}"), ("M0 LR8-strict (registered)", f"{f}_R_strict_{h}"),
                         ("Q1 quote crossing + LR8", f"Q1_{f}"), ("Q2 MCF fills B", f"Q2_{f}")):
            s_ = tstats(z, col)
            print(f"      {name:<24} {lab:<28} {fmt(s_)}")
            res_lines.append({"cell": key, "basis": "direct", "form": name, "fill": lab, **s_})
    # --- extrapolated: per-name mean offsets in bp applied to every holdout row of the cell
    nm = d1.groupby("symbol").agg(eo=("entry_off_bp", "mean"), xo=("exit_off_bp", "mean"), n=("entry_off_bp", "size"))
    hq_e = (qe.xs(hedge, level="symbol").spread_bp.mean() + qx.xs(hedge, level="symbol").spread_bp.mean()) / 2
    r["eo_bp"], r["xo_bp"] = r.symbol.map(nm.eo), r.symbol.map(nm.xo)
    miss = r.eo_bp.isna().sum()
    r["eo_bp"], r["xo_bp"] = r.eo_bp.fillna(nm.eo.mean()), r.xo_bp.fillna(nm.xo.mean())
    off = (r.eo_bp + np.where(stopped, 0.0, r.xo_bp)) * fe / 1e4
    r["X1_t1"] = (gross1 - off - lr8_add) / one_r
    r["X2_t1"] = (gross1 - off - lr8_add - b_extra - b_stop) / one_r
    off2 = (r.eo_bp + r.xo_bp) * fe / 1e4 + hs * te * hq_e / 1e4          # fund leg: one full spread over the round trip
    r["X1_t2"] = (gross2 - off2 - lr8_add_ns - lr8_hedge) / one_r
    r["X2_t2"] = r.X1_t2 - (b_extra + hs * np.maximum(0.02, 2.0 * 3.6e-4 * te)) / one_r
    print(f"  --- EXTRAPOLATED (each name's mean measured offsets applied to all {len(r)} holdout rows; "
          f"{miss} rows of names with no sample use the cell mean; {hedge} round-trip spread {hq_e:.2f} bp)")
    for name, (f, sel) in forms.items():
        z = r[sel(r)]
        for lab, col in (("M0b plain LR8 (registered)", f"{f}_R_lr8_{h}"), ("M0 LR8-strict (registered)", f"{f}_R_strict_{h}"),
                         ("Q1 quote crossing + LR8", f"X1_{f}"), ("Q2 MCF fills B", f"X2_{f}")):
            s_ = tstats(z, col)
            print(f"      {name:<24} {lab:<28} {fmt(s_)}")
            res_lines.append({"cell": key, "basis": "extrapolated", "form": name, "fill": lab, **s_})
    # --- short rows under the short-sale restriction removed (02_bar_checks.py) on top of Q1 extrapolated
    bc = pd.read_parquet(f"{S}/skeptic_costs_barchk_holdout_{d}_{sset}_{h}.parquet")[["ssr"]]
    z = r.join(bc)
    z = z[(z.side < 0) & z.etb & ~z.ssr.astype(bool)]
    for lab, col in (("M0 LR8-strict", f"t1_R_strict_{h}"), ("Q1 quote crossing + LR8", "X1_t1")):
        s_ = tstats(z, col)
        print(f"      T1-short ETB, no restriction {lab:<24} {fmt(s_)}")
        res_lines.append({"cell": key, "basis": "extrapolated, no SSR rows", "form": "T1-short easy-to-borrow", "fill": lab, **s_})
    # --- by group: before-cost move vs the measured round trip
    g = r.assign(gross_bp=gross1 / fe * 1e4, q1_cost_bp=(off + lr8_add) / fe * 1e4)
    g = g[(g.side > 0) | g.etb]
    print("  --- before-cost T1 move vs round-trip cost, by group (all holdout rows; long + short easy-to-borrow)")
    for gn, gg in g.groupby("group"):
        s_ = tstats(gg, "gross_bp")
        print(f"      {gn:<4} n {s_['n']:>5}/{s_['sessions']:>3}  before costs {s_['avg']:+6.2f} bp (day t {s_['day_t']:+.2f})   "
              f"LR8 {gg.cost_lr8_bp.mean():5.1f}  LR8-strict {gg.cost_strict_bp.mean():5.1f}  Q1 measured {gg.q1_cost_bp.mean():5.1f} bp")
pd.DataFrame(res_lines).round(4).to_csv("out/04_harsh_fills.csv", index=False)
