# Move Hunt swarm: opening drive and early range (OD-A..OD-D) results

*Educational only - not financial advice.* Scored 2026-12-10 against PREREG.md, which was written before any scoring. Addendum 1 was written after the main grid and before its own runs.

- **Engine (money):** the 2-year screen, meaning E2 lab frames with 5-minute bars and `mcf.research.gates.lab_trades`.
  - Entry at the decision-bar close. Lab exits are t1s1, t05s1 and t1s05, with R = 0.25 x daily ATR, and the trade is flat at 15:55.
  - Costs are on the LR8 basis with the time-of-day multiplier. One trade per symbol-day, and at most 20 per setup-side per day.
  - No new simulator was written. run_od.py reuses the pack harness join and lab_trades. The addendum used score_rule.py as is.
- **Data source:** the 2-year screen, plus "Live" capture from the moves.csv catalogue.
- **Locked block:** never read.
- **Configurations:** 96 counted.
  - OD-A, OD-B and OD-C: 24 each.
  - OD-D: 18 main + 6 addendum = 24.
  - One addendum config (short earn t05s1) was killed for lack of memory (the container is shared) and is counted but unscored.
- **Multiple testing:** t_required = sqrt(2 ln 96) = 3.02. No config comes near it.
- **Finalists:** chosen on FIT only (best FIT avg R with FIT n >= 100). VALIDATE was read once.
- **Comparison bar:** the "Standard" is the top-10 benchmark standard (ultimate_1119/top10/PLAN.md). FIT stands in for T1 fit and VALIDATE for T1 check. T2 (`data/cache_fresh`) is not in this container, so Tier A can only be "MET on T1 legs".

## Headline (plain words)

1. **The opening range picks the movers.** Every rule finds the day's top-25 movers at 3-17x the base rate. The best pre-registered case is OD-D on earnings days at 15x FIT / 10.7x VALIDATE. The plain wide-OR break is 4-5x.
   - So "who will move" is solved well enough at 09:50.
2. **The breakout / drive triggers do not make money.** They enter at a WORSE bar than a random bar on the same symbol-days:
   - FIT: 89 of 90 main configs are below random (median -0.082R).
   - VALIDATE: 85 of 90 are below random (median -0.057R).
   - Caveat: the random baseline is drawn only on days the rule fired, so it carries look-ahead and flatters random.
   - Even so, the trigger itself shows no timing edge. Chasing the break or the drive extreme with 0.25-ATR brackets is a cost.
3. **Direction is the missing piece**, as the pack warned.
   - The tape gate (SPY from its open at the entry bar) and the sector-relative gate did not turn the ORB lineage positive.
   - OD-A is REALLY BAD on both sides.
4. **Two finalists clear the Tier A T1 legs on average R, but neither passes the pre-registered bar:**
   - **OD-D short earn:** earnings gap-down held into 09:50, then a break below the OR low. It fails vs random on FIT, and n is small.
   - **OD-B short F2 S1:** VALIDATE best-day share is 60%, it fails vs random, and it is negative in LIVE_OOS.
   - The post-hoc addendum, which takes the earnings gap-down at 09:55 with no trigger, is negative on FIT in every geometry. **The "earnings gap-down held" short is not a robust lead.**
5. **Capture would rise, but it would lose money.**
   - Pooling the 8 finalists, they would have been on the right side, before the extreme, of 99 Live-catalogue moves that live missed (10-29..12-03, 1,150 moves). That takes capture from 60 caught (5.2%) to about 159 (13.8%).
   - 89 of those 99 are outside the earnings blackout.
   - The setups that produce them lose money in this engine.
   - On the 2-year catalogue the pooled finalists enter 8-9% of each side's top-25 moves before the extreme.

## Per setup (finalist)

Columns: n | avg R | avg R w/o best day | best-day share | avg R w/o top-2 days | day t. "Random" = random bar, same symbol-days. "Prec" = share of fires that are top-25 h90 movers on the rule's side, with lift vs the base rate (FIT 3.18%, VAL 2.64%, LIVE 2.46%). "Capture" = share of the split's top-25 right-side moves entered before the extreme. "Live +" = Live-catalogue moves (10-29..12-03) not caught live that the setup enters right side before the extreme (of 1,150; live caught 60).

