# Educational only — not financial advice
"""KH-04 costs skeptic, step 5: small extras (all POST-HOC, counted). Sources: bar study (2-year history bars / Live
session bars; engine "KH-04 bar-return event study with costs") + Alpaca SIP quotes sample. Not Live trades.
 a. displayed size at the offer against one MCF position (sizes read as shares);
 b. spread of the entries that pass / fail the live spread gate (30 bp and 25% of the stop);
 c. T-REV at the quote (extrapolated like step 4 C), so no direction is left unpriced;
 d. break-even: the largest before-cost lean against the measured round trip;
 e. names whose bars are on a split-adjusted price basis: effect on the cents-based cost lines."""
from __future__ import annotations

import io

import numpy as np
import pandas as pd

from skeptic_costs_common import OUT, SK, day_stats, fmt
from skeptic_costs_04_quote_fills import load_quotes

BUF = io.StringIO()
N = [0]


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    BUF.write(s + "\n")


def main():
    d = pd.read_parquet(f"{SK}/merged.parquet")
    pl = pd.read_parquet(f"{SK}/quotes_plan.parquet")[["session", "symbol", "grp"]]
    q = load_quotes()
    for c in q.columns:
        if c not in ("session", "symbol"):
            q[c] = pd.to_numeric(q[c], errors="coerce")
    x = pl.merge(q, on=["session", "symbol"]).merge(d, on=["session", "symbol"], how="left")
    r1 = 0.25 * x.atr14
    f = x.k_p_e / x.mid_entry
    x["adj_basis"] = np.abs(np.log(f)) > 0.03
    x["sp_R"] = (x.ask_entry - x.bid_entry) / x.mid_entry * x.k_p_e / r1
    x["gate"] = (x.spread_bp_entry > 30) | (x.sp_R > 0.25)
    x["pos_usd"] = 125.0 / (r1 / x.k_p_e)
    x["offer_usd"] = x.ask_sz_entry * x.ask_entry          # raw quote units: shares x raw price
    x["bid_usd"] = x.bid_sz_entry * x.bid_entry
    P("== a. displayed size at the touch against one MCF position (1R = 0.125% of $100,000; sizes read as shares) ==")
    for blk in ("holdout", "dev"):
        g = x[(x.split == blk) & (x.grp != "ctrl")]
        P(f"  {blk}: n {len(g):,}; position median ${g.pos_usd.median():,.0f}; offer median ${g.offer_usd.median():,.0f}, bid median ${g.bid_usd.median():,.0f}; "
          f"offer smaller than the position {100 * (g.offer_usd < g.pos_usd).mean():.1f}%; bid smaller {100 * (g.bid_usd < g.pos_usd).mean():.1f}%")
        N[0] += 1
    P("\n== b. entries that pass / fail the live spread gate (spread <= 30 bp and <= 25% of the stop), repeats ==")
    for blk in ("holdout", "dev"):
        g = x[(x.split == blk) & (x.grp != "ctrl")]
        for nm, m in (("pass", ~g.gate), ("fail", g.gate)):
            gg = g[m]
            P(f"  {blk} {nm}: {100 * len(gg) / len(g):.1f}% of entries; spread mean {gg.spread_bp_entry.mean():.1f} bp, median {gg.spread_bp_entry.median():.1f}; "
              f"median price ${gg.prev_close.median():.0f}; in R mean {gg.sp_R.mean():.2f}")
        N[0] += 1
    P("   (MCF Live journals, research/live_ready/NOTES.md: mean spread at signal 9.3 bp on trades that passed the gate)")

    P("\n== c. T-REV at the quote, all rows, extrapolated with the step-4 half-spread table ==")
    d["px_bucket"] = pd.cut(d.prev_close, [0, 10, 20, 50, 100, 250, 1e9], labels=["$5-10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"]).astype(str)
    rows = []
    for blk in ("holdout", "dev"):
        tab = pd.read_csv(f"{OUT}/04_half_spread_table_{blk}.csv", comment="#")
        a = d[(d.split == blk) & d.REP5].copy()
        cuts = a.adv20.quantile([1 / 3, 2 / 3]).to_numpy()
        a["adv_t"] = np.digitize(a.adv20, cuts)
        tb = tab.groupby("px_bucket").apply(lambda t: pd.Series({"hs_e_b": np.average(t.hs_e, weights=t.n), "hs_x_b": np.average(t.hs_x, weights=t.n)})).reset_index()
        a = a.merge(tab[["px_bucket", "adv_t", "hs_e", "hs_x", "n"]], on=["px_bucket", "adv_t"], how="left").merge(tb, on="px_bucket", how="left")
        thin = a.n.isna() | (a.n < 15)
        a["hs_e"], a["hs_x"] = np.where(thin, a.hs_e_b, a.hs_e), np.where(thin, a.hs_x_b, a.hs_x)
        for t, sd, nm in (("l", -1, "T-REV long (prior side down)"), ("s", 1, "T-REV short, all (prior side up)"), ("s", 1, "T-REV short, etb + free")):
            g = a[(a.last_side == sd) & a[f"my_{t}_ok"]].copy()
            if nm.endswith("free"):
                g = g[g.etb & ~g.ssr]
            rr = 0.25 * g.atr14
            st = g[f"k_{t}_stopped"]
            g["Q1"] = g[f"my_{t}_R_lr8"] - (g.hs_e + np.where(st, 0.0, g.hs_x)) * g.k_p_e / 1e4 / rr
            for basis, col in (("before costs", f"my_{t}_gross_R"), ("LR8-strict", f"my_{t}_R_strict"), ("Q1 at the quote + LR8", "Q1")):
                s = day_stats(g, col)
                rows.append({"block": blk, "side": nm, "basis": basis, **s})
                P(f"  {blk:7s} {nm:34s} {basis:22s} {fmt(s)}")
            N[0] += 1
    pd.DataFrame(rows).to_csv(f"{OUT}/05_trev_at_quote.csv", index=False)

    P("\n== d. break-even ==")
    for blk in ("holdout", "dev"):
        g = d[(d.split == blk) & d.REP5 & d.e90.notna()]
        e = g.groupby("session").e90.mean().mean()
        bp = (g.e90 * g.atr14 / g.k_p_e * 1e4).groupby(g.session).mean().mean()
        P(f"  {blk}: B1 excess {e:+.4f} ATR = {4 * e:+.3f}R = {bp:+.2f} bp of price per trade (frozen direction: continuation). "
          f"Measured round trip (quote crossing + LR8): about 20 bp = 0.21R. Median 1R = {(0.25 * g.atr14 / g.k_p_e * 1e4).median():.0f} bp.")

    P("\n== e. split-adjusted price basis (bars) against raw quotes, sampled rows ==")
    g = x[x.adj_basis]
    P(f"  rows: {len(g)} of {len(x):,} ({100 * len(g) / len(x):.2f}%); DEV {100 * x[x.split == 'dev'].adj_basis.mean():.1f}%, HOLDOUT 2-year bars "
      f"{100 * x[(x.split == 'holdout') & (x.tier == '2y')].adj_basis.mean():.1f}%, HOLDOUT Live session bars {100 * x[(x.split == 'holdout') & (x.tier == 'live')].adj_basis.mean():.1f}%")
    fac = (g.mid_entry / g.k_p_e)
    P(f"  raw price / bar price: median {fac.median():.2f}, min {fac.min():.3f}, max {fac.max():.1f}; raw price higher than the bar price (later forward split) in "
      f"{100 * (fac > 1).mean():.0f}% of them, lower (later reverse split) in {100 * (fac < 1).mean():.0f}%")
    real_strict_bp = (2 * (0.01 + 1e-4 * g.mid_entry) + 1.4e-4 * g.mid_entry) / g.mid_entry * 1e4
    P(f"  LR8-strict on those rows: charged {g.cost_strict_bp.mean():.1f} bp on the bar price; on the real price it is {real_strict_bp.mean():.1f} bp")
    P(f"  raw price under $5 while the bar price passed the $5 floor: {int((g.mid_entry < 5).sum())} rows")
    N[0] += 1
    P(f"\npost-hoc looks in this script: {N[0]}")
    open(f"{OUT}/05_out.txt", "w").write("Educational only — not financial advice\n" + BUF.getvalue())


if __name__ == "__main__":
    main()
