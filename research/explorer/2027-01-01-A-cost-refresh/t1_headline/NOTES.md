Educational only — not financial advice

# A22 cost refresh — track T1 headline (2027-01-01)

Research only. Every number is **Live (paper, run 1)**, 10 journals, costs in, TEST = 2026-12-02..12-31 (21 sessions,
12,065 cleaned trades) unless it says otherwise. E = frozen LIVE-L predicted cost minus realised cost, R per trade,
realised clipped at the frozen FIT bounds (A1: -0.379R / +0.608R). **E < 0 = backtests charge too little.**
Ranges: session-clustered bootstrap, 21 dates, 2,000 draws, seed 20270101, 5th / 95th percentile, the same draws
everywhere (A3). With 21 sessions these ranges are somewhat too narrow; the t of the per-session mean E is shown beside them.
Rule changes inside the window: 12-02 ARENA (1R halved, one rulebook, seat moves), 12-03 halt scale, 12-20 one-pool judging.

## Result in short
- **Pooled E = -0.0137R per trade (range -0.0187 .. -0.0083; session t -4.4).** Real cost 0.1208R, LIVE-L charged 0.1071R.
  In price terms: real 14.4 bps, charged 13.9 bps, **short by 0.5 bps of price** per trade.
- **PREREG verdict, strictly by the written rule: PROMISING** (|pooled E| <= 0.03R, but 4 of the 15 primary cells MISS).
  The pooled size alone would pass (|E| <= 0.015R, range inside +/-0.03R); the cell rule is what moves it to PROMISING.
- **Direction: backtests under-charge** (the bad direction), on 18 of 21 sessions. The pooled gap is small; the miss is
  concentrated in **stop exits**.
- **The 4 MISS cells are all four primary stop cells**: $10-20 -0.044R, $20-50 -0.034R, $50-100 -0.053R, $100+ -0.051R.
  All stops together: -0.046R (range -0.052 .. -0.040, t -10.7) = about **4 bps of price** per stop-out
  (real 0.173R vs 0.127R charged). None is a one-day result, none goes away on the FIT stop-width mix.
- Market exits are about right (-0.006R, range -0.013 .. +0.002). Target exits are slightly over-charged (+0.010R, range
  +0.004 .. +0.017). So the pooled -0.014R is a -0.046R stop miss partly offset by targets.
- LR8-research on the same trades: **-0.051R** (range -0.056 .. -0.046), 3.7x further off than LIVE-L. LIVE-L is still the
  better model by a wide margin.
- Not a split: re-weighted to the FIT cell shares (A6a) E = -0.0146R (range -0.0192 .. -0.0094), same class. Testing
  accounts only -0.0109R (-0.0169 .. -0.0047); Graveyard alone -0.0189R (-0.0271 .. -0.0107). Both same direction, same class.

Same size as the fit's own odd-day yardstick (-0.013R) — but that one was a hold-out of the same weeks; on the rebuilt FIT
set the frozen cells have E = -0.00001R, so the -0.0137R is drift since 11-25, as A2 intends.

