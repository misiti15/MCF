# Educational only — not financial advice
"""KH-05 costs skeptic, step 3: measured spreads at 12:01:00 / 15:55:00 ET and the trade forms re-costed with fills
at the quote. Sources: (a) bar study on 2-year history bars / Live session bars (engine "KH-04 bar-return event study
with costs", 12:01 entry); (b) "Alpaca SIP quotes sample" (step 2). Neither is Live trades. Every row is POST-HOC
and counted; none can pass anything.
Fill levels (same definitions as KH-04's costs skeptic):
  registered : entry at the 12:01 open print, time exit at the 15:54 close print, LR8 / LR8-strict;
               registered "at the quote" = LR8 + 2 x KH-04's 11:21 half-spread (table by price x dollar volume).
  Q1 : buy at the offer / sell at the bid in force at 12:01:00 and (time exits only) at 15:55:00, plain LR8 on top.
       A stopped trade pays the entry crossing + the LR8 stop charge.
  Q2 "MCF shadow fills B": Q1 + max($0.02, 2.0 x 3.6 bp) at the entry + 3 bp of the fill more on a stop."""
from __future__ import annotations

import glob
import io
import json
import os

import numpy as np
import pandas as pd

from skeptic_costs_common import OUT, S, SK, day_stats, fmt, load_block, ser_stats
from skeptic_costs_02_quotes_sample import prevailing

BUF = io.StringIO()
NLOOK = [0]


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    BUF.write(s + "\n")


def load_quotes() -> pd.DataFrame:
    res = []
    for f in sorted(glob.glob(f"{SK}/quotes/*.parquet")):
        ses, minute, tag = os.path.basename(f)[:-8].split("_")
        q = pd.read_parquet(f)
        if len(q):
            res.append(prevailing(q).assign(session=ses, leg="entry" if minute == "151" else "exit", src=tag))
    q = pd.concat(res, ignore_index=True).sort_values("src").drop_duplicates(["session", "symbol", "leg"], keep="first")
    w = q.pivot(index=["session", "symbol"], columns="leg", values=["bid", "ask", "mid", "spread_bp", "spread_c", "age_s", "bid_sz",
                                                                     "ask_sz", "after_T", "spread_bp_med_win"])
    w.columns = [f"{a}_{b}" for a, b in w.columns]
    w = w.reset_index()
    for c in w.columns:
        if c not in ("session", "symbol"):
            w[c] = pd.to_numeric(w[c], errors="coerce")
    return w


def recost(g: pd.DataFrame, direction: int, hs_e=None, hs_x=None) -> pd.DataFrame:
    """direction +1 = T-CONT, −1 = T-REV. With hs_e / hs_x (bp columns) -> table extrapolation; else each trade's own quotes."""
    g = g[(g.side12 != 0) & g.validcl].copy()
    g["dir"] = direction * g.side12
    L = (g.dir > 0).to_numpy()
    st = np.where(L, g.my_l_st, g.my_s_st).astype(bool)
    fill = np.where(L, g.my_l_fill, g.my_s_fill)
    if hs_e is None:
        ent = np.where(L, g.ask_entry - g.p_e, g.p_e - g.bid_entry)                 # worse than the print by this much
        have_x = g.bid_exit.notna().to_numpy() & (g.mxcl == 384).to_numpy()
        exd = np.where(L, g.pxcl - g.bid_exit, g.ask_exit - g.pxcl)
        exh = ((g.ask_exit - g.bid_exit) / 2).fillna((g.ask_entry - g.bid_entry) / 2)
        ex = np.where(st, 0.0, np.where(have_x, exd, exh))
    else:
        ent = g[hs_e] * g.p_e / 1e4
        ex = np.where(st, 0.0, g[hs_x] * g.p_e / 1e4)
    r1 = g.one_r
    g["st"] = st
    g["ent_bp"], g["ex_bp"] = ent / g.p_e * 1e4, np.where(st, np.nan, ex / g.p_e * 1e4)
    g["gross"] = np.where(L, g.my_l_g, g.my_s_g)
    g["lr8"] = np.where(L, g.my_l_lr8, g.my_s_lr8)
    g["strict"] = np.where(L, g.my_l_str, g.my_s_str)
    g["reg_quote"] = g.lr8 - 2 * g.hs_x_bp * g.p_e / 1e4 / r1
    g["Q1"] = g.lr8 - (ent + ex) / r1
    g["Q2"] = g.Q1 - (np.maximum(0.02, 7.2e-4 * g.p_e) + np.where(st, 3e-4 * np.nan_to_num(fill), 0.0)) / r1
    g["Q1_half"] = g.lr8 - 0.5 * (ent + ex) / r1
    g["short_ok"] = L | (g.etb & ~g.ssr12).to_numpy()
    return g


