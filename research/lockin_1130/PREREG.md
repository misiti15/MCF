# LOCKIN-1130 — "Lock in gains" blitz, pre-registration

*Educational only — not financial advice.* Research only: no setup, exit, config, account, assignment or ledger change,
no orders. Alpaca: none needed (live marks come from the runner's own poll files on the data branches, read with `git show`).
Written 2026-11-30 ~02:40 UTC (Sun 11-29 ~21:40 ET) **before any score** in this folder was computed. Committed before
`score_*.py` is run; the commit hash is the proof of order.

## Owner question
Sessions climb to a reasonable high (often early), then fall to a big low and rarely come back. Why, and what — tested,
costed — would lock in gains, either as a mechanic on existing setups or as new setups built for it?

## Settled work this builds on (not repeated)
- giveback_1119: 3,836 exit / lock configs (time cuts, breakeven, trails, partials, target caps, clock exits 12-15h,
  SPY-turn exit, day-lock A1-A4 at +5/+8R with 30/50% give-back) — 0 passed. Holding beats cutting; locks = trading less.
- exploration 11-27 outside.md: closed-R profit lock k = 0.25/0.5/1.0 sd — red-day lever only (post-hoc), R = size cut;
  reviewer first-N path control.
- bdi/1128: 73.2R Primary give-back in the week, 61% open winners stopped together; SCP stop-cluster pause and SCB
  breakeven-at-cluster both failed vs random.
- neveragain_1125 / squeeze_1125 / IDXHEDGE (one-shot hedge at −6/−10R, 0/12) / QQQOPEN (09:55 fade/follow, hold/trail).
- No positive per-lot edge after costs; "trade less on bad days" levers are size cuts.

What is new here: (1) a minute-level open+closed anatomy of every account's day with a random-walk null for "why the peak
is early and recovery is rare"; (2) lock mechanics triggered on **open+closed** marks inside the real Primary book engine
on the 2-year bench, with three controls each (earlier day-lock tests used a synthetic lab book or closed-R triggers);
(3) early-clock de-risk (10:15 / 11:00; only 12-15h was tested), house-money sizing and a post-peak side-balance rule
(untested); (4) four new lock-in setups including a post-peak index hedge triggered by the book's *profit* (IDXHEDGE
triggered on losses).

