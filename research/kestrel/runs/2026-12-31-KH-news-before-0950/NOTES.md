Educational only — not financial advice

# KH-10 NOTES — news before 09:50 as a "who is in play" tag

**Verdict: FAIL in all three lanes (lane A, the headline lane: "FAIL — no lift over the price facts").** Run 2026-12-31-20 KH, lane H (Move Hunt). Research only: nothing in trading, setups, exits, config or rules was changed.

**In plain words.**
1. **Asked:** at 09:50, does "this company had a news headline since yesterday's close" help pick the day's 50 biggest movers, on top of what the gap, the first 20 minutes' range and the early volume already say? Direction was not asked.
2. **Answer:** no. Adding the headline put fewer movers in a 50-name list, not more, and no weight on the headline of any size helps.
3. **Key number:** 239 movers found with the headline against 247 without, of 1,113 in 24 sessions: **−0.74 points** of the day's movers (day t −0.95). A random tag of the same width does about the same (−1.13), so the headline carries no information for the list.
4. **What it means for finding moves beforehand:** by 09:50 the tape has already voted. A name that has news and is going to move is already showing it in its gap, range and volume; a name that has news and a quiet tape is no more likely to move than any other quiet name.
5. **What next:** nothing to build or propose from this. Pre-09:50 headlines are closed as a who-moves feature on this feed. The open news questions are elsewhere: earnings names inside the list (KH-29), mid-session headlines scored forward (KH-11), and a clean-up of the news feed's symbol tags (new row KH-35).

Words used below. **Mover** = one of the day's 25 biggest up or 25 biggest down moves after 09:50, measured in units of the name's usual daily range (ATR14); this is KH-04's label `y`. **Price list / s9** = the frozen 09:50 score built from nine price and volume facts (KH-04), top 50 names. **recall@50** = the share of the day's movers that a 50-name list holds; 2 points is about one mover. **Headline tag / `hl_any`** = at least one news item for the name between the prior session's close and 09:50. **Matched controls** = no-headline names of the same session with the same gap, opening range and early volume. **Placebo (PB1)** = a control scored against the other controls: what the matching produces with no headline at all. **DEV** = the 16 earlier sessions used for fitting; **HOLDOUT** = the 24 later sessions, scored once. **Day t** = t of the per-session mean; **carry t** = the same allowing for carry between neighbouring sessions.

## 1. Failures and corrections first

