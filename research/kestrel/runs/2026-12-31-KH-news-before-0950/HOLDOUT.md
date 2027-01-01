Educational only — not financial advice

# KH-10 News before 09:50 as a "who is in play" tag — HOLDOUT (scored once)

Run 2026-12-31-20 KH, lane H, area KH-10. **Every number: bar study on Live session bars with live-ingested
news stamps.** HOLDOUT = 24 sessions 2026-11-16..2026-12-23, 28,436 name-sessions, 1,113 movers (`y`, KH-04's
label), 6,906 headline name-sessions. DEV = 16 sessions 2026-10-20..2026-11-10 (lane A DEV values are
leave-one-session-out). Not Live trades, not a 2-year backtest, not a Session replay. No trade, no R, no cost
line. Direction is not asked. RESEARCH ONLY.

One run: `code/freeze_holdout.py holdout` at 2027-01-01 02:56 UTC (2026-12-31 21:56 ET) on git head `56ba5ecf`
(freeze commit `5ffeac72`, pushed first). No crash, no re-run, no re-windowing, no second look. Frozen weights
`frozen/coefs.json` (`1161aa7c08461f1d`), scorer `code/holdout.py` (`07047d5228efa985`). Files: `holdout/`.

**Verdicts (PREREG section 8; lanes never averaged; lane A is the headline).**

| lane | verdict |
|---|---|
| **A (WHO)** | **FAIL — no lift over the price facts** (A1 = −0.74 points, t −0.95; only effects above the printed MDE, about +2.6 points, are ruled out) |
| **B (MATCHED)** | **FAIL** (B1 = +0.73 points, net of placebo +0.25, ratio 1.17, t 2.02 / 1.77: under the size floor, the ratio floor and the t bar) |
| **C (KIND)** | **FAIL** (C1 = +0.24 points, net of placebo −0.24, t 0.73 / 0.63) |

**In plain words.**
1. Adding "the company had a headline since yesterday's close" to the nine price facts put FEWER movers in the
   50-name list, not more: 239 against 247 of 1,113 in 24 sessions.
2. Among names with the same gap, opening range and early volume, headline names were movers a little more
   often (5.10% against 4.37%). Half of that gap is what the matcher produces by itself, and it misses every
   bar.
3. Without results headlines nothing is left. Results headlines still mark movers strongly, but there were only
   154 of them in 24 sessions and 50 of their 52 movers were already in the price list.
4. On DEV (results season) the matched lift looked large (+3.03). It did not carry to the off-season block.

## 1. Failures first

1. **A1 fails on sign.** recall@50: S1 21.63% against s9 22.37% = **−0.74 points** (DEV +0.45). W/o best day
   −1.06, w/o top 2 −1.38, day t −0.95, carry t −1.05, 7 sessions up / 12 down / 5 flat, best day 2026-11-23
   (+6.52). Best-day share not defined (total below zero). The headline weight fitted in results season moved
   15.0 names a session (DEV 10.6): 29 movers came in, 37 went out, net **−8 movers in 24 sessions**.
2. **A2 fails on sign.** −1.11 points (21.27% against 22.37%), day t −1.41, carry t −1.45, 5 sessions up.
   Re-order form does not hold.
3. **Every lane A guard fails too.** DA1 (both arms refitted) −1.01; DA2 (tree baseline) −0.27; `hl_strict`
   −1.27; `hl_pm` −1.55 (day t −2.27); `hl_fresh` −0.82 (day t −2.34, carry t −3.43); `hl_res` −0.35 (DEV +2.10,
   the best DEV row: it did not carry). Of the 8 DA5 forms only `hl_open` is above zero (+0.09, one session).
4. **DA11 is the worst row:** all headline names first, keep 50: **−5.39 points** (day t −3.95, carry t −2.91).
   Ranking by the tag destroys the list.
5. **B1 misses all three parts of Y1.** +0.73 points (5.10% against 4.37%), ratio **1.17** (floor 1.20), day t
   **2.02**, carry t **1.77** (bar 2.40); net of PB1 **+0.25** (floor +1.0), and the net series is −0.15 without
   its top 2 days with 80% of its total on one day (Y2 fails on the net reading). DEV was +3.03 / net +2.46.
6. **The matcher's own placebo is two thirds of B1.** PB1 +0.48 (day t 1.16, carry t 1.44), DEV +0.57. The
   controls are less liquid than the units (`ladv` percentile 0.47 against 0.59) and less often common stock
   (73% against 95%): the same imbalance analyst B found on DEV.
7. **B1 lives only in names that are already busy.** Top `or20` quintile +3.29, top gap tercile +2.57, top
   `rvol20` tercile +2.44; units inside s9's top 50 +13.26; units **outside the top 50: −0.18** (3.44% against
   3.62%). That is why it adds no recall.
