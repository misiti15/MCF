"""GEN-POOL-1222 summary: pool.csv + pool_meta.json -> SUMMARY.md. Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import pandas as pd

D = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
p = pd.read_csv(D / "pool.csv")
m = json.loads((D / "pool_meta.json").read_text())
MIN_DT = 30   # a day-type verdict needs >= 30 screen trades on that day type; fewer = "thin"


def status(n, e):
    if pd.isna(n) or n < MIN_DT or pd.isna(e):
        return "thin"
    return "positive" if e > 0 else "negative"


for k in ("up", "flat", "down"):
    p[f"{k}_status"] = [status(n, e) for n, e in zip(p[f"{k}_n"], p[f"{k}_exp_r"])]
tot = p.up_n + p.flat_n + p.down_n
p["up_share"] = (p.up_n / tot).round(3)
p["down_share"] = (p.down_n / tot).round(3)
p["up_day_positive"] = p.up_status == "positive"
p["down_day_only"] = (p.down_status == "positive") & (p.up_status != "positive") & (p.flat_status != "positive")
p.to_csv(D / "pool.csv", index=False)


def f(x, n=3):
    return "–" if pd.isna(x) else f"{x:+.{n}f}"


L = ["Educational only — not financial advice", "",
     "# GEN-POOL-1222 — research-only Setup Generator pool (2-year screen)", "",
     f"**Pool: {len(p)} tier-1 candidates** from **{m['configurations_scored']:,} configurations scored** in "
     f"{len(m['batches'])} batches of 3,000 random specs (seeds {m['batches'][0]['seed']}..{m['batches'][-1]['seed']}). "
     "Nothing seated, nothing enabled; no config / assignments / ledger / registry writes.", "",
     f"Source: **2-year screen** (generator quick screen: first qualifying 5-min bar per symbol-day, production-cost R "
     f"after costs, day-clustered t), panel {m['panel']['rows']:,} rows / {m['panel']['sessions']} sessions "
     f"{m['panel']['first']}..{m['panel']['last']}; train ≤ 2025-12, valid 2026-01..2026-12-21; locked block "
     "2024-11..2025-02 never read. Not live, not a tested edge; weight 0 toward any On Deck / Primary minimum (SRCV1).", ""]
L += ["## Counts", "",
      f"- Side: **{(p.side == 'short').sum()} short / {(p.side == 'long').sum()} long**",
      f"- Up days (SPY 09:50→close > +0.3%), 2-year-screen avg R with ≥ {MIN_DT} up-day trades: positive "
      f"{(p.up_status == 'positive').sum()} (shorts {((p.up_status == 'positive') & (p.side == 'short')).sum()} / longs "
      f"{((p.up_status == 'positive') & (p.side == 'long')).sum()}), negative {(p.up_status == 'negative').sum()} (shorts "
      f"{((p.up_status == 'negative') & (p.side == 'short')).sum()} / longs {((p.up_status == 'negative') & (p.side == 'long')).sum()}), "
      f"thin < {MIN_DT} trades {(p.up_status == 'thin').sum()}",
      f"- Trades concentrated on down days (≥ 60% of screen trades on SPY-down days): {(p.down_share >= 0.6).sum()}",
      f"- **Down-day-only** (positive on down days; up and flat days negative or thin): **{p.down_day_only.sum()}** "
      f"({(p.down_day_only & (p.side == 'short')).sum()} short / {(p.down_day_only & (p.side == 'long')).sum()} long)",
      f"- Positive on all three day types: {((p.up_exp_r > 0) & (p.flat_exp_r > 0) & (p.down_exp_r > 0)).sum()}",
      f"- Mechanism quality: coherent {(p.mechanism_quality == 'coherent').sum()} / weak {(p.mechanism_quality == 'weak').sum()} "
      "(weak = layers point opposite ways; kept but flagged)",
      f"- One-big-day check (screen): best-day share ≥ 50% in {(p.best_day_share >= 0.5).sum()}; avg R w/o best day ≤ 0 in "
      f"{(p.avg_wo_best_day <= 0).sum()}; avg R w/o top 2 days ≤ 0 in {(p.avg_wo_top2_days <= 0).sum()}",
      f"- Max overlap with existing setups / GEN / other pool picks: median {p.max_overlap.median():.2f}, max "
      f"{p.max_overlap.max():.2f} (rule: > 0.60 skipped)", ""]
L += ["### Mechanism classes", "", "| class | n | short | long | median all avg R |", "|---|---:|---:|---:|---:|"]
for c, g in p.groupby("mechanism_class"):
    L.append(f"| {c} | {len(g)} | {(g.side == 'short').sum()} | {(g.side == 'long').sum()} | {g.all_exp_r.median():+.3f} |")
L += ["", "### Windows / exits", "", "| window | n |   | exit | n |", "|---|---:|---|---|---:|"]
w = p.window.value_counts()
g = p.geom.value_counts()
for i in range(max(len(w), len(g))):
    a = (w.index[i], w.iloc[i]) if i < len(w) else ("", "")
    b = (g.index[i], g.iloc[i]) if i < len(g) else ("", "")
    L.append(f"| {a[0]} | {a[1]} | | {b[0]} | {b[1]} |")
L += ["", "### Day-type split (pool medians, avg R per trade after costs)", "",
      "| side | n | up | flat | down | valid-up | valid-down |", "|---|---:|---:|---:|---:|---:|---:|"]
for s, g in p.groupby("side"):
    L.append(f"| {s} | {len(g)} | {g.up_exp_r.median():+.3f} | {g.flat_exp_r.median():+.3f} | {g.down_exp_r.median():+.3f} | "
             f"{g.valid_up_exp_r.median():+.3f} | {g.valid_down_exp_r.median():+.3f} |")
L += ["", "## Batches", "", "| batch | seed | scored | rankable | tier 1 | new-family tier 1 | overlap-skipped | picked | pool |",
      "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for b in m["batches"]:
    L.append(f"| {b['batch']} | {b['seed']} | {b['specs_scored']} | {b['rankable']} | {b['tier1']} | {b['tier1_new_families']} | "
             f"{b['skipped_overlap']} | {b['picked']} | {b['pool_size']} |")
top = p.sort_values("score", ascending=False).head(25)
L += ["", "## Top 25 by generator score (all finalists are in pool.csv)", "",
      "| id | side | window | exit | trades/day | train avg R (t) | valid avg R (t) | up / flat / down avg R | w/o best day | best-day share | mech | flag |",
      "|---|---|---|---|---:|---|---|---|---:|---:|---|---|"]
for _, r in top.iterrows():
    flag = "down-day-only" if r.down_day_only else {"positive": "", "negative": "up < 0", "thin": "up thin"}[r.up_status]
    L.append(f"| {r.pool_id} | {r.side} | {r.window} | {r.geom} | {r.per_day:.1f} | {f(r.train_exp_r)} ({r.train_t}) | "
             f"{f(r.valid_exp_r)} ({r.valid_t}) | {f(r.up_exp_r)} / {f(r.flat_exp_r)} / {f(r.down_exp_r)} | "
             f"{f(r.avg_wo_best_day)} | {r.best_day_share:.2f} | {r.mechanism_class} ({r.mechanism_quality}) | {flag} |")
L += ["", "## Honest reading", "",
      f"- Tier 1 is a low bar: train AND valid avg R > 0 after costs at 1-40 trades/day. With {m['configurations_scored']:,} "
      "configurations scored, some tier-1 picks are luck; the day-clustered t's and the valid-period numbers are the better guide, "
      "and the screen ignores live frictions (fills, slots, borrow, the −2R per-setup stop).",
      "- Day-type split uses SPY 09:50 → close (up > +0.3%, down < −0.3%, else flat) over all open sessions; flat days are the "
      "most common (≈ 47%), so a setup that only works on down days earns on roughly 1 day in 4.",
      "- Mechanisms are a rule-based reading of each spec's own conditions (code/mechanism.py), not proof of cause.",
      "- Overlap was checked against the 60 enabled non-GEN lab setups (sample months 2025-06 / 2026-03), all GEN setups in "
      f"config/account_gen.yaml ({m['prior_gen_setups']}) and earlier pool picks; {len(m['existing_not_checked'])} non-lab "
      "setups cannot be evaluated this way (same as the real batches).", ""]
(D / "SUMMARY.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:30]))
