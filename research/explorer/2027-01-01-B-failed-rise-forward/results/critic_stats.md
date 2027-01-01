Educational only — not financial advice

# B24 critic (statistics) — attack on PREREG_draft.md (2027-01-01)

Evidence only (rule 26): nothing here proposes a gate, block, day-type switch or filter on shorts.
All numbers below are **Live, LR8 R, seen data only (2026-10-06..12-23, the allowed pickle)**, same T6 sample as the parent (53 sessions, 30,322 deduped trades, 7 failed-rise days, 41 non-event days; parent D = −0.289R reproduced exactly). No trade after 12-23 was read. One Alpaca pull: SPY 5-minute bars 10-06..12-23.
Scratch code: /tmp/claude-0/-home-user-MCF/d8516d0d-06a4-5609-b808-701f681e4c83/scratchpad/critic_stats/var.py, var2.py.

## Verdict on the draft
The design is honest (one statistic, fixed sample, score-once lock) but **it cannot do its job at 8 days**. The noise is the day-to-day swing of the whole short book, not the number of trades, and the draft's thresholds do not reflect it. Main numbers:

| what | value |
|---|---|
| SD of a day's mean short R after the clock, 41 non-event days | 0.30 to 0.39R by clock (0.29 to 0.35R on the 11 ARENA days) |
| SD of D under "no effect" (8 pseudo-event days drawn from the 41 non-event days, real clocks, 17,859 valid draws) | **0.140R** (10 days 0.129, 12 days 0.122, 16 days 0.111) |
| D needed for permutation p <= 0.05 at 8 days | **about −0.23R** (12 days −0.20, 16 days −0.19) |
| Seen D (−0.289R) against that null | z about −2.0; the draft's own permutation on the seen 7 days gives p = 0.019, times 9 cuts = 0.17 |
| Parent's "day t −5.05" and "bootstrap t −3.79" | overstated: they use the small spread among the 7 event days (0.16R), not the 0.37R spread of ordinary days |

## Findings and required fixes

**F1. Power is poor and the −0.10R line is decoration.** At 8 days the p <= 0.05 condition already needs D <= about −0.23R, so "D <= −0.10R" never binds (under no effect, D <= −0.10R happens 24% of the time). Simulated outcome rates for the draft's full rule (shift added to placebo days):

| true effect | 8 days: CONFIRMED / NOT CONFIRMED | 12 days | 16 days |
|---|---|---|---|
| 0 | 3% / 70% | 3% / 71% | 2% / 74% |
| −0.10R | 15% / 40% | 16% / 36% | 16% / 36% |
| −0.15R | 25% / 26% | 29% / 21% | 30% / 20% |
| −0.20R | 38% / 16% | 46% / 11% | 49% / 9% |
| −0.289R (full seen size) | 64% / 5% | 74% / 3% | 80% / 2% |

False-positive rate is fine (about 3%). False-negative rate is the problem: a real −0.15R effect is called NOT CONFIRMED as often as CONFIRMED, and is UNDECIDED half the time. For 80% power at −0.15R about 40 event days are needed (over a year); more days help slowly because ordinary-day noise dominates.
- FIX: print this table in the PREREG (section 6 placeholder: **MDE at 8 days is about −0.35R for 80% power; −0.23R for 50%**).
- FIX: raise the target to **12 qualifying events** (keep the 2027-06-30 latest date; score with what exists, 8 or more = verdict allowed).
- FIX: state in the PREREG that NOT CONFIRMED and UNDECIDED **do not clear the lead**; only "D > 0" or "D > −0.05R with 12+ days" may be written up as "no sign of it".
- FIX: drop the −0.10R clause or say it is non-binding.

**F2. Regression to the mean.** The cut was the most extreme of 9 overlapping cuts. With a no-effect SD of about 0.147R at 7 days, the most extreme of roughly 5 independent looks is expected near −0.17R by luck alone. A rough shrunk forecast for the forward D is **−0.10 to −0.15R**, less after the −2R stop. At that size the draft confirms about 15 to 25% of the time.
- FIX: write the expected forward effect (−0.10 to −0.15R) and the chance of each verdict at that size into the PREREG, so a miss is not read as a refutation.

**F3. Much of the seen effect is a market bet.** SPY rose from the trigger to the close on 5 of the 7 seen event days (mean +0.17%, one day +1.07%). A day's short mean falls about 0.26 to 0.55R per +1% SPY after the clock (correlation −0.50 to −0.62 on non-event days). After adjusting each event day for its own SPY move, the seen D drops from −0.289R to **−0.206R and 3 of 7 days turn positive** (+0.03, +0.04, +0.05). Short and long day means correlate −0.34 to −0.66.
- FIX: promote one SPY-adjusted readout to a named **co-primary description** (not the verdict): D_adj = event-day Y minus the fitted value from a straight-line fit of Y on SPY's clock-to-close return over comparison days, same clock. It cuts the noise about 20% (SD 0.37 to 0.30R) and answers "worse than the market move explains?". Freeze the fit (linear, comparison days in window, one slope per clock) now. Keep the raw D as the verdict statistic.
- FIX: S2 as drafted (per-trade, beta 1) is a second definition of the same thing; keep beta 1, and say which of S2 / D_adj is quoted first.

