Educational only — not financial advice

# A16 final skeptic: does the FAIL stand?

**Yes, the registered verdict is FAIL, and no fair cut overturns it. But it is a mild FAIL: the range built from seven versions is too wide for the bar, while each single shift on its own meets both bars.**
Live record 12-02..12-24, costs in; every version with a later stop is part offline. My own scoring code gives the same main counts as T3.

| Bar | Result | Needed | Met? |
|---|---|---|---|
| B1 knife days | 130 of 1,082 = 12.0% | 10% or less (108) | no; hangs on the mask (93 = 8.6% without unknown-spread signals) |
| B2 all setups | 52 of 67 = 77.6% | 90% | no |
| B2 setups with a knife day | 27 of 42 = 64.3% | 80% | no |
| B3 sign changes | 6 of 67 = 9.0% | 5% or less (3) | no |
| Setups / offline coverage | 67 / 75.5% | 20 / 50% | enough, so not "could not tell" |

## Attacks that try to save it (all [added])
| Reading | B2 | B2 knife setups | Sign changes |
|---|---|---|---|
| Without the impossible 12-10 day (below) | 53/67 = 79.1% | 28/42 = 66.7% | 5 = 7.5% |
| Drop any one session (17 runs) | 73.1-80.6% | 55.0-69.0% | 4-9 (6.0-13.4%) |
| Without both one-poll shifts | 56/67 = 83.6% | 22/33 = 66.7% | 5 = 7.5% |
| Only 0.10R shifts (much milder) | 64/67 = 95.5% | 14/17 = 82.4% | 1 = 1.5% |
| Only the one-poll shifts | 60/67 = 89.6% | 28/35 = 80.0% | 2 = 3.0% |
| Middle half of the range (25-75%) | 64/67 = 95.5% | 39/42 = 92.9% | 1 = 1.5% |
| Standard error never under 0.10R | 55/67 | 30/42 | same |

**The strongest objection.** With seven equal versions each has a 1-in-7 chance, so for a setup with one knife day "5-95%" is simply lowest to highest. The bar tests the worst of seven guesses.
Put ONE shift on every setup and every day at once, the worst common error:

| Shift on all days | Setups scored (rest have a day without an offline R) | Moved 0.25 SE or less | Sign changes |
|---|---|---|---|
| One poll earlier / later | 67 / 57 | 65 (97.0%) / 52 (91.2%) | 2 / 1 |
| 0.10R earlier / later | 67 / 65 | 66 (98.5%) / 63 (96.9%) | 1 / 0 |
| 0.25R earlier / later | 67 / 61 | 63 (94.0%) / 57 (93.4%) | 2 / 2 |
| 0.50R earlier / later (described) | 67 / 57 | 61 (91.0%) / 53 (93.0%) | 3 / 1 |

Each meets 90%, 80% and 5% on the setups scored. The later rows are open: if every unscored setup missed, "one poll later" would be 52 of 67.
So the finding is "we cannot say which way the doubt goes", not "a small shift rewrites the records". This was seen after the results and cannot raise the verdict.

## Attacks that try to make it worse (all [added])
- Only setups with a stop refusal (51): 37 pass B2 (72.5%), 6 change sign (11.8%). Setups that never lose hide little; 25 of 67 have no knife day.
- B1 against days that could matter: 124 of the 337 days that reached -2 (36.8%), 116 of the 177 days with a refusal (65.5%). The 12.0% is diluted.
- With 0.50R added: B2 45 of 67 (67.2%), 9 sign changes (13.4%).
- Every mix of versions, not draws: 18 setups move over 0.25 SE, and 6 can change the sign of avg R (4 in the draws).
- Independent draws do not flatter it: one version for all of a setup's days gives 54 of 67 and 6 (T3).
- Setups with 5-7 days: 22 of 29 pass, 4 change sign; 11 or more days: 13 of 17, 1. Few days raise sign changes, not the B2 miss.
- B1 leaving out one session: 11.5-12.5%. Its session-clustered standard error is 1.15 points, so 10% is inside two standard errors.

## In plain R
- Reach of the stop range on avg R per trade: median **0.01R** over 67 setups, **0.02R** over the 42 with a knife day; 90th percentile 0.05R and 0.08R.
- Over 0.02R: 22 setups. Over 0.05R: 6. Over 0.10R: 1 (NM-AR-AM, 0.58R, and that one is not real).
- Added to the day-to-day doubt, it widens the total error by 0.1% (median) and by more than 5% for 2 of 67 setups.
- Scale: leaving out one well-chosen day changes the sign of avg R for 38 of 67 setups; the stop's timing does so for 4. The two are not the same test, but too few days is the bigger problem.

## Errors to correct in the track files
1. **T2, T3, T5: NM-AR-AM-gapdown-capitulation-long, Testing A 12-10.** All 21 entries went in at one poll (10:50:19 ET) with nothing held and V = 0. The next poll (10:56:07) read -4.29R. No stop could have fired before them. It stays in the bars but must not be shown as a real doubt. T5 then has 1 crossing (NM-HL-T75-pm-long 12-18, part offline, unknown spreads), not 3.
2. **T3: "the earlier side alone (Live only) also misses both"** holds only with that day. Without it B2 is 61 of 67, knife setups 22 of 28 (one short of 80%), sign changes 3 of 67 (met) (verify_t3t5).
3. **T1:** "Closed losses cannot come back": 20 of 79 such days ended above -2 through other lots. "No later signal" should be "none that got as far as the stop" (9 of the 135 had some).
4. **"One poll earlier" is not a reading error.** At the poll whose entries it removes, V was a median -1.10R; within 0.25R of -2 on 2 of 21 days. It stands for another schedule.
5. T2 "56% unknown" is 57.0% of usable first refusals. T2 S5: 3 lists change from booking, not 4. T3 Generator row: 9 of 10 and 5 of 6. T5 parent mismatch: GEN-261022-05 is a cost-basis difference.
6. T4 "passes, only just" should read "could go either way" (resampled 0.20-0.29R around the 0.25R line).

## Limits
17 sessions, 5-17 days per setup, rough standard errors. Shifts treat Live's checks as fixed. Lot cap, burst count, account halt and open loss of added trades are not modelled. My readings were chosen after seeing the results.
Rule changes in the window: ARENA 12-02; HALT-SCALE-1202 from 12-03; lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.

Run: `python attack.py <data dir>` (10 s), then `python common.py`. Files: `results.json`, `setups_skeptic.csv`, `s1_days.csv`.
Configurations: main re-run + 50 [added] = 51 (17 are leave-one-session-out). None can change the verdict.
