"""KH-03 costs skeptic, step 2: execution checks that need only the stored 1-minute bars.
Educational only - not financial advice. Bar study, robustness check on the three frozen cells (holdout + DEV).

 A. How violent is the entry minute? 1-minute range (H-L)/O of the follower's entry bar (t+2) vs the same name's
    median 1-minute range in that session 09:50-15:55 (a volatility proxy for spread widening; packs carry no quotes).
 B. Tick floor: 1 cent as bp of price per row, share of rows under $10 / $20, and what LR8 / LR8-strict assume.
 C. Short-sale restriction (Reg SHO Rule 201): share of T1-short rows where the name had already traded >= 10%
    below the prior close that session before the entry (regular-session bars), or had done so the session before
    (the restriction carries over one day). A market short cannot hit the bid there.
 D. Halts / missing bars between the shock minute and the exit (LULD proxy).
 E. Price-adjustment breaks (ATR / 1R sanity): daily close-to-open gaps > 30% in the 18 stocks.
 F. Entry print vs the bars around it: signed gap from the t+1 close to the t+2 open, and where the t+2 open sits
    inside its own bar (0 = at the bar's low, 1 = at its high), by side.
Usage: python 02_bar_checks.py
"""
from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd

from common import FROZEN, S, SETS, bars, cell_rows, fmt, load, tstats

pd.set_option("display.width", 250)
ALL = sorted(set(SETS["STK"]) | set(SETS["ETH"]))

# ------------------------------------------------------------------ daily table of the listed names (all sessions)
dl = []
for f in sorted(glob.glob(f"{S}/daily/*.parquet")):
    day = os.path.basename(f)[:10]
    assert day >= "2025-03-01"
    d = pd.read_parquet(f, columns=["symbol", "open", "high", "low", "close"])
    d = d[d.symbol.isin(ALL)].assign(session=day)
    dl.append(d)
daily = pd.concat(dl).sort_values(["symbol", "session"]).reset_index(drop=True)
g = daily.groupby("symbol")
daily["pc"] = g["close"].shift()
daily["ssr_today_full"] = daily.low <= 0.9 * daily.pc            # triggered at some point that session
daily["ssr_carry"] = g["ssr_today_full"].shift().fillna(False)   # in force all of the next session
daily["gap"] = daily.open / daily.pc - 1
print("=== E. price-adjustment breaks: daily close -> next open gaps beyond +/-30% in the listed names ===")
brk = daily[daily.gap.abs() > 0.30]
print(brk[["symbol", "session", "pc", "open", "gap"]].to_string(index=False) if len(brk) else "  none")
carry = daily.set_index(["symbol", "session"]).ssr_carry

for split in ("holdout", "dev"):
    rows, shocks = load(split), load(split, "shocks")
    print(f"\n==================== split = {split} ====================")
    for key, (d, sset, h, minf) in FROZEN.items():
        r = cell_rows(rows, shocks, d, sset, h, minf)
        rec = []
        for day, gg in r.groupby("session"):
            B = bars(day)
            for x in gg.itertuples():
                i = B["ix"][x.symbol]
                O, H, L, C = B["O"][i], B["H"][i], B["L"][i], B["C"][i]
                m, t = int(x.m_e), int(x.t)
                rng = (H - L) / O * 1e4
                base = np.nanmedian(rng[20:386])
                k = m + h - 1
                miss = int(np.isnan(C[t + 1:k + 1]).sum())
                gap = np.nan
                if np.isfinite(C[m - 1]):
                    gap = x.side * np.log(O[m] / C[m - 1]) * 1e4
                pos = (O[m] - L[m]) / (H[m] - L[m]) if H[m] > L[m] else np.nan
                low_so_far = np.nanmin(L[:m]) if m > 0 else np.nan
                rec.append((x.Index, rng[m], rng[t], base, miss, gap, pos, low_so_far <= 0.9 * x.prev_close,
                            bool(carry.get((x.symbol, day), False)), 1e4 * 0.01 / O[m], O[m]))
        e = pd.DataFrame([q[1:] for q in rec], index=[q[0] for q in rec],
                         columns=["rng_e", "rng_t", "rng_base", "miss", "gap_bp", "open_pos", "ssr_intraday",
                                  "ssr_carry", "cent_bp", "px"])
        r = r.join(e)
        r["ssr"] = r.ssr_intraday | r.ssr_carry
        print(f"\n##### {key}: {d}, {sset}, {h} min; rows {len(r)}")
        print(f"  A. 1-min range, bp of price (median): entry bar t+2 {r.rng_e.median():.0f}, shock bar t {r.rng_t.median():.0f}, "
              f"same name's ordinary minute that session {r.rng_base.median():.0f}  -> entry bar = "
              f"{(r.rng_e / r.rng_base).median():.2f}x ordinary (p75 {(r.rng_e / r.rng_base).quantile(.75):.2f}x, "
              f"p90 {(r.rng_e / r.rng_base).quantile(.9):.2f}x)")
        a = r.groupby("group").apply(lambda q: pd.Series({
            "rows": len(q), "med_px": q.px.median(), "cent_bp_med": q.cent_bp.median(),
            "share_px<10": (q.px < 10).mean(), "share_px<20": (q.px < 20).mean(),
            "rng_e_med": q.rng_e.median(), "rng_base_med": q.rng_base.median(),
            "strict_bp": q.cost_strict_bp.mean(), "lr8_bp": q.cost_lr8_bp.mean()}), include_groups=False)
        print("  B. tick floor and cost charged by group:")
        print(a.round(2).to_string().replace("\n", "\n     "))
        sh = r[(r.side < 0) & r.etb]
        print(f"  C. T1-short easy-to-borrow rows {len(sh)}: restriction in force on {100 * sh.ssr.mean():.1f}% "
              f"(triggered earlier that session {100 * sh.ssr_intraday.mean():.1f}%, carried from the day before "
              f"{100 * sh.ssr_carry.mean():.1f}%); sessions touched {sh[sh.ssr].session.nunique()} of {sh.session.nunique()}")
        for lab, q in (("restricted", sh[sh.ssr]), ("free", sh[~sh.ssr])):
            if len(q):
                print(f"       {lab:<10} T1-short before costs R  {fmt(tstats(q, f't1_gross_R_{h}'))}")
                print(f"       {lab:<10} T1-short LR8-strict R    {fmt(tstats(q, f't1_R_strict_{h}'))}")
        print(f"  D. follower bars missing between t+1 and the exit: rows with >= 1 missing {100 * (r.miss >= 1).mean():.2f}%, "
              f">= 3 missing {100 * (r.miss >= 3).mean():.2f}%, >= 5 missing {100 * (r.miss >= 5).mean():.3f}% "
              f"(max {r.miss.max()})")
        print(f"  F. t+1 close -> t+2 open, signed by the shock side: mean {r.gap_bp.mean():+.2f} bp, median "
              f"{r.gap_bp.median():+.2f}; t+2 open position inside its bar (0 = low, 1 = high): long rows "
              f"{r[r.side > 0].open_pos.mean():.3f}, short rows {r[r.side < 0].open_pos.mean():.3f}")
        r[["session", "event_id", "symbol", "side", "ssr", "ssr_intraday", "ssr_carry", "rng_e", "rng_base", "miss",
           "cent_bp", "px"]].to_parquet(f"{S}/skeptic_costs_barchk_{split}_{d}_{sset}_{h}.parquet")
