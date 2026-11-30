# VPRIMARY-1130: a "Virtual Primary" built from the leading setups

*Educational only — not financial advice.* Research and design only. No config, setup, account, assignment or ledger
change, and no orders. Alpaca was used for GET market data only (1-minute bars).

- **Pre-registration:** `PREREG.md` (sha256 in `PREREG.sha256`), pushed as commit 99406bc65b before any book was scored.
  The owner's 11-30 addendum (one-setup accounts) was added to it before scoring.
- **Configs:** 16 (4 selection rules, 4 LATCH-OPEN variants, 2 two-book splits, 6 small-book structures).
  Cumulative count: about 9,920 → **about 9,936**. **Virtual leaders (the pre-registered bar): 0 of 16.**
- **Engine label:** every book number is **E4 "VP-book"**, a one-off simulator built as an extension of
  `research/lockin_1130/engine.py` (booksim lineage). Rule 31 says no new one-off simulators. If the owner wants
  the nightly scorecard, it has to be built into an existing engine (the shadow book or `c3score`) as a reviewed change.
- **Data:** every non-Graveyard live journal: Primary, On Deck, Testing A-F (including Explore 1 and Live Lab), and Gen.
  - Run 1, closed lots, 10-23..11-27: 18,007 lots and 217 setups, 152 of them with at least 20 trades.
  - R is LR8 after costs. A signal that appears in two accounts is counted once (there were 0 such duplicates).
  - Scored weeks are 11-02..11-27: **19 sessions, 4 weeks**.
  - Open marks come from Alpaca SIP 1-minute closes and cover 8,149 of 8,149 symbol-days.

## The answer in plain words (failures first)

1. **No book built from the "leading setups" made money.** All 16 configurations lost. So did the simple sum of the
   same setups and the actual Primary account. Over the same 19 sessions:

   | Book (19 sessions, lot R after costs) | Total R | R/day | Green days | Green 3-day windows | Green weeks | Worst 5 days | Max drawdown |
   |---|---|---|---|---|---|---|---|
   | Actual Primary (journal) | −133.7 | −7.0 | 6/19 | 4/17 | 1/4 | −151.5 | −135.7 |
   | Weekly top 10, one account (T10-SH) | −259.7 | −13.7 | 5/19 | 1/17 | 0/4 | −196.3 | −259.7 |
   | Same top 10, two accounts, least-conflict split (2B-MIN) | −274.6 | −14.5 | 5/19 | 1/17 | 0/4 | −209.3 | −274.6 |
   | Same top 10, longs / shorts accounts (2B-SIDE) | −254.2 | −13.4 | 5/19 | 1/17 | 0/4 | −191.0 | −254.2 |
   | Same top 10, independent sum (no book rules) | **−741.0** | −39.0 | 6/19 | 2/17 | 0/4 | −686.1 | −741.0 |
   | Weekly top 5, one account (T5-SH) | −176.1 | −9.3 | 6/19 | 2/17 | 0/4 | −168.4 | −176.1 |
   | Top 1 setup alone (SB1) | −70.2 | −3.7 | 5/19 | 4/17 | **2/4** | −74.5 | −70.8 |
   | Top 3, one setup per account (SB3-SEP) | −138.7 | −7.3 | 6/19 | 4/17 | 0/4 | −145.5 | −138.7 |
   | Random 10 of the eligible pool, one account (500 draws, mean) | −98.5 | −5.2 | | | | | |

2. **One book vs two books vs the independent sum.**
   - Primary's own rules (the −20R halt above all, then the −2R latch) cut the top-10 loss from −741R to −260R.
     The halt skipped 773 signals, most of them on 11-25.
   - Splitting into two accounts did **not** help. Conflicts between the leading setups are rare:
     - Netting skipped 8 signals out of 1,161 taken lots.
     - Slots skipped 17 signals. Buying power at Primary size never binds before slots do.
     - The mean shared symbol-day rate is 4-6%. Opposite-side overlap is 0-1.3%.
   - Two accounts also mean two −20R halts and twice the slots, so more losing lots get through: −274.6 vs −259.7.
   - On the same bankroll, two half-size accounts would be −137 per $100k of capital. That is the same R per dollar
     at risk, with half the dollars at risk.
