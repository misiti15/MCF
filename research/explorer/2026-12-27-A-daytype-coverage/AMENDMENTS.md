Educational only — not financial advice

# A15 amendments by the critic (2026-12-27, before any score). They override PREREG.md where stricter.

**What I looked at (counts, tags, code only).** Clock count, clock dates, traded/seated days and spans per setup, setups per session and side, T4 eligibility, tag mix, tag code.
No coverage, stretch share (only the floor from spans in item 8), result by tag or later result was computed. Seen by accident while checking tags: a few printed account long/short totals for 12-11, 12-23
and 12-24 in `research/bdi/*/acct_out.txt`. I used none of them. Three generic simulations (random or Calendar-only days, no setup's own days) are quoted in 3, 6 and 9.

**Confirmed (Live counts).** 194 setups reproduce, 43 on 10-30, 38 clock dates; 57 sessions; 490 Calendar sessions (33 before the lock, 457 after); READY 68; T4 has 144 setups over 41 later sessions.
Tags equal the production tag on all 15 December sessions that have an `acct_out.txt`. No entry is before 09:50, so the tag is known before every trade. If a count changes, stop and explain.
## General
1. **Definitions.** Traded day = `trades` > 0 in `forecast.load("2026-12-24")`, seated or not. Clock, coverage and stretch use its trade counts with no removal of doubles. Take tags from
   `spy_tags.csv`; never recompute them (10-26 sits exactly on 0.3000). Seed 20261227. Percentages against bars are not rounded.
2. **Doubles (T3, T4 results only).** Exact entry times never match across accounts (0 cases), so the PREREG rule does nothing. Instead: same setup, date, symbol and side, *different* account,
   entry within 120 seconds of the kept trade = one trade; keep the earliest (tie: first account name in alphabetical order). Print how many go.
## T1 / B1
3. **What B1 really says.** B1 compares a setup with itself at other dates. It shows whether our weeks were unusual, not whether 15 days are broad: pure Calendar stretches of
   15, 10 and 5 straight sessions cover only 62%, 53% and 37% at the median. So B1 is met only if BOTH hold: (a) the 20% bar below, (b) at least half of the 194 setups have coverage (>= 2 days) >= 50%.
4. **Null.** Pattern = positions of traded days counted in Calendar sessions from the first traded day. All starts where first and last day both lie in 1..33 or both in 34..490; the setup's real start stays in.
   Flagged = share of starts with coverage lower than observed + half the share equal < 0.10 (many ties; plain "below the 10th percentile" would flag too few). Round coverage to 1e-9 first.
5. **Setups that can't fail.** 34 of 194 have <= 5 traded days, and 11 have <= 3; many nulls are then mostly zero. Testable = coverage 0 would be flagged (half the share of zero-coverage starts < 0.10).
   Compute (a) three ways: all 194; testable only; one per distinct set of traded dates (164 sets). The **highest** flagged share decides.
6. **Not 194 separate facts.** They share one 57-session window, and starts overlap (about 30 separate 15-day stretches). [added, config 10] Slide the whole 57-session panel together over the 401 starts
   after the lock, tags only, same flags: report how often the flagged share is above 20% by luck. Shown beside B1 as context; it can't rescue it.
## T2 / B2
7. **Exact.** Max over all runs of 5 consecutive Live sessions of trades in the run / trades in the clock record. >= 0.50 counts. All 194 stay in, few-day setups too.
8. **Bar nearly lost before scoring.** 19 setups have a traded span of <= 10 sessions, which forces a share >= 50% (two 5-day runs cover it). The bar allows 19 of 194. The bar stays as registered, but
   **PASS is close to unreachable by construction and the README must say so.**
9. **Wording of a miss.** Few trades alone do much of this: 30 trades thrown evenly at 15 days give >= 50% in 29% of cases, equal trades on 10 random days of 15 in 50%. So call it "one market stretch" only
   if the share of setups above the 95th percentile of their own shuffle is over 10%. Otherwise write "too few trading days, not a special stretch". Shuffle = daily counts, zeros included, permuted over the
   setup's seated-or-traded days in the record.
10. **Positive R.** Sum of trades with r > 0, own best 5-session run, no removal of doubles. Setups with none are left out and counted. Not part of B2.
## T3 / B3
11. **Panel.** Series = setup x side (7 setups trade both), all accounts, >= 5 traded days in the 57 sessions. Value = mean r of the day minus the series' plain mean over its days. Session value = plain mean over
    series, per side. Setups enter at different dates (4 seated on 10-06, 201 on 10-30): drop sessions with < 10 series on either side, and list them.
12. **Statistic.** S = (between-tag sum of squares, longs + shorts) / (total sum of squares, longs + shorts), each side around its own mean, sessions equal. Adjusted = (S - m) / (1 - m), m = mean S over the
    shuffles. The same shuffled tags go to both sides at once. p = (1 + number with S >= observed) / (1 + draws).
13. **Shifts.** Circular over the kept sessions in order, all N - 1 shifts, so the smallest p is about 0.02. The larger p of the two methods decides, for the 9-tag version only.
    The gap-only and move-only versions are shown but can't meet B3.
14. **Power.** One side, 57 sessions, normal noise, shuffles only: a true share of about 24% is seen 80% of the time (16% if the sides were independent). Redo it with the kept N, using both p's.
    Own-mean removal hides part of any tag effect for setups that lived only in the flat October weeks. So a miss is always "could not tell", never "the kind of day does not matter".
15. **[added, configs 11-12, can't lift B3]** Own mean removed separately before and from 12-02 (ARENA stop); only series with >= 30 traded days.
## T4 / B4
16. **No look-ahead.** Calendar weights use only Calendar sessions up to and including the setup's clock day. Setup mean m and tag mean = plain means of daily mean r over the record's traded days.
    (b) = sum over tags of weight x [m + n/(n+5) x (tag mean - m)], unseen tags at m. n = the setup's traded days with that tag. Target = plain mean of daily mean r after the clock day.
    Eligibility uses trades before removal of doubles (144).
17. **Upper limit.** 97.5th percentile of the mean squared-error difference (b - a), 10,000 draws each, predictions fixed: (i) resample the later sessions and rebuild targets (setups with no day in a draw drop out);
    (ii) setups; (iii) whole clock dates; (iv) whole families (`forecast.load` family). The **highest** limit decides. Only the 9-tag version can meet B4.
18. Setups must stay in play to be scored, so this is survivors only: say so. Also print the average size of (b - a); if it is under 0.01R, say the correction hardly changes anything.
## Verdict and extras
19. PASS / PROMISING / FAIL as registered, with B1 as tightened in 3-5. If B1 alone is met, the sentence is "our weeks were not unusual, but the reps are narrow or bunched"; never "broad enough".
20. **Dividend dates.** Raw closes make the gap about 0.28 points too low on SPY's ex-dividend days. Production does the same, so tags stay. [added, config 13; dates and size from memory, not checked]
    Adding 0.28 flips four tags: 2024-09-20, 2026-03-20 and 2026-12-18 become flat-open, 2025-06-20 becomes gap-up. Redo B1 and B3 with these; report only, can't raise a verdict.
21. **Thin edges.** 12 of the 57 Live tags sit within 0.03 (gap) or 0.02 (move) of a cut, and 10-07 moved -0.188%. D1 must say "no early move" depends on the 0.20% cut.
22. **Half days** (all five in the Calendar): remove them from Calendar and records, keep clock days fixed. **Late starts:** first entry of the book was 10:40 on 10-26 and 10:05 on 12-03, and first polls on
    12-17 and 12-18 came at 09:53-09:54. Keep them; mention only. Without the 10-30 cluster: redo B1-B4. In every check the worse reading stands, and any flip is named in the README.
23. **D1:** count windows of 16 and also separate runs (they overlap). **D4:** few traded days means both low coverage and a noisy record, so show it beside a split at the median number of traded days; no causal words.
24. Configurations: 9 planned + 4 added here = 13. Anything further is labelled [added] and counted. No list by tag, no "works on X days" sentence, for any setup or family.
