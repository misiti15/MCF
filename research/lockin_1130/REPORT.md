# LOCKIN-1130: "Lock in gains" blitz

*Educational only — not financial advice.* Research only. No setup, exit, config, account, assignment or ledger change,
and no orders. Alpaca was used for GET market data only (1-minute bars).

**Pre-registration:** `PREREG.md` (sha256 in `PREREG.sha256`), pushed as commit 3a65dc7066 before any score was computed.
**Configs:** 17. That is 15 pre-registered (11 mechanics, 4 new setups) plus 2 sensitivity variants of L3 (give-back
fraction 0.3 and 0.7, post-hoc, not used for any choice). Cumulative count: about 9,790 → **about 9,807**. Clean passes: **0**.

## The answer in plain words

**Why do sessions peak and then fall, and rarely come back?**
1. **The early high is small compared with a normal day's swing.**
   - On Primary, +0.1% of the account is about **1.8R**. A typical day moves about **17R** (one standard deviation).
   - Primary reached +0.1% on 15 of 25 days, and on 9 of them before 11:00. **5 of those 9 early days closed red.**
   - At 10:00-10:30 Primary holds only about **1.6 lots** on average. The book is not yet built.
   - So a +0.1-0.2% morning is mostly noise. It is not a gain that the book has "earned".
2. **Exposure keeps growing after the high, and each lot loses a little on average.**
   - The average lot loses about −0.16R after costs (settled finding).
   - Primary has about 10 open lots at its peak and up to about **17** later in the day. On the bench it is 8, rising to 16.
   - **48%** of Primary's peak-to-close give-back (−166R of 347R) came from **lots entered after the peak**.
   - Of that, costs were 20R.
3. **The book is one big same-side bet, so its stops come in clusters.**
   - At the peak, 86% of Primary's open lots are on one side. That is the same as at any other minute (88%).
   - The book is always one-sided, not only on bad days. Live Primary is 77% short; the bench book is 99% short.
   - Lots already open at the peak gave back **−150R (43%)**, almost all through stops (−142R).
   - After the book's peak the market moved against it on 57% of peak days live, and on 70-80% on the 2-year bench.
     That market move explains only about **15-25%** of the size of the give-back (r 0.38 live, 0.42-0.49 bench).
     The rest comes from single names.
4. **"Rarely up, down, up again" is mostly the arithmetic of a losing book.** After a drop of one daily swing from the
   day's high, the curve came back to that high:

   | | After a drop of 1 daily sd | Same moves in shuffled order |
   |---|---|---|
   | Live, all 8 accounts | 16% | 18% |
   | Bench CHECK | 12% | 12% |
   | Bench T2 | 2% | 4% |

   - Recovery is about as rare as it would be for the same day's moves in random order.
   - Live, recovery is slightly rarer than chance, because stops cluster, but the sample is small.
5. **The "10:00-10:30 market reversal" hypothesis does not hold up.**
   - The big peaks are late, not early. Of Primary's 13 days with a peak of at least +0.25 sd (about +4.3R), **only 2
     peaked before 11:00, and 9 peaked after 12:00**. On the bench, 89-99% of such peaks come after 11:00.
   - After a first half hour of at least 0.4% in either direction, SPY reverses by 11:00 on only 46-60% of bench days,
     which is a coin flip. Live it was 6 of 9.
   - Primary's peak minute is a median **165 minutes** away from SPY's turning point.
   - Only 11% of Primary's entries come before 10:30. "First-hour shorts" is not what the book is.

**What would lock in gains?** Tested and costed: **nothing adds R beyond trading less.** One family does what the owner
asks, which is to keep more of a good day and turn some red days green: the **account-level profit trigger**
(H1 / L1 / L3). It does this by trading less on days that are already up, so on R it is no better than an equal-size cut.

## Data and rule context
- **Live:**
  - Primary, On Deck, Testing A (testing2), Testing B (explore1), Testing C (livelab), Testing D/E/F.
  - Window 2026-10-23..11-27 (25 sessions; no newer session existed). Graveyard and Gen were not used.
  - R is after LR8 costs.
  - Open marks come from the runner's own per-minute poll files (11-06 on; before 11-12, less the average lot cost).
  - Days before that (10-23..11-05) use 1-minute bars. Those marks are clipped to [−1.5, +3]R; see the self-check.
