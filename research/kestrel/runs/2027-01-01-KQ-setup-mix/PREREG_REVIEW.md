Educational only — not financial advice

# KQ-16 setup-mix check — pre-registration review (design skeptic)

Run 2027-01-01-09 KQ, area KQ-16. Written 2027-01-01 before any score. This review read PREREG.md, SOURCES.md and
DATA.md and tried to break the design. It computed lot counts, session counts and bucket-flag statistics only
(`code/prereg_review_counts.py`, which loads no R column); 0 configurations were scored and no average R was seen.
Fixes are in PREREG.md "Amendment 1 (pre-score design review)". Nothing outside this run folder was changed.

## In plain words

1. The biggest problem: the pass bar could be met without the data saying anything. Four of the five cuts were
   certain to get a verdict word (the counts already show it), so "PASS = 4 of 5 cuts get a word" was decided before
   scoring. The word itself came from a share (inside part / pooled gap) with no error bar. Fixed: a word now counts
   only when it is firm (session-jackknife t of "inside part minus which-setup part" at 2 or more), and a cut whose
   pooled gap does not re-measure gets its own word instead of a split of noise.
2. The tide cut (C4) has 12 tide sessions in its published window, under the design's own 15-session floor. It is
   "cannot tell" already. The window is not moved to rescue it.
3. The error-bar thresholds for the two whole-session cuts were too easy (they used all sessions as degrees of
   freedom when the comparison is 17 days against 40, or 6 against 6). Fixed.
4. Several definitions left room for choice (tercile ties, breakpoints, own-setup thirds, the known-case check).
   They are now numbers or exact rules.
5. No look-ahead in the R sense, no mixed sources in the Live table, no rule-26 conflict and no duplicate of earlier
   work were found. 39 configurations became 41 plus 1 counted reproduction.

## Issues and resolutions

| # | Issue | Severity | Resolution (Amendment 1) |
|---|---|---|---|
| 1 | **Pass bar decided by structure, not data.** The "cannot tell" screen uses only lot counts, sessions and flag variance. Counted now: C1, C2, C3, C5 clear it, so 4 of 5 words, and PASS, were certain before scoring | high | A3 / A4: words are firm or leaning; run verdict counts firm words only (PASS >= 3, PROMISING 1-2, FAIL 0) |
| 2 | **Inside share is a ratio with no error bar**, and it is taken over a pooled gap that may itself be noise under the re-measured definitions (2 of 5 cuts are "re-measured, not reproduced") | high | A3: step 2 "pooled gap not re-measured" (sign flip or abs(t) < 2); step 3 uses D = I - W with a jackknife t instead of I / G |
| 3 | **C4 fails the design's own 15-session floor** (6 up + 6 down days in 12-02..12-24); the text was ambiguous about whether that floor or the "5 per side" line applied | medium | A1: the floor applies as written; C4 primary = cannot tell; window not moved; the 12-31 row stays a description |
| 4 | **Degrees of freedom too generous for whole-session flags**: bar 2.67 "at 57 sessions" for a 17-vs-40 day comparison; 2.92 "at 17" for C4 when flat days are outside the gap | medium | A3: smaller side - 1 (C5 bar 2.92, C4 bar 4.03); C2 stated at its real 25 sessions (2.80) |
| 5 | **Pass bar partly met by the tide / by construction**: the tide cut is mechanically "inside setups" (a long earns on an up day), and it would have counted toward PASS | medium | Removed by #3 (C4 is out) and #1 (only firm words count); A5.7 says no tide claim is made |
| 6 | **Cost is a function of the cut variable** for C1 and C3 (tight stops and wide spreads pay more in R; 27 of 33 PUB-1119 sessions carry the modelled LR8 cost), so part of any gap is arithmetic | medium | A5.1: before-cost gap required beside every C1 / C3 figure, cost part shown; word stays on after-cost R |
| 7 | **C2 level 3 selection**: setup x session cells with lots on both sides of 13:00 exclude mornings where a latch stopped the setup; 28 of 63 setup-sessions are before-only and only 1 cell has >= 10 lots each side | medium | A5.2: description only, counts printed, caution line under time-bucket tables since 12-02 |
| 8 | **Analyst freedom in definitions**: tercile ties and quantile method, "short lot", own-setup thirds, jackknife formula | medium | A2: breakpoints frozen as numbers (C1 0.8487 / 1.6256; C3 0.04782 / 0.09724), tie rules and formula written |
| 9 | **T4 (the only real-data check) was optional and loosely defined** | medium | A5.4: exact recipe and count anchors (31,530; 204 setups, 30,388); "not run" caps the run at PROMISING; counted as 1 reproduction |
| 10 | **Published C1 / C3 population included the Graveyard**; the arena-only re-measurement could differ for that reason alone and the reader could not see it | low | A5.3: 2 Graveyard description rows on PUB-1119, own table, never pooled; 39 -> 41 configurations |
| 11 | **Uncounted reads**: T4 reads real R; before-cost companion lines | low | A5.4 and A6: 41 configurations + 1 reproduction; companion prints stated as prints of the same configuration |
| 12 | **C1 and C3 possibly one cut twice** (both use the stop distance) | low | Checked without R: Spearman -0.28; flags overlap on a minority of lots. Both stay (A5.6) |
| 13 | **Placebo too thin** for a 99th percentile (500 draws = 5 values); for C5 the permutation is not like the real one-block flag | low | A5.5: 1,000 draws; C5 placebo checks error-bar size only |
| 14 | **A single-account cut (C2, Testing H) could lead the summary** | low | A5.8: report order C1, C3, C5, C4, C2 |
| 15 | **"Inside setups" could be read as tradeable** and turned into a proposal on protected or rule-26 ground | low | A5.9: no proposal of any kind follows from a word |

