"""STEADY-1201 (A) COST MAP tables + the "edge needed" arithmetic. Reads out/costmap_symbols.csv and
out/costmap_random_draws.csv.gz (costmap.py). Normal approximation: a day of n trades with per-trade net mean mu, sd sigma
and average pairwise correlation rho has day mean n*mu and sd sigma*sqrt(n*(1+(n-1)rho)), so
P(green day) = Phi(mu*sqrt(n_eff)/sigma), n_eff = n/(1+(n-1)rho). Weeks (5 days), months (21 days) and t over D days
follow by sqrt scaling. Educational only - not financial advice."""
import os
import numpy as np, pandas as pd
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/out"
T = pd.read_csv(OUT + "/costmap_symbols.csv"); Dr = pd.read_csv(OUT + "/costmap_random_draws.csv.gz")
K = [0.5, 1.0, 1.5, 2.0, 3.0]
IDX = ["SPY", "QQQ", "IWM", "DIA"]; SECT = "XLK XLF XLE XLV XLI XLY XLP XLU XLB XLC XLRE SMH XBI KRE".split()
LEV = "TQQQ SQQQ SPXL SPXS UPRO SPXU TNA TZA SOXL SOXS TECL QLD SSO".split()
T["group"] = np.where(T.symbol.isin(IDX), "A index ETF", np.where(T.symbol.isin(SECT), "B sector ETF", np.where(T.symbol.isin(LEV), "C leveraged ETF",
             "D stock " + pd.cut(T.price, [5, 20, 50, 100, 1e9], labels=["$5-20", "$20-50", "$50-100", "$100+"], right=False).astype(str))))
L = []
L.append("## Names and inputs (FIT 2025-03..09 medians)\n")
L.append(f"{len(T)} names (price ≥ $5, median daily dollar volume ≥ $20M). Spreads: median decision-time quote from the live journals (10-06..12-01), {T.spread_bps.notna().sum()} names have one.\n")
L.append("| Group | names | median price | ATR5 bps | spread bps |\n|---|---|---|---|---|")
for g, x in T.groupby("group"):
    L.append(f"| {g} | {len(x)} | {x.price.median():.0f} | {x.atr5_bps.median():.1f} | {x.spread_bps.median():.2f} |")
for s in ["SPY", "QQQ", "IWM", "TQQQ", "SOXL", "XLK", "NVDA", "TSLA"]:
    r = T[T.symbol == s]
    if len(r):
        r = r.iloc[0]; L.append(f"| {s} | 1 | {r.price:.0f} | {r.atr5_bps:.1f} | {r.spread_bps} |")
L.append("\n## Round-trip cost as a fraction of 1R, by stop width (group medians)\n")
L.append("Cells: LIVE-L time/market exit · LIVE-L stop exit · LR8 market · LR8 + full quoted spread. Width = k × ATR5.\n")
L.append("| Group | " + " | ".join(f"k={k}" for k in K) + " |\n|---|" + "---|" * len(K))
for g, x in T.groupby("group"):
    L.append(f"| {g} | " + " | ".join(f"{x[f'livel_mkt_{k}'].median():.3f} · {x[f'livel_stop_{k}'].median():.3f} · {x[f'lr8_mkt_{k}'].median():.3f} · {x[f'lr8spr_mkt_{k}'].median():.3f}" for k in K) + " |")
for s in ["SPY", "QQQ", "IWM", "TQQQ", "SOXL"]:
    x = T[T.symbol == s]
    if len(x):
        L.append(f"| {s} | " + " | ".join(f"{x[f'livel_mkt_{k}'].iloc[0]:.3f} · {x[f'livel_stop_{k}'].iloc[0]:.3f} · {x[f'lr8_mkt_{k}'].iloc[0]:.3f} · {x[f'lr8spr_mkt_{k}'].iloc[0]:.3f}" for k in K) + " |")
L.append("\n## The low-cost zone (cost ≤ 0.04R): names that qualify at each k\n")
L.append("| k × ATR5 | LIVE-L market exit | LIVE-L stop exit | LR8 market | LR8 + spread | stop ≥ 8 spreads |\n|---|---|---|---|---|---|")
for k in K:
    L.append(f"| {k} | {(T[f'livel_mkt_{k}'] <= .04).sum()} | {(T[f'livel_stop_{k}'] <= .04).sum()} | {(T[f'lr8_mkt_{k}'] <= .04).sum()} | {(T[f'lr8spr_mkt_{k}'] <= .04).sum()} | {(T[f'nspr_{k}'] >= 8).sum()} |")
