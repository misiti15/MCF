Educational only — not financial advice

# PREREG — B13: which pool shorts survive on stocks we can actually short? (Explorer-B, 2026-12-26)

Written before any score on the new basis; two critics (statistics, engine) attacked the draft and their fixes are in. Already known: every pool number in `gen_pool_1222/pool.csv` (2-year screen);
B1's look at the 111 shorts on easy-to-borrow (ETB) stocks at the signal-close fill (27 of 111 stay positive w/o their best day); B12's pooled 60-minute look at all 200 pool rules on 2021-2024 (+0.014% a signal).
**Not** known: next-minute fills for the pool, the size of the fund share, and any result with the rules' own stops and targets before 2024-10.

**Question.** The generator scored its 111 shorts on 1,226 names, among them about 195 funds and 67 names that are not easy to borrow, filled at the signal bar's own close. What is left on
ordinary shares we could borrow, filled a moment later, with full costs and with each day counted fairly? And do the rules that are left hold up on years the generator did not use?

## Data
- **RECENT** = 2024-10-01..2026-12-23, bars from the repo's release packs. The 111 rules were *chosen* on this period (out of 66,000 configurations), so any average here is flattered.
- **OLD** = 2021-01-04..2024-09-30, Alpaca SIP bars. **Years the generator did not use to pick the rules; B12 already looked at the pooled 60-minute move there; this is the first scoring with the rules' own stops and targets.** That sentence goes beside any PASS.
- Cents per share are charged on that day's real share count (raw / adjusted price) in both periods. Same earnings blackout as the screen in both; the calendar covers about 90-94% of the stock names in 2021-2024.
- Locked 2024-11-01..2025-02-28 never requested or read (asserted). Excluded from scoring: 2026-12-02, 12-03, 12-15, 12-16 (cut-short packs and the day after), 2025-03-03..03-21 (after the locked gap), all half days.
- **Class** of each name (`results/classes.csv`): STOCK (shares, ADRs, REITs); funds split PLAIN / LEVLONG / INVERSE / COMBOND. **ETB** = the 2026-10-05 list, today's view of the past. The daily borrow record (17 sessions since 11-04) is used only to say how stable that list is.
- Symbol list is today's: dead names are missing (makes shorts look worse); names that shrank below the volume floor too.

## Trade and engine label
First qualifying 5-minute bar per symbol-day, the rule frozen as in pool.csv. 1R = 0.25 x daily ATR. Two fill bases:
**pub** = signal bar's close, production cost (the pool's own basis). **nx** = the next minute's open; stop and target move with the entry; a stop jumped over fills at the open;
costs = production cost + 1.4 bp + 3 bp on every stop fill (at least as strict as LR8). Path in 5-minute bars, stop first. Flat 15:55.
**Tradable basis = nx fill, ETB, STOCK.**
Rule 31 deviation: the screen's path function has no next-open entry or gap fill, so `build.py path()` adds both. In pub mode it equals `generator.data.sim` on 40,000 made-up cases. Every nx number and every OLD number is labelled
**one-off 5-minute simulator (E4, B13)**; only pool.csv's own figures keep the label 2-year screen. Weight 0 toward any minimum.
**Gate:** on all dates to 2026-12-21, pub on all names reproduces pool.csv (n within 2%, avg R within 0.01 for at least 100 of 111).

## Part 1 — how much of the short edge was funds? (description with ranges)
Steps, setups weighted equally, RECENT: published -> bad days out -> next-minute fill and full cost (same trades) -> non-ETB out -> funds out; the fund step also shown first.
**D1** = avg R on ETB stocks minus avg R on ETB funds without INVERSE, within the same rule (20+ trades on 10+ days in each), averaged over rules, 95% range from redrawing days, before and after costs. **OLD is the main number** (no rule was chosen
there); RECENT beside it is "selected period, biased". A matched version uses only rule-days with both kinds. INVERSE shown apart. "The edge was funds" needs OLD D1 below 0 with a range that excludes 0.

