# Educational only — not financial advice
"""KH-10 skeptic USE, step 3: the 09:51 quote sample against the live spread gate (registered U6, done post-hoc) and
the measured spread beside the direction-free move sizes. Spread gate as PREREG U6: spread <= 30 bp AND spread <=
25% of a quarter-ATR stop (spread$ <= ATR14 / 16). Source: "Alpaca SIP quotes sample" at 09:51:00 ET on the 24
HOLDOUT sessions + bar study on Live session bars. NOT Live trades; no trade simulated."""
from __future__ import annotations

import io
import json

import numpy as np
import pandas as pd

from skeptic_use_common import HEAD, OUT, SK, fmt, load, ser_stats

BUF = io.StringIO()
ROWS = []
NX = [29]


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    BUF.write(s + "\n")


u = load("holdout")
pl = pd.read_parquet(f"{SK}/quotes_plan_labelled.parquet")
q = pd.read_parquet(f"{SK}/quotes_prevailing.parquet")
log = json.load(open(f"{OUT}/02_quotes_pull_log.json"))
P("pull log:", {k: log[k] for k in ("requests_this_run", "max_requests_in_any_60s", "name_sessions_planned", "rows", "seconds")})
x = pl.merge(q, on=["session", "symbol"], how="left").merge(
    u[["session", "symbol", "atr14", "one_r", "p_e", "shortable", "class_known", "abs_cl_R", "abs_90_R", "abs_cl_bp", "rx_atr", "lr8_R", "strict_R", "lr8_bp", "hl_other"]],
    on=["session", "symbol"], how="left")
x["got"] = x.spread_bp.notna()
x["usable"] = x.got & (x.age_s.fillna(99) <= 15) & ~x.after_T.fillna(True).astype(bool)
P(f"planned {len(x)} | a quote found {int(x.got.sum())} ({100 * x.got.mean():.1f}%) | two-sided quote at most 15 s old at 09:51:00: {int(x.usable.sum())} ({100 * x.usable.mean():.1f}%)"
  f" | pages max {int(q.pages.max())} (5 = possibly cut)")
x["spread_d"] = x.ask - x.bid
x["gate_bp"] = x.spread_bp <= 30
x["gate_atr"] = x.spread_d <= x.atr14 / 16
x["gate"] = np.where(x.got, x.gate_bp & x.gate_atr, False)          # no usable quote = not takeable (counted as a fail)
x["spread_R"] = x.spread_d / x.one_r                                  # one full spread = a market round trip at the quote
x["cost_q_R"] = x.spread_R + x.lr8_R                                  # spread + LR8 (its slip lines kept: conservative)
x["move_in_spreads"] = x.abs_cl_bp / x.spread_bp
x["take"] = x.gate & x.shortable
G = {"swapped in (all)": x.sw_in, "swapped out (all)": x.sw_out, "s9 top 50, headline (all)": x.top9 & x.hl_any,
     "s9 top 50, no headline (seeded)": x.seeded.str.contains("tn"), "flagged movers (all)": x.hl_any & x.y,
     "unflagged movers (seeded)": x.seeded.str.contains("um"), "flagged non-movers (seeded)": x.seeded.str.contains("fn"),
     "flagged movers NOT in s9 top 50 (all)": x.hl_any & x.y & ~x.top9, "results-headline names in the sample": x.hl_res}
tab = []
for nm, m in G.items():
    d = x[m]
    g = d[d.got]
    tab.append({"group": nm, "n": len(d), "quote %": 100 * d.got.mean(), "spread bp median": g.spread_bp.median(), "spread bp p75": g.spread_bp.quantile(0.75),
                "spread cents median": g.spread_c.median(), "spread in R median": g.spread_R.median(), "<= 30 bp %": 100 * d.gate_bp.mean(),
                "<= ATR/16 %": 100 * d.gate_atr.mean(), "gate pass %": 100 * d.gate.mean(), "common+ETB %": 100 * d.shortable.mean(),
                "gate AND common+ETB %": 100 * d["take"].mean(), "spread+LR8 in R median": g.cost_q_R.median(),
                "spread+LR8 <= 0.15R %": 100 * (d.cost_q_R <= 0.15).mean(), "|09:51->15:54| / spread median": g.move_in_spreads.median()})
