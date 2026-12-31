Educational only — not financial advice

# KQ-08 DISPATCH — mutual-information triage at 60 minutes (dispatcher / dedup, 2026-12-31 about 10:40-11:30 ET)

Research only. Nothing scored, no outcome read, 0 configurations tried. Market was open while this was written:
0 Alpaca requests, 0 bar downloads, 0 journal reads. Two read-only GitHub REST calls (release list, asset list of
`bars-2026-12`). Web: arXiv, Robot Wealth and Quantpedia reachable; PLoS, PNAS, JMLR, NCBI and readthedocs blocked
(see SOURCES.md). Nothing committed by this stage. Code read with `git show` on
`origin/claude/intraday-trading-system-witis4`; `/home/user/MCF` not touched.

## Verdict in 8 lines

1. **PROCEED, but NARROWED. Overlap about 50%: question 1 (is there direction at 60 minutes?) is about 70%
   answered; question 2 (is an MI ranking a good, stable, cheap triage tool?) is 0% answered.** Not a rule-26 topic.
2. **Loud flag on question 1.** "Any-shape" screens for direction at 60 minutes have already been run three ways:
   banded scans (bands = any shape, by clock window), tree models, and boosted stacks. All null:
   `research/swarm_1207` (1,732 intraday band triggers x next-60-min direction, 0 pass; 48 direction stacks /
   votes / models, 0 pass), `research/primitives/primitives` (the 29 METRIC_MAP metrics x deciles x 5 clock
   windows x side, 12,030 configs, holdout fail), `research/turns_1130` (92 indicator tests + trees, best
   direction AUC 0.52), KM-01 (boosted model on 30 entry facts vs the signed 60-min move, Live: +0.027, day t 1.24).
   An MI screen that finds "no direction" adds little. Do NOT re-ask "is there direction" as the headline.
3. **What is genuinely new (three things).** (a) Nobody has put every feature on ONE population with ONE dependence
   number, a session-level null and a stated detectable size (prior nulls are scattered over populations, labels and
   bracket exits). (b) Nobody separated direction information from size information in the signed move: MI with the
   signed move is NOT direction (a volatility feature changes the spread of the signed move and scores high with no
   side in it). (c) Nobody has measured whether ANY feature screen's ranking on earlier dates predicts later dates
   (rank stability), for MI or for the plain rank-correlation screen MCF uses.
4. **Sharpest form.** Primary = the TOOL test (question 2), anchored on the SIZE target where real signal exists
   (the Fable review of 12-26 said: "KQ-08 mutual-information triage (keep only with the size target)",
   `research/kestrel/fable_review_1226/REVIEW.md` line 169, listed under low priority). Secondary = direction, asked
   only as "direction information beyond size": I(X; sign | size) by the chain rule, on market-adjusted moves, with
   a planted positive control and a cost bar in nats.
5. **KQ-04 is in flight on the same outcome.** `runs/2026-12-30-KQ-tod-vol-norm` (PREREG + BUILD committed, not
   scored) reads the signed 60-min move (`fwd60_r`) on HOLDOUT 2026-07-01..12-23 for 3 signed quantities (move from
   open, 15-min return, VWAP distance) with per-session Spearman. KQ-08 must not redo those 3 as rank tests, must
   not use any KQ-04 result in its design, and must disclose the shared block.
6. **Indicator Explorer (I1-I20, theirs to 2027-01-06)** scores each indicator at the NEXT-BAR horizon (3-min bars,
   Hunch universe). KQ-08 is the 60-min cross-feature screen; it gives no per-indicator "efficiency" verdict.
7. Population: liquid universe x 5 decision times (KQ-01 grid), about 3.5M eligible rows on 425 full sessions; a
   second, separate population = Live lots. Features: about 80 (the 32 METRIC_MAP items + the rest of the 86-item
   arena indicator library + 8 range / clock facts from KQ-01 / KQ-04). Splits: section 5.
8. Main risks: no untouched block exists (section 5); KSG noise floor is above the expected effect (section 4);
   session clustering; the stored frames are gone and must be rebuilt with a parity check (section 6).

