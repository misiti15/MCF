Educational only — not financial advice.

# GW6 — Why did the GEN 12-05 batch work? (BDI green-week push, 2027-01-02)

**Verdict: FAIL (no repeatable pick-time cause found).** The 12-05 batch's Live win is real money on the books, but
by the pre-registered bar (PREREG.md, committed 95cbe2ed6a before scoring) it is a 1–2 day, one-setup record,
and no number the generator knew at pick time separates good picks from bad ones. No pick-basis change is
supported. "No lift" is the honest result.

Source for every Live number: Live, accounts A–H (Gen account excluded, as in REVIEW.md), sessions
2026-12-02..2026-12-31, closed trades, LR8 cost basis (`with_cost_r`), journals on the mcf-data* branches as of
2027-01-01 21:2x UTC. Pick-time numbers: 2-year screen (generator run reports; train ≤ 2025-12, valid
2026-01..2026-10-07; not a tested edge). Rules in effect inside the window: ARENA (12-02), HALT-SCALE-1202 (12-03),
ROT-B8 / ACCEL-K12 / GY-MOVE-1228 (12-28), GEN-WEEKLY-1227 (12-28), GEN-EXTRA-1228 (12-29), GEN-EXTRA-1229 and
EXT-SL-1229 (12-30). The 12-05 batch started trading 12-07; October setups from 12-02.

## What differed at generation time

- **Generator and screen: identical.** Same grammar, same quick screen, same ranking and tier-1 rule, same
  train/valid split for every batch (code history of `mcf/research/generator`: only the long quota and the
  ACCEL-K12 speed-up with identical picks changed). The 12-05 fill ran 5 batches of 5 with `--min-long 2`;
  October ran 10 a night (no long quota 10-19..10-26, ≥ 5 long from 10-27); the 12-20+ seat fills ran with 5 of 5
  long. So the only pick-rule difference is the side quota.
- **Pick-time averages** (25 picks 12-05 / 90 October / 50 fills): short share 0.48 / 0.41 / 0.14;
  LAM+LUNCH share 0.40 / 0.22 / 0.22; screen train exp R 0.157 / 0.100 / 0.205; valid exp R 0.073 / 0.053 /
  0.087; all-sample t 0.96 / 0.79 / 0.94; trades/day 5.8 / 4.7 / 6.2; score 0.80 / 0.57 / 0.71; min ADV about
  the same (log10 7.9 / 7.8 / 7.9); deflated-screen DSR −6.1 / −6.5 / −6.2 (all fail deflation). The fills had
  screen numbers as good as 12-05 and lost — the screen average does not carry the result.
- **Tradability** (Live signals, outcome-time, descriptive): skipped share 66.5% (12-05) vs 63.8% (October);
  same skip mix (−2R stop, cost, spread, not shortable). Nothing here; the tradability mask is WK-06 (not redone).
- **Pick-time best-day share of the screen is not stored in the run reports** — a real gap (see P2).

## Q1 — Luck (pre-registered rule: "1–2 days" if w/o top 2 ≤ 0 OR day t < 1.5)

| group | lots | setups | R | avg R | w/o best day | w/o top 2 | best-day share | day t (per-lot means / daily totals) | R w/o top setup |
|---|---|---|---|---|---|---|---|---|---|
| 12-05 batch | 765 | 19 | +114.1 | +0.149 | +0.091 | +0.034 | 47% (12-15, +53.9) | 1.04 / 1.41 | +53.7 |
| October batches | 2,342 | 57 | −62.8 | −0.027 | −0.049 | −0.072 | n/a | −1.28 / −0.52 | −105.5 |
| 12-20+ fills | 179 | 18 | −30.3 | −0.169 | −0.368 | −0.443 | n/a | −0.71 / −0.67 | −50.8 |

→ day t < 1.5: **"1–2 lucky days" by the pre-registered rule.** Without GEN-261205-04 the batch is +53.7R, avg
+0.092, w/o top 2 days +0.009, day t 1.05. Of 12 setups with ≥ 5 active days, 6 are positive w/o best day.
Both the 12-05 batch and the October batches had their best day on 12-15 (+53.9 and +43.9): a tape day.

Per setup (Live A–H), top of the batch (full table out/res_1205_setups.csv):

