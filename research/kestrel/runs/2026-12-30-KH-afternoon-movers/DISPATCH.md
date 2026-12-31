Educational only — not financial advice

# KH-05 DISPATCH — afternoon movers from the 12:00 state (dispatcher / dedup, run 2026-12-30-20 KH)

Research only. Nothing scored, 0 configurations tried, 0 Alpaca requests, 0 bar downloads. Market closed.
The only outcome-side numbers read here are counts of decision times in the stored Live Move Hunt catalogue
(`research/bdi/moves/moves.csv`), used to size the question (Part 3). This stage commits REGISTRY.md and this file only.

## Verdict in 7 lines

1. **PROCEED with KH-05. Not a duplicate: about 35% covered.** Not a rule-26 guardrail topic. No row was marked
   dup or guardrail in this run; KH-05 was the first open lane-H row.
2. What is already known (the 35%): four rule setups at 14:00-15:30 pick late movers at 3-12x the base rate and
   have no direction (movehunt_1209/late-day, 70 configs, 0 pass); late moves are mostly not the day's biggest;
   SPY's afternoon direction cannot be called at 12:00 (pmdir_1127).
3. What nobody has done: rank the WHOLE universe at 12:00 and count how many of the afternoon's 50 biggest
   movers a 50-name list holds (recall@50), against a plain baseline, as KH-04 / MOVEHUNT_1127 did at 09:50.
4. Also new: what the 12:00 state adds over the 09:50 state carried forward. Is the afternoon list just the
   morning list still moving, or do fresh names appear that only the 10:00-12:00 tape shows?
5. Direction is asked once, in one pre-registered cell, with an honest prior of "none" (every direction test so
   far failed: LD1-LD4, B5, BDI1028-LLS, PMDRIFT-1223, ASYMREV1, RANGEX1).
6. Size of the prize, stated up front: in the stored Live catalogue only 7-11% of the day's top-25 moves are
   decided at or after 12:00 (Part 3). So KH-05 is a measurement of a second, afternoon list; it cannot lift
   whole-day capture by more than that share.
7. Data is on hand: the KH-04 bar packs and builder cover the full session; about 421 scorable sessions.

## Part 1 — What was searched