8. **The lift is in ATR units only.** DB6 on `y_pct`: −0.59 (day t −1.84, carry t −2.37). DEV −0.30.
9. **C1 fails.** Non-results headline names 4.44% against 4.20% = +0.24 points (ratio 1.06), day t 0.73, carry t
   0.63; net of PB1 **−0.24**. DEV +0.59 / net +0.02. ANALYST-kind first items −0.60, MNA −1.09, DEAL +0.03.
10. **Season shift, as PREREG warned.** Results headlines: 13.6% of flagged names on DEV, **2.2% on the
    HOLDOUT** (154 of 6,906; 0 to 14 a session). Flagged movers with a results headline: 55% on DEV, 15% on the
    HOLDOUT. The weight c / b = 0.47 was fitted where the tag mostly meant "results today".
11. **Power.** The realised sd of A1 is 3.84 points: MDE 2.56 (t 2.40) / 2.02 (t 1.71). This run cannot tell a
    true +1.0 from zero; it does say the point estimate is below zero in every lane A difference row but three (`hl_open` +0.09, DA7
    common-stock movers +0.06, DA9 next-session carry +0.18; none with a t above 1.1).
12. **U6 not done** (no stored 09:51 quote sample). 68 of 69 registered configurations scored on the HOLDOUT.
13. **Not fresh, not virgin.** DA10, DB3 and DB8 repeat rows KH-04 / KH-06 already printed on these sessions.
    DB8 reproduces KH-06: +11.51 points (42.1% against 30.6%) on 41 sessions; KH-06 printed +11.1 on 44.

## 2. Gated cells

| cell | DEV | HOLDOUT | n | sessions | levels | w/o best day | w/o top 2 | best-day share | day t | carry t | bar | result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1** added recall@50 | +0.45 (t 0.59) | **−0.74** | 28,436 (1,113 movers) | 24 | 21.63% vs 22.37% | −1.06 | −1.38 | n/a (total <= 0) | −0.95 | −1.05 | >= +1.0; t >= 2.40 | **fail** |
| A2 re-order | −0.29 (t −0.34) | **−1.11** | 28,436 | 24 | 21.27% vs 22.37% | −1.51 | −1.79 | n/a (total <= 0) | −1.41 | −1.45 | >= +1.0; t >= 2.40 | **fail** |
| **B1** matched precision | +3.03 (t 5.93) | **+0.73** | 6,906 units, 0 without a control | 24 | 5.10% vs 4.37%, ratio 1.17 | +0.59 | +0.47 | 23% (2026-11-24) | 2.02 | 1.77 | net >= +1.0; ratio >= 1.20; t >= 2.40 | **fail** |
| B1 net of PB1 | +2.46 (t 3.19) | **+0.25** | 6,906 | 24 | — | +0.05 | −0.15 | 80% (2026-11-23) | 0.44 | 0.40 | >= +1.0 | **fail** |
| **C1** non-results headlines | +0.59 (t 2.01) | **+0.24** | 6,752 units, 0 without a control | 24 | 4.44% vs 4.20%, ratio 1.06 | +0.15 | +0.07 | 38% (2026-11-18) | 0.73 | 0.63 | net >= +0.5; t >= 2.40 | **fail** |
| C1 net of PB1 | +0.02 (t 0.02) | **−0.24** | 6,752 | 24 | — | −0.45 | −0.69 | n/a (total <= 0) | −0.41 | −0.41 | >= +0.5 | **fail** |

Side check, `y1530` (not a configuration, cannot change a verdict): A1 −0.74, A2 −1.10, B1 +0.76 (t 2.07 /
1.84), C1 +0.27 (t 0.80 / 0.70). Same reading.

## 3. Placebos

| placebo | DEV | HOLDOUT | n | sessions | w/o best day | w/o top 2 | best-day share | day t | carry t | reading |
|---|---|---|---|---|---|---|---|---|---|---|
| PB1 control against control (`hl_any` units) | +0.57 (t 0.79) | **+0.48** (4.76% vs 4.29%) | 6,905 | 24 | +0.26 | +0.11 | 47% (2026-12-04) | 1.16 | 1.44 | the matcher alone gives two thirds of B1 |
| PB2 headline 5 good sessions earlier | −0.11 (t −0.24) | **−0.49** (3.82% vs 4.31%) | 7,243 | 24 | −0.58 | −0.66 | n/a (total <= 0) | −2.08 | −2.48 | not a newsy-name trait: Y4 holds |
| DA8 shifted flag in the A1 form | −0.42 (t −1.48) | **−0.10** | 28,436 | 24 | −0.20 | −0.31 | n/a (total <= 0) | −0.43 | −0.57 | W5 moot (A1 below zero) |

## 4. Rules, line by line

**Lane A.** W1 no (−0.74; t −1.05). W2 no. W3 yes (DEV c = 0.497 > 0; DEV A1 +0.45 > 0). W4 no (DA1 −1.01, DA2
−0.27). W5 not met (A1 is not above zero; DA8 −0.10). W6 no (`hl_strict` −1.27). |A1| < 1.0 with t under 1.71
-> **"FAIL — no lift over the price facts (effects above the printed MDE are ruled out)"**. A2: does not hold.