---

## 1. Dedup map: every prior measurement of feature -> next-hour move

Searched: REGISTRY.md, KNOWLEDGE.md sections 2-8, `research/explorer/TOPICS.md` + `INDICATORS.md`, all 211
`research/` folder names, NOTES / REPORT headlines, `research/backlog.jsonl` titles. Word search for "mutual
information / Kraskov / KSG / maximal information / distance correlation / transfer entropy": **0 MCF studies**
(only the REGISTRY row, the Fable review line, and one outside paper summary in `outsider_1222/SOURCES.md`).

### 1a. Size (how far) at about 60 minutes: well covered, real, direction-free

| prior | population / window | features | method | result |
|---|---|---|---|---|
| KQ-01 `runs/2026-12-27-KQ-vol-forecast` | ~2,350 eligible names x 5 times, 310 DEV + 115 holdout sessions (2025-04..2026-12-23), bar study | 24 range forecasts + 5 baselines | QLIKE, walk-forward | PASS: HAR blend 19-21% better than time-scaled ATR14 (t 9.3); clock = 54% of the gain; rank corr 0.826 |
| `research/turns_1130` | 180,231 intraday stretches, 1,226 + 469 names, FIT / CHECK / T2 | speed, stretch, clock, volume | AUC | big move AUC 0.73-0.77 |
| `research/swarm_1207` | 465-1,180 names, 2021..2026-12-03, hourly snapshots | 6,452 patterns, 313 stacks | hit rate vs base, z | 187 RELIABLE, all size / travel |
| `research/movehunt_1209`, `movehunt_1127`, `overnight_1207/OV-06` | 09:50 who-moves | gap, opening range, volume, ATR%, earnings | list precision | WHO 2-17x chance |
| KM-01 | 34,811 Live lots OOS | 30 entry facts | boosted model | abs(score) vs abs(move) +0.068, t 4.46 |

Size at 60 minutes is NOT re-asked. It is used here as the positive control and as the tool-test target.

### 1b. Direction (which way): every prior measurement, its shape coverage and its power