**F4. Same-clock baseline is not well defined for late clocks.** At the 13:25 and 13:55 clocks, 6 and 11 of the 41 comparison days have under 15 shorts (some have 0 or 1), and a comparison day with one trade weighs the same as one with 300. The draft's minimum applies to event days only (asymmetric selection). In the permutation, draws with an empty pseudo-event are redrawn (1,795 redraws per 20,000 on seen data), which quietly conditions on activity.
- FIX: apply the **same minimum (15 shorts after the clock) to comparison days and to pseudo-event days**, per clock. Seen D with that rule: −0.313R (so not a rescue of the result).
- FIX: replace "redraw" with "assign clocks so every pseudo-event qualifies, else count the draw as invalid and report the share"; or permute clocks only among days qualifying at that clock.
- FIX: say what happens if two events share a clock and if a comparison set has under 10 qualifying days at a clock (proposed: that event's D_e uses the nearest earlier 5-minute clock with 10 or more).

**F5. Exchangeability over time.** Non-event short means drifted by regime: −0.12R (10-06..11-11), +0.03R (11-12..12-01), +0.08R (12-03..12-23). A plain permutation treats all days as interchangeable; if events bunch in a weak or strong stretch, D moves for that reason. On seen data it did not matter (regime-matched D −0.278R; comparison limited to the 10 sessions either side −0.307R), but forward it can.
- FIX: freeze a **time-stratified** comparison as the verdict version: each event day is compared with qualifying non-event days within 15 sessions either side, and the permutation shuffles inside calendar blocks (proposed: blocks of 20 sessions from 2026-12-28 or 2027-01-04). The all-days version becomes a readout.
- Lag-1 autocorrelation of day means is small (+0.10, lag 2 +0.12): no block bootstrap needed, but two events on consecutive sessions should be flagged.

**F6. Forking paths still open.**
1. Day mean is trade-weighted: a burst setup (up to 30 entries / 10 min) can own a day. Setup-equal weighting gives the same seen D (−0.288R) but is a free choice later. FIX: name trade-weighted as the verdict and setup-equal as a fixed readout.
2. "Still below 0 without its most negative day" and "75% of days" at other than 8 events: FIX: give the required count for every n from 5 to 12 in a table (ceil(0.75n)), now.
3. "Near the line" events count: good. But the fallback "build events from stored packs" after a failed reproduction is a second event source. FIX: if the two sources disagree on any forward day, that day is reported both ways and the Alpaca version decides; state it.
4. "No arena account traded (ops log)" exclusion is judged by a person. FIX: define it mechanically (zero Live entries of either side before 10:30 across all accounts, from the entry-time columns only).
5. Count mode reads short counts before scoring. Counts are only weakly related to outcome (correlation with Y −0.15 to +0.12), acceptable, but FIX: log every `count` run (date, who) in results/.
6. 12-28..12-31: the definition was published 12-24 but the statistic, minimum and thresholds were not. FIX: start **2027-01-04**; show 12-28..12-31 only inside S7-style pooled description. Costs about half an event.
7. S7 (old + new pooled) will look strong by construction (7 selected days inside). FIX: label "not evidence" in the table header, or drop it.
8. Window end "close of the session with the 8th (12th) event": fine and outcome-blind; keep it. Do not use "everything up to the scoring date".

**F7. The −2R per-setup stop.** Two effects, both toward zero: losses per setup-day are capped, and setups that lost before the trigger are latched out, so post-trigger shorts come from the morning's survivors. Only 2 of the 7 seen days were under ARENA (D_e −0.30 and −0.06). 
- FIX: add a fixed readout "D on entries by setups not latched at T vs all" is not computable from closed trades alone, so instead report per event day the number of short setups already latched at T (from the journal's latch log, count only) and say plainly that the forward test is of "the effect that survives the stop".

**F8. Dedupe.** The key includes HH:MM, so the same signal filled a minute apart in two accounts counts twice (771 seen shorts become 687 without the setup in the key, 653 at one per symbol per 5 minutes; avg R unchanged at −0.292R). It only changes weights inside a day. FIX: keep the parent's key for the verdict; fix account order as a written list in the PREREG instead of "BRANCHES at scoring time" (accounts can be added or renamed).

**F9. Sign test arithmetic.** Under no effect a placebo D_e is negative only 43% of the time (day means are skewed), so "7 of 8 p = 0.035" is slightly conservative, fine; but the sign test assumes the baseline is known. Keep it as a condition, quote its p from the permutation draws, not from the binomial.

**F10. Missing required column.** Avg R w/o top 2 days for the seen cut: **−0.306R** (703 trades, 5 days; without best day also −0.306R, 719 trades). Best-day share n/a, total negative. Put it in the PREREG's "what was seen" line.

## Seen cut, full row (Live, LR8, 10-06..12-23; LR8 from 11-12, half-size lots 11-17, burst brake 11-23, ARENA −2R stop from 12-02)
Shorts after a failed rise: 771 trades, 7 days, avg R −0.291, avg R w/o best day −0.306, best-day share n/a (total negative), day-clustered t −5.05 (see caveat above; against the ordinary-day spread z is about −2.0), avg R w/o top 2 days −0.306. D vs same clock −0.289R; without its most negative day −0.255R; SPY-adjusted −0.206R.

## Answers to the draft's open questions
1. Start 2027-01-04. 2. Keep 15. 3. 12 events, 8 minimum for a verdict. 4. Drop −0.10R as a condition; keep −0.05R for NOT CONFIRMED only with 12+ days. 5. Fixed end at the Nth event. 6. Yes, comparison days need 15 too. 7. Beta 1.

## Configurations counted
On seen data only: 1 reproduction of the parent D; 1 placebo-null / power grid (4 day counts x 6 effect sizes); 1 permutation p on the seen 7; 8 descriptive variants (regime-matched, ±10-session matched, setup-equal, symbol-equal, comparison >= 15, SPY-adjusted, 2 dedupe keys). Total 11. Forward outcomes computed: 0.

## Problems
- The power numbers assume forward day-to-day spread like 10-06..12-23; the 11 ARENA non-event days are a little calmer (SD 0.29 to 0.35R), which would help slightly.
- The SPY adjustment was fitted on 41 days per clock; slopes are rough.