**Lane B.** Y1 no (net +0.25 < 1.0; ratio 1.17 < 1.20; t 1.77 < 2.40). Y2: holds on B1's own series (+0.59 /
+0.47 / 23%), fails on the net series (−0.15 w/o top 2; 80%). Y3 yes. Y4 yes (PB2 −0.49). Y5 yes (DB5 +0.40,
t 1.42). -> **FAIL.** The verdict does not depend on which Y2 reading is used: Y1 fails either way.

**Lane C.** Z1 no (net −0.24; t 0.63). Z2: holds on C1's own series, fails on the net series. Z3 yes. Lane B is
not PROMISING, so the wording is plain **FAIL** (not "the headline tag is the earnings tag").

**M1 (a reason to trade) is falsified on these 24 sessions; M0 (the tape has already voted) stands.** M2 (a
newsy-name trait) is not the reading: both shifted-day placebos are at or below zero.

## 5. Descriptive rows worth a line (leads at most; never results)

Rows with |day t| AND |carry t| >= 3.2 on the HOLDOUT:
- **DC3 results headline** (B1 form): +20.71 points (32.5% against 11.8%), n 154, 23 sessions, w/o best +18.93,
  w/o top 2 +17.24, best-day share 13%, day t 4.35, carry t 5.35. DEV +19.32. But 50 of the 52 results-headline
  movers already sit in s9's top 50 (U3), and `hl_res` in the A1 form adds −0.35 points. This is KH-06's
  earnings result again (+7.80 against controls, +0.00 recall) and KH-29's question, not a news tag.
- **DB4 units inside s9's top 50:** +13.26 (28.4% against 15.2%), n 470, w/o best +11.68, w/o top 2 +10.40,
  share 16%, day t 4.48, carry t 4.46. DEV +20.86. Analyst B's warning stands: these controls are less extreme
  (not a clean match). It says a headline name INSIDE the list is hit more often (27.9% against 15.9% unmatched,
  U3): an ordering fact inside the list, which A2 (the registered re-order) did not turn into recall.
- **DB1 top gap tercile:** +2.57 (7.73% against 5.16%), n 2,416, w/o top 2 +1.88, share 22%, day t 3.28, carry
  t 4.84. DEV +6.46.
- DB3 (unmatched, +1.60) and DB8 (+11.51): not fresh.
- U5: swapped-in names sit in price buckets with a slightly wider table half-spread (+0.46 bp a session; pooled 6.41 against
  5.93 bp; day t 4.10): small, and the table understates 09:51.
- DA11 (−5.39, day t −3.95, carry t −2.91) is one t short of the rule; it is the clearest "do not rank by the
  tag" row.

Anatomy and use (U rows):
- **U1 width:** 164-373 headline names a session (median 291), 24.3% of E(s) (DEV 29.5%); no session under 100.
- **U2:** 358 of 1,113 movers carry a headline (32%); 52 of them a results headline (15% pooled; DEV 55%).
  Mover rate: results 33.8%, other headlines 4.53%, no headline 3.51%, base 3.91%.
- **U3:** 63% of `hl_other` movers (193 of 306) sit beyond s9 rank 100, where the tag's hit rate is 3.22%
  against 2.86% without a headline: too thin an edge to lift a 50-name list.
- **U4:** 15.0 swaps a session; swapped-in hit rate 8.1% against 10.3% for swapped-out names (per-session
  difference −1.68 points, day t −0.65); 2.5% of swapped-in names carry a results headline (DEV 35%).
- **U5:** swapped-in names are larger and dearer (median price $113 against $76, ADV $284M against $163M,
  96% common against 83%), not cheaper or wider. The tag behaves as a size / coverage proxy.
- **By time (DC1):** overnight +0.93 (t 2.41 / 3.22), pre-market +0.84 (t 1.72), first 20 minutes +0.69 (t
  0.99). **By count (DC2):** 1 item +0.55, 2 items +1.79 (t 2.91 / 2.98), 3+ items +0.08. **Fresh (DC4):**
  +1.31 (t 1.36) against not fresh +0.65 (t 1.64). **Kinds (DC5):** EARN +5.43 (t 2.88 / 2.55, n 507), OTHER
  +0.88, DEAL +0.03, ANALYST −0.60, MNA −1.09; OFFER, FDA, LEGAL thin (under 200 units).

## 6. Configurations

- HOLDOUT: **68 registered configurations scored once** (lane A 23, lane B 22, lane C 23); U6 not done; 0
  post-hoc rows on the HOLDOUT. Not configurations: 4 `y1530` side-check rows, 2 same-session sub-rows (A1 on
  DA8's sessions, B1 on PB2's sessions), 2 net-of-placebo derived rows.
