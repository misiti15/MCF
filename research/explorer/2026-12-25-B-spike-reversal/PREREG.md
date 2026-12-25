Educational only — not financial advice

# B11 pre-registration — when the index spikes in the morning, does it reverse or keep going? (Explorer-B, 2026-12-25)

Written before any return after a trigger was read. Research only: no setup, exit, config or ledger change.

**Why:** in B1, two mornings (2025-04-07, 2026-04-02) made most of the "up-day short" profit. The index jumped, then fell back. Is that a repeatable market trade, or two lucky days?

**Two rival stories, both falsifiable**
- *Overshoot:* a headline or a stop run hits a thin order book, price goes too far, and liquidity returns. Then the spike gives back part of its move, and stretched spikes give back more.
- *News:* the spike is real information that slower funds trade into for hours. Then it keeps going.
- *Neither:* price is fair straight after the spike. Then the average is near zero and only the cost is left.

## Data
- 10-year index bars: Alpaca SIP 5-minute bars, SPY and QQQ, raw prices, 2016-01-04..2026-12-23. Full sessions only: the 21 early-close (13:00) days are dropped by name, plus QQQ 2016-02-22 (missing bars).
- The locked block 2024-11-01..2025-02-28 is never requested. The 20-session memory restarts after it.
- FIT 2016-2020, CHECK 2021-01..2024-10, RECENT 2025-03..2026-12.
- Primary sample = FIT + CHECK. RECENT contains the two mornings that raised the question, so it is shown separately, with and without them, and never decides.
- SPY's morning bars were used in other studies (pmdir_1127, wildcard_1127, B4), but not for this question.

## Spike (code/lib.py `events`)
- Move over the last W minutes, starting at 09:50 or later, at a 5-minute bar close no later than 12:00.
- Spike = |move| at least k times the usual move for that clock time (root mean square of the same W-minute move over the prior 20 sessions).
- Move = log change between two 5-minute closes. One event per index per session: the first bar that qualifies. Entry = open of the next 5-minute bar. Everything is known at entry.
- Spike size (used below) = trigger close minus the close W minutes earlier, in dollars. Non-spike day = that index had no spike of the trigger in question.
- Primary: **W = 15, k = 3**. Six wider cells: (W15, k2.5), (W15, k4), (W15, k6), (W30, k3), (W30, k4), and W15 with a plain size of 1% or more.

## Tests (one value per day: SPY and QQQ averaged when both trigger, each from its own entry, also when they point opposite ways)
Reversal return = return against the spike's direction, entry to 15:55 (close of the 15:50 bar), in bp, before costs. Positive = reversed, negative = kept going. All tests use FIT + CHECK and are two-sided.