## Checked and found sound (no change)

- **Look-ahead.** Nothing is fitted to R. Tercile breakpoints come from lot attributes on the earliest window and are
  applied forward. Betas use prior sessions only. The C4 tag uses the day's close and is declared a hindsight label.
- **Sources.** The Live table holds Live lots only on one LR8 basis. The what-if comparison (W1) sits in its own
  side table, before costs on both sides, outside every verdict count, and no what-if sum is reported as a rule cost.
  Shadow, Session replay and the 2-year sources are not used. The locked block is out of range (data start
  2026-10-06).
- **Rule 26.** C4 touches day type only as a description of a published table; no day-type switch, gate, cap,
  earlier exit or sizing tilt is tested or proposed.
- **Duplication.** tod_1216 tested time buckets inside setups across the book, not the three-setup 13:00 cut; the
  Indicator Explorer covers entry readings; KM-03 ranks lots with a model; KQ-10 pools by mechanism group and its
  12-02..12-31 holdout is not touched here (groups are setups and setup x time / session cells only). STRENGTHS
  section 6 already has the market-adjusted tide cells; A5.7 says so.
- **The split.** I is unchanged by the zero of R, and W = G - I, so the which-setup part is too; only the M / N
  breakdown moves with the centring, which the design states.
- **Feasibility.** The scratch panel, packs and journals are on disk and load; the count script ran in seconds.
  1,000 placebo draws x 5 cuts x up to 61 deletions are small group-bys.
- **Graveyard.** Own tables throughout, never in a verdict.

## Limits that remain (stated, not fixable here)

- 61 sessions, 21 since ARENA: a firm word needs a large difference between the two parts. "Leaning" may be the most
  common outcome, and that is a valid result.
- C2 has 3 setups and 102 afternoon lots (18 / 30 / 54 by setup).
- C5's inside-setup gap compares different weeks, and the setups present on both sides of 12-02 are those the
  Friday reviews kept; the skeptic pass (item 2) still has to size that.
- Spread on a taken lot is the fill-time quote, not the quote the gate read.
- Rule and config changes inside every window (ARENA 12-02 above all) are printed beside every table, as section 5
  lists.

## Counts used in this review (no R)

From `code/prereg_review_counts.py` on the scratch panel (lots counted once, arena only): see the table in Amendment
1, A1. Later windows under the frozen breakpoints: C1 LATER 3,665 wide vs 1,830 tight lots (28 sessions, 20 setups
with >= 10 each side, 45% of lots); C1 FULL 6,575 vs 4,741; C3 LATER 5,900 low vs 4,456 high (73 setups, 75%); C3
FULL 12,032 vs 10,587. Core setups: 1,203 lots in Testing H and 288 in Testing G over the full window.