- **Bench:**
  - Primary's 4 setups (L3-fromopen, RW3, RW5, NM-ETF): 52,544 bench10 lots with 1-minute paths, LIVE-L costs.
  - The base book reproduces earlier studies: CHECK −3.03 R/day, T2 −1.80, FIT −4.23.
  - Splits: FIT (170 days), CHECK (276), T2 (415).
  - **Locked block 2024-11-01..2025-02-28: filtered at read and asserted absent. Never read.**
- **Rule changes inside the live window (ledger):**
  - 10-28: Primary size.
  - 10-29: −2R closed latch.
  - 10-30: testing cost filter.
  - 11-11: TEAM-6.
  - 11-12: LR8 costs, −20R halt, half-day flatten.
  - 11-17: TSZ1 half lots in testing; WB/SPYEXIT exits on copies.
  - 11-19: Epoch 1.
  - 11-20: stop rounding, FOOTRACE-EXIT.
  - 11-21: cost-basis fix.
  - 11-23: ST7 out of Primary, BRAKE-BURST.
  - 11-27: GEN seed, 12:55 half-day flatten.
- **After the window:** 11-30 AV50 / ETF-STOP50 for NM-ETF and the Friday-review-1127 moves.
- Live figures mix all of these regimes. The bench does not.

## Part 1: anatomy (`live_anatomy.py`, `bench_anatomy.py` → `out/live_anatomy_out.txt`, `out/bench_anatomy_out.txt`)

| Account | Days | Total R | Red days | Median peak (R) | Mean give-back (R) | Days ≥ +0.25 sd → closed red | Open-at-peak lots (R) | Entries after peak (R) |
|---|---|---|---|---|---|---|---|---|
| Primary | 25 | −147.0 | 17 | +5.4 | 13.9 | 13 → 5 | −149.5 | −166.0 |
| On Deck | 25 | −646.5 | 17 | +7.0 | 35.0 | 2 → 0 | −261.6 | −587.1 |
| Testing A | 25 | −573.4 | 20 | +4.6 | 34.1 | 5 → 1 | −170.4 | −567.5 |
| Testing B | 16 | −145.2 | 8 | +5.9 | 26.6 | 3 → 1 | −61.0 | −237.1 |
| Testing C | 16 | −352.3 | 10 | +3.1 | 26.3 | 1 → 1 | −139.1 | −270.9 |
| Testing D | 11 | −22.2 | 4 | +8.2 | 15.0 | 9 → 2 | −83.2 | −41.4 |
| Testing E | 11 | −123.0 | 9 | +6.7 | 23.5 | 8 → 6 | −137.4 | −80.5 |
| Testing F | 11 | −314.0 | 8 | +7.2 | 38.3 | 1 → 0 | −131.8 | −270.4 |

- **Entries after the peak are the larger part of the give-back in 6 of 8 accounts.** In the testing accounts this is
  mostly 11-25.
- **Bench (P4 book), days with a peak of at least +0.25 sd** (3.0R):

  | | Days | Closed red | Kept half the peak | Peak before 11:00 | Peak after 14:00 |
  |---|---|---|---|---|---|
  | CHECK | 137 | 49 | 72 | 11% | 51% |
  | T2 | 130 | 32 | 79 | 1% | 64% |

- **Open lots at the peak vs later:** 8.5 vs 16.1 (CHECK) and 3.2 vs 6.3 (T2).
- **5-minute autocorrelation of the curve:** about 0 (−0.01 to +0.02). There is no momentum to ride and no mean
  reversion to wait for.

## Part 2: lock mechanics on the Primary book (`bench_score.py`, `bench_extra.py`, `live_replay.py`)
X = 0.25 × FIT daily sd = 3.0R (k 0.5 = 6.0R). Every rule acts one minute after its trigger. Early exits pay a full
LIVE-L market cost.

### Bench results, ΔR per day vs the base book (CHECK / T2)