## Data
- **Live:** run 1 journals of Primary, On Deck (testing), Testing A (testing2), Testing B (explore1), Testing C (livelab),
  Testing D/E/F, 2026-10-23..11-27 (no newer session exists at writing), R after LR8 costs (`mcf.costs.cost_r_lr8`).
  Poll marks: polls/<date>/*.jsonl.gz (~1 per minute: realised + open marks, per-lot marks, SPY/QQQ % on the day).
  Open marks before 11-12 carry no cost: the curve subtracts the account's average pre-11-12 lot cost per open lot.
  Graveyard and Gen not used. No Graveyard stats in owner-facing text.
- **Bench:** Primary's 4 setups (L3-fromopen, RW3, RW5, NM-ETF) bench10 candidate lots (regsteer_1126 cand.parquet,
  52,544 lots; LIVE-L costs on shorts, LR8 research on NM-ETF), with 1-minute close and adverse-extreme paths from
  data/cache_hist + cache_fresh (`build_paths.py`). Splits: FIT 2024-10 + 2025-03..09 (170 d), CHECK 2025-10-01..2026-11-04
  (276 d), T2 2023-01..2024-09 (415 d). **Locked block 2024-11-01..2025-02-28 filtered at read and asserted absent.**
- Book engine (`engine.py`, after primshorts_1126 booksim): <= 77 open lots, <= 30 per setup, <= 3 per setup-symbol,
  burst brake 30 entries / 10 min per setup, −2R per-setup latch (closed), −20R halt on realised + open. Decisions at a
  minute close act at the **next** minute's close. Early exits pay the LIVE-L *market* exit cost of the lot (conservative;
  the original exit cost is replaced, not refunded). Tightened stops fill at the stop level, or at the bar close if the bar
  closes beyond it.

## Part 1 — anatomy (descriptive; no configs)
Per account-day (live) and per bench day (P4 book): open+closed R curve per minute; peak time; peak→close give-back;
share of days with peak >= +X that close red; P(the curve regains its running max | it fell D below it) for D in
{0.5, 1, 2} x account daily sd, against a **within-day shuffle null** (1-minute increments permuted, 200 draws) and a
sign-flip null; lag-1 autocorrelation of 5-minute increments; decomposition of peak→close into lots open at the peak
(winners / losers, majority-side share vs the random-minute base rate), entries after the peak, costs, exit reasons;
signed SPY / QQQ move from the peak time to the close and its regression on the give-back; exposure ramp by time of day;
SPY 10:00-10:30 reversal base rate (live window vs the 2-year bench).

## Part 2 — lock-in mechanics on the Primary book (configs counted)
X = k x FIT daily sd of the base bench book (k given per config); live uses the account's expanding sd (>= 5 prior days,
shifted one day). "MTM" = realised + open marks after costs.

| # | Config | Rule |
|---|---|---|
| 1-2 | L1-k0.25, L1-k0.5 | once MTM >= X: no new entries for the rest of the day (open lots run) |
| 3-4 | L2-k0.25, L2-k0.5 | once MTM >= X: every open lot's stop moves up to its after-cost breakeven (mark 0); entries continue; later entries unaffected |
| 5 | L3-k0.25-50 | once MTM >= X, if MTM later falls to 50% of the day's peak: flatten all open lots, no new entries |
| 6-7 | T1-1015, T1-1100 | at 10:15 / 11:00, every open lot marked >= +0.5R is closed (take profits on open winners) |
| 8 | P1 | per lot: half off at +0.5R mark, stop on the rest to breakeven (replication of a settled class on the real book) |
| 9 | H1 | house money: after MTM first reaches X(k0.25), new entries are allowed only while the open risk of post-trigger entries (lots x 1R) <= banked closed R |
| 10 | H2 | house money: from 10:30 every new entry is half size unless the day's closed R > 0 |
| 11 | S1 | side balance: after MTM has been >= X(k0.25), if >= 80% of open lots are on one side, new entries on that side are blocked while that holds |

**Controls (not configs):**
- C1 same-day random cut of equal size: entry rules (L1, H1, H2, S1) — drop the same number of lots (H2: same weight) at
  random among that day's taken lots, 200 draws; exit rules (L2, L3, T1, P1) — the same action at a random minute of the
  same day (among minutes with open lots), 200 draws. Percentile of the actual ΔR within the draws.
- C2 constant size cut: every day's base R scaled by the rule's exposure ratio (lot count for entry rules; lot-minutes for
  exit rules), per split.
- C3 first-N path control: entry rules — each day capped at its first N base lots, N matching total lots removed;
  exit rules — every open lot flattened at one fixed clock time, chosen to match lot-minutes removed.

**Pass (all, on BOTH CHECK and T2):**
1. ΔR/day > 0 with day-clustered t >= 2.0 (family bar for reference: N = 15, sqrt(2 ln 15) = 2.33);
2. >= 90th percentile vs C1, and ΔR/day > C2 and > C3;
3. best day's share of ΔR < 50%; worst-5 days not worse;
4. per-setup: more setups better than worse; largest single-setup worsening reported;
5. winners kept: < 10% of base lots ending >= +1R are cut below +1R.
**Separate, pre-declared "lock-in lever" verdict** (the owner's goal is green days, so this is scored too, not post-hoc):
red days below C1's 5th percentile AND give-back on days with peak >= X lower than C1's mean, on both CHECK and T2, with
ΔR/day not below C2. A rule that passes only this is reported as a red-day / give-back lever, not an R lever.
Also reported for every config: red-day count change, green days, avg green-day R, worst-5, R/week (5 days), the
one-big-day check, give-back on peak days, per-setup better/worse counts with sizes.
**Live replay** (Primary first, then pooled accounts; poll resolution, descriptive only, never a pass input): entry
rules block journal lots entered after the trigger poll; exit rules close lots at the next poll's mark minus an extra
exit cost (half the lot's LR8 cost).

## Part 3 — new lock-in setups (configs counted; scored once on CHECK and T2, FIT reported)
| # | Setup | Rule |
|---|---|---|
| 12 | N1-REVFADE | SPY at the 10:00 close >= 0.40% from the open (either sign): fade it at the next minute; stop = the day's extreme so far (+1 bp); target = 50% retrace toward the open; exit by 11:00. |
| 13 | N2-PEAKHEDGE | on the bench P4 book: once MTM >= X(k0.25) and >= 80% of open lots are short, when SPY closes 0.20% above its low since the book's peak minute: buy SPY sized to the book's FIT short beta (R per 1% SPY per open short lot, estimated on FIT only) x open short lots; exit at the first SPY close back at the trigger low (stop) or 15:55. Scored as R added to the book. |
| 14 | N3-EARLYMOM | SPY move 09:30→09:45 >= 0.25% (either sign): follow at the next minute; stop = the open; target = 50% of the 15-minute move; exit by 10:15. |
| 15 | N4-EARLYFAST | P4 signals entered before 10:30, as a separate sleeve: exit at the first of +0.5R mark, the original stop, or 10:45. Compared lot for lot with the same lots' original R. |
Index costs: LR8-IDX ~2.7 bp round trip plus a stress case (+2 bp per side). R for index trades = (exit − entry) / |entry − stop|.
**Pass:** CHECK and T2 avg R > 0 after costs with t >= 2.0, FIT same sign, best day < 50% of total, stress case > 0;
N2 also: book worst-5 not worse and give-back on peak days lower than without the hedge. Anything promising goes to
research/backlog.jsonl via its gates (never live).

## Counting
15 configs (11 mechanics + 4 setups). Cumulative before this study ~9,790 → ~9,805. Controls and anatomy are not counted.

## Rule changes inside the live window (ledger effective dates)
10-28 Primary size; 10-29 −2R closed latch; 10-30 testing cost filter; 11-11 TEAM-6; 11-12 LR8 costs, −20R halt, LR1
half-day flatten; 11-17 TSZ1 half lots in testing, WB/SPYEXIT exits on copies; 11-19 Epoch 1; 11-20 stop rounding,
FOOTRACE-EXIT; 11-21 cost-basis fix; 11-23 ST7 out of Primary, BRAKE-BURST; 11-27 GEN seed, half-day flatten 12:55.
After the window: 11-30 AV50 / ETF-STOP50 for NM-ETF in Primary and the Friday-review-1127 moves.

*Educational only — not financial advice.*
