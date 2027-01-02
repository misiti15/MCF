Educational only — not financial advice

# GW10 targets — why did winners stop paying in the holiday week? (results)

BDI green-week wave, 2027-01-02. Pre-registration: `PREREG.md` (committed before any number below was computed).
Research only: nothing here changes config, setups, exits, seats or rules.

**Source.** Live, journal run 1, closed lots, Testing A–H pooled (every lot, "AH") plus Gen shown separately, ARENA
sessions 12-02..12-31, R after costs on the LR8 basis. Parity with REVIEW.md is exact: 6,670 AH lots, −266.1R since
ARENA, −208.7R in the holiday week. Price paths (excursions, "did the price ever reach the target") are rebuilt from
stored 1-minute SIP bars (bars-2026-12 packs; the 12-02 and 12-15 packs are partial, so those two days were re-pulled
from Alpaca with GET requests). Entry quotes come from `signals.info`, with 100% of lots joined. SPY's 2-year record is
Alpaca 1-minute bars with the locked block 2024-11-01..2025-02-28 excluded from the request.

**Rules in effect inside the window.** ARENA from 12-02, HALT-SCALE (12-03), ROT-B7 and GEN-FILL (12-21), ROT-B8,
GEN-WEEKLY-1227 and GY-MOVE-1228 (12-28/29), GEN-EXTRA-1228 (12-29), GEN-EXTRA-1229 (12-30). Only seat moves fall inside
the window. No execution, exit or target code changed: the only code commit on the trading branch from 12-18 to 12-31 is
ACCEL-LATESTART (12-24), an alert-only workflow. EXT-SL-1229 was an outside idea that was screened, passed 0 of 6
variants and was never admitted, so it cannot have changed anything live.

**Week labels.** W1 = 12-02..04, W2 = 12-07..11, W3 = 12-14..18, W4 = 12-21..24, W5 = 12-28..31 (the holiday week). The
pre-registered "prior" period is W3+W4. Note: REVIEW.md's "26% and 21%" target rates are W2 and W3. W4 was already 19.7%.

## 1. What changed (AH, `out/weekly.md`)

| | W1 | W2 | W3 | W4 | **W5** | prior W3+W4 |
|---|---|---|---|---|---|---|
| Target exits, % of all lots | 23.2 | 26.3 | 21.1 | 19.7 | **10.0** | 20.7 |
| Lots that have a target at all, % | 73.0 | 62.3 | 53.8 | 65.1 | 53.9 | 57.0 |
| **Target exits, % of lots that have a target** | 31.8 | 42.2 | 39.2 | 30.3 | **18.6** | 36.3 |
| Price reached the target before 15:55, ignoring the stop (target lots) | 36.4 | 46.6 | 44.3 | 32.0 | **19.1** | 40.3 |
| Lots whose best move in their favour while held stayed below +0.25R (rebuilt) | 39.7 | 31.0 | 28.9 | 32.2 | **39.9** | 29.8 |
| Median best move in the lot's favour, entry to close, in ATR | 0.129 | 0.175 | 0.182 | 0.137 | **0.103** | 0.168 |
| Median target distance, R / ATR | 0.81 / 0.22 | 0.85 / 0.23 | 0.76 / 0.21 | 0.88 / 0.23 | 0.89 / 0.24 | 0.81 / 0.22 |
| Median stop distance, ATR | 0.267 | 0.266 | 0.262 | 0.264 | 0.263 | 0.263 |
| Stop exits, gross R (median) | −1.032 | −1.037 | −1.041 | −1.038 | −1.035 | −1.041 |
| Entry slip against the decision quote, R (median / mean) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / +0.001 | 0 / 0 | 0 / 0 |
| Price traded through the target but the lot did not exit there, % | 1.19 | 0.85 | 1.30 | 1.54 | 0.73 | 1.38 |
| Flattened lots, R | +1.7 | +111.8 | +355.7 | +28.3 | −10.0 | +384.0 |
| Win % | 44.9 | 52.5 | 54.1 | 50.1 | 35.3 | 53.0 |
| Short % of lots | 69 | 65 | 51 | 47 | 79 | 50 |