| Config | ΔR/day (t) | Same-day random | Constant cut | First-N / fixed-clock | Red days (random p5) | Peak-day close: base → rule (random) | R pass | Lock-in lever |
|---|---|---|---|---|---|---|---|---|
| L1-k0.25 stop entries at +X | +1.21 (2.37) / +0.24 (2.18) | 100 / 100 pct* | +1.12 / +0.29 | +2.14 / +1.59 | 172→138 (168) / 249→232 (244) | 1.53→3.96 (1.25) / 2.43→3.20 (1.93) | FAIL (first-N) | FAIL (T2 below constant cut by 0.05) |
| L1-k0.5 | +0.50 (1.29) / +0.08 (1.62) | 100 / 100* | +0.60 / +0.09 | +2.75 / +1.72 | 172→157 / 249→244 | | FAIL | FAIL |
| L2-k0.25 breakeven at +X | **−0.32 (−2.66)** / −0.02 | 2 / 80 | | | 172→174 / 249→245 | 1.53→0.89 | FAIL | FAIL |
| L2-k0.5 | −0.13 / 0.00 | 66 / 94 | | | | | FAIL | FAIL |
| L3 flatten at 50% give-back after +X | +0.61 (1.07) / +0.19 (1.43) | 100 / 100 | **+1.29 / +0.33** | −0.09 / −0.13 | **172→128 (164) / 249→217 (240)** | 1.53→2.76 (1.23) / 2.43→3.03 (2.43) | FAIL (t, constant cut) | FAIL (below constant cut) |
| T1-1015 winners off at 10:15 | +0.05 / −0.01 | 96 / 6 | | | unchanged | | FAIL | FAIL |
| T1-1100 | −0.01 / 0.00 | 40 / 34 | | | unchanged | | FAIL | FAIL |
| P1 half off at +0.5R, rest to breakeven | +0.01 / −0.05 | | +0.56 / +0.30 | | 172→175 / 249→262 | 1.53→0.81 | FAIL | FAIL |
| **H1 house money** | **+0.97 (2.30) / +0.17 (2.06)** | 100 / 100* | +0.82 / +0.16 | **+2.48 / +1.72** | **172→159 (167) / 249→240 (243)** | **1.53→3.49 (2.07) / 2.43→2.98 (2.49)** | FAIL (first-N) | **PASS** |
| H2 half size after 10:30 unless green | +0.83 (3.49) / +0.63 (5.17) | (weight) | +1.52 / +0.94 | +2.48 / +1.34 | 172→185 / 249→272 (worse) | 1.53→0.48 | FAIL | FAIL |
| S1 side balance after +X | +1.18 (2.34) / +0.22 (2.10) | 100 / 100* | +1.03 / +0.23 | +2.29 / +1.59 | 172→140 / 249→234 | 1.53→3.90 / 2.43→3.14 | FAIL (first-N) | FAIL (T2 below constant cut by 0.01) |

\* The pre-registered same-day random cut for entry rules is biased in the rule's favour. Locked days are selected for
their good early lots, so a random cut on those days removes winners. Outside.md's reviewer said the same. That is why
the first-N cap, the constant cut and the placebo below decide.

**Post-hoc time-matched placebo** (added after the first run; `out/bench_extra_out.txt`). The same action at the same
clock minute, applied to days where the rule did not fire. Excess per fired day, CHECK / T2:

| Rule | Excess per fired day, CHECK | Excess per fired day, T2 |
|---|---|---|
| L1 | −0.75 (t −0.76) | −0.24 (t −0.68) |
| L3 | −0.93 (t −0.73) | +0.43 (t +0.69) |
| S1 | −0.72 | −0.35 |
| H1 | −1.24 (t −1.50) | −0.47 (t −1.73) |

None beats "do the same thing at that time on any day". This repeats giveback_1119 A1/A4 on the real book.

**Winners skipped or cut** (base lots that would have ended at +0.5R or better), CHECK / T2:

| Rule | CHECK | T2 |
|---|---|---|
| H1 | 23% | 7% |
| L1 | 33% | 14% |
| L3 | 44% | 19% |

So L3 breaks the owner's 10-19 rule ("not so restricted we are scared to stay in trades").

**H1 (the only pre-registered lock-in-lever pass), full read:**
- **Weekly R:** CHECK −15.1 → −10.3 (+4.9/week); T2 −9.0 → −8.1 (+0.9/week).
- **Green days:**

  | | Green days | Average green day |
  |---|---|---|
  | CHECK | 104 → 117 | +7.90 → +5.29R |
  | T2 | 166 → 175 | +3.34 → +2.99R |

  It gives up some of the right tail.
- **Worst 5 days:** CHECK −178.1 → −156.4; T2 unchanged at −122.0.
- **One-big-day check:** best day 14% (CHECK) and 20% (T2) of the gain; ΔR without the best day is +0.84 / +0.14 R/day.
- **Per setup (Remedies rule):**
  - CHECK: 4 better, 0 worse. L3 +128.7R, RW5 +73.8, RW3 +65.4, NM-ETF +0.9.
  - T2: 3 better, 1 worse. L3 +35.1, RW3 +20.1, RW5 +19.5, NM-ETF −3.1.
  - Largest worsening: NM-ETF −3.1R on T2.