3. **Picking last week's leaders was no better than picking at random.**
   - In total R, every rule's book was at the **0.2-24th percentile** of its random-N control. Most were at 1-5%, so
     worse than random.
   - Per lot it was at the 7-39th percentile (−0.17 to −0.35R per lot against random −0.11 to −0.14). The total looks
     worse than random partly because rule-picked setups trade more.
   - This repeats dev_tactics (explore 11-27): the weekly top 10 did worse than the field in 4 of 5 weeks, and
     promoted setups went from +0.190 to −0.197R per trade.
   - A frozen weekly list stops "daily chasing", but it does not create an edge that the records do not have.
4. **Is one setup enough? Not today.** Over 10-23..11-27, 152 setups have at least 20 trades (`singles.csv`).
   - 29 were green in more than half the weeks they traded. 32 have total R > 0. 15 have avg R without their best day
     > 0. **0 have avg R without their best day > 0 and no `1 day` tag.**
   - The medians are a 42% green-day rate, 33% green 3-session windows and 40% green weeks. The median longest losing
     streak is 3 traded sessions, and the worst is 11.
   - The most consistent records are thin.
     - GEN-261027-01 (long): 5/5 green weeks, 42 trades, avg R w/o best day +0.105, but 62% of its R is one day (`1 day`).
     - L3-gap-slope-fromopen-FD: 5/6 green weeks, but its best day is 160% of its total (−0.045 w/o best day).
     - NM-ETF-late-dip-di-long: 4/5 green weeks with total R −4.6.
     Green weeks and green totals are not the same thing.
   - **2-year bench check** (committed bench10 summaries, LIVE-L costs, locked block never read): none of the 11 bench10
     setups is positive in both CHECK and T2.
     - L3-fromopen: −0.063 / −0.120.
     - NM-ETF: +0.041 / −0.037.
     - ST7: +0.093 / −0.097.
     - CWT09-vwaploss: +0.054 / −0.181.
     - The other GEN / NM setups above have no bench10 run.
   - **Small books.** The owner's addendum asked about one setup per account, in 1-3 accounts.
     - SB1 (top 1): −70.2R, 2 of 4 green weeks.
     - SB2 in separate accounts: −83.0R (−41.5 per $100k). SB3 in separate accounts: −138.7R (−46.2 per $100k).
     - In one account the results are identical or close (SB2-ONE −83.0, SB3-ONE −140.7): the top 2-3 never conflicted.
     - Top 3 by green-3-session rate (SB3-G3-SEP): −58.3R, 1 of 4 green weeks, 24th percentile of random. This choice is
       guardrail-flagged under rules 23/26.
     - **The evidence does not support "1-3 independent primary accounts, one strong setup each" now.** No setup is
       strong enough to carry an account alone. Separate accounts only add capital and safety-stack cost; they remove
       no conflict, because there was almost none.
5. **What did help** was trading less. It is descriptive and not proposed.
   - LATCH-OPEN cut every top-N book's loss:

     | Book | Closed-R latch | LATCH-OPEN |
     |---|---|---|
     | T5-SH | −176 | −97 |
     | T10-SH | −260 | −150 |
     | T5-TOT | −153 | −82 |
     | T10-TOT | −218 | −139 |

   - It did this by skipping 2-5x more signals. That matches LOCKIN-1130: nothing tested adds R beyond trading less.
   - **Account R** (dollar P/L ÷ $250) is about 0.27x lot R, because Primary's $4,156 slot cap binds on most lots of
     these tight-stop setups. For example, T10-SH is −70.7 account R against −259.7 lot R. "Full size" in R is
     mostly slot-capped size in dollars.

## Data and rule context
- **Rule changes inside the scored weeks (ledger effective dates):**
  - 11-11: TEAM-6.
  - 11-12: LR8 costs, −20R halt / latch on cost R, half-day flatten, account restructure.
  - 11-16: ROT1.
  - 11-17: TSZ1 (testing half lots; R comparable, dollars not).
  - 11-19: Epoch 1, U9-TGT, EXIT100.
  - 11-20: stop rounding, FOOTRACE-EXIT.
  - 11-21: cost-basis fix.
  - 11-23: ST7 out of Primary, BRAKE-BURST, PSHADOW.
  - 11-27: GYH, ROT-B3, GEN seed.