### OD-A "Wide-OR break with the tape" (24 configs)

Spec:
- **Universe:** tradable.
- **Day gate:** or_range_atr >= G, and rel_sector_fo on the trade's side.
- **Trigger, 09:55..E:** close beyond the 09:30-09:50 OR, VWAP on the trade's side, and spy_fo on the trade's side at that bar.
- **Exits:** lab geometry, flat 15:55.
- **Cap:** 20 per day.

**Long finalist: G0.76 E10:30 t05s1.** 5,953 uncapped fires.

| Split | Stats | Random | Prec |
|---|---|---|---|
| FIT | 947 \| -0.054 \| -0.063 \| - \| -0.073 \| t -2.16 | +0.021 | 16.2% (5.1x) |
| VALIDATE | 2,770 \| -0.108 \| -0.113 \| - \| -0.116 \| t -5.43 | +0.002 | 4.4x |
| LIVE_OOS | 214 \| -0.164 \| -0.196 \| - \| -0.230 \| t -2.25 | -0.013 | 4.6x |

- Capture: FIT 4.1%, VALIDATE 4.4%, LIVE_OOS 4.2%. Live +31 (+2.7 pp).
- **Verdict: REALLY BAD.** FIT+VAL combined is -0.095, t -5.41.

**Short finalist: G0.76 E11:30 t1s1.** 7,187 uncapped fires.

| Split | Stats | Random | Prec |
|---|---|---|---|
| FIT | 1,135 \| -0.061 \| -0.077 \| - \| -0.093 \| t -1.92 | +0.077 | 4.3x |
| VALIDATE | 3,124 \| -0.038 \| -0.045 \| - \| -0.051 \| t -2.64 | +0.039 | 4.7x |
| LIVE_OOS | 177 \| +0.030 \| -0.067 \| 297% \| -0.187 \| t -1.09 | +0.140 | 6.7x |

- Capture: FIT 4.1%, VALIDATE 5.0%, LIVE_OOS 5.0%. Live +25 (+2.2 pp).
- **Verdict: REALLY BAD.** It is below -0.03 on both FIT and VAL.

### OD-B "Drive held into 09:50" (24 configs)

Spec:
- **Window:** 09:50-10:00.
- **Conditions:** |fromOpen| >= F in the trade direction; at the HOD for longs / LOD for shorts (within 0.15 ATR); VWAP on the trade's side; volumeRatio >= 1.5; or_range_atr >= 0.5; optional rel_sector_fo >= 0.5 aligned.
- **Exits:** lab geometry. **Cap:** 20 per day.

**Long finalist: F2 S1 t1s05.**

| Split | Stats | Random | Prec |
|---|---|---|---|
| FIT | 898 \| -0.023 \| -0.044 \| - \| -0.053 \| t -1.79 | +0.042 | 4.8x |
| VALIDATE | 3,102 \| -0.080 \| -0.084 \| - \| -0.089 \| t -3.85 | -0.014 | 3.4x |
| LIVE_OOS | 181 \| -0.130 \| -0.177 \| - \| -0.200 \| t -1.49 | -0.118 | — |

- Capture: about 3.7-3.8%. Live +20 (+1.7 pp).
- **Verdict: REALLY BAD.** Combined is -0.067, t -4.11.

**Short finalist: F2 S1 t1s1.**

| Split | Stats | Random | Prec |
|---|---|---|---|
| FIT | 810 \| -0.025 \| -0.048 \| - \| -0.067 \| t -2.41 | +0.134 | 3.1x |
| VALIDATE | 2,658 \| +0.012 \| +0.005 \| **60.1%** \| -0.002 \| t -1.03 | +0.070 | 2.7x |
| LIVE_OOS | 155 \| -0.110 \| -0.239 \| - \| -0.389 \| t -1.37 | +0.110 | — |