**L3 robustness:**
- A 1-minute later fill gives +0.63 / +0.19 R/day.
- An extra 0.05R cost per flattened lot gives +0.35 / +0.11.
- By halves: CHECK +0.92 / +0.31; T2 +0.42 / **−0.04**.
- Give-back fraction 0.3 / 0.7 gives +0.63 / +0.74 (CHECK) and +0.18 / +0.23 (T2).
- Per setup on CHECK, RW3's gain is a `1 day` record (best day 105% of its total).

### Live replay (descriptive; days with at least 5 prior sessions; `out/live_replay_out.txt`)

| | Primary, 20 days: ΔR | Best day share | Red days | Worst 5 | All 8 accounts, 100 account-days: ΔR | Red days |
|---|---|---|---|---|---|---|
| L1-k0.25 | +79.1R | **51% (`1 day`)** | 14 → 11 | −151.5 → −104.7 | +866R (best 42%) | 68 → 57 |
| L3-k0.25-50 | +79.2R | **54% (`1 day`)** | 14 → 9 | −151.5 → −72.3 | +840R (47%) | 68 → 50 |
| H1 | +75.2R | 47% | 14 → 11 | −151.5 → −104.7 | +838R (43%) | 68 → 60 |
| L2 / T1 / P1 | −19 to +17R | — | flat or worse | — | −6 to +51R | — |

- Per account the effect is mixed.
  - On Deck: +363 to +386R, but 97-100% from one day (11-25).
  - Testing F: +293 to +305R, 87-89% from one day.
  - Testing B: −5 to −57R. Testing D: −5 to −11R. Both are worse.
- A constant cut of equal size gives +54 to +64R on Primary and +688 to +741R pooled.

## Part 3: new lock-in setups (`newsetups.py` → `out/newsetups_out.txt`)

| Setup | FIT | CHECK | T2 | Live 10-23..11-27 | Stress cost | Verdict |
|---|---|---|---|---|---|---|
| N1-REVFADE: fade a ≥ 0.4% SPY first half hour at 10:01, 50% retrace target, out by 11:00 | +0.29R (n 27, t 1.11) | +0.27 (33, t 0.83; best day 63%) | +0.31 (24, t 0.97) | +0.29 (11, t 0.52) | negative in every window | FAIL. Same sign in all 4 windows; parked in the backlog |
| N2-PEAKHEDGE: buy SPY at the market's turn after the book's peak, sized to the FIT beta (−0.83R per 1% per short lot) | +1.23 per firing (in-sample) | −0.07 (108 firings) | −0.17 (94) | — | −0.45 / −0.35 | FAIL. Worst-5 and peak-day close unchanged |
| N3-EARLYMOM: follow a ≥ 0.25% SPY first 15 minutes, fast target, out by 10:15 | −0.03 | −0.18 (40, t −1.74) | −0.33 (31, t −2.85) | −0.01 (12) | — | FAIL |
| N4-EARLYFAST: P4 lots entered before 10:30, exit at +0.5R or 10:45 | −0.08 | −0.09 vs original +0.03 per lot | −0.08 vs original −0.08 | — | — | FAIL |

## Verdict and proposals

**Why (one line):** the morning high is made on a few lots and is small next to the day's swing. The book then keeps
adding same-side lots that lose a little on average after costs, and those lots get stopped together. So the expected
path after almost any high slopes down, and a random path with that drift rarely climbs back.

**Ruled out (do not re-propose without a new mechanism):**
- breakeven-at-profit (L2);
- early-clock winner exits (T1 10:15 / 11:00);
- partial at +0.5R (P1, settled class);
- "half size unless green" (H2, a pure size cut);
- the post-peak index hedge (N2);
- early SPY momentum with fast targets (N3);
- an early fast-target sleeve of the book's own signals (N4);
- side balance (S1). It is the same as L1 on a book that is 99% short.
- Not tested, because already settled: ratcheting or chandelier trails, flatten-a-fraction (giveback_1119: 0 of 3,836
  configs).