| place | search words | hits on the mechanism |
|---|---|---|
| `research/kestrel/REGISTRY.md` (all rows) | noon, 12:00, afternoon, midday, lunch, late day, 13:00, 14:00, power hour, last hour, recall@50, who moves | KH-05 itself; P18 (pmdir); P13-P15, P17 (09:50 who-moves, turns); E-B4, E-B5 (done, FAIL); E-B21 (Explorer's, claimed); **KM-08 (open, lane M: ranker at 09:50 / 10:30 / 12:00)**; KQ-01 (done), KQ-04 (claimed), KQ-05, KQ-18 (open, lane Q); KH-11, KH-15 (open, next-90-minute tags) |
| `research/kestrel/KNOWLEDGE.md` | same | lines 76-86 (who vs which way; SPY at 12:00 FAIL), 138-148 (KH-04 recall@50), 345 |
| `research/explorer/TOPICS.md` | same | B4, B5 (done, FAIL); B21 (claimed 2026-12-30-17, theirs); B22, B27 (open, theirs; neither ranks afternoon movers) |
| `research/explorer/INDICATORS.md` | same | 0 |
| `research/backlog.jsonl` (1317 lines, titles) | same + "pm", "second half", "into the close" | 137 titles matched and read; the nearest are in Part 2. All are single rule setups or execution variants; 0 universe-wide rankers at 12:00 |
| `research/` folder names | pm, noon, after, late, lunch, tod, mid, eod, close, turn, movehunt | lateqshort_1120, movehunt_1127, movehunt_1209, overnight_1207, pmdir_1127, tod_1216, turns_1130 |
| `research/**/*.md` text | "12:00 state", "at 12:00", "afternoon mover", "12:00-15:55", "from 12:00", "who moves in the afternoon", "midday ranker", lunch | Workbench files for LUNCH-gated GEN setups, reps2 nightly notes, pmdir_1127; 0 studies of who moves after 12:00. `research/bdi/`: 0 hits |

## Part 2 — Nearest prior work (what each answered, what it left open)

| # | Item (file) | What it did | Numbers | Not covered |
|---|---|---|---|---|
| 1 | **movehunt_1209/late-day** (`PREREG.md`, `RESULTS.md`). 2-year screen data, tradable names, decisions 14:00-15:30, exit 15:55. | Four rule setups (LD1 late loser turn, LD2 power-hour continuation, LD3 late squeeze, LD4 close-imbalance proxy) + LD5 FOMC afternoon (exploratory). 70 configs. | 0 of 4 pass. Late top-25 precision 10.7-23% vs base 2.6-3.3% (3-12x), capture of late top-25 moves 2-4% per setup. All four lose to RANDOM bars in the same names on VALIDATE (e.g. LD2 short −0.189R, day t −4.56). Median late top-25 move 0.59-0.60 ATR vs about 1.0-1.1 whole-day; only 10-11% of late top-25 moves make the whole-day top 25. Live: 58 of 1,350 catalogue moves decided at or after 14:00 (4.3 pp ceiling). FOMC days: about 19 long / 27 short late moves beat the day's 25th move vs about 2.5 on other days. | Decision time 14:00+, not 12:00. Precision of four hand rules, never a ranker over all names and never recall of the list. No baseline of "volatile names at this clock time". No comparison with the 09:50 state. Label horizon 14:00-15:55 only. |
| 2 | **pmdir_1127** (`REPORT.md`). SPY, 6 frozen models at 12:00, 14 configs. | SPY direction 12:00 to close. | FAIL beyond drift: best model 46.4% on CHECK vs 50.4% always-long; AUC 0.41-0.49; SPY trade −0.12 to −0.31R. Morning direction stopped carrying after 2023 (big mornings follow through 49-50%). | Index direction only. Says nothing about which stocks move. Settles the market-direction leg: KH-05 does not re-ask it. |
| 3 | **KH-04** (`research/kestrel/runs/2026-12-30-KH-repeat-movers/`). Bar study, 2-year history bars + Live session bars, 442 configs. | 09:50 nine-fact logistic ranker, recall@50 on the 09:50-anchored list; catalogue-history flags. | FAIL: flags add −0.19 points recall@50 (141 holdout sessions, day t −0.74); who yes, direction none (excess −0.0019 ATR, day t −0.57); −0.11 to −0.17R LR8-strict, −0.26 to −0.29R at the quote. Post-hoc: boosted trees +1.25 points over the logistic on the holdout. | Decision 09:50 only. Its code, packs, catalogue rebuild, cost and control helpers are the template (Part 5). |
| 4 | **MOVEHUNT_1127 / OV-06 / movehunt_1209 pack** (P13-P15). | Who moves from 09:50 facts. | K6 23.0% of top movers in 50 names vs 4.7% random; direction 49.2-49.5%. OV-06 stale-ATR caveat: in % labels the range/ATR lift falls to 0.95x. | 09:50 anchor. No later decision time. |
| 5 | **lateqshort_1120** (`REVIEW.md`). Live, one setup. | Why one late short setup had a hot streak. | Gain = the index drop it rode (+0.158R gross = market component; left over +0.001R). | One setup's Live record; not a who-moves study. |
| 6 | **Explorer B5** failed morning (`research/explorer/2026-12-24-B-failed-morning/NOTES.md`). | Leaders vs laggards after SPY breaks back through its 09:50 price. | FAIL: −2.8 bp a day before costs (t −0.92) vs about 33 bp cost; sign flipped in 2026. | Direction of the relative move on 23% of days. Not who moves. Settles "morning leaders follow / fade": not repeated. |
| 7 | **Explorer B4** sector leaders. | Sector fund leadership into the afternoon. | FAIL: −1.25 bp a day vs 13.4 bp cost, 0 of 124. | Sector funds, direction. |
| 8 | **BDI1028-LLS** (backlog `bdi1028-leader-laggard-spread`). 2-year history, 8 configs. | At 10:30 / 12:00 buy the N strongest, short the N weakest. | 0 pass: −0.025 to −0.112R; 12:00 long leaders beat a same-minute random long by +0.01..+0.10R in train and valid. | A direction basket of 5-10 names. The one crumb that 12:00 strength carries a little; far below cost. |
| 9 | **PMDRIFT-1223** (backlog `sat1024-pm-drift-continuation`), **CWT46** (`cwt-b-b6-afternoon-breakout-mover`), **RANGEX1**, **ASYMREV1** (11:00 / 13:00), **PMTURN-LAGGARD**, **RSHOD-WEAKTAPE**, **WMTU-1217**. | Single afternoon / midday rule setups. | All FAIL or parked (e.g. CWT46 best +0.009R, t 0.22, 0 of 32; RANGEX1 −0.093R, t −4.77; ASYMREV1 −0.067..−0.081R; RSHOD −0.152R, day t −5.26). | Each is a direction trade from one trigger. None measures recall of the afternoon list. Do not rebuild any of them. |
| 10 | **`wi-lunch-reversal`** (backlog, status idea, 0 configs). | Lunch-hour reversal of the morning move. | Untested; flagged as possibly a duplicate of heat_fade_long. | A direction idea. KH-05's one direction cell covers its sign (continue vs reverse from 12:00) once; no setup build. |
| 11 | **tod_1216** (Live). | Same setup by time of day; riding to 15:55. | Midday trades −0.038R vs other hours (day t −1.36); 0 of 139 setups clearly worse; ride −0.004R. | MCF's own lots, not the universe. |
| 12 | **KQ-01** vol forecast (done), **KQ-04** time-of-day normalisation (claimed 2026-12-30-16 KQ). | Per-name next-60-minute RANGE forecast (QLIKE). | HAR blend 22.25% better than time-scaled ATR14; the clock alone is 54% of the gain; fitted ATR14 scale ran stale (0.62 at 13:00). | A per-name level forecast, not a cross-sectional mover list. It tells KH-05 what the baseline must contain: clock profile + ATR + today's realised range. |
| 13 | **KM-08** (lane M, OPEN, not run). | Planned: multivariate ranker of the next-60-minute move at 09:50 / 10:30 / 12:00 vs the MOVEHUNT_1127 score. | — | Open rows are not coverage. Fence in Part 4 so the two do not collide. |
| 14 | **KH-11 / KH-15** (open). | Headline tag and group-fund shock tag for the next 90 minutes. | — | Event tags at any minute; not a 12:00 state ranker. KH-05 uses no news and no fund-shock feature. |

**Overlap by part.**
- WHO moves after 12:00, as a universe-wide ranker with recall: about 30% known (LD1-LD4 show late movers are
  findable by volatility-type rules at 14:00+; no ranker, no recall, no 12:00).
- Gain of the 12:00 state over the 09:50 state and over a clock-and-ATR baseline: 0% known.
- How big afternoon moves are and how they sit in the whole-day list: about 60% known for 14:00+ (late-day
  headline 1); 12:00-14:00 unknown.
- WHICH WAY from 12:00: about 70% known (all negative). Asked once here, not explored.
- **Total about 35%. Verdict: PROCEED.**

**Guardrail check (rule 26).** A who-moves measurement at one clock time is none of the listed topics. Fences
for later stages: no day-type on/off switch, no gate on proven setups, no sizing tilt, no daily cap, no
limit-entry / latency project, no per-setup time-of-day filter (tod_1216 found none). The run ends at a
measurement or a backlog idea with a mechanism.

## Part 3 — Size of the question (stored Live Move Hunt catalogue, decision-time counts only)

`research/bdi/moves/moves.csv` (whole-day top 25 per side; the catalogue is built from Live session bars):

| set | sessions | rows | decided before 09:50 | 09:50-11:55 | 12:00-13:55 | 14:00 or later | share at or after 12:00 | median move, ATR (12:00+ / earlier) | caught by a setup (12:00+) |
|---|---|---|---|---|---|---|---|---|---|
| tradable | 23 (10-29..12-03) | 1,117 | 688 | 348 | 50 | 31 | 7.3% | 1.08 / 1.02 | 7 of 81 |
| all | 22 (10-29..12-02) | 1,100 | 682 | 322 | 62 | 34 | 8.7% | 1.18 / 1.15 | 2 of 96 |
| lite-1m | 17 (12-04..12-30) | 850 | 536 | 217 | 49 | 48 | 11.4% | 1.19 / 1.00 | 10 of 97 |

- About 4 of a day's 50 whole-day movers are decided at or after 12:00, and Live setups were in 2-10% of them.
- The lite-1m set includes 12-28..12-30, which are reserved for forward re-scores (KH-11, KH-14, KH-17, KH-21,
  KQ-17, KM-09). Only decision-time counts were read here; later stages end their windows at 2026-12-23.
- Consequence: the whole-day catalogue cannot be the target (4 positives a day). The target is a **12:00-anchored
  afternoon list**, built the way OV-06 / KH-04 built the 09:50-anchored list.

## Part 4 — The refined question (what later stages do, and what they must not repeat)

**Decision time 12:00 ET, one time only. Features use bars up to the 11:59 bar close and prior sessions.
Entry, where a trade form is shown, is the open of the 12:01 bar or later (never before 09:50 by construction).**

### Target
- **Afternoon list:** per session, each name's best 90-minute move per side from 5-minute decision points
  12:00..15:30, capped at 15:55 (catalogue definition `research/bdi/moves/moves.py` v1, as rebuilt by
  `build_kh04.py`), top 25 per side = 50 names. Primary label in ATR14 units; the same list in % as the
  stale-ATR check (OV-06). Secondary, descriptive: the move 12:00 to 15:55 close.
- Report how this list sits against the whole-day list (share that would make the day's top 25; median size),
  extending late-day's 14:00 numbers to 12:00.

### A. WHO — the primary question
- **A1, recall@50 of a 12:00 ranker.** A walk-forward logistic (the KH-04 form, no learner search) on 12:00
  facts: range and volume so far vs their own clock-time norm, move from the open and from 09:50, last
  30 / 60 minutes' range and volume share, distance to the day's high / low, position vs VWAP, gap, ATR % of
  price, prior-day range, earnings window.
- **A2, the baselines it must beat** (this is the new part):
  1. random (50 / names);
  2. clock-and-ATR: ATR % of price, 5-session realised range, liquidity only (what is known before the open);
  3. **the 09:50 state carried forward**: the KH-04 nine-fact 09:50 score applied to the afternoon target;
  4. "already moving": today's realised range 09:30-12:00 in ATR alone.
  Primary cell = recall@50 of the 12:00 ranker minus baseline 3, per session, day-clustered t. Baselines 2 and 4
  answer "is it only volatile names" and "is it only this morning's movers".
- **A3, fresh vs carried names.** Share of the afternoon 50 that were on the 09:50-anchored morning list;
  recall on the fresh names alone. If the afternoon list is mostly the morning list, say so plainly.
- **A4, named splits (descriptive, counted):** FOMC sessions (late-day's 14 dates) vs others; with and without
  leveraged / inverse funds; with and without the 2025-04-02..04-11 shock stretch; 2-year history bars vs
  Live session bars tiers (KH-04 found the survivor-biased tier understated a rate).

### B. WHICH WAY — asked once
- One pre-registered cell: sign of the 12:00 to 15:55 move of the ranker's top 50 relative to the sign of the
  09:50 to 12:00 move (continue vs reverse), SPY-hedged, vs matched same-session controls of equal morning
  range. Mechanism for continuation: institutional orders worked through the day; for reversal: the lunch
  fade of the morning move (`wi-lunch-reversal`). Falsified if the share is within noise of 50% on the holdout
  or flips sign between DEV and holdout.
- A trade form (12:01 entry, fixed exit, labelled bar-return event study; LR8, LR8-strict and the at-the-quote
  haircut measured as KH-04's cost skeptic did) is shown **only** if the cell clears its bar. No grid.

### Do NOT repeat
- LD1-LD4 / LD5 or any 14:00-15:30 rule setup; PMDRIFT, CWT46, RANGEX1, ASYMREV1, PMTURN, RSHOD, WMTU.
- SPY / index direction at noon (pmdir_1127), leaders-vs-laggards after a failed morning (B5), sector
  leadership (B4), the leader / laggard basket (BDI1028-LLS).
- The KH-04 catalogue-history flags as a new test (they may enter only as part of the frozen 09:50 baseline).
- A learner comparison (boosted trees vs logistic): that is KH-21 / KM-08. KM-08's 10:30 leg and its
  next-60-minute target stay with lane M; the KH-05 NOTES should tell the lane-M dispatcher what KH-05
  settled about 12:00 so KM-08 is re-checked for overlap before it is claimed.
- News or fund-shock features (KH-10, KH-11, KH-15), per-name range forecasting by QLIKE (KQ-01 / KQ-04 /
  KQ-17), time-of-day cutoffs for MCF's own setups (tod_1216).

### Mechanisms to state in the PREREG (falsifiable)
- **Information arrives during the morning.** Volume and range relative to a name's own clock-time norm at
  10:00-12:00 mark names where a large order or news is still being worked; those keep moving after lunch.
  Falsified if the 12:00 ranker adds nothing over the 09:50 score carried forward (baseline 3).
- **Volatility clusters within the day.** A name that ranged wide all morning ranges wide in the afternoon.
  True but uninteresting if baseline 4 alone matches the ranker; then the honest result is "the afternoon list
  is this morning's movers".
- **The afternoon has its own clock.** The U-shape concentrates afternoon range after 14:00 and on scheduled
  14:00 events; calendar days (FOMC) change who moves. Tested by the named split, not by a switch.

Suggested budget: at most about 12 configurations; one primary cell for A (A2 baseline 3), one for B; all
else descriptive and counted. Pass bar and the try-count correction set in the PREREG before any score.

## Part 5 — Data plan and reuse

- **Bars: stored only, no Alpaca pull needed.** Release assets `1min-<day>.parquet` (tags `bars2y-2025-03` ..
  `bars2y-2026-10` = "2-year history bars"; `bars-2026-10` .. `bars-2026-12` = "Live session bars"), exactly as
  KH-04. The locked block 2024-11-01..2025-02-28 has no tag and is never requested; assert min time stamp
  >= 2025-03-01 in every reader. `bars2y-2024-09` / `-10` are not used (an island before the locked block).
- **Sessions.** KH-04 scored 280 DEV + 141 holdout sessions (first about 2025-04-07, last 2026-12-23) after
  dropping 7 half-day / short packs (2025-07-03, 11-28, 12-24; 2026-11-27, 12-02, 12-15, 12-24). The same set
  applies; half-days must stay out here for a second reason (13:00 close: no afternoon).
- **Split by date (KH-02 / KH-03 / KH-04 layout).** DEV 2025-04..2026-05-21, purge, HOLDOUT 2026-06-01..
  2026-12-23 scored once. That block has been scored by KH-02, KH-03 and KH-04 for other questions; no
  afternoon-list statistic has been read on it. Sessions from 2026-12-28 stay untouched.
- **Code to reuse (import or copy, no new simulator family, ENG1-A):**
  `research/kestrel/runs/2026-12-30-KH-repeat-movers/code/build_kh04.py` (pack download, reduce, catalogue
  rebuild, 09:50 facts; needs a 12:00 decision anchor and the afternoon window as parameters),
  `check_build.py`, `analyst_a_who.py` (walk-forward logistic, recall@50, day t), `analyst_b_way.py` (matched
  controls, hedged direction), `analyst_c_trade_capture.py` and `skeptic_costs_*.py` (LR8 / LR8-strict via
  `mcf.costs`, at-the-quote fills), `freeze_holdout.py`, `skeptic_leak_*.py`, `skeptic_stats_*.py`.
- **Scratch:** `/home/user/kh05-scratch` (does not exist yet; KH-04's scratch is gone), venv
  `/home/user/kh05-scratch/venv`; KH-04's build took about 1.1 GB. Disk free: 59 GB.

**Traps to design out.**
1. **Stale ATR and the clock.** ATR-unit labels flatter names whose volatility just rose; and any "big so far
   today" feature partly re-reads the clock profile. Show % labels and baselines 2 and 4.
2. **Target leakage at the seam.** A 90-minute move "decided" at 12:00 must use prices from 12:00 on only;
   features stop at the 11:59 close. A move that started at 11:30 and is still running is a feature
   (move so far), not part of the label.
3. **Morning-list carry.** Without A3 a high recall can be nothing more than the 09:50 list still moving.
4. **Scheduled 14:00 events.** FOMC days and Treasury auction days (Explorer B21, theirs) reshape the list;
   report with and without, never as a switch.
5. **Sparse minutes, splits, leveraged funds, survivorship:** as KH-04 DISPATCH Part 4 (coverage at the
   decision time, drop sessions after an adjustment break, with / without leveraged and inverse funds, count
   names present early and absent later).
6. **Dollar-volume floor.** Minute-bar dollar volume is 0.79 of the daily figure (KNOWLEDGE 328-333): decide
   the floor before scoring and report the overlap with the stored catalogue.
7. **Shorts.** Afternoon down-movers are often already 10% under the prior close (short-sale restriction,
   KH-16 open): flag them in any trade form.

Every cited result in later stages shows n, sessions, effect, effect w/o best day, w/o top 2 days, best-day
share and day-clustered t, and is labelled "bar study on 2-year history bars / Live session bars", never Live.