- **Before (selection window only):** 10-28 Primary size, 10-29 −2R latch, 10-30 testing cost filter.
- **After:** 11-30 AV50 / ETF-STOP50 and the Friday-review-1127 moves.
- Every live figure mixes these regimes. The VP-book applies one fixed rule set to all 19 days.
- **11-25** (one market day) is −85.7R of T10-SH's −259.7R and −470.4R of its −741R independent sum.
  Without 11-25, every book is still negative. T10-SH is −174.1, SB1 −37.4, and actual Primary −91.4.

## Part 1: per-config detail (`out_tables.txt`, `out/results.json`, `out/daily.json`)
Weekly R (W2 / W3 / W4 / W5; `out_weekly.txt`):

| Book | W2 | W3 | W4 | W5 |
|---|---|---|---|---|
| Actual Primary | −33.9 | −44.7 | +4.1 | −59.2 |
| T10-SH | −20.1 | −64.9 | −61.7 | −113.1 |
| T5-SH | −14.7 | −43.7 | −16.4 | −101.4 |
| T5-TOT | −14.7 | −43.7 | +6.5 | −101.4 |
| SB1 | +0.6 | −37.5 | +11.5 | −44.8 |

- **Signals lost per book rule:**

  | Book | Halt | Latch | Per-setup cap | Slots | Symbol cap | Netting | Brake |
  |---|---|---|---|---|---|---|---|
  | T10-SH | 773 | 135 | 132 | 17 | 11 | 8 | 0 |
  | T5-SH | 117 | 65 | 75 | 0 | 7 | 2 | 0 |

  - The netting rule and the symbol cap together cost under 2% of signals in every book.
- **Per-setup contribution** (`results.json` → `per_setup`):
  - The top-10 books are carried by many small losers, not by one setup. The largest contributors are listed per book.
  - The weekly lists were dominated by GEN setups with short records: 4-6 of each top 10.
  - L3-gap-slope-fromopen-FD was #1 in 3 of 4 weeks. It is already in Primary.
- **Avg R/day without the best day:** negative in all 16 configs. No book was positive, so the best-day share is
  undefined everywhere.

## Part 2: conflicts between the leading setups (`out/conflicts.json`)
- **Weekly top 10, pairwise, pre-week data:**
  - Mean shared symbol-day rate: 4.3-5.6%.
  - Opposite-side overlap: 0-1.3%. It shows up in 0-11 pairs of 45 each week.
  - Mean daily R correlation: 0.00-0.23. 2-13 pairs are at or above 0.5. The W5 list was all shorts and moved together.
  - Basket co-days (both setups with more than 10 lots on the same day): 14-47 per week.
- **Final top 10 as of 11-27:**
  - The highest correlations are GEN-261029-06 with GEN-261026-07 (0.92) and GEN-261026-07 with GEN-261023-06 (0.92),
    on only 6-7 shared days.
  - The proposed least-conflict split (`final_split_min`) puts these GEN shorts in different accounts.
- **Conclusion:** the owner's concern about same-ticker clashes is real but small (under 1% of signals).
  - The bigger shared risk is the same-day, same-side factor. The leading setups are mostly shorts that lose together
    on up days.
  - A split by conflict does not remove that factor. A split by side (2B-SIDE) does not either, because W5's list had
    no longs.

## Part 3: single setups (`singles.csv`, `out_singles_summary.txt`)
See the plain answer above. The ranking is in `singles.csv`, sorted by green-week rate, then green 3-session rate,
then total R. Every row carries its `1 day` tag, avg R without the best day, day-clustered t, shrunk estimate and
bench10 CHECK / T2 / FIT where available.

## Part 4: account plan (design; every item is an owner decision, Friday-after-close only)
The evidence says "do not reassign real capital to a virtual leader yet". The plan therefore starts with the scorecard
and only widens testing capacity.