- 46% of lots have no target (hold-style exits). "Targets on 10% of lots" therefore mixes two things. Among lots that
  have a target, the rate halved: 36.3% → 18.6%.
- The rebuilt "never reached +0.25R" share is 39.9%, against 40.6% from the journal. Journal MFE was empty on 0% of
  lots, so REVIEW's 41% figure is not a measurement artefact.
- By entry window, the collapse is in the 13:00–15:00 entries: target rate among target lots 8.2% (W3 39.5%, W4 21.0%),
  498 lots, −164.3R, and 50.6% never reached +0.25R. The 09:50–11:00 entries fell less (35.0% against about 45%), and
  11:00–13:00 entries were in line with W4.

## 2. (c) Mechanical — nothing broken found

None of the pre-registered checks (i)–(vii) fired:
- (i) Within the same setup (18 setups with targets and ≥ 5 lots in both periods), W5 target distance against prior
  is 0.978× in R (range 0.91–1.14) and 0.989× in ATR. Stop distance in ATR is 1.005× across 31 setups.
- (ii) Missed targets (price traded through, no exit) were 0.73%, the lowest of the five weeks.
- (iii) Stop slippage was normal (median −1.035R gross).
- (iv) Entry slip against the quote was zero.
- (v) Exit labels were the same set every week (flatten / stop / target / timestop / spy_exit).
- (vi) No exit, target or fill code changed (see above).
- (vii) No empty journal MFE.

**Conclusion: this is not an ops fault.** Targets were where they always are. Price simply did not get there.

## 3. (b) Mix of setups — a secondary part (`out/decomp.md`, Kitagawa shift-share, cells = setup)

| Outcome | Prior | W5 | Gap | Composition (setups in both periods) | Within-setup | New W5 setups | Setups gone |
|---|---|---|---|---|---|---|---|
| Target rate, all lots | 0.207 | 0.100 | −0.107 | −0.052 | −0.056 | −0.016 | +0.018 |
| Target rate, target lots | 0.363 | 0.186 | −0.177 | −0.053 | **−0.102** | −0.006 | −0.016 |
| Flattened R per lot | +0.137 | −0.010 | −0.147 | +0.026 | **−0.144** | −0.016 | −0.013 |
| R per lot | +0.017 | −0.205 | −0.222 | +0.006 | **−0.176** | −0.066 | +0.013 |

- Mix explains 47% of the all-lot target-rate gap and 42% of the target-lot gap. Both are below the pre-registered
  50% bar.
- For R per lot, mix explains about nothing (+0.006). The new seats (first traded 12-28 or later, all GEN) cost
  −0.066R per lot of the −0.222 gap: 105 lots, −65.3R, 0% targets on the 50 longs. This is already covered by WK-06 and
  WK-08, so it is cited here, not repeated.
- The same setups did worse. Of the 31 setups with ≥ 5 lots in both periods (819 of the 1,018 W5 lots), target rate
  fell from 0.189 to 0.100 lot-weighted (12 lower, 6 higher, 13 equal). R per lot fell from +0.121 to −0.180 (24 lower,
  7 higher).

## 4. (a) Market — mostly the tape after entry (direction plus size), not "a low-range holiday tape" as such

**Pre-registered SPY-range fit** (`out/decomp.md`, `out/spy2y.md`):
- Across the 17 sessions of W1–W4, the target rate among target lots rises with SPY's 09:50→15:55 range by +9.7 points
  per 1% of range (r 0.48, p 0.051; Spearman over all 21 sessions +0.59).
- W5's range explains only 15% of the target-rate gap (20% using the full-session range). Every W5 day sits below the
  fit: −6, −10, −11 and −26 points against a residual SD of 10.8.
- The pre-registered reach test does pass. "Price reached the target at all" fell 21.2 points against 17.7 for target
  exits (120%). The moves were missing: the stop did not come first on moves that would have paid.

**Matched look, ARENA sessions:**
- Sessions with SPY 09:50→15:55 range ≤ 0.89% (the W5 median): 7 sessions (12-02, 12-07, 12-08, 12-21, 12-22, 12-23,
  12-24). Target rate among target lots 25.0%, win 45.2%, −0.085R per lot, 1 of 7 green.
