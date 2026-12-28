Educational only — not financial advice

# KH-02 HOLDOUT — scored once, 2026-12-28 03:33 ET

**Verdict: FAIL.** "A headline adds nothing to an equal-size move" holds on the holdout as it did on development.

**In plain words.**
1. Only the primary test P0 was frozen (0 of 24 development cells passed), so the holdout had one test with a bar of day-clustered t >= 1.50.
2. On the holdout the headline stocks carried on +0.0017 ATR (about 0.6 bp) more than their matched no-news stocks over 60 minutes. Day-clustered t is +0.36: noise.
3. Per event the average is slightly negative (−0.0011 ATR) and it is negative without the best day and without the top 2 days.
4. Traded, it loses: the event's own carry is +0.9 bp before costs and −5.7 bp after LR8-strict costs; trade form T1 is −0.085R after costs. Matched no-news stocks lose the same (−0.089R).
5. Capture: a mid-session headline flags 0.23 of the day's 50 big movers before the bulk of the move, about half the rate expected by chance.

Source: bar study on **Live session bars** (`bars-*`), HOLDOUT 2026-10-06..12-23, 53 scored sessions; headlines from the Alpaca news API (fiscal.ai). Development (DEV) numbers beside them are a bar study on **2-year history bars**, 2026-05-14..09-30, 93 sessions. Neither is Live trades. Costed numbers use the builder's engine **"KH-02 bar-return event study with costs"**; nothing was re-simulated.

Rule-change context: 14 of the 53 holdout sessions (2026-12-03..12-23) fall under ARENA (one rulebook, 1R = 0.125% of equity, from session 2026-12-02). That changes live accounts only; it has no effect on a bar study. Also inside the window: DEV and HOLDOUT are different bar tiers (tier break at 2026-10-06).

## 1. Freeze check (done before any holdout file was opened)

| check | result |
|---|---|
| FROZEN.md present | yes |
| DEV grid re-read from `analyst_a/results.json` | 24 cells, `dev_pass` false on all; highest day t +1.41 (HARD, >= 0.20, 15 min) against the bar 2.52 |
| Finalists allowed by PREREG section 9 | none; "if no cell passes, the holdout is scored once on P0 only" |
| FROZEN.md configuration | P0 only, k = 1, bar t >= 1.50, follow direction, one-sided: matches PREREG sections 7, 9, 10 |
| Descriptive rows, T1, capture | same single pass, P0 only, no gate: matches PREREG section 9 |
| `code/analyst_a.py` hash | `40af44c0...989d7e`, equal to the hash in FROZEN.md |
| Fallback needed | no (FROZEN.md already equals the PREREG fallback) |

Deviations from PREREG, all procedural:
- PREREG stage 5 says the freeze and the holdout script are committed and pushed before the run. They were NOT committed: this role was told not to commit. In its place the script hash was taken before the run: `code/holdout.py` sha256 `5160bc77585e28973c790a414548ddf60e6fcfab1f21be9976c2729ba0b1fef5` (also stored in `holdout/results.json`).
- Condition 4 "same sign on DEV and HOLDOUT" is scored on the per-session mean excess, as FROZEN.md fixed before the run (DEV −0.0003).

Run log (skeptic item 11):
- The scorer logic was first run on the DEV files through a scratch copy and reproduced analyst A exactly (P0, D1-D17, T1, C1, C2 to the last digit).
- First launch on the holdout failed in the shell before Python started (output folder missing); no holdout file was read. Only file hashes had been taken.
- Second launch ran to the end. `holdout.py` refuses to run again while `holdout/results.json` exists.
- Input hashes (first 12) equal BUILD.md: events `e4ba01153673`, controls `ae696096bde6`, catalogue `309da66b6398`, pool `3a45e7b51664`.

## 2. P0, the one test

P0 = all headline classes, |X| >= 0.10 ATR, 60 minutes, event minus the mean of its matched controls, market-adjusted, ATR units, follow direction. Multiple-testing bar: k = 1, day-clustered t >= 1.50 (DEV bar was 2.52 for 24 cells).