## Primary cells (cells.csv, chart cells.png)
| cell | n | E (R) | 90% range | session t | flag | E without most extreme session | E on FIT width mix | E in bps of price |
|---|---|---|---|---|---|---|---|---|
| $5-10 market | 277 | -0.021 | -0.036 .. -0.005 | -1.7 | ok | -0.015 | -0.022 | -2.8 |
| $10-20 stop | 249 | **-0.044** | -0.063 .. -0.025 | -2.8 | **MISS** | -0.051 (12-11) | -0.046 | -6.8 |
| $10-20 market | 537 | -0.003 | -0.013 .. +0.008 | -0.5 | ok | -0.005 | -0.004 | +0.4 |
| $10-20 target | 228 | +0.017 | -0.001 .. +0.033 | +0.4 | ok | +0.025 | -0.001 | +7.3 |
| $20-50 stop | 816 | **-0.034** | -0.045 .. -0.024 | -6.3 | **MISS** | -0.037 (12-03) | -0.033 | -4.1 |
| $20-50 market | 1,530 | -0.010 | -0.016 .. -0.003 | -2.1 | ok | -0.007 | -0.010 | -1.5 |
| $20-50 target | 540 | +0.014 | +0.006 .. +0.025 | +3.6 | ok | +0.018 | +0.013 | +4.8 |
| $50-100 stop | 799 | **-0.053** | -0.066 .. -0.039 | -5.8 | **MISS** | -0.049 (12-09) | -0.052 | -4.6 |
| $50-100 market | 1,518 | -0.011 | -0.021 .. -0.000 | -1.4 | ok | -0.008 | -0.008 | -0.6 |
| $50-100 target | 572 | -0.002 | -0.014 .. +0.012 | -0.8 | ok | -0.009 | -0.010 | +2.1 |
| $100+ stop | 1,302 | **-0.051** | -0.063 .. -0.040 | -6.5 | **MISS** | -0.057 (12-02) | -0.050 | -3.5 |
| $100+ market | 2,498 | +0.001 | -0.014 .. +0.015 | -0.2 | ok | -0.005 | +0.001 | +0.9 |
| $100+ target | 972 | +0.014 | +0.005 .. +0.022 | +1.9 | ok | +0.010 | +0.012 | +3.7 |
| Longs | 6,304 | -0.009 | -0.016 .. -0.002 | -0.7 | ok | -0.007 | -0.013 | -0.0 |
| Shorts | 5,761 | -0.019 | -0.030 .. -0.007 | -3.5 | ok | -0.024 | -0.018 | -1.1 |

Information only (< 200 TEST trades, A4): $5-10 stop n 148, E -0.032R (-0.069 .. +0.015) = **UNRESOLVED** by the A5 label
(it is also the one cell that failed the parity gate, by 0.002R; without 12-18 it is -0.008R); $5-10 target n 79, +0.005R.
- MISS 4, UNRESOLVED 0 among the 15 primary cells. A5(b): no MISS carries the "1 day" tag (each stays beyond 0.03R without
  its most extreme session; that session's share of the cell's summed error is between -4% and +16%). A6(b): no MISS is
  "mix, not drift". A5(c): 17 cells at 90% give about 1-2 range exclusions by chance; four stop cells in a row, all one
  sign, with session t of -2.8 to -6.5, is not that.
- The session t for Longs (-0.7) is much weaker than its range suggests: 12-02 was strongly positive for longs. Read
  Longs as "about right", Shorts as the under-charged side (-0.019R).
- In bps of price a few cells change sign against R (e.g. $10-20 market) because bps weights wide-stop trades more; R is
  the prereg unit.

## Sensitivities (sensitivities.csv)
| run | n | E (R) | 90% range | session t |
|---|---|---|---|---|
| primary (A1 frozen bounds) | 12,065 | -0.0137 | -0.0187 .. -0.0083 | -4.4 |
| LR8-research, same trades | 12,065 | -0.0508 | -0.0560 .. -0.0455 | -16.6 |
| A6(a) re-weighted to FIT cell shares (cut) | 12,065 | -0.0146 | -0.0192 .. -0.0094 | -5.2 |
| own-window 1 / 99 clip (PREREG original) | 12,065 | -0.0143 | -0.0193 .. -0.0088 | -4.6 |
| no winsorising | 12,065 | -0.0153 | -0.0214 .. -0.0091 | -4.3 |
| without 12-24 (half day) | 11,773 | -0.0132 | -0.0183 .. -0.0076 | -4.1 |
| Testing accounts only (9 journals) | 7,748 | -0.0109 | -0.0169 .. -0.0047 | -3.1 |
| Graveyard alone (cut) | 4,317 | -0.0189 | -0.0271 .. -0.0107 | -3.8 |
| A9 bound: moved stops kept | 12,387 | -0.0003 | -0.0052 .. +0.0051 | -0.4 |
| [added] without the holdtr family | 10,114 | -0.0131 | -0.0197 .. -0.0061 | -3.3 |

- Every planned sensitivity gives the same class and direction (-0.011R to -0.015R).
- Clipped share at the frozen bounds: FIT 1.00% low / 1.00% high (by construction); TEST 0.41% low / 1.04% high; GAP
  0.10% / 0.39%. TEST has fewer very negative costs (lucky fills) than the fit and the same share of very bad ones.
  TEST's own bounds would be -0.307R / +0.612R.