| prior | horizon | population | features | shape coverage | result | power / note |
|---|---|---|---|---|---|---|
| `swarm_1207/A_intraday` | **next 60 min**, rest of day, next day | 465-1,180 names, T3 2021-22 / T2 2023-24 / X 2024-09-16..2026-12-03, hourly snapshots | 21 families, 206 band triggers (hourly move in % and ATR, open drive, ...) + 84 layers | bands (any shape); snapshot times fixed; layers = interactions | **0 of 1,732 direction configs; 0 of 48 direction stacks / votes / logistic / boosting** | bar 3.86; boosting 10% -> 89% in sample, ~50% after |
| `research/primitives/primitives` | bracket R (+-1R, +0.5/-1, +1/-0.5; exit 15:55), not a fixed 60 min | 1,226 names, 5-min bars, train 2026-06-30..08-25 (40 s), valid 08-26..09-15 (14 s) | **the 29 METRIC_MAP metrics + 3 flags** | deciles + 5% tails x **5 clock windows** x side (any shape AND clock interaction) | 16 finalists (15 one gap family at 13:00), all FAIL on holdouts (09-16..10-05 and Apr-Jun 2026) | 12,030 configs; 14 valid days = low power; bracket label mixes size and side |
| `research/setups2` (swarm 10-06) | bracket R | same frame, 68 sessions | layered masks of the same metrics | ~855,600 configs | 1 survivor (`volume_flip_1`, +0.138R test) | search, not a screen |
| `research/turns_1130` | 15 / 30 / 60 min after a 1-ATR stretch | 180,231 events | RSI 2/5/14, VWAP reclaim, wicks, MACD, Bollinger, stochastic, volume | 92 indicator tests (fifths), logistic + tree | turn vs continue best AUC 0.52; best fifth 49-51% vs 47-48% base; 0 of 92 positive after costs | conditional on a stretch only |
| KM-01 `runs/2026-12-28-KM-move-target` | **signed 60-min move** after entry | 34,811 Live lots OOS, 36 sessions 2026-11-04..12-24 | 30 entry facts + family | boosted trees (any shape, interactions) | **+0.027 per-session rank corr, day t 1.24** (bar 2.22); SPY-adjusted +0.008 | detects >= 0.07 at 80% power; selected population (lots only) |
| Kestrel-M v0 / `steady_1201/model`, `round5` | R after costs | Live lots; 164 names 5-min | 30 facts; multi-feature | boosted / logistic | no lift (+0.015, t 0.59); 0 of 8; AUC 0.49-0.53 | R label, not move |
| `movehunt_1209`, `gapnews_1127`, `overnight_1207` | 09:50 -> 90 min / close | top movers | fromOpen, VWAP distance, sector-relative, SMA20 distance | best bins | ~1.2 : 1 at best; FAIL | top movers only |
| KH-04 / KH-05 / KH-06 (12-30, 12-31) | 09:51 / 12:01 -> close | repeat / afternoon / down movers, 141 holdout sessions 2026-06-01..12-23 | prior-move side, morning-move side | matched-name excess | −0.0019 ATR (t −0.57; 0.033R ruled out); −0.0027 ATR (t −0.42; 0.05 ATR ruled out) | list members only |
| KH-02 / KH-03 | 60 min after a news stamp / bitcoin shock | headline names; crypto stocks | event flag | matched control | no direction; −0.079R / −0.085R after LR8-strict | event studies |
| `research/hunch`, Indicator Explorer I1-I9 | next 3-min bar (1-3 bars) | 100-200 names | each indicator family | log-loss lift | +0.50 pp over always-down (day t 1.24); I1 VWAP WEAK | horizon <= 9 min: different question |
| KQ-04 (in flight, unscored) | **signed 60 min** (`fwd60_r`, market-adjusted) | ~2,400 names x 31 times, same sessions as KQ-01 | move from open, 15-min return, VWAP distance, bar range | per-session Spearman, top-10% continuation | pending | rank only; 3 signed features |
| Compass / PMDIR / day-type | SPY direction | index | readings | — | no edge beyond drift | index, not cross-section |

Read-out. Direction has been screened with any-shape tools (bands, trees) on the METRIC_MAP metrics and on price-path
families, at or near the 60-minute horizon, and is null each time. What those nulls do NOT give: one population,
one label free of bracket geometry and of size, a common unit of dependence, a session-level null, and a power
statement per feature. The primitives scan is the nearest: same 29 metrics, any shape, by clock. KQ-08 differs in
label (fixed 60 min, market-adjusted, size taken out), population (full liquid universe, 425 sessions vs 54), and
in asking about the screen itself.

### 1c. Screen stability (question 2): nothing prior

Nearest: `outsider_1222` (setups: fit vs check Spearman −0.16), `decay_1222` (a Live record does not predict its
future), `src_value` (2-year sources weight 0), primitives (131 train + valid survivors, finalists failed the
holdout). All are about setups or configs, none about whether a FEATURE ranking carries over, and none compares two
screening statistics. Generator thresholds (`mcf/research/generator/screen.py quantile_table`) are pooled quantile
cuts, never ranked by a dependence measure. **New.**

## 2. What this run should NOT do