z = T[T["livel_mkt_3.0"] <= .04]
L.append(f"\nLIVE-L ≤ 0.04R at k=3 (market exit): {len(z)} names; by group {z.group.value_counts().to_dict()}; median ATR5 {z.atr5_bps.median():.0f} bps, median price ${z.price.median():.0f}.")
L.append("LIVE-L's b term (volatility-scaled slippage, R units) sets a floor no stop width removes: market exits b = 0.014 ($5-20), 0.020 ($20-50), 0.039 ($50-100), 0.049 ($100+); stop exits 0.016-0.092. So at LIVE-L **no $50+ name, SPY/QQQ/IWM included, can reach 0.04R at any width**; the zone is $5-50 names with ATR5 large enough that a/width falls under ~0.02-0.025R.\n")
# width needed in bps for the zone
L.append("Stop width (bps of price) needed for ≤ 0.04R at a time exit: LIVE-L $5-10 ≈ " + f"{23.86/(0.04-0.0142):.0f}" + ", $10-20 ≈ " + f"{15.44/(0.04-0.0137):.0f}" + ", $20-50 ≈ " + f"{7.67/(0.04-0.020):.0f}" + " bps; $50+: impossible. LR8 SPY ≈ " + f"{(1+1+0.206+0.4)/0.04:.0f}" + " bps with the spread (≈ 7-8 × SPY ATR5).\n")
L.append("## Random entries (FIT, 60-minute time exit): per-trade sigma, stop-out rate, blended cost\n")
L.append("| k | draws | gross mean R | sigma R | stop-out | LIVE-L cost (blended) | LR8 cost (blended) |\n|---|---|---|---|---|---|---|")
S = {}
for k, x in Dr.groupby("k"):
    S[k] = x.gross.std()
    L.append(f"| {k} | {len(x)} | {x.gross.mean():+.3f} | {x.gross.std():.3f} | {(x.kind == 'stop').mean():.2f} | {x.livel.median():.3f} | {x.lr8.median():.3f} |")
nd = NormalDist()
L.append("\n## Edge needed per trade (net, then gross at the zone's 0.04R cost)\n")
L.append("Binding constraint = the largest of: green days ≥ 60% (z 0.253 per day), green weeks ≥ 70% (0.524/√5), positive months ≥ 75% (0.674/√21), t ≥ 2.5 over 270 CHECK days. sigma from the random draws at k=3 (" + f"{S[3.0]:.2f}" + "R) and k=1 (" + f"{S[1.0]:.2f}" + "R).\n")
L.append("| trades/day n | rho | n_eff | net mu needed, sigma k=3 | gross needed at 0.04R cost | net mu needed, sigma k=1 | gross needed at k=1 LIVE-L cost |\n|---|---|---|---|---|---|---|")
c1 = Dr[Dr.k == 1.0].livel.median()
for n in (10, 20, 40):
    for rho in (0.0, 0.1, 0.3):
        ne = n / (1 + (n - 1) * rho)
        zz = max(nd.inv_cdf(0.60), nd.inv_cdf(0.70) / np.sqrt(5), nd.inv_cdf(0.75) / np.sqrt(21), 2.5 / np.sqrt(270))
        m3, m1 = zz * S[3.0] / np.sqrt(ne), zz * S[1.0] / np.sqrt(ne)
        L.append(f"| {n} | {rho} | {ne:.1f} | {m3:.3f} | **{m3 + 0.04:.3f}** | {m1:.3f} | {m1 + c1:.3f} |")
L.append("\nGreen days ≥ 60% is the binding rule in every row: it needs a daily Sharpe of 0.253, i.e. an annualised Sharpe ≈ 0.253 × √252 ≈ **4.0**.")
open(HERE + "/COSTMAP.md", "w").write("# STEADY-1201 (A) COST MAP — where can a small edge survive?\n\n*Educational only — not financial advice.* "
    "Descriptive (FIT window only; not counted as configs). Script: costmap.py → breakeven.py. Locked block never read.\n\n" + "\n".join(L) + "\n")
print("\n".join(L))
