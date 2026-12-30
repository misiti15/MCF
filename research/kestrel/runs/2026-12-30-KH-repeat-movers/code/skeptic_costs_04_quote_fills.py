# Educational only — not financial advice
"""KH-04 costs skeptic, step 4: measured spreads and the trade form re-costed with fills at the quote.
Sources: (a) bar study on 2-year history bars / Live session bars (engine "KH-04 bar-return event study with costs");
(b) "Alpaca SIP quotes sample" (step 3: the national best bid / offer in force at 09:51:00 and 11:21:00 ET for a seeded
sample of repeat-mover events and no-history names). Neither is Live trades. Every row here is POST-HOC and counted;
none can pass anything. Fill levels:
  registered : entry at the 09:51 open print, time exit at the 11:20 bar's close print, LR8 / LR8-strict.
  Q1 "LR8 on its real basis": buy at the offer / sell at the bid in force at the entry instant and (for a time exit)
       at the exit instant, then plain LR8 on top. A stopped trade pays the entry crossing + the LR8 stop charge.
  Q2 "MCF shadow fills B": Q1 + max($0.02, 2.0 x 3.6 bp) at the entry + 3 bp of the fill more on a stop
       (config/default.yaml shadow.fill_profiles.B).
Reads the per-request cache, so it can run while the pull is still going."""
from __future__ import annotations

import glob
import io
import os

import numpy as np
import pandas as pd

from skeptic_costs_common import OUT, SK, day_stats, fmt
from skeptic_costs_03_quotes_sample import prevailing

BUF = io.StringIO()
NLOOK = [0]


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    BUF.write(s + "\n")


def load_quotes() -> pd.DataFrame:
    res = {}
    for f in sorted(glob.glob(f"{SK}/quotes/*.parquet")):
        ses, minute, tag = os.path.basename(f)[:-8].split("_")
        q = pd.read_parquet(f)
        if not len(q):
            continue
        pv = prevailing(q).assign(session=ses, leg="entry" if minute == "021" else "exit", src=tag)
        res[(ses, minute, tag)] = pv
    q = pd.concat(res.values(), ignore_index=True)
    q = q.sort_values("src").drop_duplicates(["session", "symbol", "leg"], keep="first")
    w = q.pivot(index=["session", "symbol"], columns="leg", values=["bid", "ask", "mid", "spread_bp", "spread_c", "age_s",
                                                                     "bid_sz", "ask_sz", "after_T", "spread_bp_med_win"])
    w.columns = [f"{a}_{b}" for a, b in w.columns]
    return w.reset_index()