- **A9 bound (triggered by the builder): read it as a one-direction bound, not an estimate.** Keeping the 322 moved stops
  lifts E to -0.0003R, but 98.8% of those rows sit on the lower clip bound: the journal keeps the original stop, so the
  "slip" is the trail's gain booked as negative cost. It says only that E cannot be above about zero; it does not soften
  the stop finding for ordinary stops.
- **[added] holdtr cut (no verdict):** the stop miss is not the trailing-stop family. Stop exits without holdtr: -0.045R
  (n 2,764, range -0.052 .. -0.038); holdtr stops alone -0.051R (n 550); all stops -0.046R. (In FIT the kept holdtr stops
  were already at -0.036R, n 509.)
- [added, descriptive only] where the stop miss sits: on stop-exit trades the entry part rose from 0.008R (FIT) to 0.038R
  (TEST) and the exit part from 0.113R to 0.134R. Both parts cost more; the secondary tracks own this cut.

## GAP window (information, 3 sessions, no range)
11-27 (half day) +0.006R, 11-30 -0.003R, 12-01 -0.017R; pooled -0.0055R on 2,028 trades (LR8-research -0.048R).

## Per-session E (sessions.csv)
18 of 21 TEST sessions negative; median -0.016R; worst -0.035R (12-24, half day), best +0.026R (12-02, the ARENA start).
First 11 sessions -0.0131R, last 10 -0.0146R: no trend. Weeks: 12-02..04 +0.001R, 12-07..11 -0.024R, 12-14..18 -0.017R,
12-21..24 -0.010R (holiday), 12-28..31 -0.013R (holiday). The holiday weeks are not the source.

## What this means, and the next step
- Usable as is for pooled numbers: a backtest with a typical exit mix is short by about 0.01-0.015R per trade, inside the
  0.03R band. That is the good news: the cells did not go stale with ARENA.
- Where it matters: studies whose trades mostly end at the stop. There the frozen cells are short by about 0.035-0.055R
  per stop-out (about 4 bps of price). A setup with 40% stop exits carries roughly 0.018R per trade of uncharged cost from
  this alone; target-heavy setups are, if anything, charged slightly too much.
- Next step inside this study: the one pre-registered refit (fit 12-02..12-16, score 12-17..12-31) is worth running; the
  stop cells are the ones to watch. Nothing is adopted here.

## Caveats
- **Parity gate:** the builder reports a strict-reading FAIL in one non-primary cell ($5-10 stop, 0.002R). PREREG says a
  failed gate stops the run as INFRA; this track was run on the coordinator's instruction. The failing cell is
  information-only here and cannot set the verdict, but the coordinator's decision should be recorded in the report.
- Paper fills, not real-money fills. 21 sessions; ranges somewhat too narrow.
- TEST exit mix (27% stop / 53% market / 20% target) is unlike the fit (36% / 28% / 36%) and unlike a typical backtest;
  the pooled number depends on the mix, the cell numbers do not.
- `verdict.json` is written in this subfolder (A11a asks for the verdict on file before any refit code runs).
- The without-12-24 range reuses the same 2,000 draws with 12-24 given zero weight (so draws have 21 picks over 20 dates).

## Configurations tried: 8
1. frozen LIVE-L, A1 bounds (primary, sets the verdict)
2. LR8-research on the same trades
3. (the one refit: not run by this track)
4. sensitivity: own-window 1 / 99 clip
5. sensitivity: no clip
6. sensitivity: without 12-24
7. sensitivity: Testing accounts only
8. A9 bound: moved stops kept
9. **[added]** stop exits / all trades without the holdtr trailing-stop family (no verdict)

Reporting cuts of the primary run, not configurations (A13): A6(a) FIT-cell-share re-weight, A6(b) FIT-width re-weight per
cell, A5(b) leave-one-session-out, Graveyard alone, by exit kind, per session / week, GAP, the entry / exit split on stops.
A6(c) (per-cell setup concentration) is left to the mix track. No setup record is cited, so no per-setup table applies.

## Files
`score.py` (run: `python score.py [PACK_DIR]`), `cells.csv`, `sessions.csv`, `sensitivities.csv`, `verdict.json`, `cells.png`.