1. **The first pass of this run stopped as INFRA, on our own drafting error.** The pre-registration had a data floor "any scored session with fewer than 40 target names". DEV session 2026-10-30 has 39 different names, although both lists are full (25 up + 25 down, 11 names on both; a name on both counts once). The floor measured the overlap of the two lists, not missing data. The pre-registration also named the target two ways (KH-04's list, decision points to 15:00, and "to 15:30", which is KH-06's form; they differ on 9 of 50,658 rows). The builder rightly did not re-read a registered floor by itself; an interim INFRA note was committed (`ba932e44`).
2. **Amendment 1 fixed both, before any score.** Committed 2 minutes later (`e1702428`, PREREG.md only): floor = "either list incomplete"; gated target = KH-04's label `y`, with the 15:30 form as a side check that cannot change a verdict. At that moment only build counts existed (sessions, rows, list sizes, file hashes): no analyst, freeze or holdout file was in git, and 0 of 69 configurations had been scored. Honest reading: this is a change to a registered floor made after seeing a count, inside the same run, which is why it is stated here first. All three skeptics checked it independently (commit order, the 372 values printed by the first build) and call it legitimate. It could not have helped a result: with 2026-10-30 dropped instead, the fitted headline weight is 0.479 instead of 0.469 and the lane A result is the same −0.74; the 15:30 side check gives −0.74 / −1.10 / +0.76 / +0.27 for the four gated cells. The rebuild was byte-identical to the first build (10 of 10 files, same hashes; 0 news items added or removed between the two pulls).
3. **Lane A fails on sign, and more firmly than the holdout report said.** The holdout report wrote "cannot tell a true +1.0 from zero". Statistics skeptic: a true gain of +1.0 point is rejected at the ordinary 5% level (t −2.22, p 0.018; upper bound +0.60), though not at the stricter 4-test level. Every weight from 0.1 to 2.0 on the headline loses recall (−0.08 to −5.21), including the weight fitted on the HOLDOUT itself (−0.72).
4. **"The season explains it" is withdrawn as the reason.** DEV sits in results season (results headlines are 13.6% of flagged names) and the HOLDOUT does not (2.2%), as the pre-registration warned. That is why DEV looked better than it was. It is not why lane A fails: see point 3.
5. **"Headlines hurt the list" is reworded.** Adding any tag at that weight costs about one point by itself (random tag −1.13, sd 0.49, 2,000 shuffles). The real tag's −0.74 is inside that noise (p 0.21). Correct reading: no information for the list.
6. **Lane B's placebo line is corrected.** The holdout report said the matcher alone gives two thirds of the matched lift (PB1 +0.48 of +0.73). PB1 is one noisy draw; shuffling gives a matcher bias of about +0.19. So a small matched link of about +0.5 point is left (p 0.02-0.04, uncorrected). It is still under every registered bar, and it sits only in names the price list already holds (outside the top 50: −0.18).
7. **Two strong-looking descriptive rows are weakened; neither is a lead.** Results headlines against matched controls: +20.71 points as printed, but the row's own placebo is +12.28 (net +8.43, t 1.71 / 1.29), and with controls of equal price score it is +7.51 (n 112, t 1.44 / 1.54). Headline names inside the top 50: +13.26 as printed, +5.60 with equal price score (n 393, t 1.83 / 1.77). No fresh row of this run survives a correction over all 64 tested rows (bar t 3.87).
8. **One holdout sentence is withdrawn.** "Names the headline brings into the list are slightly wider (+0.46 bp, t 4.10)" was a t on a price-bucket table. Measured on quotes at 09:51 there is no difference (−1.49 bp, t −0.93).
9. **A new data fault in the news feed (works against the tag; removing it does not rescue it).** The vendor tags items by ticker across exchanges: up to 980 of 6,906 HOLDOUT headline rows (14%, an upper bound) have no item that names the company (Roche under ROP, VINCI under DG, TELUS under T), and about 28 of the 154 "results" rows are another company's results. With named items only: lane A −1.36, lane B +0.67, lane C +0.11. Also: items stamped over Thanksgiving attach to no scored session (140 names on 2026-11-30 had one and carry no tag).
10. **The 09:30 news batch.** 2,222 of 12,406 headline rows rest only on items stamped 09:30-09:35. Whether they were visible by 09:50 is inferred (item id order; 675 of 675 in the same-day stored log), not measured. It does not matter for the verdict: with only items before 09:00, lanes A / B / C give −1.09 / +0.37 / +0.15; with the prior evening only −0.56 / +0.46 / +0.43.
11. **Power was low, as registered.** Chance of a PASS if the true gain were +1.0 point: 15%. The design could fail or stay unread; it could hardly pass. That is not a reason to re-run on the same sessions.
12. **A skeptic's slip, disclosed.** The leak skeptic's first script run loaded stored news-log files for 2026-12-24..12-31 (headlines only, no prices) and printed item counts. Nothing from them entered a number; the script was fixed. No bar pack after 2026-12-23 was opened.
13. **Not fresh.** The HOLDOUT sessions had been seen by KH-04 and KH-06 for the level rows ("movers have headlines more often"; KH-06's row reproduces here: +11.51 points on 41 sessions). Only the added-recall and matched cells were new.

## 2. Sources and context

- **Every number: a bar study on Live session bars with live-ingested Alpaca news stamps.** Not Live trades, not Shadow, not a Session replay, not a 2-year backtest or screen. 2-year history bars were used only for warm-up and for the frozen price score (fitted on 2025-04-07..2026-05-21, before the first scored session).
- Section 5 adds an **Alpaca SIP quotes sample at 09:51** (2,015 name-sessions, same 24 sessions) from the usability skeptic.
- **No trade is built, so there is no trade R.** The only cost figures are the LR8 cost line (`mcf.costs`) and the measured spread set beside a move size, with 1R = 0.25 x ATR14 as in the "KH-04 bar-return event study with costs" engine. No new simulator.
- Sessions: 43 live-ingested. DEV 16 (2026-10-20..11-10), 3 left out between the blocks, HOLDOUT 24 (2026-11-16..12-23; 28,436 name-sessions, 1,113 movers, 6,906 headline rows). News stamped before 2026-10-18 21:00 ET is back-filled and was never used. The locked block 2024-11-01..2025-02-28 was not read; sessions from 2026-12-28 were not opened.
- **Rule-change context:** about 200 ledger entries have effective dates inside 2026-10-20..12-23 (sizing, stops, filters, moves), and the ARENA rulebook took effect from session 2026-12-02. None touches these numbers: they are built from bars and news, not from MCF's trades. The 0.15R cost filter quoted in section 5 is the ARENA value.

## 3. The four gated cells (HOLDOUT, 24 sessions, scored once; rebuilt to the third decimal by three skeptics with their own code)

| cell | what it measures | DEV | HOLDOUT | n | sessions | levels | w/o best day | w/o top 2 days | best-day share | day t | carry t | bar | result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1** | movers in the top 50 with the headline added, minus without (points of recall@50) | +0.45 | **−0.74** | 28,436 (1,113 movers) | 24 | 21.63% vs 22.37% (239 vs 247) | −1.06 | −1.38 | n/a (total below zero) | −0.95 | −1.05 | +1.0 and t 2.40 | fail |
| A2 | top 100 by price score, headline names first, keep 50 | −0.29 | **−1.11** | 28,436 | 24 | 21.27% vs 22.37% | −1.51 | −1.79 | n/a | −1.41 | −1.45 | +1.0 and t 2.40 | fail |
| **B1** | mover rate of headline names minus their matched controls (points) | +3.03 | **+0.73** | 6,906 | 24 | 5.10% vs 4.37%, ratio 1.17 | +0.59 | +0.47 | 23% (2026-11-24) | 2.02 | 1.77 | +1.0 net of placebo, ratio 1.20, t 2.40 | fail |
| B1 net of placebo PB1 | | +2.46 | **+0.25** | 6,906 | 24 | — | +0.05 | −0.15 | 80% (2026-11-23) | 0.44 | 0.40 | +1.0 | fail |
| **C1** | the same for headline names with no results headline | +0.59 | **+0.24** | 6,752 | 24 | 4.44% vs 4.20%, ratio 1.06 | +0.15 | +0.07 | 38% (2026-11-18) | 0.73 | 0.63 | +0.5 net of placebo, t 2.40 | fail |
| C1 net of placebo PB1 | | +0.02 | **−0.24** | 6,752 | 24 | — | −0.45 | −0.69 | n/a | −0.41 | −0.41 | +0.5 | fail |

Placebos (HOLDOUT, 24 sessions): PB1 control against control +0.48 (n 6,905; w/o best day +0.26, w/o top 2 +0.11, best-day share 47%, day t 1.16, carry t 1.44). Headline of 5 sessions earlier, matched form: −0.49 (n 7,243; w/o best −0.58, w/o top 2 −0.66, share n/a, t −2.08 / −2.48). Headline of 5 sessions earlier in the A1 form: −0.10 (n 28,436; −0.20 / −0.31, t −0.43 / −0.57). So the tag is not just "a name that is always in the news"; it is simply not a mover mark beyond the tape.

**Verdicts by the pre-registered rules.**
- **Lane A: FAIL — no lift over the price facts.** The gain is under +1.0 with t under 1.71. All guards agree: both arms refitted −1.01, tree baseline −0.27, headlines before 09:30 only −1.27, results headlines only −0.35 (DEV +2.10, the best DEV row; it did not carry), all headline names ranked first −5.39 (t −3.95 / −2.91).
- **Lane B: FAIL.** Misses the size floor (net +0.25 vs +1.0), the ratio floor (1.17 vs 1.20) and the t bar (1.77 vs 2.40).
- **Lane C: FAIL.** Nothing is left once results headlines are taken out.
- No PASS or PROMISING wording was earned anywhere.

## 4. Why it fails (descriptive rows; none is a result or a lead)

| row (HOLDOUT, 24 sessions unless stated) | value | n | w/o best day | w/o top 2 days | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|
| Matched lift for headline names OUTSIDE the price list's top 50 | −0.18 points (3.44% vs 3.62%) | 6,436 | −0.27 | −0.36 | n/a | −0.59 | −0.55 |
| Matched lift INSIDE the top 50, as printed | +13.26 (28.4% vs 15.2%) | 470 | +11.68 | +10.39 | 16% | 4.48 | 4.46 |
| the same with controls of equal price score (stats skeptic) | +5.60 | 393 | +4.54 | +3.42 | 22% | 1.83 | 1.77 |
| Headline names at price rank 51-100 (the ones a re-order could pull in) | −0.49 (8.01% vs 8.50%) | 406 | −1.33 | −2.14 | n/a | −0.25 | −0.34 |
| Results headline, matched form, as printed (23 sessions) | +20.71 (32.5% vs 11.8%) | 154 | +18.93 | +17.24 | 13% | 4.34 | 5.35 |
| the same net of its own placebo (leak skeptic, 23 sessions) | +8.43 | 154 | +6.59 | +5.05 | 25% | 1.71 | 1.29 |
| the same with controls of equal price score (22 sessions) | +7.51 | 112 | +5.49 | +3.26 | 30% | 1.44 | 1.54 |
| Lift measured in % of price instead of ATR units | −0.59 | 6,906 | −0.69 | −0.80 | n/a | −1.84 | −2.37 |
| Hit rate of names swapped into the list minus names swapped out | −1.68 | 718 | −2.94 | −3.93 | n/a | −0.65 | −0.69 |
| Least liquid third of names, matched form (1 of 12 post-hoc sub-groups) | +1.69 (6.73% vs 5.04%) | 1,599 | +1.12 | +0.93 | 36% | 2.25 | 2.55 |
| Most liquid third | +0.07 | 3,244 | −0.13 | −0.31 | 273% | 0.16 | 0.16 |

- **The tag is wide and imprecise.** 288 flagged names a session (164 to 373), a quarter of the liquid names; 5.18% of them are movers (base 3.91%, no headline 3.51%). The price list's 50 names are 20.6% movers.
- **Where a headline does go with a move, the tape already shows it.** Of 52 results-headline movers, 50 were already in the price list; of the 62 results names outside the list, 2 were movers (3.2%, below the base).
- **What the headline changes in the list:** 15.0 names a session swap; 29 movers came in and 37 went out in 24 sessions (net −8).
- **The tag behaves like a size / coverage mark.** Names it brings in are larger and dearer (median price $113 vs $76; 96% common stock vs 83%).
- **The price score is not a straw man.** Refitted on everything up to 2026-10-16 it finds 22.18% (frozen 22.37%); a tree finds 23.25%; the headline form is negative on all 6 baselines tried (−0.27 to −1.05).
- The least-liquid row is the only sub-group with a pulse; it is 1 of 12 post-hoc rows, before the matcher's own bias is taken off, and it is where taking is hardest (35% pass the spread gate, spread + LR8 0.33R). Not a lead.

## 5. Could any of it be taken? (usability skeptic; Alpaca SIP quotes sample at 09:51, post-hoc)

| row (24 sessions) | value | n | w/o best day | w/o top 2 days | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|
| Spread-gate pass rate, flagged movers minus unflagged movers | −12.09 points (51.3% vs 63.5%) | 641 | −14.29 | −16.20 | n/a | −2.53 | −2.47 |
| Gate pass, names swapped in minus swapped out (the registered row U6, done post-hoc) | +4.33 points (64.1% vs 59.7%) | 706 | +2.67 | +1.13 | 41% | 1.01 | 1.04 |
| Full spread, swapped in minus swapped out | −1.49 bp | 706 | −2.12 | −2.77 | n/a | −0.93 | −0.71 |
| Range made beyond the 09:30-09:50 range, headline names minus matched controls (ATR) | −0.012 | 6,786 | −0.014 | −0.016 | n/a | −1.87 | −1.96 |
| Size of the move 09:51 to 15:54, headline names minus matched controls (R, no side) | −0.037R | 6,786 | −0.046 | −0.055 | n/a | −1.33 | −1.42 |

- Of 14.7 flagged movers a session, 7.2 pass the spread gate and the borrow flag; direction is unknown for all of them.
- A flagged mover's median spread at 09:51 is 19.3 bp = 0.21R; spread + LR8 = 0.24R; 25% sit under the 0.15R cost filter.
- After gate and borrow the list change is 11 movers in, 13 out.
- Headline names do not move more after 09:50 than matched no-headline names. There is no extra move to pay the spread with.
- The 11:21 spread table used in earlier runs understates 09:51: median half-spread 7.9 bp measured against 5.9-6.4 in the table.
- Limits: one instant (09:51:00); the borrow flag is a December 2026 snapshot; three groups are seeded samples of 12 a session.

## 6. DEV in one paragraph (16 sessions, results season; never a result)

Lane A on DEV was already under its floor: +0.45 points (leave-one-session-out; w/o best day +0.08, w/o top 2 −0.28, best-day share 84%, day t 0.59). Lane B looked strong: +3.03 (n 5,500; w/o best +2.70, w/o top 2 +2.46, share 16%, day t 5.93). It was mostly results headlines (13.6% of flagged names but 55% of flagged movers) and did not carry to the off-season block (+0.73). Lesson kept in KNOWLEDGE: a block that sits in results season flatters any news row.

## 7. Configurations tried (all stages)

| stage | count |
|---|---|
| registered, scored on DEV and once on the HOLDOUT | 68 of 69 (4 gated, 64 descriptive) |
| the 69th (spread-gate row U6) | done post-hoc by the usability skeptic; counted in its 34 |
| DEV post-hoc (analysts A 1, B 7, C 5) | 13 |
| leak skeptic, post-hoc on the read HOLDOUT | 20 |
| statistics skeptic, post-hoc | 18 |
| usability skeptic, post-hoc | 34 |
| **total** | **153** |

Some skeptic rows repeat one another (the weight sweep, the Amendment 1 sensitivity); each is counted. Shuffle controls, the 15:30 side-check rows and reproductions are not configurations. No finalist was selected: all 4 gated cells were scored. No post-hoc row can pass anything.

Requests: Alpaca 1,793 GET in total (1,656 news in two pulls of 828, 137 historical quotes; all with the market closed, 0 rate-limit answers); MarcoFlow 0; 40 public bar-pack downloads by the leak skeptic.

## 8. What was not done

- No direction, no trade form, no setup card, no filter / gate / sizing use (by design).
- No forward re-score on sessions from 2026-12-28 (reserved for other rows; nothing here earns one).
- Visibility of the 09:30 news batch by 09:50 was not measured (needs a first-seen logger: KH-13).
- Deleted or re-tagged news items before 2026-12-01 cannot be bounded (no stored log); December shows none (2,080 of 2,080 match).
- The wrong-company share (14%) is an upper bound from a name test; the 200-item sample was not hand-counted (KH-35).
- No second news source, no sentiment or text model, no pre-market volume.
- A results-season HOLDOUT does not exist yet (KH-34, from about mid-January 2027).
- `build/match_pool_counts.json` was not re-made at the rebuild (no committed script writes it); its inputs are byte-identical.
- The top of BUILD.md still carries the first-pass "infra_fail" text; its section 7 marks it closed by Amendment 1.

## 9. Decisions taken in this unattended run (noted, not asked)

- Amendment 1 instead of dropping the session or abandoning the run (orchestrator's ruling: drafting error, not a data gap).
- Where a skeptic's number differs from the holdout report, the skeptic's number is used here.
- Total configurations reported as the plain sum of all stages (153), overlaps included.
- No proposal is made. KH-33 and KH-34 stay open with a lower honest prior; one new row (KH-35, news symbol-tag audit) was added.

## 10. Files

In this folder: `DISPATCH.md`, `PREREG.md` (with Amendment 1), `BUILD.md`, `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `FROZEN.md`, `HOLDOUT.md`, `SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_USE.md`, `NOTES.md`, `PROPOSALS.md`; `code/`, `build/`, `analyst_a/`, `analyst_b/`, `analyst_c/`, `frozen/`, `holdout/`, `skeptic_leak/`, `skeptic_stats/`, `skeptic_use/`. Scratch `/home/user/kh10-scratch` deleted at the end of the run.