def main():
    d = pd.read_parquet(f"{SK}/merged.parquet")
    pl = pd.read_parquet(f"{SK}/quotes_plan.parquet")[["session", "symbol", "grp"]]
    q = load_quotes()
    for c in q.columns:
        if c not in ("session", "symbol"):
            q[c] = pd.to_numeric(q[c], errors="coerce")
    x = pl.merge(q, on=["session", "symbol"], how="inner").merge(d, on=["session", "symbol"], how="left")
    P(f"sample: planned {len(pl):,} name-sessions on {pl.session.nunique()} sessions; quotes back for {len(x):,} on {x.session.nunique()} sessions "
      f"(holdout {x[x.split == 'holdout'].session.nunique()}, DEV {x[x.split == 'dev'].session.nunique()})")
    x = x[x.bid_entry.notna()].copy()
    # Price basis: the 2-year history bars are split-adjusted, the quotes are not. Where the 09:51 open print and the
    # quote mid differ by more than 3% the quote is rescaled to the bar's basis (spreads in bp are unchanged).
    f = x.k_p_e / x.mid_entry
    x["adj_basis"] = np.abs(np.log(f)) > 0.03
    x["adj_factor"] = np.where(x.adj_basis, f, 1.0)
    for c in ("bid_entry", "ask_entry", "mid_entry", "bid_exit", "ask_exit", "mid_exit", "spread_c_entry", "spread_c_exit"):
        x[c] = x[c] * x.adj_factor
    P(f"price basis: {int(x.adj_basis.sum())} of {len(x):,} sampled name-sessions ({100 * x.adj_basis.mean():.2f}%) have bars on a different price basis "
      f"than the quotes (split-adjusted history); names: {sorted(x[x.adj_basis].symbol.unique())[:40]}")
    P("   by block / tier: " + str(x.groupby(['split', 'tier']).adj_basis.agg(['sum', 'mean']).round(4).to_dict('index')))
    x["px_bucket"] = pd.cut(x.prev_close, [0, 10, 20, 50, 100, 250, 1e9], labels=["$5-10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"])
    r1 = 0.25 * x.atr14
    x["oneR_bp"] = r1 / x.k_p_e * 1e4
    x["hs_e_bp"] = x.spread_bp_entry / 2
    x["hs_x_bp"] = x.spread_bp_exit / 2
    x["sp_e_R"] = (x.ask_entry - x.bid_entry) / r1
    x["print_vs_mid_bp"] = (x.k_p_e / x.mid_entry - 1) * 1e4
    x["gate30"] = x.spread_bp_entry > 30
    x["gate25"] = x.sp_e_R > 0.25
    x["gate_any"] = x.gate30 | x.gate25
    x["quote_usd_ask"] = x.ask_sz_entry * 100 * x.ask_entry
    x["pos_usd"] = 125.0 / (r1 / x.k_p_e)

    # ---------------------------------------------------------------- A. spreads
    P("\n== A. Quoted spread at 09:51:00 (entry) and 11:21:00 (time exit): Alpaca SIP quotes sample ==")
    rows = []

    def sp_row(lbl, blk, g):
        if not len(g):
            return
        r = {"block": blk, "group": lbl, "n": len(g), "sessions": g.session.nunique(), "median_price": g.prev_close.median(),
             "spread_entry_bp_mean": g.spread_bp_entry.mean(), "spread_entry_bp_median": g.spread_bp_entry.median(),
             "spread_entry_bp_p90": g.spread_bp_entry.quantile(.9), "spread_entry_cents_median": g.spread_c_entry.median(),
             "spread_entry_window_median_bp_mean": g.spread_bp_med_win_entry.mean(),
             "spread_exit_bp_mean": g.spread_bp_exit.mean(), "spread_exit_bp_median": g.spread_bp_exit.median(),
             "spread_entry_R_mean": g.sp_e_R.mean(), "spread_entry_R_median": g.sp_e_R.median(),
             "round_trip_cross_bp_mean (half in + half out)": (g.hs_e_bp + g.hs_x_bp).mean(),
             "charged_LR8_bp_mean": g.cost_lr8_bp.mean(), "charged_strict_bp_mean": g.cost_strict_bp.mean(),
             "measured_Q1_bp_mean (cross + LR8)": (g.hs_e_bp + g.hs_x_bp + g.cost_lr8_bp).mean(),
             "wider_than_30bp_pct": 100 * g.gate30.mean(), "wider_than_25pct_of_stop_pct": 100 * g.gate25.mean(),
             "fails_live_spread_gate_pct": 100 * g.gate_any.mean(),
             "print_vs_mid_bp_mean": g.print_vs_mid_bp.mean(), "print_vs_mid_abs_bp_median": g.print_vs_mid_bp.abs().median(),
             "quote_age_s_median": g.age_s_entry.median(),
             "offer_size_usd_median": g.quote_usd_ask.median(), "offer_smaller_than_position_pct": 100 * (g.quote_usd_ask < g.pos_usd).mean()}
        rows.append(r)
        NLOOK[0] += 1

    for blk in ("holdout", "dev"):
        xb = x[x.split == blk]
        sp_row("all sampled", blk, xb)
        for g in ("rep_up", "rep_dn", "ctrl"):
            sp_row(g, blk, xb[xb.grp == g])
        sp_row("repeat (both)", blk, xb[xb.grp != "ctrl"])
        sp_row("repeat lag 1", blk, xb[(xb.grp != "ctrl") & (xb.lag_last == 1)])
        sp_row("repeat CNT5>=2", blk, xb[(xb.grp != "ctrl") & (xb.CNT5 >= 2)])
        for t in ("2y", "live"):
            sp_row(f"repeat, tier {t}", blk, xb[(xb.grp != "ctrl") & (xb.tier == t)])
        for b, g in xb[xb.grp != "ctrl"].groupby("px_bucket", observed=True):
            sp_row(f"repeat, price {b}", blk, g)
        for b, g in xb[xb.grp != "ctrl"].groupby("cost_tier"):
            sp_row(f"repeat, registered cost tier {b}", blk, g)
        for b, g in xb[xb.grp != "ctrl"].groupby("kind"):
            sp_row(f"repeat, class {b}", blk, g)
    sp = pd.DataFrame(rows)
    sp.to_csv(f"{OUT}/04_spreads.csv", index=False)
    P(sp.round(2).set_index(["block", "group"]).T.to_string())

    # paired per session: repeat spread minus no-history spread
    for blk in ("holdout", "dev"):
        xb = x[x.split == blk]
        a = xb[xb.grp != "ctrl"].groupby("session").spread_bp_entry.mean()
        b = xb[xb.grp == "ctrl"].groupby("session").spread_bp_entry.mean()
        st = day_stats((a - b).dropna().rename("v").reset_index(), "v")
        P(f"  {blk}: repeat minus no-history spread at entry, bp, paired by session: {fmt(st, dec=2)}")
        NLOOK[0] += 1

    # ---------------------------------------------------------------- B. trade form at the quote, sampled trades
    P("\n== B. T-CONT on the SAMPLED trades, registered vs at the quote (direct: each trade's own quotes) ==")
    tr = []
    cell = {}
    for blk in ("holdout", "dev"):
        for grp, t, sd, nm in (("rep_up", "l", 1, "long"), ("rep_dn", "s", -1, "short, all"), ("rep_dn", "s", -1, "short, etb + free")):
            g = x[(x.split == blk) & (x.grp == grp) & x[f"my_{t}_ok"]].copy()
            if nm.endswith("free"):
                g = g[g.etb & ~g.ssr]
            if not len(g):
                continue
            rr = 0.25 * g.atr14
            st = g[f"k_{t}_stopped"]
            ent = np.where(sd > 0, g.ask_entry - g.k_p_e, g.k_p_e - g.bid_entry)           # worse than the print by this much
            have_x = g.bid_exit.notna() & (g.k_mx90 == 110)
            ex_direct = np.where(sd > 0, g.k_px90 - g.bid_exit, g.ask_exit - g.k_px90)
            ex_half = (g.ask_exit - g.bid_exit) / 2
            ex = np.where(st, 0.0, np.where(have_x, ex_direct, ex_half.fillna((g.ask_entry - g.bid_entry) / 2)))
            g["ent_bp"] = ent / g.k_p_e * 1e4
            g["ex_bp"] = np.where(st, np.nan, ex / g.k_p_e * 1e4)
            g["Q1"] = g[f"my_{t}_R_lr8"] - (ent + ex) / rr
            q2 = np.maximum(0.02, 7.2e-4 * g.k_p_e) + np.where(st, 3e-4 * g[f"k_{t}_fill"].fillna(0), 0.0)
            g["Q2"] = g["Q1"] - q2 / rr
            g["Q1_gated"] = np.where(g.gate_any, np.nan, g["Q1"])
            g["Q1_half"] = g[f"my_{t}_R_lr8"] - 0.5 * (ent + ex) / rr
            for basis, col in (("before costs", f"my_{t}_gross_R"), ("LR8 (registered)", f"my_{t}_R_lr8"), ("LR8-strict (registered)", f"my_{t}_R_strict"),
                               ("Q1 at the quote + LR8", "Q1"), ("Q2 shadow fills B", "Q2"), ("Q1, only entries passing the live spread gate", "Q1_gated"),
                               ("half of the quote crossing + LR8 (if real fills get price improvement)", "Q1_half")):
                s = day_stats(g, col)
                tr.append({"block": blk, "side": nm, "basis": basis, **s})
                P(f"  {blk:7s} {nm:18s} {basis:70s} {fmt(s)}")
                NLOOK[0] += 1
            P(f"          entry worse than the print: mean {g.ent_bp.mean():.1f} bp (half-spread {g.hs_e_bp.mean():.1f}); time exit worse than the print: "
              f"{g.ex_bp.mean():.1f} bp; cost Q1 mean {((g[f'my_{t}_gross_R'] - g.Q1)).mean():.3f}R vs LR8 {(g[f'my_{t}_gross_R'] - g[f'my_{t}_R_lr8']).mean():.3f}R, "
              f"strict {(g[f'my_{t}_gross_R'] - g[f'my_{t}_R_strict']).mean():.3f}R; fails live gate {100 * g.gate_any.mean():.1f}%")
            cell[(blk, nm)] = g
    pd.DataFrame(tr).to_csv(f"{OUT}/04_tradeform_at_quote_sampled.csv", index=False)

    # ---------------------------------------------------------------- C. extrapolation to every T-CONT row
    P("\n== C. T-CONT on ALL rows, half-spreads applied by price bucket x dollar-volume tercile (EXTRAPOLATED from the sample of the same block) ==")
    d["px_bucket"] = pd.cut(d.prev_close, [0, 10, 20, 50, 100, 250, 1e9], labels=["$5-10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"])
    ex_rows = []
    for blk in ("holdout", "dev"):
        xs = x[(x.split == blk) & (x.grp != "ctrl")].copy()
        if xs.session.nunique() < 20:
            P(f"  {blk}: sample too small so far ({xs.session.nunique()} sessions); skipped")
            continue
        cuts = d[(d.split == blk) & d.REP5].adv20.quantile([1 / 3, 2 / 3]).to_numpy()
        f_adv = lambda s: np.digitize(s, cuts)
        xs["adv_t"] = f_adv(xs.adv20)
        tab = xs.groupby(["px_bucket", "adv_t"], observed=True).agg(hs_e=("hs_e_bp", "mean"), hs_x=("hs_x_bp", "mean"), n=("hs_e_bp", "size")).reset_index()
        tb = xs.groupby("px_bucket", observed=True).agg(hs_e_b=("hs_e_bp", "mean"), hs_x_b=("hs_x_bp", "mean")).reset_index()
        tab.assign(block=blk).to_csv(f"{OUT}/04_half_spread_table_{blk}.csv", index=False)
        a = d[(d.split == blk) & d.REP5].copy()
        a["adv_t"] = f_adv(a.adv20)
        a = a.merge(tab, on=["px_bucket", "adv_t"], how="left").merge(tb, on="px_bucket", how="left")
        thin = a.n.isna() | (a.n < 15)
        a["hs_e"] = np.where(thin, a.hs_e_b, a.hs_e)
        a["hs_x"] = np.where(thin, a.hs_x_b, a.hs_x)
        for t, sd, nm in (("l", 1, "long"), ("s", -1, "short, all"), ("s", -1, "short, etb + free")):
            g = a[(a.last_side == sd) & a[f"my_{t}_ok"]].copy()
            if nm.endswith("free"):
                g = g[g.etb & ~g.ssr]
            rr = 0.25 * g.atr14
            st = g[f"k_{t}_stopped"]
            cross = (g.hs_e + np.where(st, 0.0, g.hs_x)) * g.k_p_e / 1e4
            g["Q1"] = g[f"my_{t}_R_lr8"] - cross / rr
            g["Q2"] = g["Q1"] - (np.maximum(0.02, 7.2e-4 * g.k_p_e) + np.where(st, 3e-4 * g[f"k_{t}_fill"].fillna(0), 0.0)) / rr
            g["Q1_half"] = g[f"my_{t}_R_lr8"] - 0.5 * cross / rr
            for basis, col in (("before costs", f"my_{t}_gross_R"), ("LR8 (registered)", f"my_{t}_R_lr8"), ("LR8-strict (registered)", f"my_{t}_R_strict"),
                               ("Q1 at the quote + LR8", "Q1"), ("Q2 shadow fills B", "Q2"), ("half the crossing + LR8", "Q1_half")):
                s = day_stats(g, col)
                ex_rows.append({"block": blk, "side": nm, "basis": basis, **s,
                                "cost_bp_mean": float(((g[f"my_{t}_gross_R"] - g[col]) * rr / g.k_p_e * 1e4).mean())})
                P(f"  {blk:7s} {nm:18s} {basis:26s} {fmt(s)} | cost {ex_rows[-1]['cost_bp_mean']:.1f} bp")
            NLOOK[0] += 3
    pd.DataFrame(ex_rows).to_csv(f"{OUT}/04_tradeform_at_quote_all_rows.csv", index=False)
    P(f"\npost-hoc looks in this script: {NLOOK[0]}")
    open(f"{OUT}/04_out.txt", "w").write("Educational only — not financial advice\n" + BUF.getvalue())


if __name__ == "__main__":
    main()
