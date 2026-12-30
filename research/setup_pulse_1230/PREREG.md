# SETUP PULSE 2 (1230): pre-registration — "priming" rebuilt on the 2-year history

**Educational only — not financial advice.** Research only. Owner (chat 2026-12-29 ~22:00 ET): "Let's try the run now"
— lifts the 12-28 research hold for this one study. Guardrail rule 26 (day-type switches) applies as STUDY ONLY: no
live switch, no config / setup / exit change, no orders, no PR. Written and pushed BEFORE any scoring.

## Idea under test (owner 12-29)
Setups have several conditions that line up ("prime") before they fire. If short setups are priming early, the day is
likely bad and longs needn't play; if nothing short primes, favour longs. Study 1 (research/setup_pulse_1229, FAIL,
0 of 6) could only see FIRED / BLOCKED signals on 52 live sessions. This study rebuilds the near-misses.

## Step 0 — feasibility (done before this file; no outcome data looked at)
- Feasible cheaply for ONE family only: the **Setup Generator (GEN) setups**. Each of the 165 modules in
  research/generator/modules (109 long, 56 short) is an AND of 2-4 threshold conditions (`CONDS`) on the 5-minute
  history frames, computed by the generator's own code (mcf/research/generator/data.py `build_month`,
  mcf/research/arena/indicators.py). "One condition short" is then exact: count the unmet conditions per symbol-bar.
- NOT rebuilt: every hand-built family (CWT, L3, heat fades, ORB ...). Their layers live inside strategy classes and
  the Session replay; counting near-misses there would need a new engine (ENG1-A forbids one). Bars are 5-minute
  decision bars (the only bars GEN setups use), not 1-minute.
- Graveyard-only reading: rebuildable only for the Graveyard's GEN members (65 modules named in
  config/account_graveyard.yaml today: 45 long, 20 short). That list is today's membership (hindsight about live
  results, not about history); it is a fixed list here.
- Caveat stated up front: GEN setups were themselves picked by a quick screen over this same open history
  (train <= 2025-12, valid 2026-01+), so their simulated book R is optimistic everywhere; the priming counts were never
  selected on what SPY did next.

## Data (source names per docs/GLOSSARY.md)
- **2-year history** 5-minute frames (research/history2y), universe as the generator: adv20 >= $20M, earnings blackout
  out, bar closes 09:50..15:00. The locked block 2024-11-01..2025-02-28 is never read (the loader refuses it; SPY rows
  from headtail.parquet are date-filtered to exclude it).
- CHOOSE block: 2024-10-01..2025-12-31 (open sessions only). SCORE block (scored ONCE): 2026-01-01..2026-10-12.
- Live-era consistency check, labelled, never blended, cannot rescue or sink the verdict: the same history frames on
  2026-10-13..2026-12-03 (the frames end 12-03; this is "2-year history, live-era dates", NOT Live). No live journals
  are used in this study.

## The reading
For setup s (conditions c1..cn incl. its market-context condition; liquidity floor MIN_ADV) and a symbol-bar on day d
with bar close 09:50..T: miss = number of conditions not met (missing value = not met). near = miss == 1,
fired = miss == 0. The setup's own time window is IGNORED for the reading (a clock gate, not a market condition;
otherwise PM setups could never prime early). rate_s(d,T) = share of the setup's eligible symbol-bars 09:50..T that
count. P_short / P_long = mean rate over short / long setups. D = P_short - P_long.
Call for day d: **DOWN if D(d) > median of D over the previous 20 sessions with a reading** (same variant), else UP.
First 20 sessions of the panel get no call. The trailing window runs across the locked gap and across block borders
(readings only; no outcomes).

## Variants (6, all counted; nothing else will be tried)
| # | Name | Counts | Conditions | Setups | T |
|---|---|---|---|---|---|
| 1 | PF-1000 | near + fired | all | all GEN | 10:00 |
| 2 | PF-1030 | near + fired | all | all GEN | 10:30 |
| 3 | PF-1100 | near + fired | all | all GEN | 11:00 |
| 4 | NEAR-1030 | near only (exactly one short) | all | all GEN | 10:30 |
| 5 | STOCK-1030 | near + fired | market-context conditions dropped (stock-level layers only; setups left with < 2 conditions excluded) | all GEN | 10:30 |
| 6 | GY-1030 | near + fired | all | Graveyard GEN members | 10:30 |

The **one-sided rule** (longs sit out on DOWN calls; shorts never touched) is a second target applied to every
variant's calls, not an extra variant.

## Targets
- **SPY**: return from the T bar close to the 15:55 bar close, in bp (SPY price at T from the context table's
  spy_fo and the 09:50 SPY bar; 15:55 from headtail.parquet).
- **Books** (engine: **generator quick-screen engine**, mcf/research/generator/data.py — entry at the 5-minute bar
  close, lab geometries, flat 15:55, production costs of RESEARCH_RULES rule 1 incl. x3 extended tier; this engine
  does not carry the LR8 live cost model, which exists for live journals — stated wherever a book number appears):
  each GEN setup trades its first qualifying bar per symbol-day inside its own window; the after-T book of a side =
  all those trades with entry bar close > T. No slots, latch or halt. Long book LB(d,T), short book SB(d,T) in R.

## Baselines (fixed)
- ALWAYS-LONG: call UP every day (same T as the variant).
- SPYDIR-1030: call = sign of SPY 09:50 -> 10:30, scored on SPY 10:30 -> 15:55 (study 1's best reading).
- MOM-T (shown for context): sign of SPY 09:50 -> T on the variant's own T.

## Report for every variant, CHOOSE and SCORE side by side
Call days, DOWN share, hit rate, mean signed bp (call x SPY return), delta vs each baseline, day-clustered t of the
signed bp, best-day share, total w/o top 2 days. One-sided rule: per-day difference v(d) = -LB(d,T) on DOWN-call days
and 0 otherwise (the long book with the rule minus without it), its mean, day t, best-day share, w/o top 2; next to
the same number for SPYDIR/MOM DOWN calls; short book on DOWN vs UP call days. Never called "R saved".
Confound ("already falling"): OLS of SPY T->close on D (z-scored on the trailing 20) and SPY 09:50->T; and LB on the
DOWN call and SPY 09:50->T; t of the pulse term; correlation of D with SPY-so-far.
Remedies rule: for any passer, per long setup the R on DOWN-call days (how many setups the rule helps / hurts and by
how much).

## Pick and pass bar
PICK = the variant with the highest CHOOSE-block mean signed bp (ties: earlier T, then lower #). Only the pick can
pass; the other five are reported as "not the pick". On the SCORE block the pick must show ALL of:
1. hit rate above SPYDIR-1030 and above ALWAYS-LONG;
2. mean signed bp above SPYDIR-1030 and above ALWAYS-LONG;
3. day-clustered t of the signed bp >= 1.5;
4. best-day share < 50%;
5. pulse term t >= 1.5 after SPY 09:50->T is partialled out.
One-sided rule (separate verdict, same pick): v(d) total > 0, day t >= 1.5, best-day share < 50%, and better than the
MOM-T DOWN-call version.
A pass would be a lead for a pre-registered live-era shadow log only — never a live switch (rule 26, owner decision).
Configurations: 6. Seeds: none (no randomness).