tab = pd.DataFrame(tab)
tab.to_csv(f"{OUT}/03_gate_by_group.csv", index=False)
P(tab.round(2).T.to_string())


def X(label, a, b, n, dec=2):
    NX[0] += 1
    st = ser_stats(a - b, n)
    ROWS.append({"cfg": f"X{NX[0]}", "label": label, "a": float(a.mean()), "b": float(b.mean()), **st})
    P(f"X{NX[0]} {label}: {a.mean():.{dec}f} vs {b.mean():.{dec}f} | difference {fmt(st, dec)}")


ps = lambda m, c: 100 * x[m].groupby("session")[c].mean()
P("\nper-session differences (points of share)")
X("U6 (registered, done post-hoc): gate pass, swapped-in minus swapped-out", ps(x.sw_in, "gate"), ps(x.sw_out, "gate"), int((x.sw_in | x.sw_out).sum()))
X("gate AND common+ETB, swapped-in minus swapped-out", ps(x.sw_in, "take"), ps(x.sw_out, "take"), int((x.sw_in | x.sw_out).sum()))
X("gate pass, flagged movers minus unflagged movers", ps(x.hl_any & x.y, "gate"), ps(x.seeded.str.contains("um"), "gate"), int((x.hl_any & x.y).sum() + x.seeded.str.contains("um").sum()))
X("gate pass, headline minus no-headline names inside s9's top 50", ps(x.top9 & x.hl_any, "gate"), ps(x.seeded.str.contains("tn"), "gate"), int((x.top9 & x.hl_any).sum() + x.seeded.str.contains("tn").sum()))
g = x[x.got]
md = lambda m: g[m[g.index]].groupby("session").spread_bp.median()
X("median spread (bp) at 09:51, swapped-in minus swapped-out (U5 said the table: +0.46 bp half-spread)", md(x.sw_in), md(x.sw_out), int((x.sw_in | x.sw_out).sum()))

P("\nmovers a session that are flagged AND pass the gate AND are common+ETB (takeable as a name; direction unknown):")
k = x[x.hl_any & x.y].groupby("session").agg(flagged_movers=("y", "size"), gate=("gate", "sum"), take=("take", "sum"))
k2 = x[x.hl_any & x.y & ~x.top9].groupby("session").agg(not_in_top50=("y", "size"), not_in_top50_take=("take", "sum"))
k = k.join(k2).fillna(0)
k.to_csv(f"{OUT}/03_takeable_flagged_movers_per_session.csv")
P(k.describe().loc[["mean", "min", "50%", "max"]].round(1).to_string())
P(f"pooled: {int(k.flagged_movers.sum())} flagged movers -> gate {int(k.gate.sum())} -> gate+borrow {int(k['take'].sum())}; of the {int(k.not_in_top50.sum())} outside s9's top 50: {int(k.not_in_top50_take.sum())}")
sw = x[x.sw_in | x.sw_out]
P(f"swap table after the gate: swapped-in movers {int((sw.sw_in & sw.y).sum())} -> gate+borrow {int((sw.sw_in & sw.y & sw['take']).sum())}; "
  f"swapped-out movers {int((sw.sw_out & sw.y).sum())} -> gate+borrow {int((sw.sw_out & sw.y & sw['take']).sum())}")
P(f"\nPOST-HOC configurations in this script: {NX[0] - 29} (X30-X{NX[0]}; X30 = the registered U6)")
pd.DataFrame(ROWS).to_csv(f"{OUT}/03_posthoc_cells.csv", index=False)
x.drop(columns=["bid", "ask", "bid_sz", "ask_sz", "mid"], errors="ignore").to_csv(f"{OUT}/03_quote_sample_rows.csv", index=False)
open(f"{OUT}/03_out.txt", "w").write(HEAD + "\n" + BUF.getvalue())
