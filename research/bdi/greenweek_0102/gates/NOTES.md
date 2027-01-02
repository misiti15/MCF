Educational only — not financial advice

# GW17 gates — are the live gates where the edge is? (BDI green-week wave, 2027-01-02) — verdict: **PROMISING** (tool change, not a trading change)

**Short answer.** Yes, the gates take out losing trades. But they do it through **cost per R**, not by spotting weaker
signals. Before costs, the signals the gates skip are about break-even, the same as signals skipped for neutral reasons.
The cost filter is the gate that matters. In Live it blocks trades whose stop is so tight that costs alone come to about
0.17R. In the 2-year backtest, applying the cost filter exactly raises **139 of 163 setups** (mean +0.030R per trade,
both halves positive). That passes the pre-registered B1 bar. The spread and borrow proxies add about nothing. Gating
alone makes the backtest *more* optimistic than Live, not less (gap −0.047 → −0.073R). It only lands near Live once the
quoted spread is also charged on the trades the gates keep (post hoc). So the proposal is a **pair** of changes to the
research tool: the exact cost filter plus a spread charge. Gating alone would mis-rank admissions (it "rescues" RW7 and
RW3, which lose in Live).

Sources: **Live** journals (run 1 + the runner's what-if run, i.e. **SIMULATED** outcomes for signals not taken), 9 accounts
(no Graveyard), 12-02..12-31 (ARENA rulebook, 21 sessions). **2-year backtest**, lab engine (`mcf.research.gates.lab_trades`)
plus the Setup Generator's existing path engine for hold / holdtr (`mcf.research.generator.data.sim` + headtail). History
covers 2024-10 and 2025-03..2026-12-03. The locked block was never loaded. Costs: what-if and backtest rows keep their
engine costs (1c + 1 bp a side, time-of-day entry multiplier, +2c on stops; `cost_r` keeps r_multiple for simulation rows).
Live lots use LR8 (`cost_r_lr8`). Rule changes in the Live window: 12-02 ARENA (one rulebook, −2R per-setup stop
everywhere, seat map), 12-03 halt scale, GEN seats 12-03..12-30 (research/ledger.jsonl). Pre-registration: PREREG.md (+ AMEND-1, written
after the skip-reason census and before any R was seen).
Prior work cited, not repeated: GW11 whatworks (ST3 post hoc), GW4 grossedge (friction ≈ 0.10R/lot, spread mostly the
spread itself), REVIEW.md (what-if sums −871.5R spread / −460.7R cost).

## Part A — Live skips, gate vs control (SIMULATED what-if R, engine costs)
| Bucket | n | Avg R | w/o best day | Best-day share | Day t | w/o top 2 | Pre-cost avg (post hoc) | Engine cost R | Net after quoted spread (post hoc) |
|---|---|---|---|---|---|---|---|---|---|
| G-COST (cost filter 0.15R) | 3,400 | **−0.172** | −0.186 | n/a | **−3.12** | −0.195 | −0.000 | 0.172 | −0.250 |
| G-SPREAD (> 30 bp or > 25% of stop) | 3,161 | −0.034 | −0.049 | n/a | −1.18 | −0.066 | +0.023 | 0.057 | **−0.427** (spread 0.39R) |
| G-BORROW (not shortable / ETB) | 2,960 | −0.058 | −0.086 | n/a | −0.99 | −0.108 | +0.007 | 0.065 | no quote |
| G-ALL | 9,521 | −0.091 | −0.108 | n/a | −2.70 | −0.122 | | | |
| CONTROL (lot cap, opposite side) | 188 | +0.020 | −0.010 | 145% | 1.09 | −0.042 | +0.052 | 0.031 | |
| C-LATCH (−2R stop / halt, AMEND-1) | 5,418 | −0.026 | −0.070 | n/a | −0.48 | −0.102 | +0.047 | 0.074 | |
| C-BURST (AMEND-1) | 440 | −0.163 | −0.234 | n/a | 0.59 | −0.324 | −0.098 | 0.065 | |

- **A1 (pass: per-day difference ≤ −0.03R and day t ≤ −2).** The cost filter passes against CONTROL (−0.290, t −2.16) and
  C-LATCH (−0.119, t −2.20). It misses against C-BURST, which has only 9 days. G-ALL misses (−0.238, t −1.91 vs CONTROL;
  −0.072, t −1.51 vs C-LATCH). Spread and borrow are never close. LIVE-L costs give the same picture (part_a.json).
- **Mechanism (post hoc).** Before costs, every gate bucket is about 0 (−0.000 to +0.023), the same as the controls.
  The gates are not picking out worse *signals*. The cost filter skips tight stops (median 99 bp). There the engine's costs
  alone are 0.17R, so the filter is pure cost arithmetic. Spread skips would also pay about 0.39R of quoted spread, which the
  what-if does not charge. So the REVIEW's −871.5R figure understates what the spread gate saves.
- **A2:** 58 setups had ≥ 10 gate skips and ≥ 10 control skips. Gate-skipped was worse in 36 of them (mean −0.289) and
  better in 22 (mean +0.270). Median difference −0.099. See a2_per_setup.csv and a_gate_per_setup.csv.
- **ST3-rsi5up-short-pm-t1s1-FD (GW11 lead):** 12 gate-skipped signals at −0.163 (w/o best day −0.267, day t −0.83, w/o top 2
  −0.330) against 15 Live lots at +0.372 (w/o best day +0.275, best-day share 51%, day t 2.76, w/o top 2 +0.167). This
  agrees with GW11 but the sample is tiny.
- **A3 (different cost basis, descriptive):** Live traded lots were −0.049 (LR8, pays the quoted spread). The numbers are
  not comparable 1:1 with what-if rows.

## Part B — 2-year backtest, gated vs ungated (163 of 189 enabled lab setups with ≥ 30 trades; 390k trades)
Proxies and their quality:
- **Cost filter: EXACT.** Same formula as `runner._realism`: (2·(1c + 1 bp·px) + 2c) / stop > 0.15R, with each setup's own
  override. It passes 80% of backtest trades.
- **Spread: PROXY, moderate.** OLS of log spread on log price, log ADV and time of day, fit on 7,759 Live quotes
  (12-02..12-15) and validated on 6,676 (12-16..12-31). AUC 0.756, correlation 0.54. It **over-gates** (predicted pass 71%
  vs actual 81%, and 0.25 vs 0.59 in the lowest decile). ADV comes from today's universe, not point-in-time. It assumes
  2024-26 spreads behave like December's.
- **ETB: PROXY, weak.** The borrow record covers only 21 days from 11-04. Inside it, the exact 09:08 flag is used (3,741
  backtest shorts). Outside it, each name's pass share over those days is used, which is hindsight. Flags flip 5.7% a day,
  and 30% of the live universe is mixed.

| Pooled (each trade once) | n eff | Avg R | w/o best day | Best-day share | Day t | w/o top 2 |
|---|---|---|---|---|---|---|
| UNGATED | 390,308 | +0.058 | +0.028 | 52% | −2.89 | +0.020 |
| CF only | 311,279 | +0.088 | +0.057 | 37% | +0.53 | +0.049 |
| SPREAD only | 291,496 | +0.062 | +0.030 | 53% | −3.13 | +0.021 |
| ETB only | 372,919 | +0.059 | +0.028 | 53% | −2.92 | +0.020 |
| ALL | 223,297 | +0.094 | +0.059 | 40% | +0.06 | +0.049 |

(A positive avg with a negative day t means the typical day loses and a few busy hold-setup days carry the total.)

- **B1 PASS.** Mean lift across setups (ALL − UNGATED) is **+0.030R** (median +0.024). 139 setups improve (mean +0.040)
  and 24 get worse (mean −0.027). H1 +0.053, H2 +0.019, and 67% of setups improve in both halves. Nearly all of it is the
  cost filter (+0.029, 86% improve). Spread adds +0.001 (49% improve). ETB subtracts 0.001 (20% improve). The ETB evidence
  is mixed and noise-level. Outside the record days, the static proxy drops roughly average shorts ("never/absent" names
  +0.031 vs +0.025 for "always ETB"). Inside the 21 record days, the blocked shorts did worse (+0.021, n 275) than the
  allowed ones (+0.094).
- **B2: 14 of 163 admission verdicts flip** (b_per_setup.csv has every setup's robust columns):
  - 6 go neither → POSITIVE: NM1-cwt09-g10-vwaploss-short, NM-RWR4-ns2-up3-qqqup-slopedn-short, GEN-261021-10, GEN-261027-03-WB1,
    GEN-261229-03, GEN-261023-09-WB4.
  - 3 go POSITIVE → neither: GEN-261205-24 (Live −0.010, 64 lots), LD3-st2-idxturn, GEN-261029-10.
  - 5 go REALLY-BAD → neither: CWT12-flag-s1-long, GEN-261029-09, CWT04-backside-vwaptest-a15, **RW7-gapdn-bounce-early-short-FD**
    (Live −0.150 on 474 lots) and **RW3-gapdn-rsi5pop-flowsell-short-FD** (Live −0.105 on 162 lots). These last two move
    *away* from their Live record.
- **B3: gating alone tracks Live worse.** Across 47 setups with ≥ 30 Live lots (ARENA, LR8):
  - Rank correlation with Live: UNGATED 0.28, ALL 0.21.
  - Mean Live − backtest: −0.047 ungated, −0.073 gated.
  - Mean absolute gap: 0.128 ungated, 0.146 gated.
- **Post hoc (posthoc_b.json), ALL + spread charge.** This charges the proxy's predicted spread on the kept trades (mean
  0.106R; GW4 estimated about 0.07R in Live, so the proxy probably over-charges).
  - Mean setup avg: +0.008, vs +0.083 ungated and +0.113 gated only.
  - Live − backtest: **+0.028**, so the backtest now comes out slightly below Live (the owner's "underestimate, not overestimate").
  - Rank correlation 0.21, absolute gap 0.132. No better per-setup tracking: 21 Live sessions are too noisy to rank setups on.
  - It beats the plain ungated backtest in only 3% of setups, but beats ungated-with-spread in 90%.

## PROPOSAL (research-tool change; no trading, config, seat or rule change)
Make the 2-year backtest used for admissions and seat fill **cost-aware at the gate level**. It must be **both** pieces
together:
1. Apply the cost filter exactly (formula above, each setup's own limit) before scoring.
2. Charge a quoted-spread estimate on every kept trade, and drop or down-weight trades whose predicted spread fails the
   30 bp / 25%-of-stop check. Use the proxy above until a recorded-quote model exists (the quote logs since the U9 quote
   record), re-fit monthly.

For borrow, do **not** apply the ETB proxy to R. Show the ETB pass share as a capacity / reps column until the borrow
record has ≥ 60 days.

Scope: this is an added gate layer on the existing lab / generator engines, not a new simulator (ENG1-A). Label it
"2-year backtest (gate-aware)" beside the plain one. Never blend the two.

Owner? It is housekeeping-class as a tool, but it **changes admission verdicts for 9% of setups**, and the 11-19
testing-admission "really bad" thresholds were set on gate-blind backtests. Under the conflict-check rule, it should go to
the owner as one Decision Desk card before use. No guardrail hit. It could ship after hours.

## Configs and labels
- Part A: 12 A1 cells (4 gate groups × 3 controls) plus A2 and A3, and 2 post hoc measures (pre-cost R, quoted-spread
  charge).
- Part B: 5 variants × 163 setups = 815 scored, plus 2 post hoc variants (U+SC, ALL+SC) and 1 post hoc ETB split. All
  reported.
- Not run (bt_coverage.json): 4 t05s05 setups (no lab column), 5 geom "S", 2 prefilter setups (incl. L3-gap-slope-fromopen-FD)
  and 7 CWT / LIQ live-lib modules. Also not modelled, for gated and ungated alike: refire, scale-out and trailing parameters.
- Live-universe names missing from the 1,221-name lab universe are not covered. Survivorship (today's list) applies.

## Green-day impact
None shown directly. The gates already run Live, so nothing changes in trading. The indirect route is better admission
and seat-fill rankings. This study shows the ranking fix needs the spread charge, and a 21-session Live record can't yet
confirm it ranks better.

Files: PREREG.md, load_live.py, part_a.py, posthoc_a.py, setups_list.py, spread_model.py, bt.py, bt_hold.py, score_b.py,
posthoc_b.py. Results: part_a.json, posthoc_a.json, a2_per_setup.csv, a_gate_per_setup.csv, spread_model.json, part_b.json,
b_per_setup.csv, posthoc_b.json, posthoc_b_per_setup.csv, bt_coverage.json.