1. **Start scorecard-only.** A nightly Virtual Primary is computed from the journals, with no account change.
   - Every Friday after the close it freezes:
     - the top 5 and top 10 by `SHRUNK_WOBD`;
     - the top 5 by `TOTAL_WOBD` (rule 33);
     - the SB1-SB3 small books.
   - The frozen lists are replayed every night under Primary's rules: one book, two books, and the independent sum.
   - Each line sits next to actual Primary, BASE1 and the random-N percentile.
   - It is reporting only (rule 15), but rule 31 requires it to be built into an existing engine (the shadow book or
     `mcf/report/c3score.py`) as a reviewed change.
2. **Primary stays Primary.** It keeps its 4 setups at full size, because it is the only full-size rehearsal of the
   −2R latch / −20R halt / burst brake.
   - Its unused slots (it holds about 10-17 of 77 lots at peak) are used for exposure only through **Primary shadow
     lanes** (rule 34, PSHADOW): journal-only Primary-rules records for 4-8 rotating candidates, with no orders, slots,
     latch or halt.
   - Real-order guests in Primary would change Primary's record and its halt. That is not recommended.
3. **On Deck becomes a testing account ("Testing G").** It gets equal weight with Testing 1/2 under the rule extended
   to "all testing accounts are equal", and the FOOTRACE-EXIT exit rule instead of EXIT100.
   - It has 400 slots and 150 lots per setup, and arena resource skips are 0.2-2.4%. So it can take about **15-20 more
     setups** at the ~10 lots/day typical of the arena.
   - Candidates: the lowest-rep setups from the footrace and low-rep lists. Its current 10 setups stay.
4. **Grouping rule** for every testing account (soft, never a cap; STOP2):
   - Long and short members of the same mechanism family go to different accounts.
   - Pairs with daily R correlation ≥ 0.75 (the CORR1 / FP-B pairs) go to different accounts.
   - Netting conflicts are under 1%, so no symbol-level grouping is needed.
5. **Extra live reps:** about 15-20 setups in Testing G, plus 4-8 Primary shadow candidates. That is about 20-28 more
   setups with records, against today's 152 with at least 20 trades.
6. **Brief and board.**
   - The brief gets one line: "Virtual Primary wk N: T5 x R / T10 x R (1 book), y R (2 books), sum z R; actual Primary
     w R; random pct p", with the rule-change dates in the window.
   - The board gets a "Virtual Primary" card, fed by a new `docs/live/vprimary.json`, under the leaderboard. It shows
     the frozen lists, the weekly R / green weeks / green 3-session windows / worst 5 days, and the SB1-SB3 lines.
     The figures are labelled E4 and never mixed with live records (rule 7).
7. **Gate from virtual leader to real rehearsal, then to live funds.** The bars are fixed now.
   - **Virtual leader:** the PREREG bar for **4 consecutive frozen weeks**:
     - R/day > 0 and avg R/day without the best day > 0;
     - best-day share under 50%;
     - at least 3 of 4 green weeks;
     - at or above the 95th percentile of its random-N control;
     - every member passing C3-BAR2 on its non-overlap record.
   - **Real rehearsal at full Primary size** (Primary itself, or the TWIN account of the GY-SHADOW-TWIN draft) for at
     least 15 sessions:
     - R/day > 0 after costs, and without the best day > 0;
     - at least 3 of 4 green weeks;
     - max drawdown under 20R;
     - at most 1 halt;
     - live minus VP-book replay within ±0.03R per lot (the rule 21 parity standard).
   - **Live funds:**
     - the rehearsal bar held for 20 sessions;
     - each member's 2-year bench positive in CHECK and T2 after LIVE-L costs and in up and down sessions;
     - the locked block scored once at the rule-18 bar;
     - the owner's yes.
8. **Safety rules are unchanged** in every book: the −2R latch, the −20R halt and the burst brake, plus the Friday
   switches (LATCH-OPEN, HS-SCALE) as they are. The scorecard shows what each one fired, and LATCH-OPEN as a variant.
9. **1-3 one-setup primary accounts: not supported by this evidence** (see Part 3). They stay as SB1-SB3 lines on the
   scorecard and are reconsidered only if a setup passes the virtual-leader bar alone.

**Rules and tools that would need changing** (owner decisions):
- **Promotion = move** (CLAUDE.md 10-20):
  - The scorecard and PSHADOW need no change.
  - A rehearsal account running setups that also trade in testing is a copy and needs the owner's exception. The TWIN
    draft already flags this.
