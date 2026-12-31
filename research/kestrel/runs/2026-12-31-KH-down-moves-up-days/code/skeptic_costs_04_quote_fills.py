# Educational only — not financial advice
"""KH-06 costs skeptic, step 4: measured spreads at 09:51:00 / 11:21:00 ET on the list's shortable names, MCF's live
spread gate, the 09:51 open print against the quote, C1 re-costed at the measured quote (short sells at the BID,
covers at the OFFER), and what is left of the capture / WHO numbers once a name must be shortable AND pass the gate.
Sources: (a) bar study, engine "KH-04 bar-return event study with costs"; (b) "Alpaca SIP quotes sample" (step 2).
Neither is Live trades. POST-HOC, counted; nothing here can pass anything.
  Q1 : sell at the bid in force at 09:51:00, cover a time exit at the offer in force at 11:21:00, plain LR8 on top;
       a stopped trade pays the entry crossing + the LR8 stop charge (stop level kept at the registered p_e + 1R).
  Q2 "MCF shadow fills B": Q1 + max($0.02, 2.0 x 3.6 bp) at the entry + 3 bp of the fill more on a stop."""
from __future__ import annotations

import glob
import io
import json
import os

import numpy as np
import pandas as pd

from skeptic_costs_common import HEAD, OUT, S, SK, day_stats, fmt, load_block, lr8_vec, ser_stats, sessions
from skeptic_costs_02_quotes_sample import prevailing

BUF = io.StringIO()
CFG = []
PX_BINS = [0, 10, 20, 50, 100, 250, 1e9]
PX_LAB = ["<$10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"]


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
            res.append(prevailing(q).assign(session=ses, leg="e" if minute == "021" else "x", src=tag))
    q = pd.concat(res, ignore_index=True).sort_values("src").drop_duplicates(["session", "symbol", "leg"], keep="first")
    w = q.pivot(index=["session", "symbol"], columns="leg", values=["bid", "ask", "mid", "spread_bp", "age_s"])
    w.columns = [f"{a}_{b}" for a, b in w.columns]
    return w.reset_index()


def lr8_R(d: pd.DataFrame) -> np.ndarray:
    ex = np.where(d.ts_stopped, d.ts_fill, d.px90).astype(float)
    out = np.empty(len(d))
    for s, ix in d.reset_index(drop=True).groupby("session").indices.items():
        out[ix] = lr8_vec(np.full(len(ix), -1), d.p_e.to_numpy(float)[ix], ex[ix], d.ts_stopped.to_numpy()[ix], s)
    return out / d.one_r.to_numpy(float)