- DEV: 68 registered + 13 post-hoc (exploratory; A 1, B 7, C 5).
- **Total tried in this run: 81 distinct configurations** (68 registered, each read on DEV and on the HOLDOUT,
  + 13 post-hoc on DEV); 4 gated. No finalist selection: all 4 gated cells were scored.
- Rule / config context: no trade number appears, so no sizing, stop or filter change inside 2026-10-20..
  2026-12-23 touches these rows (ARENA rulebook from session 2026-12-02 is a live-trading change only).
- Alpaca requests by this stage: 0 (run total 1,656, news only). MarcoFlow: 0. Locked block and sessions after
  2026-12-23 not read.

## 7. Full tables (written by `code/holdout.py`; DEV = analysts' value, lane A leave-one-session-out)

Columns: n = name-sessions (lane A) or matched units (lanes B, C); level / base = recall of the two arms, or
unit rate / control rate, in %; "+ days" = sessions above zero. U1-U3 are levels (their t is not a test).

### Lane A — added recall (points of recall@K)

| cell | what | DEV | DEV day t | n | ses | level | base | ratio | HOLDOUT | w/o best | w/o top 2 | best-day share | best day | day t | carry t | + days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | recall@50(S1) - recall@50(s9), frozen DEV weight | +0.45 | +0.59 | 28,436 | 24 | 21.63 | 22.37 | 0.97 | **-0.74** | -1.06 | -1.38 | n/a (total <= 0) | 2026-11-23 | -0.95 | -1.05 | 7/24 |
| A2 | re-order: top 100 by s9, headline names first, keep 50 | -0.29 | -0.34 | 28,436 | 24 | 21.27 | 22.37 | 0.95 | **-1.11** | -1.51 | -1.79 | n/a (total <= 0) | 2026-11-19 | -1.41 | -1.45 | 5/24 |
| DA1 | both arms refitted on DEV: nine facts + hl_any vs nine facts, @50 | +0.55 | +0.50 | 28,436 | 24 | 21.25 | 22.26 | 0.95 | **-1.01** | -1.36 | -1.71 | n/a (total <= 0) | 2026-12-16 | -1.26 | -1.38 | 4/24 |
| DA2 | tree baseline: t9 + hl_any vs t9, @50 | +0.19 | +0.37 | 28,436 | 24 | 22.97 | 23.25 | 0.99 | **-0.27** | -0.38 | -0.50 | n/a (total <= 0) | 2026-12-04 | -0.84 | -1.18 | 5/24 |
| DA3 | S1 + hl_any x s9 vs s9, @50 | -0.43 | -0.48 | 28,436 | 24 | 20.52 | 22.37 | 0.92 | **-1.85** | -2.40 | -2.93 | n/a (total <= 0) | 2026-11-23 | -1.53 | -1.28 | 6/24 |
| DA4-A1@25 | A1 form at recall@25 | +0.63 | +0.80 | 28,436 | 24 | 14.95 | 15.41 | 0.97 | **-0.46** | -0.76 | -0.91 | n/a (total <= 0) | 2026-12-07 | -0.73 | -0.59 | 9/24 |
| DA4-A2@25 | A2 form: top 50 by s9, keep 25 | +0.36 | +0.39 | 28,436 | 24 | 15.14 | 15.41 | 0.98 | **-0.27** | -0.47 | -0.68 | n/a (total <= 0) | 2026-12-07 | -0.47 | -0.46 | 8/24 |
| DA4-A1@100 | A1 form at recall@100 | +0.91 | +0.81 | 28,436 | 24 | 30.71 | 31.39 | 0.98 | **-0.68** | -1.09 | -1.34 | n/a (total <= 0) | 2026-11-23 | -0.80 | -0.85 | 8/24 |
| DA4-A2@100 | A2 form: top 200 by s9, keep 100 | -0.44 | -0.32 | 28,436 | 24 | 30.00 | 31.39 | 0.96 | **-1.39** | -1.82 | -2.11 | n/a (total <= 0) | 2026-11-23 | -1.49 | -1.39 | 10/24 |
| DA5-hl_strict | s9 + hl_strict vs s9, @50 | +0.42 | +0.45 | 28,436 | 24 | 21.10 | 22.37 | 0.94 | **-1.27** | -1.61 | -1.96 | n/a (total <= 0) | 2026-11-23 | -1.50 | -1.91 | 6/24 |
| DA5-hl_on | s9 + hl_on vs s9, @50 | -0.02 | -0.02 | 28,436 | 24 | 21.91 | 22.37 | 0.98 | **-0.46** | -0.58 | -0.71 | n/a (total <= 0) | 2026-12-18 | -1.58 | -1.27 | 3/24 |
| DA5-hl_pm | s9 + hl_pm vs s9, @50 | +0.84 | +0.98 | 28,436 | 24 | 20.82 | 22.37 | 0.93 | **-1.55** | -1.81 | -2.08 | n/a (total <= 0) | 2026-11-23 | -2.27 | -2.33 | 5/24 |
| DA5-hl_open | s9 + hl_open vs s9, @50 | -0.15 | -1.00 | 28,436 | 24 | 22.46 | 22.37 | 1.00 | **+0.09** | +0.00 | +0.00 | 100% | 2026-11-23 | +1.00 | +1.10 | 1/24 |
| DA5-hl_n | s9 + hl_n vs s9, @50 | -0.28 | -0.55 | 28,436 | 24 | 22.02 | 22.37 | 0.98 | **-0.35** | -0.74 | -0.99 | n/a (total <= 0) | 2026-11-23 | -0.61 | -0.73 | 4/24 |
| DA5-hl_res | s9 + hl_res vs s9, @50 | +2.10 | +2.04 | 28,436 | 24 | 22.02 | 22.37 | 0.98 | **-0.35** | -0.46 | -0.48 | n/a (total <= 0) | 2026-11-16 | -1.70 | -1.66 | 1/24 |
| DA5-hl_other | s9 + hl_other vs s9, @50 | +0.15 | +0.40 | 28,436 | 24 | 22.07 | 22.37 | 0.99 | **-0.31** | -0.50 | -0.62 | n/a (total <= 0) | 2026-11-16 | -0.73 | -0.80 | 5/24 |
| DA5-hl_fresh | s9 + hl_fresh vs s9, @50 | +0.82 | +2.38 | 28,436 | 24 | 21.55 | 22.37 | 0.96 | **-0.82** | -0.95 | -1.09 | n/a (total <= 0) | 2026-12-18 | -2.34 | -3.43 | 2/24 |
| DA6 | A1 lists against y_pct | +0.49 | +0.66 | 28,436 | 24 | 10.33 | 10.74 | 0.96 | **-0.41** | -0.63 | -0.77 | n/a (total <= 0) | 2026-12-23 | -0.65 | -0.84 | 8/24 |
| DA7 | A1 lists, recall over common-stock movers | +1.19 | +1.53 | 28,436 | 24 | 23.66 | 23.60 | 1.00 | **+0.06** | -0.71 | -1.16 | 1255% | 2026-11-19 | +0.05 | +0.05 | 8/24 |
| DA8 | PLACEBO: s9 + hl_any of 5 good sessions earlier vs s9, @50 | -0.42 | -1.48 | 28,436 | 24 | 22.27 | 22.37 | 1.00 | **-0.10** | -0.20 | -0.31 | n/a (total <= 0) | 2026-12-23 | -0.43 | -0.57 | 3/24 |
| DA9 | today's S1 top 50 on the NEXT session's movers minus s9's | -0.80 | -1.01 | 27,342 | 23 | 10.03 | 9.85 | 1.02 | **+0.18** | -0.11 | -0.23 | 157% | 2026-12-10 | +0.32 | +0.39 | 10/23 |
| DA10 | levels: recall@50(s9) - random (50 / eligible) | +28.05 | +9.45 | 28,436 | 24 | 22.37 | 4.22 | 5.30 | **+18.15** | +17.48 | +16.88 | 8% | 2026-12-08 | +11.20 | +10.33 | 24/24 |
| DA11 | all headline names first in s9 order, keep 50 | -1.15 | -0.97 | 28,436 | 24 | 16.98 | 22.37 | 0.76 | **-5.39** | -5.98 | -6.46 | n/a (total <= 0) | 2026-11-19 | -3.95 | -2.91 | 5/24 |
| A1-y1530 | side check, y1530: A1 | — | — | 28,436 | 24 | 21.56 | 22.30 | 0.97 | **-0.74** | -1.05 | -1.38 | n/a (total <= 0) | 2026-11-23 | -0.94 | -1.04 | 7/24 |
| A2-y1530 | side check, y1530: A2 | — | — | 28,436 | 24 | 21.20 | 22.30 | 0.95 | **-1.10** | -1.50 | -1.79 | n/a (total <= 0) | 2026-11-19 | -1.41 | -1.44 | 5/24 |
| A1-on-DA8-sessions | A1 on DA8's sessions (sub-row of A1 for W5) | — | — | 28,436 | 24 | — | — | — | **-0.74** | -1.06 | -1.38 | n/a (total <= 0) | 2026-11-23 | -0.95 | -1.05 | 7/24 |

