Educational only — not financial advice.

# WK-10 B — burst-brake K6 priority, paired test: result

**Verdict: FAIL (3 of 4 bars not met). `mh-1128-brake-queue-k6-priority` is closed (parked).** Keeping the K6-ranked
lots instead of the first-come lots would have changed the result by +0.011R per lot, with a day-clustered t of 0.06.
BRAKE-BURST (30 entries / 10 minutes, PROT-23) is untouched.

Source: Live journals of all 10 accounts (state branches as of 12-31), sessions 2026-11-23..2026-12-30. TAKEN lots =
Live R on the LR8 basis; SKIPPED lots = the journal's what-if rows (engine costs) minus the 0.05R haircut (corrected
what-if, never a raw sum). Rule changes inside the window: BRAKE-BURST itself from 11-23; ARENA one-rulebook (1R =
0.125%, −2R per-setup stop in every account) from 12-02. PREREG.md committed first (9c1243c12). Configurations: 1.

| Bar | Result | Met? |
|---|---|---|
| 1. ≥ +0.03R per lot | **+0.0111R** (+32.7R over 2,934 lots; TAKEN −0.239R → K6 picks −0.228R) | no |
| 2. Day-clustered t ≥ 2 | **0.06** (20 sessions; 11 better, 9 worse) | no |
| 3. > 0 without the best session and without 11-25 | +0.0026R without 11-24 (+25.6R); +0.0107R without 11-25 | yes |
| 4. ≥ 60% of setups improved | **18 of 38 = 47%** (20 worse) | no |

- 59 of 59 events scored, 38 setups, 9 accounts; K6 changed 1,390 of the 2,934 lots (47%), so the test had room to
  show something. K6 score present on 99.4% of pool lots; K6 from Alpaca bars matches K6 from the history cache at
  rank correlation 0.999 on the shared sessions.
- Inside a brake pool K6 does not rank R: mean rank correlation of K6 with lot R −0.07. Skipped lots average −0.248R
  against −0.239R for the taken ones — the brake is not throwing away better lots, as the review found (same sign 85%).
- Per account: Graveyard +0.042, Testing D +0.123, Testing C +0.115, Gen +0.027, Testing B +0.024; Testing G −0.034,
  Testing A −0.050, Testing E −0.051, Testing F −0.047 R per lot. Per setup: score_out.txt (largest +29.7R
  GEN-261021-02, largest −21.6R GEN-261205-04).
- The Testing D 11-25 GEN-261027-10 case (+287R blocked in the raw what-if): the whole burst was good that day
  (skipped lots +1.32R each, taken +0.70R each). K6 picks +63.2R against +49.7R taken at the same 71 lots: +13.5R, one
  event. That was a "more lots on a good burst" effect (a cap-size question, already scored negative without its best
  day — PROT-23, rule 26), not a "which lots" effect.
- Sensitivity, labelled, not scored: with the 0.05R haircut off, +0.035R per lot, day-clustered t 0.68, 21 of 38
  setups improved (55%) — bars 2 and 4 still fail, so the verdict does not hang on the haircut.

Disclosed implementation notes: (1) a skip row carries the bar-evaluation time of its batch while a Live trade row
carries the later order time, so TAKEN lots are matched on the same clock through the setup's `submitted` signal rows
(joined by broker order id; 0 lots unmatched). The first draft used the trade time and found no TAKEN lots for 4
events; fixed before any K6 score was computed. (2) Brake skips carry no quote, so the what-if correction has no
spread term for them — only the haircut. (3) The prereg's "2-year lab replay of brake windows" from the backlog item
is not run: the Live paired test failed, so it is not needed.

As expected up front (KM-01 / KM-03: these features rank move size, not R). Nothing to measure next week; the item is
closed. Files: PREREG.md, pool.py, fetch.py, score.py, score_out.txt, results.json, events_scored.csv.