def main():
    ses = sessions()
    pl = pd.read_parquet(f"{SK}/quotes_plan.parquet")[["session", "symbol", "grp"]]
    q = load_quotes()
    U = {b: load_block(b) for b in ("dev", "holdout")}
    u = pd.concat(U.values(), ignore_index=True)
    x = pl.merge(q, on=["session", "symbol"], how="left").merge(u, on=["session", "symbol"], how="left")
    P("planned", len(pl), "| with an entry quote", int(x.bid_e.notna().sum()), "| with both", int((x.bid_e.notna() & x.bid_x.notna()).sum()),
      "| median quote age s", round(x.age_s_e.median(), 2), "| age > 15 s", f"{100 * (x.age_s_e > 15).mean():.1f}%")
    x = x[x.bid_e.notna() & x.bid_x.notna()].copy()
    # price-basis check (split-adjusted history): rescale the quote to the bar basis when the mid is far from the print
    k = x.p_e / x.mid_e
    off = (k - 1).abs() > 0.05
    P("rows whose quote is on another price basis (|print/mid - 1| > 5%):", int(off.sum()), f"({100 * off.mean():.2f}%) -> rescaled")
    for c in ("bid_e", "ask_e", "mid_e"):
        x.loc[off, c] = x.loc[off, c] * k[off]
    kx = x.px90 / x.mid_x
    offx = (kx - 1).abs() > 0.05
    for c in ("bid_x", "ask_x", "mid_x"):
        x.loc[offx, c] = x.loc[offx, c] * kx[offx]
    x["sp_e"], x["sp_x"] = x.ask_e - x.bid_e, x.ask_x - x.bid_x
    x["sp_e_R"] = x.sp_e / x.one_r
    x["gate_fail"] = (x.spread_bp_e > 30) | (x.sp_e_R > 0.25)
    x["gate_bp"], x["gate_frac"] = x.spread_bp_e > 30, x.sp_e_R > 0.25
    x["hs_e_bp"], x["hs_x_bp2"] = x.spread_bp_e / 2, x.spread_bp_x / 2
    x["print_vs_bid_bp"] = (x.p_e - x.bid_e) / x.mid_e * 1e4          # what a market SELL loses against the 09:51 open print
    x["print_vs_mid_bp"] = (x.p_e - x.mid_e) / x.mid_e * 1e4
    x["inside"] = (x.p_e >= x.bid_e - 1e-9) & (x.p_e <= x.ask_e + 1e-9)
    x["blk"] = np.where(x.session >= "2026-06-01", "holdout", "dev")
    x["pxb"] = pd.cut(x.p_e, PX_BINS, labels=PX_LAB).astype(str)
    x["S950"] = x.session.map(ses.S950)
    x["expost"] = x.session.map(ses.expost_type)
    x.drop(columns=[c for c in x.columns if c.endswith("_pr")], errors="ignore").to_parquet(f"{SK}/quote_rows.parquet")

    P("\n## 1. measured spreads (Alpaca SIP quotes sample)")
    rows = []
    def line(lab, d):
        if len(d) < 5:
            return
        r = {"group": lab, "n": len(d), "sessions": d.session.nunique(), "spread_e_mean_bp": d.spread_bp_e.mean(), "spread_e_med_bp": d.spread_bp_e.median(),
             "spread_e_R_mean": d.sp_e_R.mean(), "spread_x_mean_bp": d.spread_bp_x.mean(), "round_trip_cross_bp": (d.hs_e_bp + d.hs_x_bp2).mean(),
             "table_assumed_cross_bp": 2 * d.hs_x_bp.mean(), "gate_fail_pct": 100 * d.gate_fail.mean(), "gate_bp_pct": 100 * d.gate_bp.mean(), "gate_frac_pct": 100 * d.gate_frac.mean(),
             "one_r_bp_med": (d.one_r / d.p_e * 1e4).median()}
        rows.append(r)
        P(f"{lab:52s} n {r['n']:5d}/{r['sessions']:3d} | 09:51 spread {r['spread_e_mean_bp']:5.1f} / {r['spread_e_med_bp']:5.1f} bp = {r['spread_e_R_mean']:.3f}R | 11:21 {r['spread_x_mean_bp']:5.1f} bp | "
          f"round trip {r['round_trip_cross_bp']:5.1f} bp (table assumed {r['table_assumed_cross_bp']:5.1f}) | gate fail {r['gate_fail_pct']:5.1f}% (>30bp {r['gate_bp_pct']:.1f}%, >25% of stop {r['gate_frac_pct']:.1f}%)")
    h, dv = x[x.blk == "holdout"], x[x.blk == "dev"]
    line("HOLDOUT C1 events (shortable, top 50)", h[h.grp == "ev"])
    line("HOLDOUT C1 events that are down-movers (hits)", h[(h.grp == "ev") & h.y_dn950])
    line("HOLDOUT C1 events, not down-movers", h[(h.grp == "ev") & ~h.y_dn950])
    line("HOLDOUT C1 events on the UP list", h[(h.grp == "ev") & h.y_up950])
    line("HOLDOUT other shortable names (outside top 50)", h[h.grp == "ctrl"])
    line("HOLDOUT top-50 NOT shortable", h[h.grp == "top_ns"])
    line("HOLDOUT top-50 restricted", h[(h.grp == "top_ns") & h.ssr950])
    line("HOLDOUT C1 events, 2-year history bars tier", h[(h.grp == "ev") & (h.tier == "2y")])
    line("HOLDOUT C1 events, Live session bars tier", h[(h.grp == "ev") & (h.tier != "2y")])
    line("HOLDOUT C1 events, S950 up-state", h[(h.grp == "ev") & (h.S950 == "up")])
    line("HOLDOUT C1 events, ex-post up (description)", h[(h.grp == "ev") & (h.expost == "up")])
    for b in PX_LAB:
        line(f"HOLDOUT C1 events, price {b}", h[(h.grp == "ev") & (h.pxb == b)])
    line("DEV sample C1 events (40 sessions)", dv[dv.grp == "ev"])
    line("DEV sample other shortable names", dv[dv.grp == "ctrl"])
    pd.DataFrame(rows).to_csv(f"{OUT}/04_spreads.csv", index=False)

    P("\npaired by session, C1 events minus other shortable names:")
    for blk, d in (("HOLDOUT", h), ("DEV", dv)):
        for col, lab in (("spread_bp_e", "09:51 spread bp"), ("sp_e_R", "09:51 spread in R"), ("gate_fail", "gate-fail share")):
            g = d[d.grp.isin(["ev", "ctrl"])].groupby(["session", "grp"])[col].mean().unstack()
            P(f"  {blk} {lab}:", fmt(ser_stats((g.ev - g.ctrl) * (100 if col == "gate_fail" else 1)), 3))
    ev = h[h.grp == "ev"]
    g = ev.groupby(["session", "y_dn950"]).gate_fail.mean().unstack()
    P("  HOLDOUT gate-fail share, flagged down-movers minus other C1 events (points):", fmt(ser_stats(100 * (g[True] - g[False])), 2))

    P("\n## 2. the 09:51 open print against the 09:51:00 quote (C1 events, both blocks)")
    e = x[x.grp == "ev"]
    P("print - mid: mean", f"{e.print_vs_mid_bp.mean():+.2f} bp", "median abs", f"{e.print_vs_mid_bp.abs().median():.2f} bp", "| print inside the quote", f"{100 * e.inside.mean():.1f}%",
      "| a market SELL at the bid gets", f"{e.print_vs_bid_bp.mean():.2f} bp (median {e.print_vs_bid_bp.median():.2f}) less than the print =", f"{(e.print_vs_bid_bp * e.p_e / 1e4 / e.one_r).mean():.3f}R")

    P("\n## 3. C1 re-costed at the measured quote")
    def q_costs(d, hs_e, hs_x):
        """R cost columns from half-spreads in bp (arrays)."""
        st = d.ts_stopped.to_numpy()
        cross = (hs_e * d.p_e.to_numpy(float) + np.where(st, 0.0, hs_x * d.px90.to_numpy(float))) / 1e4 / d.one_r.to_numpy(float)
        lr = lr8_R(d)
        q1 = d.ts_gross_R.to_numpy() - cross - lr
        q2 = q1 - (np.maximum(0.02, 7.2e-4 * d.p_e.to_numpy(float)) + np.where(st, 3e-4 * np.nan_to_num(d.ts_fill.to_numpy(float)), 0.0)) / d.one_r.to_numpy(float)
        return q1, q2, cross
    # (a) sampled rows with their own quotes
    for blk, d in (("HOLDOUT", h[h.grp == "ev"].copy()), ("DEV sample", dv[dv.grp == "ev"].copy())):
        CFG.append(f"{blk}: C1 sampled rows at their own quotes Q1/Q2")
        d["Q1"], d["Q2"], d["cross"] = q_costs(d, d.hs_e_bp.to_numpy(), d.hs_x_bp2.to_numpy())
        P(f"[{blk}, sampled rows, own quotes] gross", fmt(day_stats(d, "ts_gross_R")))
        P(f"   LR8-strict                    ", fmt(day_stats(d, "ts_R_strict")))
        P(f"   registered quote line         ", fmt(day_stats(d, "ts_R_quote")))
        P(f"   Q1 measured quote             ", fmt(day_stats(d, "Q1")), "| charge", round((d.ts_gross_R - d.Q1).mean(), 3))
        P(f"   Q2 shadow fills B             ", fmt(day_stats(d, "Q2")), "| charge", round((d.ts_gross_R - d.Q2).mean(), 3))
        ok = d[~d.gate_fail]
        CFG.append(f"{blk}: C1 sampled rows passing the live gate")
        P(f"   passing the live spread gate ({100 * len(ok) / len(d):.0f}%): gross", f"{day_stats(ok, 'ts_gross_R')['avg']:+.3f}", "| Q1", fmt(day_stats(ok, "Q1")))
        P(f"      mean spread of gate-passing entries: {ok.spread_bp_e.mean():.1f} bp (Live journals: 9.3 bp at the signal, research/live_ready/NOTES.md, quoted by KH-04's skeptic)")
        bad = d[d.gate_fail]
        P(f"   failing the gate: gross", f"{day_stats(bad, 'ts_gross_R')['avg']:+.3f}", "| Q1", fmt(day_stats(bad, "Q1")))
        P(f"   down-list share: gate pass {100 * ok.y_dn950.mean():.1f}% | gate fail {100 * bad.y_dn950.mean():.1f}%  || up-list share: pass {100 * ok.y_up950.mean():.1f}% | fail {100 * bad.y_up950.mean():.1f}%")
    # (b) all C1 rows by a table (price bucket x dollar-volume third) from the sampled C1 events of the same block
    tabs = {}
    for blk, d in (("holdout", h), ("dev", dv)):
        s = d[d.grp.isin(["ev"])]
        tab = s.groupby(["pxb", "adv_t"]).agg(hs_e=("hs_e_bp", "mean"), hs_x=("hs_x_bp2", "mean"), gate=("gate_fail", "mean"), n=("hs_e_bp", "size")).reset_index()
        tb = s.groupby("pxb").agg(hs_e_b=("hs_e_bp", "mean"), hs_x_b=("hs_x_bp2", "mean"), gate_b=("gate_fail", "mean")).reset_index()
        tab = tab.merge(tb, on="pxb")
        thin = tab.n < 15
        for c in ("hs_e", "hs_x", "gate"):
            tab[c] = np.where(thin, tab[c + "_b"], tab[c])
        tab.assign(block=blk).to_csv(f"{OUT}/04_half_spread_table_{blk}.csv", index=False)
        tabs[blk] = (tab, tb)
    for blk in ("holdout", "dev"):
        tab, tb = tabs[blk]
        e = U[blk][U[blk].ev].copy()
        e["pxb"] = pd.cut(e.p_e, PX_BINS, labels=PX_LAB).astype(str)
        e = e.merge(tab[["pxb", "adv_t", "hs_e", "hs_x", "gate"]], on=["pxb", "adv_t"], how="left").merge(tb, on="pxb", how="left")
        for c in ("hs_e", "hs_x", "gate"):
            e[c] = e[c].fillna(e[c + "_b"])
        e["Q1"], e["Q2"], e["cross"] = q_costs(e, e.hs_e.to_numpy(), e.hs_x.to_numpy())
        e["S950"] = e.session.map(ses.S950); e["expost"] = e.session.map(ses.expost_type)
        CFG.append(f"{blk}: C1 all rows at the table quote Q1/Q2")
        P(f"\n[{blk.upper()}, ALL C1 rows, own 09:51 / 11:21 table] rows without a cell: {int(e.hs_e.isna().sum())}")
        for k, lab in (("ts_gross_R", "before costs"), ("ts_R_strict", "LR8-strict"), ("ts_R_quote", "registered quote line"), ("Q1", "Q1 measured quote"), ("Q2", "Q2 shadow fills B")):
            st = day_stats(e, k)
            P(f"   {lab:24s}", fmt(st), "| charge", round((e.ts_gross_R - e[k]).mean(), 3), "| R a session", round(e.groupby("session")[k].sum().mean(), 1))
        for lab, m in (("S950 up-state", e.S950 == "up"), ("ex-post up (description)", e.expost == "up"), ("2-year history bars tier", e.tier == "2y"), ("Live session bars tier", e.tier != "2y")):
            if m.sum() > 50:
                P(f"   Q1, {lab:26s}", fmt(day_stats(e[m], "Q1")))
        P(f"   mean crossing {(e.cross).mean():.3f}R | break-even: gross R a trade must reach {(e.ts_gross_R - e.Q1).mean():+.3f} (Q1) / {(e.ts_gross_R - e.Q2).mean():+.3f} (Q2); measured gross {e.ts_gross_R.mean():+.3f}")
        P(f"   expected gate-fail share over all C1 rows (table): {100 * e.gate.mean():.1f}% | among flagged down-movers {100 * e.gate[e.y_dn950].mean():.1f}%")
        fl = e[e.y_dn950].groupby("session").size().reindex(sorted(U[blk].session.unique()), fill_value=0)
        flg = (e[e.y_dn950].assign(p=lambda d: 1 - d.gate).groupby("session").p.sum()).reindex(fl.index, fill_value=0)
        room = e[e.y_dn950 & (4 * e.dn950_left_atr >= 1)]
        rg = (room.assign(p=lambda d: 1 - d.gate).groupby("session").p.sum()).reindex(fl.index, fill_value=0)
        P(f"   capture a session of 25 down-movers: flagged & shortable {fl.mean():.2f} -> expected to pass the gate {flg.mean():.2f} -> and >= 1R of fall left {rg.mean():.2f}")
    json.dump({"note": HEAD, "configs_posthoc": CFG, "n_configs": len(CFG)}, open(f"{OUT}/04_summary.json", "w"), indent=1)
    open(f"{OUT}/04_out.txt", "w").write(HEAD + "\n" + BUF.getvalue())


if __name__ == "__main__":
    main()