| setup | acct | lots / days | R | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| GEN-261205-04 VolRatio LAM short | E | 179 / 6 | +60.4 | +0.338 | +0.316 | +0.156 | 42% | 2.20 |
| GEN-261205-20 ORBfailUp LAM long | E | 49 / 10 | +16.4 | +0.335 | +0.034 | −0.145 | 92% | 1.27 |
| GEN-261205-07 RSIslope OPEN long | C | 42 / 2 | +15.5 | +0.368 | −0.488 | n/a | 125% | n/a |
| GEN-261205-08 RSI5 LUNCH short | A | 35 / 5 | +9.4 | +0.267 | +0.043 | −0.130 | 94% | 0.42 |
| GEN-261205-23 RSI5 PM short | E | 36 / 7 | +7.7 | +0.214 | +0.088 | −0.018 | 74% | 0.15 |
| GEN-261205-16 VWAPxDn LATE long | E | 27 / 5 | +6.6 | +0.245 | +0.303 | +0.142 | 59% | 1.78 |

Only -04 has day t ≥ 2, on 6 days (below the 15-day / 30-trade reps: no verdict), and its mechanism test
QLAG-1230 already failed on the 2-year screen (10,964 trades, −0.002R; REVIEW.md). 7 of 19 setups are negative.

## Q2 — Same day, same side (tape vs pick)

12-05 minus October R per lot, paired by session and side: shorts +0.073 (18 days, t 0.70, w/o top 2 diff days
−0.008); longs +0.202 (13 days, t 1.56, w/o top 2 +0.067); all cells +0.127 (31, t 1.58). Side × window × day:
+0.116 (17 days, t 0.68). Re-pricing the 765 12-05 lots at October's same-day same-side rate gives −28.7R, so
the batch did beat its October siblings on the same tape by roughly +140R — but at t ≈ 1.6 that gap is not
separable from noise in 18 sessions. Side mix alone does not explain it (shorts' gap t 0.70).

## Q3 — Pick-time features vs Live (58 GEN picks with ≥ 10 lots; outcome = C3-BAR2 shrunk avg R)

14 features, pass bar |rho| ≥ 0.30 with p < 0.05/14 and same sign |rho| ≥ 0.15 inside October. **0 of 14 pass.**
Closest: screen trades/day rho +0.30 (p 0.020, fails Bonferroni; October alone +0.09). Side (short) +0.17,
LAM/LUNCH +0.17, screen train exp −0.03, valid exp −0.06, score +0.00, all-t +0.06. Extra descriptive columns
(not counted): DSR +0.02, PBO +0.16, DEFL +0.06 (n 56). Inside the 12-05 batch alone, screen exp R / t lean
positive (rho +0.31..+0.34, n 16) but the same numbers are flat in October (−0.04..+0.05): not repeatable.
Table: out/q3_features.csv, out/q3_table.csv. Workbench copies (-WBn, 334 October lots, −44.2R) are not picks and
are left out of Q3; October picks alone are −18.6R / 2,008.

## Extra (not pre-registered, descriptive): is it just "new batch" freshness?

No. First 18 sessions of each setup's own Live life (all accounts incl. Gen; October batches ran under the
pre-ARENA Gen-account rulebook, so rules differ): October −894.5R / 6,364 lots, −0.141 avg, day t −3.38 (every
one of the 9 October batches negative); 12-05 +0.149; 12-20+ fills −0.082. 12-05 is the only GEN batch that was
positive in its first 18 sessions.

## Configurations

18 pre-registered scored configurations (3 batch luck rows, 1 paired test, 14 features) + 5 descriptive
deflation columns + 1 descriptive freshness split + 1 side × window paired cut = 25 looks. Locked block never read.

## Proposals (owner decides; GEN without mechanism is guarded — rule 26)

- **P1 — No pick-basis change from 12-05.** The 12-05 settings were the October settings with a 2-of-5 long
  quota; nothing known at pick time repeats the result. Re-running "the 12-05 way" should be expected to look like
  the October / fill batches (≈ −0.03 to −0.17R per lot Live), not like 12-05. GUARDRAIL — owner must ask before
  any new GEN batch is justified by "12-05 worked".
- **P2 — Record what is missing (housekeeping, research-only, could ship after hours):** add the screen's
  best-day share, avg w/o top 2 days and day-clustered t per pick to the run report, so the next study can test
  whether the B3 / B25 "a few big days" pattern (research/explorer TOPICS B3, B25, B82) predicts Live for GEN
  picks. No change to ranking or picks. B82 (pick by the ordinary day) is the study that would change the pick
  basis; it stays the owner's call.
- **P3 — Judge GEN batches, not only setups, on day t and w/o-top-2 at 15 active days** (report column only). Under
  that lens 12-05 today reads "+0.034 w/o top 2, day t 1.0–1.4 — not yet a result".
- Side quota: the REVIEW's all-long fills (`--min-long 5` of 5) lost −0.175R on longs, but side is not a
  significant pick-time predictor here (rho +0.17, paired short gap t 0.70). Any quota change = owner, GEN guard.

**Green-day impact:** none shown. The 12-05 batch's +114R came mostly from 2 sessions (12-15, 12-30) and one
setup; nothing here would add a green day per week.