BASES = (("before costs", "gross"), ("LR8", "lr8"), ("LR8-strict", "strict"), ("registered at the quote (11:21 table)", "reg_quote"),
         ("Q1 measured quote + LR8", "Q1"), ("Q2 shadow fills B", "Q2"), ("half the crossing + LR8", "Q1_half"))


def main():
    q = load_quotes()
    pl = pd.read_parquet(f"{SK}/quotes_plan.parquet")[["session", "symbol", "grp"]]
    U = {b: load_block(b) for b in ("dev", "holdout")}
    T = {b: pd.read_parquet(f"{S}/sk_costs/top_trades_{b}.parquet") for b in ("dev", "holdout")}
    u = pd.concat(U.values(), ignore_index=True)
    x = pl.merge(q, on=["session", "symbol"], how="left").merge(u, on=["session", "symbol"], how="left")
    P("KH-05 costs skeptic step 3. Alpaca SIP quotes sample (12:01:00 and 15:55:00 ET) joined to the bar study.")
    P(f"sample: planned {len(pl):,} name-sessions on {pl.session.nunique()} sessions; entry quote back for {int(x.bid_entry.notna().sum()):,}, exit quote for {int(x.bid_exit.notna().sum()):,}; "
      f"sessions with quotes: holdout {x[x.bid_entry.notna() & (x.split == 'holdout')].session.nunique()}, DEV {x[x.bid_entry.notna() & (x.split == 'dev')].session.nunique()}")
    x = x[x.bid_entry.notna()].copy()
    # price basis: 2-year history bars are split-adjusted, quotes are not
    f = x.p_e / x.mid_entry
    x["adj_basis"] = np.abs(np.log(f)) > 0.03
    x["adj_factor"] = np.where(x.adj_basis, f, 1.0)
    for c in ("bid_entry", "ask_entry", "mid_entry", "bid_exit", "ask_exit", "mid_exit", "spread_c_entry", "spread_c_exit"):
        x[c] = x[c] * x.adj_factor
    P(f"price basis: {int(x.adj_basis.sum())} of {len(x):,} ({100 * x.adj_basis.mean():.2f}%) rescaled to the bar basis; by tier {x.groupby('tier').adj_basis.mean().round(4).to_dict()}")
    x["hs_e_m"], x["hs_x_m"] = x.spread_bp_entry / 2, x.spread_bp_exit / 2
    x["sp_R"] = (x.ask_entry - x.bid_entry) / x.one_r
    x["gate30"], x["gate25"] = x.spread_bp_entry > 30, x.sp_R > 0.25
    x["gate_any"] = x.gate30 | x.gate25
    x["print_vs_mid_bp"] = (x.p_e / x.mid_entry - 1) * 1e4
    x["print_in_hs"] = (x.p_e - x.mid_entry) / ((x.ask_entry - x.bid_entry) / 2).replace(0, np.nan)
    x["print_inside"] = (x.p_e >= x.bid_entry - 1e-9) & (x.p_e <= x.ask_entry + 1e-9)
    x["pos_usd"] = 125.0 / (x.one_r / x.p_e)                       # ARENA size: 1R = 0.125% of $100,000
    # Displayed size is NOT used: the feed's size unit changes inside the window (round lots on the 2025 sessions,
    # shares on the late-2026 sessions; seen in the raw sample), so "offer size in $" cannot be trusted without the
    # switch date. The columns stay in the CSV as NaN on purpose.
    x["ask_usd"], x["bid_usd"] = np.nan, np.nan
    x["mover"] = x.y.astype(bool)

    # ---------------------------------------------------------------- A. spreads
    P("\n== A. quoted spread at the entry instant (12:01:00) and at the time exit (15:55:00) ==")
    rows = []

    def sp_row(lbl, blk, g):
        if len(g) < 5:
            return
        rows.append({"block": blk, "group": lbl, "n": len(g), "sessions": g.session.nunique(), "median_price": g.p_e.median(),
                     "spread_entry_bp_mean": g.spread_bp_entry.mean(), "spread_entry_bp_median": g.spread_bp_entry.median(),
                     "spread_entry_bp_p90": g.spread_bp_entry.quantile(.9), "spread_entry_cents_median": g.spread_c_entry.median(),
                     "spread_exit_bp_mean": g.spread_bp_exit.mean(), "spread_exit_bp_median": g.spread_bp_exit.median(),
                     "spread_entry_R_mean": g.sp_R.mean(), "spread_entry_R_median": g.sp_R.median(),
                     "half_spread_entry_bp_mean": g.hs_e_m.mean(), "half_spread_exit_bp_mean": g.hs_x_m.mean(),
                     "registered_table_half_spread_bp_mean (11:21, used twice)": g.hs_x_bp.mean(),
                     "round_trip_cross_bp_mean (half in + half out)": (g.hs_e_m + g.hs_x_m).mean(),
                     "registered_cross_bp_mean (2 x table)": (2 * g.hs_x_bp).mean(),
                     "charged_LR8_bp_mean": g.cost_lr8_bp.mean(), "charged_strict_bp_mean": g.cost_strict_bp.mean(),
                     "measured_cost_bp_mean (cross + LR8)": (g.hs_e_m + g.hs_x_m + g.cost_lr8_bp).mean(),
                     "measured_cost_R_mean (cross + LR8, no stop)": ((g.hs_e_m + g.hs_x_m + g.cost_lr8_bp) * g.p_e / 1e4 / g.one_r).mean(),
                     "registered_quote_cost_R_mean": g.cost_quote_R.mean(),
                     "ratio_measured_to_LR8": (g.hs_e_m + g.hs_x_m + g.cost_lr8_bp).mean() / g.cost_lr8_bp.mean(),
                     "ratio_measured_to_strict": (g.hs_e_m + g.hs_x_m + g.cost_lr8_bp).mean() / g.cost_strict_bp.mean(),
                     "wider_than_30bp_pct": 100 * g.gate30.mean(), "wider_than_25pct_of_stop_pct": 100 * g.gate25.mean(),
                     "fails_live_spread_gate_pct": 100 * g.gate_any.mean(),
                     "print_vs_mid_bp_mean": g.print_vs_mid_bp.mean(), "print_vs_mid_abs_bp_median": g.print_vs_mid_bp.abs().median(),
                     "print_inside_quote_pct": 100 * g.print_inside.mean(), "quote_age_s_median": g.age_s_entry.median(),
                     "offer_size_usd_median": g.ask_usd.median(), "position_usd_median": g.pos_usd.median(),
                     "offer_smaller_than_position_pct": np.nan,
                     "ssr12_pct": 100 * g.ssr12.mean(), "not_etb_pct": 100 * (~g.etb).mean()})
        NLOOK[0] += 1

    for blk in ("holdout", "dev"):
        xb = x[x.split == blk]
        sp_row("top 50 (sampled)", blk, xb[xb.grp == "top"])
        sp_row("other eligible names", blk, xb[xb.grp == "ctrl"])
        tp = xb[xb.grp == "top"]
        sp_row("top 50, afternoon mover (flagged mover)", blk, tp[tp.mover])
        sp_row("top 50, not a mover", blk, tp[~tp.mover])
        sp_row("top 50, on the morning list", blk, tp[tp.am_y])
        sp_row("top 50, not on the morning list", blk, tp[~tp.am_y])
        for t in ("2y", "live"):
            sp_row(f"top 50, tier {t}", blk, tp[tp.tier == t])
        sp_row("top 50, leveraged / inverse fund", blk, tp[tp.lev])
        sp_row("top 50, morning up", blk, tp[tp.side12 > 0])
        sp_row("top 50, morning down", blk, tp[tp.side12 < 0])
        for b, g in tp.groupby("px_bucket", observed=True):
            sp_row(f"top 50, price {b}", blk, g)
    sp = pd.DataFrame(rows)
    sp.to_csv(f"{OUT}/03_spreads.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        P(sp[sp.group.isin(["top 50 (sampled)", "other eligible names", "top 50, afternoon mover (flagged mover)", "top 50, not a mover",
                             "top 50, tier 2y", "top 50, tier live"])].round(2).set_index(["block", "group"]).T.to_string())
    for blk in ("holdout", "dev"):
        xb = x[x.split == blk]
        a = xb[xb.grp == "top"].groupby("session").spread_bp_entry.mean()
        b = xb[xb.grp == "ctrl"].groupby("session").spread_bp_entry.mean()
        P(f"  {blk}: top-50 minus other-names spread at 12:01, bp, paired by session: {fmt(ser_stats(a - b), dec=2)}")
        tp = xb[xb.grp == "top"]
        a = tp[tp.mover].groupby("session").gate_any.mean()
        b = tp[~tp.mover].groupby("session").gate_any.mean()
        P(f"  {blk}: live-gate failure share, flagged movers minus other top-50 names, points: {fmt(ser_stats(100 * (a - b)), dec=2)}")
        NLOOK[0] += 2

    # ---------------------------------------------------------------- B. print vs quote
    P("\n== B. is the 12:01 open print a fill a market order could get? (m_e = 12:01 rows only) ==")
    for blk in ("holdout", "dev"):
        g = x[(x.split == blk) & (x.grp == "top") & (x.m_e == 151)]
        P(f"  {blk}: n {len(g):,}; print − mid mean {g.print_vs_mid_bp.mean():+.2f} bp, |print − mid| median {g.print_vs_mid_bp.abs().median():.2f} bp, "
          f"in half-spreads: mean {g.print_in_hs.mean():+.3f}, |.| median {g.print_in_hs.abs().median():.2f}; print inside the 12:01:00 quote {100 * g.print_inside.mean():.1f}%; "
          f"a buyer at the offer pays {((g.ask_entry - g.p_e) / g.p_e * 1e4).mean():+.2f} bp more than the print, a seller at the bid gets {((g.p_e - g.bid_entry) / g.p_e * 1e4).mean():+.2f} bp less "
          f"(half-spread {g.hs_e_m.mean():.2f} bp); no print in the 12:01 minute: {100 * (x[(x.split == blk) & (x.grp == 'top')].m_e > 151).mean():.1f}% of sampled top-50 rows")
        NLOOK[0] += 1

    # ---------------------------------------------------------------- C. sampled trades at their own quotes
    P("\n== C. both trade forms on the SAMPLED top-50 trades, each at its own quotes ==")
    tr = []
    xs = {}
    for blk in ("holdout", "dev"):
        g0 = x[(x.split == blk) & (x.grp == "top")].merge(
            T[blk][["session", "symbol"] + [c for c in T[blk].columns if c.startswith("my_")]], on=["session", "symbol"], how="inner")
        xs[blk] = g0
        for nm, d in (("T-REV", -1), ("T-CONT", 1)):
            g = recost(g0, d)
            for side, m in (("long + short ok", g.short_ok), ("long + short ok, passing the live spread gate", g.short_ok & ~g.gate_any)):
                gg = g[m]
                for basis, col in BASES:
                    st = day_stats(gg, col)
                    tr.append({"block": blk, "form": nm, "side": side, "basis": basis, **st})
                    P(f"  {blk:7s} {nm:6s} {side:46s} {basis:38s} {fmt(st)}")
                    NLOOK[0] += 1
            gg = g[g.short_ok]
            P(f"          entry worse than the print {gg.ent_bp.mean():.1f} bp (half-spread {gg.hs_e_m.mean():.1f}); time exit worse than the print {gg.ex_bp.mean():.1f} bp; "
              f"cost: LR8 {(gg.gross - gg.lr8).mean():.3f}R, strict {(gg.gross - gg.strict).mean():.3f}R, registered quote {(gg.gross - gg.reg_quote).mean():.3f}R, "
              f"Q1 {(gg.gross - gg.Q1).mean():.3f}R, Q2 {(gg.gross - gg.Q2).mean():.3f}R; fails the live gate {100 * gg.gate_any.mean():.1f}%; stop rate {100 * gg.st.mean():.1f}%")
    pd.DataFrame(tr).to_csv(f"{OUT}/03_tradeform_at_quote_sampled.csv", index=False)

    # ---------------------------------------------------------------- D. extrapolate to every top-50 trade
    P("\n== D. both trade forms on ALL top-50 trades, own 12:01 / 15:55 half-spread table (price bucket x dollar-volume third; cells n < 15 -> bucket mean) ==")
    ex_rows, summ = [], {}
    for blk in ("holdout", "dev"):
        s0 = xs[blk]
        tab = s0.groupby(["px_bucket", "adv_t"], observed=True).agg(hs_e=("hs_e_m", "mean"), hs_x=("hs_x_m", "mean"), n=("hs_e_m", "size"),
                                                                     reg=("hs_x_bp", "mean")).reset_index()
        tb = s0.groupby("px_bucket", observed=True).agg(hs_e_b=("hs_e_m", "mean"), hs_x_b=("hs_x_m", "mean")).reset_index()
        tab.assign(block=blk).to_csv(f"{OUT}/03_half_spread_table_{blk}.csv", index=False)
        a = T[blk].merge(tab, on=["px_bucket", "adv_t"], how="left").merge(tb, on="px_bucket", how="left")
        thin = a.n.isna() | (a.n < 15)
        a["hs_e_t"] = np.where(thin, a.hs_e_b, a.hs_e)
        a["hs_x_t"] = np.where(thin, a.hs_x_b, a.hs_x)
        a["hs_e_t"] = a.hs_e_t.fillna(s0.hs_e_m.mean())
        a["hs_x_t"] = a.hs_x_t.fillna(s0.hs_x_m.mean())
        P(f"  {blk}: all top-50 rows: table half-spread entry {a.hs_e_t.mean():.2f} bp, exit {a.hs_x_t.mean():.2f} bp; registered table {a.hs_x_bp.mean():.2f} bp")
        for nm, d in (("T-REV", -1), ("T-CONT", 1)):
            g = recost(a, d, "hs_e_t", "hs_x_t")
            for side, m in (("long", g.dir > 0), ("short ok", (g.dir < 0) & g.short_ok), ("long + short ok", g.short_ok)):
                gg = g[m]
                for basis, col in BASES:
                    st = day_stats(gg, col)
                    ex_rows.append({"block": blk, "form": nm, "side": side, "basis": basis, **st,
                                    "cost_R_mean": float((gg.gross - gg[col]).mean()), "R_per_session": float(gg.groupby("session")[col].sum().mean())})
                    if side == "long + short ok":
                        P(f"  {blk:7s} {nm:6s} {side:16s} {basis:38s} {fmt(st)} | cost {ex_rows[-1]['cost_R_mean']:.3f}R")
                NLOOK[0] += 1
            gg = g[g.short_ok]
            b_, w_ = np.maximum(a.my_l_g, a.my_s_g).mean(), np.minimum(a.my_l_g, a.my_s_g).mean()
            cq1, cq2 = float((gg.gross - gg.Q1).mean()), float((gg.gross - gg.Q2).mean())
            summ[f"{blk}_{nm}"] = {"cost_Q1_R": cq1, "cost_Q2_R": cq2, "cost_lr8_R": float((gg.gross - gg.lr8).mean()), "cost_strict_R": float((gg.gross - gg.strict).mean()),
                                  "cost_registered_quote_R": float((gg.gross - gg.reg_quote).mean()),
                                  "breakeven_side_accuracy_Q1_pct": float(100 * (cq1 - w_) / (b_ - w_)), "breakeven_side_accuracy_Q2_pct": float(100 * (cq2 - w_) / (b_ - w_))}
        P(f"  {blk}: side accuracy needed to break even: " + json.dumps({k: round(v['breakeven_side_accuracy_Q1_pct'], 1) for k, v in summ.items() if k.startswith(blk)})
          + " at Q1; " + json.dumps({k: round(v['breakeven_side_accuracy_Q2_pct'], 1) for k, v in summ.items() if k.startswith(blk)}) + " at Q2")
        NLOOK[0] += 1
    pd.DataFrame(ex_rows).to_csv(f"{OUT}/03_tradeform_at_quote_all_rows.csv", index=False)

    # ---------------------------------------------------------------- E. tradable capture
    P("\n== E. how much of the capture sits in names MCF's own live spread gate would take ==")
    for blk in ("holdout", "dev"):
        tp = x[(x.split == blk) & (x.grp == "top")]
        fm = tp[tp.mover]
        tot = U[blk].y.groupby(U[blk].session).sum().mean()
        hit = (U[blk].y & U[blk].top).groupby(U[blk].session).sum().mean()
        gf, gfm = tp.gate_any.mean(), fm.gate_any.mean()
        dn_only = fm.y_dn & ~fm.y_up
        noshort = dn_only & (fm.ssr12 | ~fm.etb)
        both = (fm.gate_any | noshort).mean()
        P(f"  {blk}: top-50 names failing the gate {100 * gf:.1f}% (30 bp: {100 * tp.gate30.mean():.1f}%, quarter of the stop: {100 * tp.gate25.mean():.1f}%); flagged movers failing {100 * gfm:.1f}% (n {len(fm)}); "
          f"flagged movers a session {hit:.1f} of {tot:.1f} -> in gate-passing names about {hit * (1 - gfm):.1f} ({100 * hit * (1 - gfm) / tot:.1f}%); "
          f"down-side flagged movers that cannot be sold short at the market (restriction proxy or not easy to borrow): {100 * noshort[dn_only].mean():.1f}% of {int(dn_only.sum())}; "
          f"fails the gate OR is such a down mover: {100 * both:.1f}% -> tradable flagged movers about {hit * (1 - both):.1f} a session ({100 * hit * (1 - both) / tot:.1f}%)")
        P(f"  {blk}: why flagged movers fail more: spread {fm.spread_bp_entry.mean():.1f} bp vs {tp[~tp.mover].spread_bp_entry.mean():.1f} bp; 1R = {1e4 * (fm.one_r / fm.p_e).mean():.0f} bp of price vs {1e4 * (tp[~tp.mover].one_r / tp[~tp.mover].p_e).mean():.0f} bp "
          f"(median {1e4 * (fm.one_r / fm.p_e).median():.0f} vs {1e4 * (tp[~tp.mover].one_r / tp[~tp.mover].p_e).median():.0f}); lowest-ATR% third of the session: {100 * (fm.atr_t3 == 0).mean():.1f}% vs {100 * (tp[~tp.mover].atr_t3 == 0).mean():.1f}%")
        summ[f"{blk}_gate"] = {"top50_fail_pct": float(100 * gf), "flagged_mover_fail_pct": float(100 * gfm), "flagged_per_session": float(hit),
                               "flagged_gate_pass_per_session": float(hit * (1 - gfm)), "flagged_tradable_per_session": float(hit * (1 - both)), "movers_per_session": float(tot)}
        NLOOK[0] += 1
    summ["posthoc_looks"] = NLOOK[0]
    json.dump(summ, open(f"{OUT}/03_summary.json", "w"), indent=1)
    P(f"\npost-hoc looks in this script: {NLOOK[0]}")
    open(f"{OUT}/03_out.txt", "w").write("Educational only — not financial advice\n" + BUF.getvalue())


if __name__ == "__main__":
    main()