| # | Question | Statistic |
|---|---|---|
| P1 | Do spikes reverse or continue? | mean reversal return, up and down spikes together, W15 k3, two-sided |
| P2 | The B1 claim: do *up* spikes reverse? | same, up spikes only. From each event's entry-to-15:55 return, subtract the average return over the same minutes on that index's non-spike days of the same calendar year (removes the market's drift), then flip the sign. A day's value uses only its up spikes |
| P3 | Overshoot dose | Spearman correlation of reversal return with the spike multiple (move divided by usual move, no sign) at the trigger, both averaged per day, W15 k2.5 events (more spread in size). Overshoot predicts positive |
| P4 | Shaky markets | average P1 value on shaky minus calm days. Shaky = SPY's 20-day average daily range, through yesterday, is above the median of its last 250 values (`lib.shaky`). Days without that history (before 2017-01-30) are left out |

Holm correction across P1-P4 at 5%. The p-values that go into Holm: HC-robust t for P1, P2 and P4 (P4 with unequal variances), bootstrap by day (10,000 draws) for P3. Shown beside them, not deciding: 10,000 sign-flip draws for P1, bootstrap by day for P2 and P4.
P1 is not adjusted for drift: the market's 11:00-15:55 drift is 2 to 3 bp and up and down spikes mostly cancel it.
Descriptive, no pass route, on the P1 cell: horizons 15 / 30 / 60 / 120 minutes and 15:55; which comes first, half the spike given back or half the spike added (from the trigger close, by 15:55; both in one bar = tie); down spikes alone; per index; per year. Then the six wider cells at the five horizons.

## Setups (24 configs)
{fade, follow} x trigger {W15 k3, W30 k3, W15 k4} x entry {next bar, after price has moved a third of the spike in the trade's direction within 60 minutes} x exit {hold to 15:55, target 1R}; stop = 1.0 x the spike's size from entry (1R).
- Fade trades against the spike, follow trades with it. SPY and QQQ each trade their own spike: at most one trade per index per day, no re-entry. **A day's R = the average of its trades' R** (one or two), and every t, best day and count below is on days.
- "A third" entry: the first 5-minute close, among the 12 bars after the trigger bar, at least a third of the spike size away from the trigger close in the trade's direction; enter at the next bar's open. No such close = no trade.
- Stop and target are measured from the raw entry open and work from the entry bar on. Stop and target in one bar = stop. A gap through the stop fills at the open. Both exits still open at 15:55 close at the 15:55 bar's open. No cost filter, no other filter.
- Engine: mcf Backtester ("Backtester on 10-year index bars"), with its own slippage set to zero and costs LR8 on top of raw fills: 1 bp entry, max($0.01, 1 bp) market exit, max($0.02, 4 bp) stop exit, fee rates of 2026-12-23 on every date. Target filled at its price, and only when traded through by $0.01.
- The two best by FIT day-clustered t (minimum 40 days, positive average) are frozen and pushed, then scored once on CHECK. If only one qualifies, only that one. If none does, the best fade and the best follow are scored for the record and cannot pass. The choice uses FIT setup results only, never P1-P4.
- **PASS:** CHECK net R > 0 with day t >= 2.52 (= sqrt(2 ln 24)); w/o best day > 0 and best-day share < 50% on FIT + CHECK; at least 6 of 9 years (2016-2024) positive. On FIT + CHECK also: positive on SPY-up and on SPY-down days (09:50 to close); above the 95th percentile of 1,000 placebo runs (each trade moved to a random non-spike day of the same index and year, same entry minute, side, exit and stop in %); still positive when entered one bar later; at least 5 days a year on average.
- **PROMISING:** CHECK net R > 0, w/o best day > 0 on FIT + CHECK, P1 has the sign this side needs (fade: positive, follow: negative) in FIT and in CHECK, but at least one PASS line is missed.
- **FAIL:** anything else. State the 95% range of P1 next to the cost, so it is clear which size of move is ruled out.

## Live (description only)
Live arena trades (no Graveyard), LR8 R, opened in the 2 hours after a spike since 2026-10-06, with and against the spike. No verdict from it.

## Counting
4 tests + 6 wider cells x 5 horizons (30) + 24 setups + 19 descriptive cuts of the P1 cell (4 horizons, race, down spikes, 2 indexes, 11 years) = 77 planned. RECENT with and without the two mornings is a sample shown beside, not a cut to choose from. Every later look is counted as post hoc and cannot be a finding.

## Power (from counts and non-spike days only; `code/counts.py`, results/counts.csv)
- 598 spike days in the primary sample (FIT 333, CHECK 265); 251 have an up spike, 383 a down spike. SPY and QQQ spike in opposite directions on 36. P3 has 912 days. P4 has 212 shaky and 327 calm days.
- W15 k3 spikes are common: about 1 session in 4 or 5 per index, with a median size of 37 bp in SPY and 52 bp in QQQ. Spikes of 6x or more: 45 days in SPY over the whole history.
- From the 11:00-15:55 swing on non-spike days (67 bp for the SPY-QQQ average, widened by an assumed 1.3), the average seen with 80% power is about 10 bp for P1, 15 bp for P2 and 21 bp for P4; at the strictest Holm step 12, 18 and 26 bp. P3 sees a correlation of about 0.09 (0.11 at the strictest step).
- The round trip costs about 2 to 3 bp (5 to 6 bp when stopped), so a small tradable effect of 3 to 10 bp could be missed.
- The setup bar is harder: on 265 CHECK days, t 2.52 needs an average of about 18 bp, roughly 0.4R, for 80% power. A FAIL there rules out a large edge, not a small one.