- Not re-derive "size is predictable" (1a) or "the clock explains most of it" (KQ-01) as findings.
- Not report MI(feature; signed move) as direction evidence. Report its two parts (section 3).
- Not redo KQ-04's 3 signed quantities as rank tests, and not look at any KQ-04 output.
- Not give next-bar or per-indicator efficiency verdicts (Indicator Explorer's queue).
- Not turn a top-ranked feature into a setup, a filter or a gate (rule 26: gates on proven setups, live per-setup
  filters from short samples). A survivor is a registered follow-up row, nothing more.
- Not fit a multi-feature model (KM lane). Pairs (feature x clock, feature x size state) only.

## 3. The sharpest version of the question

**Label.** `y` = market-adjusted signed move over the next 60 minutes from the first 1-minute open after the
decision (KQ-04 convention: a different print from the trigger's close, so no bid-ask bounce), minus the median of
the same quantity over eligible rows of the same session and decision time, divided by an EXPECTED range known at
the decision (KQ-01's harder baseline: ATR14 + own hour + opening range), not by ATR14 alone. Then
`size = |y|`, `side = sign(y)`. Since y and (size, side) carry the same information,

    I(X; y) = I(X; size) + I(X; side | size)        (chain rule, exact)

"Direction information beyond size" is the second term. A feature can also be scored on I(X; side) alone.

**Q2, the tool (primary).** For each of about 80 features, on consecutive date blocks: does the block-k ranking by
MI predict the block-(k+1) out-of-sample information gain (rank correlation across features, top-10 overlap),
better than the block-k ranking by |per-session Spearman|, and at what compute cost? Three targets: size (positive
control, real signal), side | size (the hard one), and a session-shifted outcome (negative control, must rank at
chance). Where the two screens agree on the ranking, the cheaper one wins: "MI adds nothing over rank
correlation" is a valid, useful result.

**Q1, direction (secondary, pre-bounded).** Does any feature, alone or crossed with the clock (5 times) or with
the size state (expected-range third), carry side information beyond size that (i) beats a session-level null at
the family-wise bar, (ii) persists out of sample as a POSITIVE log-loss gain per session (train-fitted bin
frequencies scored on later sessions: one number per session, so day-clustered t, w/o best day, w/o top 2 and
best-day share all exist), and (iii) is big enough to matter. "Big enough" in nats, from KNOWLEDGE section 2's
break-even side accuracies with a 1R stop (52.9% LR8, 56.2% LR8-strict, 59.5% at the quote), dispatcher arithmetic
for PREREG to re-derive:

| effect | information (nats) |
|---|---|
| rank correlation 0.02 / 0.027 (KM-01) / 0.045 / 0.07 / 0.10 | 0.0002 / 0.00036 / 0.0010 / 0.0025 / 0.0050 |
| side accuracy 51% / 52% on ALL rows | 0.0002 / 0.0008 |
| side accuracy 52.9% / 56.2% / 59.5% on all rows | 0.0017 / 0.0077 / 0.018 |
| the same accuracy in one decile of the feature only (other 90% uninformative) | 0.00017 / 0.00077 / 0.0018 |
| movehunt's best bins (1.2 : 1 = 54.5%) if they held on 5% of rows | 0.0002 |

So the direction effects MCF has ever glimpsed sit at about 0.0002-0.0004 nats, and a tradable one-decile effect at
the quote needs about 0.002. The study must show, with a planted signal, that it CAN see 0.0002 and 0.002; then
"nothing above X nats" is a bounded null instead of one more unbounded one.

## 4. Method notes for the PREREG author (from SOURCES.md)

- **Primary estimator = quantile-binned (rank / copula) MI**, feature in 10 equal-count bins fitted on the training
  block, target in 2 (side) or 3-5 (size) bins, Miller-Madow bias correction. Under independence 2N x I is
  chi-square with (bins_x − 1)(bins_y − 1) degrees of freedom, so the noise floor with 1M independent rows is about
  0.000002 nats; even at a design effect of 20-50 it is far below 0.0002. From memory: verify by simulation.
- **KSG (k-nearest-neighbour) as a cross-check on a subsample only.** Its standard error is roughly 0.01 nats at
  10,000 rows and shrinks with the square root of N (from memory): about 0.001 at 1M rows, ABOVE the expected
  effect. It also breaks on ties (27% of 1-minute bars have high = low; RSI = 100; flags; `vwapReclaim` −1/0/1).
  Discrete features and the side target need the Ross / Gao mixed estimators or plain contingency tables.
- **Null = move whole sessions, never rows.** KNOWLEDGE section 7: a shuffle inside a session keeps the session mix
  (13 of 30 refits at day t >= 2). Use a within-symbol session shift (each symbol's outcomes taken from a session
  >= 20 sessions away, same decision time), >= 200 draws for the family maximum, >= 30 for any single statement.
- **Score by session.** Out-of-sample information gain = mean per-row log-loss improvement of predicting the target
  bin from the feature bin with training-block frequencies, averaged per session. It can be negative.
- **Positive control.** Plant side signals of 0.0002 / 0.0005 / 0.002 nats (monotone, U-shaped, and clock-only-at-
  14:30) on real feature rows of DEV; the screen must rank them in the top 5 before any real feature is read.
- Multiple testing: every statistic row counted (about 80 features x 3 targets x 2 screens x marginal / by-clock /
  by-size-state, about 1,400 rows: sqrt(2 ln N) about 3.8), Benjamini-Hochberg inside the direction family.

## 5. Splits and what has already been read on them

Stored packs (section 6): 2-year history bars 2025-03-03..2026-10-05 and Live session bars 2026-10-06..12-30.

| block | dates | full sessions | prior reads of a signed forward move on these dates |
|---|---|---|---|
| warm-up | 2025-03-03..04-21 | 35 | none (trailing features only) |
| DEV-FIT | 2025-04-22..2025-12-31 | 173 | KQ-04 analysts (DEV, 3 quantities), swarm_1207 window X, 2-year backtests |
| purge | 2026-01-02..01-08 | 5 | — |
| DEV-VAL | 2026-01-09..2026-06-30 | 118 | same; primitives holdout "Apr-Jun 2026" (bracket R, 1,226 names) |
| purge | 2026-07-01..07-08 | 5 | — |
| **HOLDOUT** | 2026-07-09..2026-12-23 | **115** (62 2-year tier + 53 Live tier) | see below |
| forward | 2026-12-28.. | 3 so far (12-28, 12-29, 12-30) | none: too few; reserved for frozen re-scores (KQ-15, KQ-17) |

- Same blocks as KQ-01 / KQ-04, so panels and purge flags line up. The 60-minute label never crosses a session, so
  the purge only guards trailing features (20-60 session windows): 5 sessions as before.
- **The holdout is not untouched, and no untouched block exists before 2026-12-28.** On these 115 sessions:
  KQ-01 read the UNSIGNED next-60-min range (5 times); KQ-04 WILL read the signed 60-min move for 3 quantities
  (unscored today); KH-02..KH-06 read list-based who-moves outcomes on 141 sessions 2026-06-01..12-23 plus
  direction for list members only (12:01 -> close, 09:51 -> close; 60 min after news / bitcoin events); primitives
  and setups2 mined bracket-R on 2026-06-30..10-05 for the 29 METRIC_MAP metrics (1,226 names); swarm_1207 scored
  next-60-min direction through 2026-12-03 (window X); KM-01 read the signed 60-min move of Live LOTS
  2026-11-04..12-24. Nobody has computed a universe-wide dependence between the feature set and the signed
  market-adjusted 60-min move there: it is first-look for THIS statistic, disclosed as a re-used block.
- Cleanest sub-block for the 29 METRIC_MAP metrics: the Live tier 2026-10-06..12-23 (53 sessions; the survivor-free
  tier), after every primitives / setups2 date. Show the two tiers apart; the Live tier alone is low power.
- For question 2 use five consecutive DEV blocks of about 58 sessions (4 forward steps, expanding and rolling),
  then ONE registered holdout statistic: the ranking frozen on all of DEV against the holdout information gain.
- Truly clean answer = a frozen forward re-score on sessions from 2026-12-28 once >= 60 exist: add it as a new
  REGISTRY row at the end of this run, whatever the verdict.
- Optional, not recommended as primary: `bars2y-2024-09` / `-10` (34 sessions 2024-09-16..10-31, before the locked
  block, never opened by a Kestrel run). Old regime, short, survivor-biased, and one slip from the locked block.

## 6. Data inventory

**Release assets (public, `gh api repos/misiti15/MCF/releases`, listed 2026-12-31):** one `1min-<day>.parquet` and
one `1day-<day>.parquet` per session.

| tier | releases | sessions | size |
|---|---|---|---|
| 2-year history bars (survivor-biased; packs are a trailing 1%-ATR screen) | `bars2y-2025-03` .. `bars2y-2026-10` (20 releases) | 401 (2025-03-03..2026-10-05) | 7.23 GB |
| same, before the locked block (never used by Kestrel) | `bars2y-2024-09`, `bars2y-2024-10` | 34 | 0.50 GB |
| Live session bars | `bars-2026-10`, `-11`, `-12` | 60 (2026-10-06..12-30) | 1.13 GB |

No pack exists for 2024-11-01..2025-02-28 (never stored). `1day` packs before 2025-05-20 reach into the locked
block: do not open; use the KQ-01 donor rule (`1day-2025-05-20`, rows dated >= 2025-03-03). Not full days: 2025-07-03,
11-28, 12-24, 2026-11-27, 12-24 (half-days), 2026-12-02 (to 12:02), 12-15 (to 10:43). KQ-01 counted 458 sessions with
a pack to 12-24 (451 full to 12-23), 6.62 GB of 1-minute packs, 528M bars; reduce = 6 min on 3 workers.

**Prior builders (cheapest honest base first).**
1. `runs/2026-12-30-KQ-tod-vol-norm/code/build_panel.py` (+ `check_lookahead.py`, `kq04_load.py`): two-pass builder
   on 5-minute bars, eligibility E1-E7, calendar K, purge flags, liquidity thirds, `p1` and `fwd60_r` signed
   outcomes, `rng60_r`, baseline inputs (`wr20`, `or20_r`), cost yardsticks, holdout outcomes in a SEPARATE file,
   and a Live-lot table from journals + packs with no Alpaca call (`lotlist`, `lots`). 4.3 + 5 min. **Use this as
   the skeleton.** Its scratch (`/home/user/kq04-scratch`) is not on this machine: rebuild.
2. `runs/2026-12-27-KQ-vol-forecast/code/build_panel.py`: the 5-time grid, HAR / Parkinson inputs (63 columns) for
   the expected-range divisor and the size baselines.
3. `runs/2026-12-28-KH-crypto-equity-lead/code/build_kh03.py`, `runs/2026-12-30-KH-repeat-movers/code/build_kh04.py`:
   pack download with `gh api`.

**The feature functions (code branch, read with `git show`, import read-only via `PYTHONPATH=/home/user/MCF`).**
- `mcf/research/heat.py heat_frame(d5)`: 15 raw metrics (`RAW`) + heat + 7 components, on one symbol's continuous
  5-minute bars.
- `mcf/research/setup_lab.py extra_features(d5, f)`: 16 more (levels, SMA distances / slope, flow3, flow9prev,
  vol_climax, divergences, wicks). `build()` = the setups2 frame. The 29 METRIC_MAP metrics = RAW (minus
  `vwapReclaim`) + extra (minus `vol_climax`, identical to `volumeRatio`, and the two divergence flags) + `heat` +
  the derived `flowFlip`, `dayRangePos`; 3 flags = `vwapReclaim`, `bear_div`, `bull_div`
  (`research/primitives/primitives/scan.py`).
- `mcf/research/arena/indicators.py compute(frame)`: the 86-item arena library on that frame (mom 13, mr 15,
  trend 12, vol 9, flow 14, struct 15, ctx 6, time 2). It contains the 32 above.
- **Stored frames are gone.** `research/setups2/data/*.parquet`, `research/heat/data`, the history2y frames, the
  KQ-01 / KQ-04 panels and the Kestrel-M dataset are not in git and not on this machine.
- Parity check without the old parquet: `research/primitives/primitives/metric_map.json` / `scan_meta.json` hold the
  train-quantile decile cuts of each metric on 2026-06-30..08-25 (1,226 names); the rebuilt features on the same
  dates should reproduce them closely. (Those are feature quantiles, not outcomes.)
- Cost: `heat_frame` is per-symbol pandas. Call it once per symbol per month on concatenated 5-minute bars with the
  prior 60 bars carried in (the live frame = prior 60 five-minute bars + today, so rolling windows match live):
  about 95,000 calls, roughly an hour on one core, 20 minutes on 3. Keep only rows at the decision times:
  about 3.5M eligible rows x 90 float32 columns, about 1.3 GB. Delete raw packs after each session.

**Recommended populations.**
- **P1 (primary): bar study.** Eligible names (KQ-01 E1-E7: price, dollar volume, ATR, bars present) x decision
  times 09:50, 10:30, 11:30, 13:00, 14:30 (decision = that 5-minute bar close; none before 09:50), 2-year history
  bars + Live session bars shown apart. About 2,350 names per time. Note the 09:50 and 10:30 windows overlap by
  20 minutes (scoring is by session, so this costs power, not validity). Costs beside every signed number: LR8,
  LR8-strict and "at the quote" (KQ-04's `cost_stop_r` / `cost_mkt_r` + the 21 bp / 0.21R constant at 09:51, half
  that late morning).
- **P2 (separate source, descriptive): Live lots.** Closed lots from the journals (`git show origin/mcf-data*:
  journal.db`, run_id 1, identical signals once), features at the last complete 5-minute bar before the signal,
  signed-by-side 60-min move from the first 1-minute bar after entry, R after LR8 beside it. KM-01 had 47,822 lots
  (incl. Graveyard as data), KQ-04's table 31,685 arena lots, 56 sessions 2026-10-06..12-23. Traps: split basis
  (195 lots), twin lots (23.3% share a symbol / side / minute: collapse), multi-part exits costed from
  `trades.meta`, and above all **selection**: a setup fires only inside a band of its own trigger feature, so
  dependence must be read inside setup (range restriction), and ARENA (12-02) sits inside the window. Power is low
  (KM-01: sees >= 0.07 rank correlation). Never pooled with P1.

**Feature list (about 80, in three declared families).** A = the 29 METRIC_MAP metrics + 3 flags (32; continuity with
the registry row and with primitives). B = the other arena-library items a single symbol can compute (about 40;
drop exact duplicates and the 6 cross-section `ctx` items or keep `ctx` as a small own group). C = 8 range / clock
facts already built by Kestrel (expected range, `or20`, `wr20`, `rv_today`, day range so far, relative volume by
minute, liquidity third, price). The clock and the expected-range third are CONDITIONING variables, not candidates.

## 7. Risks, in order

1. **A null that teaches nothing.** Direction is null by every prior method. Guard: planted positive control and
   the nats cost bar, so the result is "no feature above X nats (detectable Y)" per feature.
2. **Size leaking into "direction".** Any MI with the signed move is dominated by volatility features. Guard: the
   chain-rule split, expected-range units, market adjustment per session and time.
3. **Re-used holdout** (section 5). Guard: disclose; tiers apart; forward re-score row.
4. **Estimator noise and ties.** KSG cannot see 0.0002 nats at feasible N and mis-reads tied / discrete features.
   Guard: binned rank MI primary; KSG cross-check only; tie counts per feature in BUILD.
5. **Session clustering.** Row-level significance is 4-7x too big on MCF data (KQ-02). Guard: session-shift null,
   per-session information gain, day-clustered t, w/o best day / top 2 days, best-day share.
6. **Survivorship and price basis** on the 2-year tier (1-8 inactive names a session; re-based prices on about 5%
   of rows: ratios are safe, cents-based costs are not). Guard: Live tier shown apart; E7 drop.
7. **Parity of rebuilt features** with the live frame (RSI across the overnight join, 20-bar volume window reaching
   into yesterday until about 11:10, the 10:45 RSI warm-up artifact found in `rootcause_1119`). Guard: the decile
   parity check and a look-ahead perturbation test as in KQ-01 / KQ-04.
8. **Overlap in flight:** KQ-04 (same outcome, same block) and Indicator Explorer I10-I20 (same indicators, next
   bar). Guard: section 2.
9. **Priority note.** The Fable review ranked KQ-08 low and "only with the size target". The direction arm here is
   therefore secondary and bounded; if compute or time is short, drop the P2 Live-lot arm first, then family B.