- The other 10 sessions: 43.9%, win 54.1%, +0.026R per lot, 4 of 10 green.
- W5: 19.6%, win 35.3%, −0.205R per lot, 0 of 4 green.
- 12-28 and 12-29 (ranges 0.51% / 0.55%) look like the earlier low-range days (target rate 23.6 / 20.4).
- 12-30 and 12-31 were not low-range (1.32% / 1.23%). 12-31 is the outlier: residual −26 points, −159.7R against the R
  fit. This is the afternoon reversal against an 85%-short book that REVIEW.md already documents (correlation −0.59 with
  SPY 13:00→close).

**POST-HOC, not pre-registered** (`out/posthoc.md`): re-weighting target lots by (SPY move after entry signed by the
lot's side) × (the stock's range after entry, quartile).
- The tape W5 lots faced explains 53% of the target-rate gap. Prior cell rates applied to W5's tape mix give 0.270,
  against 0.364 prior and 0.186 actual.
- Average SPY move after entry, signed by the lot's side: −0.072% in W5 against +0.111% prior.
- Median range after entry: 0.31 ATR against 0.37.
- Inside the same tape cells, W5 was still lower (0.303 against 0.364). The part of that left over is within-setup and
  unexplained.
- Caveat: range after entry also depends on entry time, and W5 had more afternoon entries.

**How often such tapes occur** (2-year record of full sessions, n = 496, locked block out):
- SPY 09:50→15:55 range ≤ 0.89% on 57.5% of sessions (56.2% in 2026). The 2-year median is 0.83%.
- The holiday week was a normal tape. December was the unusual month: the ARENA median of 1.16% is the 73rd percentile.
- Descriptive fit of AH session R on the same range (17 sessions, r 0.54, p 0.026): −53.4R + 41.7R per 1% of range,
  which breaks even near 1.28%. Sessions above 1.28% are 22% of the 2-year record (20% in 2026).
- Taken at face value, the current A–H book is green mainly on big-range days, about one session in five. This is a
  17-session fit and an extrapolation, not a forecast.

## 5. Verdict (pre-registered bars)
- **(c) mechanical: no.** No check fired. Nothing to fix in ops.
- **(b) mix: partial, below the 50% bar.** Mix is 42–47% of the target-rate gap and about 0% of the R-per-lot gap. The
  new all-long GEN seats cost −0.066R per lot, already in WK-06 and WK-08.
- **(a) market: yes, in the "tape after entry" sense.** The reach test passes (the moves were not there). The
  pre-registered SPY-range fit alone explains only 15–21% of the gap. Post-hoc, the direction and size of the tape after
  entry explain about half. The holiday week's SPY range was ordinary; what was unusual was December's high range, which
  carried W2 and W3.
- Configurations: 6 pre-registered (4 outcomes × 1 decomposition, 1 range fit, 1 alternative range measure) plus 1
  post-hoc re-weighting. No thresholds were tuned.

## 6. Proposals (proposals only)
1. **Report line.** No approval needed; it could ship after hours as housekeeping. Show the brief's and review's
   "targets hit" as a share of lots that have a target (46% have none), with SPY's 09:50→15:55 range beside it, so a
   quiet tape is not read as a broken exit. Label the comparison weeks exactly.
2. **Research readout.** Analysis only. Add AH session R against a 09:50 range forecast (the HAR range forecast already
   passed as a measurement tool) as a forward log, to test whether "the book needs range > ~1.3%" holds out of sample.
   Any use of it to switch books or setups on and off is **GUARDRAIL — owner must ask** (day-type on/off switch). Prior
   result: the Compass gate forward log, 25 of 40 sessions, 6,761 blocked lots at −0.183R, session t −2.35, no control
   yet (research/week_review_1231/REVIEW.md, Research).
3. **Green-week work.** Point it at setups that pay on typical-range tapes. Low-range ARENA sessions were 1 of 7 green
   at −0.085R per lot, and such tapes are more than half of all sessions. This is a research direction for the backlog,
   not a rule.

**Green-day impact.** Repairing targets would add none: nothing is broken. This study shows why 4 of 5 green is out of
reach for today's A–H book. On this fit it is green mainly on the roughly 20% of sessions with big intraday ranges.