- Capture: about 2.1-2.6%. Live +14 (+1.2 pp), but -6.4R on those hits.
- Tier A T1 legs are MET on average: combined +0.0035, VALIDATE +0.012, VALIDATE w/o best day +0.005, combined w/o best day -0.002.
- **Verdict: DEBATABLE, and not a candidate.**
  - It fails vs random by -0.16 on FIT and -0.06 on VAL.
  - It is a one-big-day record: VALIDATE best-day share is 60% and w/o top-2 is negative.
  - The combined day t is -2.3.

### OD-C "Second leg" (24 configs)

Spec:
- **Day gate at 09:50:** |fromOpen| >= 1% with the side, or_range_atr >= 0.5, rel_sector_fo aligned.
- **Pullback on the prior bar:** P1 = within 0.4% of VWAP on the right side; P2 = >= 0.5 ATR off the HOD/LOD.
- **Trigger:** the bar closes beyond the prior bar's high (low) with VWAP on the right side, at 10:00..E.

**Long finalist: P2 E11:30 t1s1.**

| Split | Stats | Random | Prec |
|---|---|---|---|
| FIT | 520 \| +0.002 \| -0.017 \| (>100%) \| -0.035 \| t 0.25 | +0.004 | 20.4% (6.4x) |
| VALIDATE | 1,633 \| -0.083 \| -0.092 \| - \| -0.101 \| t -0.96 | -0.010 | 4.6x |
| LIVE_OOS | 68 \| +0.041 \| -0.104 \| 307% \| -0.200 \| t -1.21 | — | 8.4x |

- Capture: about 2%. Live +4.
- **Verdict: DEBATABLE**, failing Tier A. Combined is -0.063 with t only -0.63, and FIT is not < -0.03, so it is not REALLY BAD. It is not worth admission: VALIDATE is -0.083 and it is below random.

**Short finalist: P1 E11:30 t1s1.**

| Split | Stats | Random | Prec |
|---|---|---|---|
| FIT | 2,267 \| -0.064 \| -0.073 \| - \| -0.082 \| t -2.93 | +0.027 | 1.6x |
| VALIDATE | 5,466 \| -0.056 \| -0.059 \| - \| -0.062 \| t -2.53 | +0.002 | 1.5x |
| LIVE_OOS | 432 \| -0.100 \| -0.148 \| - \| -0.177 \| t -1.23 | — | — |

- Live +14 (+1.2 pp).
- **Verdict: REALLY BAD.**

### OD-D "Gap held, range break" incl. earnings (EARN-GO lane test; 18 + 6 configs)

Spec:
- **Gate at 09:50:** |gap| >= 2.5%; fromOpen >= 0.3% in the gap direction; or_pos on the gap side; not leveraged/inverse.
- **Trigger, 09:55-10:30:** close beyond the OR extreme in the gap direction, with VWAP aligned.
- **Universe:** earnings event days only / all gappers / tradable gappers.

**Long finalist: tradable gappers t1s05.**

| Split | Stats | Random | Prec |
|---|---|---|---|
| FIT | 369 \| -0.052 \| -0.079 \| - \| -0.101 \| t -1.62 | +0.063 | 6.0x |
| VALIDATE | 1,513 \| -0.070 \| -0.079 \| - \| -0.087 \| t -3.67 | +0.029 | 3.4x |
| LIVE_OOS | 157 \| -0.058 \| -0.147 \| - \| -0.241 \| t -2.02 | +0.217 | — |

- Live +10.
- **Verdict: REALLY BAD.**

**Short finalist: earnings event day t1s05.** 347 uncapped fires.

| Split | Stats | Random | Prec |
|---|---|---|---|
| FIT | 117 \| +0.017 \| -0.016 \| (>100%) \| -0.034 \| t 0.65 | +0.087 | **47.9% (15.1x)** |
| VALIDATE | 212 \| +0.105 \| +0.079 \| 28% \| +0.065 \| t 1.32 | +0.071 | 28.3% (10.7x) |
| LIVE_OOS | 18 \| +0.639 \| +0.584 \| 59% \| +0.353 \| t 1.85 | +0.461 | 6.8x |