- **`docs/live/assignments.json`** (`python -m mcf.report.assignments`, `tests/test_assignments.py`) is regenerated in
  the same commit as any On Deck → Testing G change or added account.
- **Testing 1 = Testing 2** (CLAUDE.md 10-23) is widened to "all testing accounts are equal", including Testing G.
- **Playing time / ROT rotation** (CLAUDE.md 11-03; rule 24 C3-ROT, ROT2): Testing G joins the arena list in
  `arena_rotation` (config/default.yaml), `mcf/rotation.py`, `docs/live/arena_resources.json` and
  `python -m mcf.report.arena_reps`.
- **Exit rules** (rule 24): On Deck's EXIT100 is replaced by FOOTRACE-EXIT. FOOTRACE / `mcf/report/footrace.py`
  arena lists change with it.
- **Promotion standard** (rule 23 C3-BAR2, rule 40 FP-C): the virtual-leader bar is added as a book-level gate. Rule 23
  says "never choose a book by green-day % or smoothness", so the green-rate small book (SB3-G3) may stay a display line
  only.
- **Ranking** (rule 33): rank by total R. `TOTAL_WOBD` should be the scorecard's headline rank. `SHRUNK_WOBD` was the
  owner's example.
- **Friday epoch** (rule 25, docs/EPOCHS.md): the weekly freeze happens in the Friday-after-close window. Any Primary
  change remains an epoch, judged against BASE1.
- **Rule 31** (no new one-off simulators): the scorecard goes into the shadow book or c3score.
- **Rule 34** (PSHADOW): this is the lane used for Primary-slot exposure. The current list is
  `shadow_setups: [L3-gap-slope-rsi5hi-FD, RW6-ns2-up3-short-FD]`.
- **Rule 37 / docs/PROTECTED.md:** check before touching any protected account key.
- **Low-rep homes** (CLAUDE.md 11-04): Explore 1 / Live Lab are unchanged.
- **CI matrix** (`.github/workflows/trade.yml`):
  - Repurposing On Deck changes only config and names.
  - A new rehearsal or extra primary account needs a matrix entry, keys, a COID prefix, a data branch, and entries in
    `mcf/research/shadow_calib.py` BRANCHES and `mcf/report/footrace.py`.
- **Nightly reporting:** `mcf/report/brief.py`, `mcf/report/daily_post.py` (testing account totals stay out of the
  daily post), `docs/live/index.html`, `docs/live/decisions.json`, and `research/reps2/nightly.py` (a new step).
- **Ledger:** a "process" entry for the scorecard and a "move" entry for On Deck → Testing G.

## Self-check
- **Lookahead:**
  - Each week's list uses only lots dated up to the previous Friday. W1 is not scored.
  - The pool grows from 31 to 117 eligible setups.
  - The final top 10 as of 11-27 (Part 2) is in-sample and only describes conflicts.
- **Replay limits:**
  - Lots are the ones each home account actually took under its own rules: the testing cost filter, no per-setup latch,
    TSZ1 half lots and the split-tape gate in On Deck.
  - So the replay can drop signals but never add ones the home account skipped.
  - Entry order uses the fill minute (decision bars were not in the extracted meta).
  - Open marks use 1-minute closes less the lot's average cost, clipped to [−1.5, +3]R.
- **Small samples:**
  - There are 19 sessions and 4 weeks. One day (11-25) carries a third of most books' loss.
  - The tau / reliability numbers from dev_tactics (3-12% signal per record) mean that no weekly list can be
    distinguished from luck in 4 weeks, in either direction.
- **One-big-day:**
  - Every book is negative, so no book is carried by a single day.
  - Every single setup with avg R without its best day > 0 carries a `1 day` tag.
- **Random control bias:** random setups trade less on average. On a losing field that makes the random total look
  better, so the per-lot percentile (7-39th) is the fairer read: selection by past record ≈ random.
- **Multiple testing:** 16 configs with 0 passes. No configuration was tuned after scoring.

Scripts: `extract.py`, `fetch_bars.py` (Alpaca GET), `vpbook.py`, `simulate.py`, `tables.py`, `singles.py`. Scratch
data (lots, bars) is not committed.

*Educational only — not financial advice.*