## Part 2 — survivors on RECENT (111 looks; a filter on data already seen, not a test)
A rule **survives** if, on the tradable basis: n >= 60 on >= 20 days; avg R > 0 in FIT (to 2025-12-31) and in VALID (2026); equal-day average R > 0; avg R w/o best day > 0; best-day share < 50%.
The list is pushed before any OLD score. If none survives, the 5 with the highest day t are carried as "best of the failures" and cannot give a PASS.

## Part 3 — years not used for picking, scored once (OLD)
Excess = nx R minus the average ETB stock short at the same minute (same floor, exit and cost; rows with fewer than 5 such names dropped from both sides).
**p** = one-sided day sign-flip: T = sum of day totals against 20,000 random sign flips of them, (1 + count) / 20,001. Day t alone was shown to be 3 to 14 times too generous when trades bunch.
- **3a. Survivors (k tests).** Tested only with OLD n >= 60, >= 30 days, effective days ((sum n)^2 / sum n^2) >= 15; the others count in k with p = 1 and cannot pass. **PASS** needs all: avg R > 0; equal-day avg > 0; w/o best day > 0;
  best-day share < 50%; Holm-adjusted p < 0.05 over k; day t >= 1.5; excess > 0 with its own day t >= 1.5; avg R > 0 in 2021-22 and in 2023 to 2024-09 separately.
- **3b. Mechanism classes (7 tests).** The pool's own class labels; rules with OLD n >= 60 on >= 20 days, tested without looking at RECENT survival; a class with fewer than 3 such rules counts with p = 1. Z_d = mean over the class's rules of (day total of the rule / its n), so the sum
  over days is the mean of the rule averages. A class **survives** if: sum Z > 0 with Holm p < 0.05 over 7; w/o best day > 0; best-day share < 50%; equal-day average > 0; excess > 0 with day t >= 1.5; > 0 in 2021-22 and in 2023-24. 95% range from 5,000 redraws of all OLD sessions
  (a rule absent from a redraw is left out of that redraw's mean), plus a weekly-block version.
- **3c. Link.** Rank correlation over rules of RECENT and OLD avg R on the tradable basis, before and after costs, with a day-redraw range. Description.

If a result fails only the excess test, it is worded "market direction, not stock picking".

## Verdict
**PASS**: at least one rule passes 3a. **PROMISING**: no rule passes, but a class survives 3b. **FAIL**: neither; it means "not shown". A class may be called "no useful edge" only if its 95% upper bound is below +0.05R.
Before averages are read, the effect visible with 80% power is printed for each class ((2.45 + 0.84) x SE) and each 3a rule. **UNDERPOWERED** is added to a FAIL if the median class or the median 3a rule needs more than +0.10R.
3a and 3b each run at 5%, so the chance of at least one false PASS or PROMISING is up to about 10%. A PASS is testing-admission evidence only; sessions after 2026-12-23 are the clean check. Nothing here is a seat or a gate on an existing setup (rule 26). A passing rule tagged
"weak" mechanism needs a written reason before it goes to PROPOSALS.

## Part 4 — Live (description, no verdict)
Live shorts 2026-10-06..12-24 from the mcf-data* journals (no Graveyard, LR8 R, duplicates once): fund against stock, by family (Generator / other); how many signals were skipped for borrow. Rule changes in the window named. Never to become a live filter.

## Part 5 — how late can the fill be? (RECENT, 1-minute bars; survivors, or the 5 carried)
Fill at the next minute's open, 1 and 2 minutes later (Live fills land about 1-2 minutes after the bar), 1-minute path. Also without names already down 10% on the day (uptick rule; B28 owns that topic). Listed as looks.

## Counting
111 (Part 2) + k (3a) + 7 (3b), on top of the pool's 66,000. Everything else is description and is labelled so. Three skeptics (rebuild, statistics, meaning) try to break the result before it is written. Later changes go in ADDENDUM.md and are marked post hoc.