- Capture: FIT 1.4%, VALIDATE 0.8%. Live +4 (all in the earnings blackout today).
- The Tier A T1 legs are MET: combined +0.074 (w/o best day +0.056, best-day share 26%, day t 1.45).
- **Verdict: DEBATABLE (near-miss).**
  - It fails vs random on FIT by -0.07 (VAL +0.035 passes).
  - n is small (117 / 212).
  - Its config-family siblings are mixed: of the 3 short-earn geometries, VAL is +0.09..+0.20 but FIT is -0.05..+0.02.
  - It needs the earnings blackout lifted (C3-EARN / EARN-GO).
- **Addendum (post-hoc, gate only, entry at 09:55, no trigger):**

  | Config | FIT | VALIDATE | LIVE_OOS |
  |---|---|---|---|
  | short earn t1s1 | -0.149 (n 224) | +0.058 (n 388) | +0.490 (n 30) |
  | short earn t1s05 | -0.114 | -0.030 | +0.191 |
  | short all gappers t1s05 | -0.054 | -0.100 | — |
  | long earn t1s05 | -0.170 | -0.155 | — |
  | long all gappers t1s05 | -0.242 | -0.092 | — |

  FIT is negative for every one, so the gate alone is not the edge either. The earnings gap-down short is **at most a forward-tracking lead**, not an admission.

## Admission summary (vs the top-10 standard / REALLY BAD line)

| Setup-side | Finalist | Verdict |
|---|---|---|
| OD-A long | G0.76 E1030 t05s1 | REALLY BAD |
| OD-A short | G0.76 E1130 t1s1 | REALLY BAD |
| OD-B long | F2 S1 t1s05 | REALLY BAD |
| OD-B short | F2 S1 t1s1 | DEBATABLE: T1 legs met on avg R; 60% best day, fails random |
| OD-C long | P2 E1130 t1s1 | DEBATABLE: fails Tier A, not REALLY BAD |
| OD-C short | P1 E1130 t1s1 | REALLY BAD |
| OD-D long | tradable gappers t1s05 | REALLY BAD |
| OD-D short | earn t1s05 | DEBATABLE / near-miss: T1 legs met, fails random on FIT, small n, needs EARN-GO |

**No setup passes the pre-registered bar, which needs (a) + (b) + (c).** None is recommended for a testing arena on this evidence.

- None of the DEBATABLE ones is "derived from a promising parent" under the admission rule, so none qualifies as debatable/derived either.
- The OD-C long mechanism (second leg after a pullback) is closest to the live winner L3-fromopen's idea, but it is not a derivative of that setup.

## What this tells the Move Hunt

- The 09:50 opening-range features are a strong **who-moves** filter: 4-6x for wide-OR names, 10-17x with earnings. They are useful as a **universe / priority layer** for other setups, for example as an `arena_priority` or slot tie-break on wide-OR names. On their own they are not an entry signal.
- **Entry on the breakout / drive bar is late.** The money lies in direction plus entry price, not in detection.
  - Next steps would need the bench engines on 1-minute bars (`data/cache_hist/1Min`, absent here). Those would allow structural stops at the OR opposite side and wider "ride the move" exits; the 0.25-ATR brackets cut 1-ATR moves short.
  - They would also need the 09:35-09:45 frames (gap 2 of the pack).
- Flagged under the guardrail and NOT built: failed-break reversals of the OR are the CWT14-failbrk family. "New CWT14 variants" is a rule-26 guardrail with about 60 backlog entries (top5_1014..1027), so it is ask-first.

## Files

All in /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/open-drive/:

- **PREREG.md** — the pre-registration.
- **run_od.py** — the scoring pass.
- **analyze.py** — the analysis.
- **configs.csv** — all 90 main configs: every split, precision, random, and 15:00 drift diagnostic.
- **summary.json** — finalists, capture and live raise.
- **trades.csv.gz** / **random.csv.gz** — trade-level results.
- **d2_*.txt** — the addendum harness outputs.

Nothing was committed, no config was touched, and no worktree was created.