**Top proposals**
1. **LOCK-SHADOW** (log-only, can start any time and changes no rule).
   - **What it logs:** a nightly would-have record on every account (Graveyard excluded from owner text) for H1 and L3.
     L1 (open+closed) comes alongside the existing outside.md PROFIT-LOCK idea.
   - **Logged each night:**
     - trigger time;
     - lots skipped or flattened;
     - ΔR;
     - red → green flips;
     - peak-day close.
   - **Controls logged:** a same-day random cut, a first-N cap of equal size, and the time-matched placebo.
   - **Success after 20 sessions** (about 12-28), on Primary and pooled. All of:
     - red days below the random p5;
     - ΔR not below the constant cut;
     - best day under 50%;
     - H1 cuts no more than 15% of +0.5R winners.
   - **Expected:** 0R now. If H1 were adopted later, the bench says about **+1 to +5R a week on Primary**, all from
     trading less on days already up. Red days fall by about 1 a month (CHECK 13 / 276 days). The average green day
     shrinks by 10-33%.
2. **Owner decision, only if more green days is wanted as a goal in itself:** H1 in Primary at a Friday epoch, after
   the shadow passes.
   - The card must say it is a size cut on good days, not an edge.
   - The first-N cap (an exposure cut on every day) gives more R: +2.5 / +1.7 R/day on the bench.
   - **Conflict to settle first:** the playing-time rule (11-03) forbids in-session throttling in Primary and Testing.
     H1 and L3 block entries in-session (on up days). The owner must say whether profit locks, like loss stops, sit
     outside that rule.
3. **Reporting change (no R):** in the intraday brief or dashboard, show the account's curve against a daily-sd band.
   - Add the line: "+0.1% before 11:00 ≈ 1.8R ≈ 0.1 of a normal day's swing; 5 of 9 such Primary days closed red."
   - The early high is not a gain the book can lock in, and seeing that stops the "it was up and then plummeted" read
     from driving rule changes.
   - The only route to days that stay green remains a setup with a positive edge after costs.

**Backlog** (`research/backlog.jsonl`, all `parked`): `lockin-1130-house-money-lock` (H1), `lockin-1130-spy-revfade`
(N1) and `lockin-1130-lineage-finding` (all 17 configs).

## Adversarial self-check
- **Lookahead:**
  - Triggers use the open+closed curve up to minute t, and actions fill at the close of t+1.
  - X comes from FIT only. Live X uses an expanding sd shifted one day.
  - N2's beta is FIT-only. FIT results are in-sample for N2 and look much better (+1.23 per firing), which is why
    only CHECK and T2 count.
  - No minute after the decision is used, except the original exit of lots left alone.
- **Leakage:** the locked block is asserted absent at load in every bench script.
- **The size-cut explanation (the main threat), checked three ways:**
  - Every positive ΔR is matched or beaten by a constant cut, a first-N cap or the time-matched placebo.
  - H1's lever pass rests on the red-day and peak-day-close tests, not on R.
  - The pre-registered same-day random control is biased for entry rules, and this report says so; it is not used as
    evidence.
- **Post-hoc parts, labelled:**
  - the time-matched placebo;
  - the +0.5R winners threshold (the pre-registered +1R found no lots, because targets net of cost sit below 1R);
  - the L3 fraction sensitivity (2 counted configs);
  - the clip of bar-based live marks to [−1.5, +3]R. I added it after seeing a bad 88R peak on Primary 10-26 from
    bar marks. It changed Primary's give-back total from 441R to 347R. The conclusions are unchanged before and after.
- **Small samples:**
  - Live is 20 eligible days per account (6 for Testing D-F).
  - Primary's L1 and L3 live gains are `1 day` records (51% / 54%).
  - The live recovery table has only 17-65 events.
- **Simplifications:**
  - The bench book has no LATCH-OPEN and no freed-slot reuse.
  - After a trigger, the latch and caps are not re-run. This holds for the rule and its controls alike.
  - Live marks are about 1 per minute. Before 11-12 they carry an average cost.
  - Index stops are tested on 1-minute closes.

## Files
- **Code:**
  - `build_paths.py`: bench lots + paths.
  - `bench_base.py`, `engine.py`: book.
  - `mechanics.py`
  - `bench_score.py`: pre-registered scoring.
  - `bench_extra.py`: post-hoc checks.
  - `bench_anatomy.py`
  - `extract_live.py`, `fetch_live_bars.py`, `live_common.py`
  - `live_anatomy.py`
  - `live_replay.py`
  - `newsetups.py`
  - `pathstats.py`
- **Outputs:** `out/*.txt` and `out/*.csv`. Scratch data (paths, polls, bars) is not in git and was deleted after the run.

*Educational only — not financial advice.*