### Lane B — matched precision (points of P(mover))

| cell | what | DEV | DEV day t | n | ses | level | base | ratio | HOLDOUT | w/o best | w/o top 2 | best-day share | best day | day t | carry t | + days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | matched precision: hl_any names vs 5 matched no-headline controls | +3.03 | +5.93 | 6,906 | 24 | 5.10 | 4.37 | 1.17 | **+0.73** | +0.58 | +0.47 | 23% | 2026-11-24 | +2.02 | +1.77 | 15/24 |
| PB1 | PLACEBO: each unit's first control vs its other controls | +0.57 | +0.79 | 6,905 | 24 | 4.76 | 4.29 | 1.11 | **+0.48** | +0.26 | +0.11 | 47% | 2026-12-04 | +1.16 | +1.44 | 12/24 |
| B1-PB1 | B1 net of PB1 (the gate's size number; per-session difference) | +2.46 | +3.19 | 6,906 | 24 | — | — | — | **+0.25** | +0.05 | -0.15 | 80% | 2026-11-23 | +0.44 | +0.40 | 14/24 |
| PB2 | PLACEBO: units = names with a headline 5 good sessions earlier | -0.11 | -0.24 | 7,243 | 24 | 3.82 | 4.31 | 0.89 | **-0.49** | -0.58 | -0.66 | n/a (total <= 0) | 2026-11-24 | -2.08 | -2.48 | 8/24 |
| B1-on-PB2-sessions | B1 on PB2's sessions (sub-row of B1 for Y4) | — | — | 6,906 | 24 | — | — | — | **+0.73** | +0.58 | +0.47 | 23% | 2026-11-24 | +2.02 | +1.77 | 15/24 |
| DB1_or20_q5_0 | B1 inside or20 quintile 1 of 5 (1 = lowest) | -1.21 | -2.58 | 854 | 24 | 1.30 | 1.18 | 1.10 | **+0.12** | -0.08 | -0.24 | 161% | 2026-12-17 | +0.30 | +0.29 | 8/24 |
| DB1_or20_q5_1 | B1 inside or20 quintile 2 of 5 (1 = lowest) | +0.24 | +0.54 | 1,210 | 24 | 2.31 | 2.03 | 1.14 | **+0.28** | +0.03 | -0.24 | 90% | 2026-12-10 | +0.47 | +0.58 | 11/24 |
| DB1_or20_q5_2 | B1 inside or20 quintile 3 of 5 (1 = lowest) | +0.93 | +1.80 | 1,408 | 24 | 2.49 | 3.33 | 0.75 | **-0.83** | -1.06 | -1.29 | n/a (total <= 0) | 2026-12-03 | -1.31 | -1.09 | 10/24 |
| DB1_or20_q5_3 | B1 inside or20 quintile 4 of 5 (1 = lowest) | +1.34 | +2.10 | 1,547 | 24 | 3.79 | 4.27 | 0.89 | **-0.48** | -0.68 | -0.89 | n/a (total <= 0) | 2026-12-07 | -0.76 | -1.24 | 12/24 |
| DB1_or20_q5_4 | B1 inside or20 quintile 5 of 5 (1 = lowest) | +8.71 | +6.44 | 1,887 | 24 | 11.55 | 8.27 | 1.40 | **+3.29** | +2.98 | +2.76 | 13% | 2026-11-24 | +3.78 | +2.84 | 18/24 |
| DB1_gap_t3_0 | B1 inside gap tercile 1 of 3 (1 = lowest) | +0.68 | +1.15 | 2,262 | 24 | 3.60 | 3.55 | 1.01 | **+0.05** | -0.23 | -0.51 | 512% | 2026-12-16 | +0.08 | +0.06 | 11/24 |
| DB1_gap_t3_1 | B1 inside gap tercile 2 of 3 (1 = lowest) | +1.16 | +1.76 | 2,228 | 24 | 3.75 | 4.09 | 0.92 | **-0.34** | -0.52 | -0.71 | n/a (total <= 0) | 2026-12-08 | -0.82 | -1.11 | 9/24 |
| DB1_gap_t3_2 | B1 inside gap tercile 3 of 3 (1 = lowest) | +6.46 | +5.74 | 2,416 | 24 | 7.73 | 5.16 | 1.50 | **+2.57** | +2.10 | +1.88 | 21% | 2026-11-24 | +3.28 | +4.84 | 17/24 |
| DB1_rvol_t3_0 | B1 inside rvol20 tercile 1 of 3 (1 = lowest) | +0.69 | +1.76 | 2,005 | 24 | 2.14 | 2.73 | 0.78 | **-0.60** | -0.75 | -0.90 | n/a (total <= 0) | 2026-12-11 | -1.50 | -1.71 | 8/24 |
| DB1_rvol_t3_1 | B1 inside rvol20 tercile 2 of 3 (1 = lowest) | -0.01 | -0.01 | 2,355 | 24 | 2.87 | 2.83 | 1.01 | **+0.03** | -0.16 | -0.34 | 555% | 2026-12-09 | +0.06 | +0.06 | 13/24 |
| DB1_rvol_t3_2 | B1 inside rvol20 tercile 3 of 3 (1 = lowest) | +6.96 | +6.34 | 2,546 | 24 | 9.45 | 7.01 | 1.35 | **+2.44** | +2.00 | +1.67 | 22% | 2026-11-24 | +3.09 | +3.38 | 19/24 |
| DB2 | B1 with a ladv tercile added to the match | +3.75 | +7.16 | 6,842 | 24 | 5.12 | 3.95 | 1.30 | **+1.17** | +1.06 | +0.95 | 13% | 2026-11-24 | +3.20 | +3.12 | 16/24 |
| DB3 | unmatched: P(y | hl_any) - P(y | no headline) | +4.32 | +8.59 | 6,906 | 24 | 5.10 | 3.50 | 1.46 | **+1.60** | +1.45 | +1.34 | 13% | 2026-12-08 | +3.97 | +3.49 | 17/24 |
| DB4_in | B1, units inside s9's top 50 | +20.86 | +5.84 | 470 | 24 | 28.45 | 15.19 | 1.87 | **+13.26** | +11.68 | +10.39 | 16% | 2026-11-24 | +4.48 | +4.46 | 17/24 |
| DB4_out | B1, units outside s9's top 50 | +0.85 | +2.75 | 6,436 | 24 | 3.44 | 3.62 | 0.95 | **-0.18** | -0.27 | -0.36 | n/a (total <= 0) | 2026-12-11 | -0.59 | -0.55 | 12/24 |
| DB5 | B1 with hl_strict (units hl_strict = 1, pool hl_strict = 0) | +2.69 | +6.21 | 5,661 | 24 | 4.95 | 4.55 | 1.09 | **+0.40** | +0.30 | +0.19 | 28% | 2026-11-24 | +1.42 | +1.37 | 15/24 |
| DB6 | B1 against y_pct | -0.30 | -0.66 | 6,906 | 24 | 2.86 | 3.45 | 0.83 | **-0.59** | -0.69 | -0.80 | n/a (total <= 0) | 2026-11-18 | -1.84 | -2.37 | 8/24 |
| DB7 | B1 on common names only (units and controls) | +3.14 | +6.02 | 6,536 | 24 | 5.03 | 4.03 | 1.25 | **+0.99** | +0.89 | +0.80 | 14% | 2026-11-24 | +2.77 | +2.00 | 19/24 |
| DB8 | reproduction, not fresh, two-sided: share of KH-06 down-movers with a headline (f3_kh06) - their controls; dev+holdout+repro1019 | +16.95 | +7.48 | 1,025 | 41 | 42.15 | 30.63 | 1.38 | **+11.51** | +10.92 | +10.32 | 7% | 2026-11-06 | +6.56 | +5.08 | 34/41 |
| B1-y1530 | side check, y1530: B1 | — | — | 6,906 | 24 | 5.12 | 4.36 | 1.17 | **+0.76** | +0.61 | +0.50 | 22% | 2026-11-24 | +2.07 | +1.84 | 15/24 |

### Lane C — anatomy and usability (B1 form unless a level)

| cell | what | DEV | DEV day t | n | ses | level | base | ratio | HOLDOUT | w/o best | w/o top 2 | best-day share | best day | day t | carry t | + days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | units = hl_other names (no results headline), pool = no headline at all | +0.59 | +2.01 | 6,752 | 24 | 4.44 | 4.20 | 1.06 | **+0.24** | +0.15 | +0.07 | 38% | 2026-11-18 | +0.73 | +0.63 | 14/24 |
| C1-PB1 | C1 net of lane B's PB1 (per-session difference) | +0.02 | +0.02 | 6,752 | 24 | — | — | — | **-0.24** | -0.45 | -0.68 | n/a (total <= 0) | 2026-12-07 | -0.41 | -0.41 | 13/24 |
| C1-y1530 | side check, y1530: C1 | +0.54 | +1.85 | 6,752 | 24 | 4.46 | 4.19 | 1.06 | **+0.27** | +0.16 | +0.08 | 41% | 2026-11-18 | +0.80 | +0.70 | 14/24 |
| DC1-hl_on | B1 form, units hl_on | +3.03 | +5.38 | 3,123 | 24 | 5.20 | 4.27 | 1.22 | **+0.93** | +0.78 | +0.64 | 20% | 2026-12-11 | +2.41 | +3.21 | 15/24 |
| DC1-hl_pm | B1 form, units hl_pm | +4.41 | +6.03 | 3,342 | 24 | 5.03 | 4.19 | 1.20 | **+0.84** | +0.65 | +0.48 | 26% | 2026-11-24 | +1.72 | +1.57 | 14/24 |
| DC1-hl_open | B1 form, units hl_open | +1.99 | +2.87 | 1,906 | 24 | 5.55 | 4.86 | 1.14 | **+0.69** | +0.48 | +0.26 | 34% | 2026-11-24 | +0.99 | +0.96 | 13/24 |
| DC2-1 | exactly 1 item | +2.77 | +5.08 | 5,024 | 24 | 4.94 | 4.39 | 1.13 | **+0.55** | +0.42 | +0.29 | 27% | 2026-12-08 | +1.35 | +1.09 | 16/24 |
| DC2-2 | exactly 2 items | +4.09 | +2.99 | 1,301 | 24 | 6.41 | 4.62 | 1.39 | **+1.79** | +1.61 | +1.43 | 14% | 2026-11-24 | +2.90 | +2.98 | 16/24 |
| DC2-3+ | 3 or more items | +3.07 | +2.04 | 581 | 24 | 3.95 | 3.86 | 1.02 | **+0.08** | -0.32 | -0.66 | 472% | 2026-12-11 | +0.08 | +0.10 | 12/24 |
| DC3 | units hl_res (results headline) | +19.32 | +5.67 | 154 | 23 | 32.46 | 11.75 | 2.76 | **+20.71** | +18.93 | +17.24 | 13% | 2026-12-22 | +4.34 | +5.35 | 15/23 |
| DC4-fresh | units hl_fresh | +8.09 | +4.37 | 901 | 24 | 6.05 | 4.74 | 1.28 | **+1.31** | +0.92 | +0.56 | 33% | 2026-12-10 | +1.36 | +1.70 | 14/24 |
| DC4-notfresh | units hl_any and not fresh | +2.71 | +4.30 | 6,005 | 24 | 4.97 | 4.32 | 1.15 | **+0.65** | +0.50 | +0.35 | 27% | 2026-11-24 | +1.64 | +1.43 | 15/24 |
| DC5-EARN | first item of kind EARN | +11.17 | +6.60 | 507 | 24 | 12.13 | 6.70 | 1.81 | **+5.43** | +4.15 | +3.19 | 27% | 2026-11-24 | +2.87 | +2.55 | 19/24 |
| DC5-MNA | first item of kind MNA | +1.23 | +0.86 | 351 | 24 | 3.06 | 4.15 | 0.74 | **-1.08** | -1.62 | -2.15 | n/a (total <= 0) | 2026-11-24 | -0.91 | -0.81 | 7/24 |
| DC5-OFFER (thin) | first item of kind OFFER | +1.53 | +0.72 | 145 | 24 | 4.64 | 3.70 | 1.25 | **+0.94** | +0.25 | -0.46 | 74% | 2026-11-17 | thin | thin | 8/24 |
| DC5-FDA (thin) | first item of kind FDA | +0.75 | +0.48 | 174 | 24 | 7.04 | 4.24 | 1.66 | **+2.80** | +1.40 | +0.85 | 52% | 2026-12-23 | thin | thin | 9/24 |
| DC5-LEGAL (thin) | first item of kind LEGAL | +6.73 | +1.55 | 109 | 23 | 3.33 | 3.30 | 1.01 | **+0.03** | -0.88 | -1.56 | 3000% | 2026-12-01 | thin | thin | 3/23 |
| DC5-ANALYST | first item of kind ANALYST | +0.58 | +0.92 | 1,840 | 24 | 3.93 | 4.53 | 0.87 | **-0.60** | -0.83 | -1.07 | n/a (total <= 0) | 2026-12-10 | -1.08 | -1.22 | 7/24 |
| DC5-DEAL | first item of kind DEAL | +1.70 | +2.53 | 854 | 24 | 4.01 | 3.98 | 1.01 | **+0.03** | -0.30 | -0.53 | 1162% | 2026-12-03 | +0.04 | +0.06 | 11/24 |
| DC5-OTHER | first item of kind OTHER | +0.93 | +2.11 | 2,926 | 24 | 4.91 | 4.04 | 1.22 | **+0.87** | +0.70 | +0.53 | 23% | 2026-12-07 | +1.64 | +1.30 | 13/24 |
| U1 | width: headline names as a share of E(s), per session (level, not a difference) | — | — | 6,906 | 24 | — | — | — | **+24.27** | +23.98 | +23.75 | 5% | 2026-11-16 | +33.28 | +27.02 | 24/24 |
| U2 | share of flagged movers that carry a results headline, per session (level) | — | — | 358 | 24 | — | — | — | **+15.20** | +12.96 | +11.53 | 18% | 2026-11-20 | +4.72 | +4.65 | 17/24 |
| U3 | share of flagged movers beyond s9 rank 100, per session (level) | — | — | 358 | 24 | — | — | — | **+52.89** | +51.42 | +50.04 | 7% | 2026-12-10 | +15.76 | +16.67 | 24/24 |
| U4 | swap table of A1: hit rate of swapped-in minus swapped-out names, per session | — | — | 718 | 24 | 8.08 | 10.31 | 0.78 | **-1.68** | -2.94 | -3.93 | n/a (total <= 0) | 2026-11-19 | -0.65 | -0.69 | 7/24 |
| U5 | cost profile: mean hs_x half-spread (bp, 11:21 table by price bucket) of swapped-in minus swapped-out names | — | — | 718 | 24 | — | — | — | **+0.46** | +0.42 | +0.38 | 14% | 2026-12-22 | +4.10 | +3.90 | 19/24 |