| measure | HOLDOUT | DEV |
|---|---|---|
| events (n) / sessions / symbols | 1,032 / 53 / 584 | 1,842 / 93 / 727 |
| P0-size events without a control | 7.3% | 6.4% |
| controls per event (mean) | 3.84 | 3.98 |
| event carry (adjusted, ATR, mean of day means) | +0.0009 | +0.0048 |
| control carry | −0.0009 | +0.0051 |
| **difference = excess (mean of day means)** | **+0.0017 ATR (+0.58 bp)** | −0.0003 ATR (+0.44 bp) |
| **day-clustered t** | **+0.36** | −0.08 |
| excess, avg per event | −0.0011 | +0.0003 |
| avg w/o best day | −0.0030 | −0.0011 |
| avg w/o top 2 days | −0.0044 | −0.0023 |
| best-day share | n/a (summed excess is negative, −1.09 ATR); best day 2026-10-08 | 425% (total near zero) |
| sessions with positive excess | 51% | 54% |

Before and after costs (the event's own raw carry; cost stated per row):

| measure | HOLDOUT | DEV |
|---|---|---|
| raw carry before costs, bp (day mean / day t) | +0.9 / +0.38 | +1.6 / +1.01 |
| ... avg per event / w/o best day / w/o top 2 | −0.1 / −1.0 / −1.7 | +2.1 / +1.1 / +0.6 |
| matched controls' raw carry before costs, bp | +0.3 | n/a in the DEV file |
| cost LR8-strict, mean | 6.6 bp = 0.084R | 6.5 bp = 0.084R |
| cost LR8, mean | 3.1 bp = 0.040R | 3.1 bp = 0.040R |
| after LR8, bp (day mean / day t) | −2.2 / −0.92 | −1.5 |
| **after LR8-strict, bp (day mean / day t)** | **−5.7 / −2.37** | −4.9 / −3.04 |
| ... avg per event / w/o best day / w/o top 2 | −6.8 / −7.6 / −8.3 | −4.5 / −5.4 / −5.9 |
| best-day share after costs | n/a (total negative) | n/a |

Trade form T1 on P0 (1R = 0.25 × ATR14, stop 1R, 60-minute exit, LR8-strict 0.084R plus stop-fill cost):

| measure | HOLDOUT | DEV |
|---|---|---|
| events before costs, R (day mean / day t) | +0.006 / +0.26 | +0.014 / +0.82 |
| **events after costs, R (day mean / day t)** | **−0.085 / −3.51** | −0.079 / −4.60 |
| ... avg per trade / w/o best day / w/o top 2 | −0.095 / −0.104 / −0.112 | −0.076 / −0.086 / −0.090 |
| best-day share | n/a (total negative) | n/a |
| matched controls after costs, R (day mean / day t) | −0.089 / −4.46 | −0.080 / −6.18 |
| events minus controls after costs, R (day mean / day t) | +0.004 / +0.21 | +0.001 / +0.08 |
| stop rate, events / controls | 13.4% / 12.3% | 13.2% / 12.9% |
| n / sessions | 1,032 / 53 | 1,842 / 93 |

## 3. PREREG section 10 conditions

| # | condition | holdout value | met |
|---|---|---|---|
| 1 | excess > 0 with day t >= 1.50 | +0.0017, t +0.36 | NO |
| 2 | excess > 0 w/o best day and w/o top 2 days; best-day share < 50% | −0.0030; −0.0044; share n/a | NO |
| 3 | raw carry minus LR8-strict > 0 and T1 after costs > 0 (also w/o best day) | −5.7 bp (−7.6); −0.085R (−0.104) | NO |
| 4 | same sign as DEV; >= 100 events on >= 30 sessions | DEV −0.0003 vs holdout +0.0017: not the same sign; 1,032 events on 53 sessions | NO (size part yes) |
| 5 | D16 (5-minute delay) excess still > 0 | +0.0079 | yes |

- PASS needs 1-5: no.
- PROMISING needs 1, 2 and 4, or excess > 0 with t >= 1.5: no.
- INFRA: no (53 sessions >= 30; 7.3% unmatched <= 30%).
- **FAIL.** Condition 4's sign reading does not decide anything: conditions 1, 2 and 3 fail on their own.

Power: the realised sd of the per-session mean excess is 0.0351 (DEV 0.0373, placebo 0.040). The holdout could see about 0.012 ATR (roughly 3.8 bp, 0.048R) at 80% power. That is below one LR8-strict round trip (0.021 ATR), so the test was not underpowered: an excess big enough to pay costs would have shown.

## 4. Descriptive rows on the holdout (no gate; none can pass or fail anything)

Excess over matched controls in ATR units, 60 minutes unless said. "Raw / net" = the event's own carry in bp before and after LR8-strict (about 6.6 bp). T1 = R after costs (day mean). "n/a" best-day share = the total is not positive.

| row | n | sessions | excess (day mean) | avg | w/o best day | w/o top 2 | best-day share | day t | event / control carry | raw / net bp | T1 R | DEV excess (day t, n) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 EARN | 64 | 39 | −0.0225 | −0.0297 | −0.0388 | −0.0476 | n/a | −0.86 | −0.0195 / +0.0030 | −7.7 / −14.4 | −0.168 | +0.0141 (+0.86, 94) |
| D2 MNA | 35 | 24 | +0.0275 | +0.0232 | +0.0117 | +0.0050 | 51% | +0.96 | +0.0471 / +0.0196 | +14.1 / +8.2 | +0.129 | −0.0215 (−1.04, 78) |
| D3 OFFER | 12 | 10 | −0.1285 | −0.1245 | −0.1678 | −0.2322 | n/a | −1.26 | −0.0620 / +0.0666 | −24.5 / −29.9 | −0.322 | +0.0187 (+0.84, 30) |
| D4 FDA | 20 | 17 | −0.0064 | −0.0048 | −0.0534 | −0.0729 | n/a | −0.14 | −0.0512 / −0.0448 | −26.3 / −35.4 | −0.262 | −0.0090 (−0.28, 55) |
| D5 LEGAL | 9 | 7 | +0.0390 | +0.0260 | +0.0038 | −0.0149 | 87% | +0.89 | +0.0402 / +0.0012 | +13.7 / +8.0 | −0.088 | +0.0440 (+1.56, 45) |
| D6 ANALYST | 373 | 53 | +0.0047 | +0.0095 | +0.0063 | +0.0031 | 35% | +0.58 | +0.0010 / −0.0037 | +2.5 / −4.3 | −0.071 | −0.0078 (−0.73, 456) |
| D7 DEAL | 156 | 44 | −0.0214 | −0.0408 | −0.0439 | −0.0470 | n/a | −1.89 | −0.0136 / +0.0077 | −6.1 / −12.8 | −0.166 | +0.0018 (+0.16, 316) |
| D8 OTHER | 363 | 53 | +0.0075 | +0.0115 | +0.0081 | +0.0058 | 31% | +0.87 | +0.0068 / −0.0007 | +4.2 / −2.7 | −0.058 | −0.0008 (−0.12, 768) |
| D9 5 minutes | 1,032 | 53 | −0.0007 | −0.0023 | −0.0028 | −0.0032 | n/a | −0.43 | −0.0001 / +0.0006 | +0.0 / −6.6 | −0.081 | −0.0006 (−0.40, 1,842) |
| D10 long events | 516 | 52 | −0.0051 | −0.0048 | −0.0072 | −0.0096 | n/a | −0.51 | −0.0048 / +0.0004 | −4.3 / −10.9 | −0.154 | −0.0046 (−0.75, 882) |
| D11 short events | 516 | 53 | +0.0037 | +0.0027 | +0.0007 | −0.0009 | 74% | +0.61 | +0.0006 / −0.0031 | +3.2 / −3.3 | −0.063 | +0.0036 (+0.59, 960) |
| D12 short, ETB names | 510 | 53 | +0.0041 | +0.0033 | +0.0012 | −0.0003 | 63% | +0.67 | +0.0002 / −0.0039 | +3.1 / −3.4 | −0.064 | +0.0035 (+0.57, 956) |
| D13 headline only, \|X\| < 0.10 | 1,951 | 53 | +0.0036 | +0.0024 | +0.0013 | +0.0005 | 47% | +1.04 | +0.0033 / −0.0003 | +0.7 / −6.5 | −0.077 | −0.0006 (−0.19, 2,997) |
| D14 volume-matched control | 804 | 53 | −0.0008 | −0.0035 | −0.0065 | −0.0082 | n/a | −0.12 | −0.0023 / −0.0015 | +0.3 / −6.5 | −0.096 | −0.0011 (−0.24, 1,479) |
| D15 earnings days | 13 | 8 | −0.0434 | −0.2023 | −0.2639 | −0.3149 | n/a | −0.41 | −0.0362 / +0.0071 | −40.6 / −46.3 | −0.492 | +0.1396 (+0.96, 7) |
| D16 5-minute delay | 1,104 | 53 | +0.0079 | +0.0058 | +0.0044 | +0.0033 | 26% | +1.76 | +0.0009 / −0.0069 | −0.1 / −6.8 | −0.097 | +0.0005 (+0.11, 1,939) |
| D17a fresh >= 50% | 276 | 50 | −0.0048 | −0.0028 | −0.0070 | −0.0109 | n/a | −0.33 | −0.0073 / −0.0025 | −5.1 / −11.2 | −0.120 | −0.0027 (−0.29, 473) |
| D17b fresh < 50% | 756 | 53 | +0.0011 | −0.0004 | −0.0032 | −0.0047 | n/a | +0.16 | +0.0024 / +0.0013 | +2.4 / −4.4 | −0.090 | −0.0003 (−0.07, 1,369) |

Reading (descriptive only):
- No class repeats its DEV sign with any strength. EARN, MNA, OFFER, ANALYST, DEAL and OTHER all flip sign between DEV and HOLDOUT. LEGAL stays positive but on 9 events in 7 sessions (87% from one day).
- The DEV "post-hoc lead" that ANALYST moves fade is not supported at 60 minutes (+0.0047, t +0.58). Its 15 / 30-minute form was not frozen and was not scored.
- Short events are positive in both blocks at the same size (+0.0036 DEV, +0.0037 HOLDOUT; t +0.6 each), about 1 bp before a 6.6 bp cost; negative without the top 2 days on the holdout.
- D16 is the highest row (t +1.76). It is 1 of 18 descriptive rows, DEV was +0.0005 (t +0.11), and it comes from the controls falling (−0.0069), not from the events carrying (+0.0009). The event's own carry is −0.1 bp before costs and −6.8 bp after. Not a lead.
- Only MNA has a positive T1 after costs (+0.129R on 35 events in 24 sessions, DEV excess negative). Too few to read.

Other facts on the holdout P0 set (no new configuration):
- Stale stamps again: the median share of X made before the stamp minute is 91%; in 96% of events more than half of X came before the stamp (DEV 94% / 96%).
- Batches: 61% of P0 events are in the 14:00 batch and 23% in the 11:00 batch (DEV: 60% of P0 events in the 14:00 batch).
- Matching: |X| 0.178 events vs 0.174 controls; ATR% 3.60% vs 3.66%; mean dollar volume $567M vs $440M (events are bigger names, same tercile, as on DEV).
- No symbol concentration: top symbol +1.27 against a sum of absolute symbol totals of 93.9.

## 5. Move Hunt capture on the holdout (PREREG section 8 definitions, descriptive)

C1 recall, 53 sessions, 50 catalogue movers per session:

| measure | HOLDOUT | DEV |
|---|---|---|
| flagged by a headline before the bulk of the move, per session | 0.23 of 50 (0.45%) | 0.34 of 50 (0.69%) |
| base rate over all ranked symbol-sides | 0.94% | 0.89% |
| lift / day t of the difference | 0.48 / −4.13 | 0.78 / −1.65 |
| sessions with any flag | 12 of 53 | 26 of 93 |
| direction-matched, \|X\| >= 0.10, per session | 0.06 of 50 (0.11% vs 0.15% base, t −0.62; 3 sessions) | 0.13 of 50 (0.26% vs 0.16%, t +1.41) |
| any mid-session first headline that day | 2.5 of 50 (5.0% vs 4.9% for any name, t +0.27) | 2.4 of 50 (4.8% vs 4.5%) |

- A big mover is no more likely than any other name to have a mid-session headline, and less likely than chance to have one before its move. The DEV direction-matched lift (1.66) did not repeat (0.74).
- Timing is the reason again: the median catalogue move is decided at 10:05 and 73% before 11:00, while the headlines sit in the 14:00 and 11:00 batches.

C2 precision (events on catalogue-universe names):

| measure | headline only, \|X\| < 0.10 | \|X\| >= 0.10 |
|---|---|---|
| n / sessions | 2,139 / 53 | 1,065 / 53 |
| events that became a top-25-size move (label 1) | 3 | 6 |
| precision (mean of day rates) | 0.14% (DEV 0.36%) | 0.53% (DEV 0.38%) |
| base rate, no-news names at the same minute | 0.15% (DEV 0.17%) | 0.19% (DEV 0.20%) |
| ... same, names that also moved >= 0.10 | 0.26% | 0.28% |
| matched controls | 0.05% (DEV 0.06%) | 0.49% (DEV 0.14%) |
| lift vs base (ratio of means) / day t of the difference | 0.91 / −0.18 | 2.76 / +1.33 |
| difference vs matched controls / day t | +0.09 pt / +0.98 | +0.04 pt / +0.12 |
| T1 before costs, R (day mean / day t) | +0.004 / +0.38 | +0.002 / +0.07 |
| T1 after costs, R (day mean / day t) | −0.079 / −6.55 (DEV −0.071 / −5.02) | −0.090 / −3.32 (DEV −0.089 / −5.15) |
| ... avg per trade / w/o best day / w/o top 2 | −0.078 / −0.084 / −0.088 | −0.098 / −0.109 / −0.117 |
| best-day share | n/a (total negative) | n/a (total negative) |
| cost used (LR8-strict, mean) | 7.0 bp = 0.077R | 6.5 bp = 0.084R |

- Precision rests on 3 and 6 events. The headline-only lift seen on DEV (2.1) is gone (0.91). For moved events the lift vs the plain base is 2.8 but the matched controls score the same (0.53% vs 0.49%): the prior move, not the headline, carries it.
- Traded, both sets lose about 0.08-0.09R after costs in both blocks.

## 6. What is salvageable

- Nothing passes and nothing is close: the P0 excess is under 1 bp in both blocks against a 6.6 bp round trip.
- The one repeat across blocks is the short side (+0.004 ATR, t +0.6 in each), far too small to trade.
- The useful finding is about the feed: stamps are 30-minute batches and over 90% of the move is made before the stamp, so this news source cannot flag moves in advance. A test of the mechanism needs a feed with real-time stamps, which would be a new pre-registration.

## 7. Configurations

- Holdout tests: 1 (P0). Gated cells scored on the holdout: 1 of 24.
- Reported in the same pass without a gate: D1-D17 (17 rows, D17 as two halves), T1, capture C1 and C2. No new configuration, no re-windowing, no cut that was not in PREREG / FROZEN.
- Run total stays as counted by the analysts (analyst A: 44 pre-registered + 10 exploratory); the holdout adds none.

## 8. Files

- `code/holdout.py` (sha256 `5160bc77585e28973c790a414548ddf60e6fcfab1f21be9976c2729ba0b1fef5`)
- `holdout/results.json` (every number above, with the DEV reference rows), `holdout/run.log`
- Not committed (this role does not commit).
