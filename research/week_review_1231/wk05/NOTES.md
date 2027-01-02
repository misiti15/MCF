Educational only — not financial advice

# WK-05 — research runs finish before new ones start (weekend 2027-01-02)

Research and housekeeping only: no setup, exit, account, workflow or scheduled task was changed. Numbers below are
row counts from the three queue files unless a source is named.

## Step 1 — resume before claim (DONE; the prompt edit itself waits for the main session)

- **Trigger to edit: `MCF Indicator Explorer (one swarm per indicator)`, id `trig_01KK9ebr26zp4Y1GQnQG8KP5`** (cron
  `CRON_TZ=America/New_York 8 1,5,9,13,17,21 * * *`, unchanged). The exact new prompt is in
  `INDICATOR_EXPLORER_PROMPT.md` (this folder). Not applied by this task.
- What the new prompt changes: look for a claimed row without NOTES first and resume it; claim a new row only when
  none exists; reuse the `ind-vwap` pack and `ielib.py`; write `PROGRESS.md` after each of the four tests; one
  indicator per run; claimed > 24 h with no NOTES goes back to `open — resume`.
- The line "claimed > 24 h, no NOTES → reopen" is now in `research/explorer/INDICATORS.md`,
  `research/kestrel/REGISTRY.md` (Dedup rule, item 0) and `research/explorer/TOPICS.md`.
- Why it was needed: Indicator Explorer had 15 claimed rows and 1 done (I1) on 01-02; its last run and Kestrel Q's
  last run ended `USAGE_LIMIT_REACHED`, so each run started a new indicator and ran out before NOTES.

## Step 2 — the three runs

Were the 12-31 claims still running? No. Last real commits in the KQ-10, KH-08 and KQ-04 folders were 12-30 / 12-31
(36 h or more before this task), none had a PROGRESS file, and no working session held them.

| run | pre-registration in the folder | result |
|---|---|---|
| **KH-08** move-rich days | yes (PREREG.md; FROZEN.md pushed before the holdout) | **DONE — FAIL by the letter, useful measurement.** HOLDOUT 141 sessions (88 2-year history bars + 53 Live session bars; bar-built counts, no trade R), scored once. All-names count: rank correlation 0.62 for the 34-fact ridge vs 0.50 for the first-20-minute busy-name count alone; MAE ratio 1.000 (day t −0.00). Stock-specific count: 0.78 vs 0.64, MAE ratio 0.899, day t 1.51 (bar 2.5; PROMISING 1.65), w/o best day and w/o top 2 positive, best-day share 15%. 59 configurations, 0 post hoc. **A count forecast only, never a switch, sizing dial or cap (rule 26).** |
| **KQ-10** partial pooling by mechanism | yes (PREREG.md + Addendum A; FIT_FROZEN.md pushed before the holdout) | **DONE — PROMISING by the letter on one clause, no edge named, unreviewed (one scorer).** Live, LR8, market-adjusted R, 253 copy groups, FIT 40 sessions before ARENA, HOLDOUT 21 sessions after (rule change 12-02 is the boundary). Groups do not differ within a side (tau 0.009 / 0 / 0.041 R; placebo p 0.40 / 1.0 / 0.067). Main forecast test not met (vs raw +0.0016, 5th pct −0.0050; vs zero +0.0065, 5th pct −0.0022); the plain side average forecasts better. 14 flagged groups, all negative; 9 of 14 held in December. 61 of 80 configurations (S2, S3, S9 not run). Measurement only. |
| **KQ-04** FOMC days | yes (PREREG.md + build code) | **BLOCKED, not scored.** Its 2.5 GB bar panel (`/home/user/kq04-scratch/`) is gone; a rebuild needs about 13 GB of transient downloads and 2.5 GB on disk (this task's scratch limit is 1.5 GB) and a 51-configuration run. 0 of 51 scored; nothing of the holdout was read. Row reopened as `open — resume` with the rebuild steps; also cannot check its FOMC dates against the Fed site from here. |

Stale claims released (no NOTES, > 24 h): Explorer A17, A18, A19, A20, A21, B20, B21, B23, B24; Kestrel KM-04, KQ-04,
KQ-08, KH-09, KQ-12; Indicators I2-I15. Each row keeps its folder path and says what exists (pre-registration, panel,
code) so the next run resumes instead of restarting. Nothing was deleted.

## Step 3 — tags, card, blocked data

**Two recorded criteria on every open row** (`QUEUE_TAGS.csv`, rebuilt by `build_tags.py`; a judgment read of each
row's text on 01-02, not a score):

| queue | open rows | both (could show ≥ +0.20R after costs AND direction / new information) | direction / new information only | neither |
|---|---|---|---|---|
| Explorer A (system) | 64 | 0 | 1 | 63 |
| Explorer B (market) | 63 | 30 | 10 | 23 |
| Indicator Explorer | 18 | 0 | 18 | 0 |
| Kestrel H (move hunt) | 30 | 4 | 12 | 14 |
| Kestrel M (models) | 16 | 0 | 0 | 16 |
| Kestrel Q (measurement) | 16 | 0 | 1 | 15 |
| **all** | **207** | **34 (16%)** | **42** | **131 (63%)** |

Rows meeting both: B20, B21, B23, B24, B30, B31, B35, B39-B43, B47, B48, B53, B54, B56, B58, B61, B62, B64, B66, B69,
B70, B71, B75-B78, B81, KH-12, KH-14, KH-30, KH-36. "Neither" does not mean useless (audits keep the numbers
honest); it means the row cannot by itself find a move.

**Before / after**

| count | review 12-31 | before (01-02 06:20 ET) | after |
|---|---|---|---|
| claimed, no NOTES | 20 | 42 (15 indicator, 13 Kestrel, 14 Explorer) | 13, none older than 24 h (2 scored, 28 reopened, 1 new claim KM-06 by a running lane) |
| open rows | 159 | 180 | 207 (179 + 28 reopened) |
| rows created / finished since the queues began (about 10 days) | — | — | 286 / 52 (about 5.5 created per finished; about 40 days of open rows at 5 finished a day) |

**D7 card:** `research/week_review_1231/cards/WK-05-D7.json` (add-rows rule; recommendation "both tags"; conflict
note names the owner's 12-23 "must never run dry" and the 12-26 Kestrel rule). Nothing applied.

**Blocked data sources** (refused by the session network policy; any allow-list change is the owner's):

| source | hosts | what it blocks |
|---|---|---|
| SEC EDGAR | www / data / efts.sec.gov (HTTP 403) | KH-07 intraday filings (blocked infra); B62 filing times; real lock-up terms for B23; the scout's "SEC direct" source |
| FINRA | cdn.finra.org and FINRA direct | B36 short interest; official check of the KH-16 short-restriction proxy; the scout's "FINRA direct" source |
| Exchange restriction / threshold lists | nasdaqtrader.com | B52 threshold lists; KH-16 official list |
| Cboe | cboe.com | source reading for KQ-05 (dealer gamma); index option data |
| SSRN | papers.ssrn.com (403 on 4 Monday retries) | scout source; papers read through summaries only |
| Fed calendar | federalreserve.gov (not checked from here) | KQ-04's FOMC dates could not be confirmed against the source |
| ETF issuer pages | several | scout source; leveraged-fund holdings |

## What is measured next week, and how

1. Claimed-without-NOTES rows older than 24 h: target 0, total claimed ≤ 5 + running lanes. Count the three queue
   files on Friday 01-08 (same script as `build_tags.py`'s status count).
2. Indicator Explorer: at least 1 indicator finished (NOTES written) per 2 runs once the new prompt is applied;
   count `done` rows in INDICATORS.md (1 today) against runs fired.
3. Share of open rows with both tags (16% today) and how many finished runs next week came from tagged rows.
4. KQ-04: scored or still blocked (needs a session with about 15 GB of free disk).
5. KQ-10 and KH-08 were scored by one scorer: a skeptic pass on each is owed before either is quoted as a result.

Files: `INDICATOR_EXPLORER_PROMPT.md`, `QUEUE_TAGS.csv`, `build_tags.py`, `../cards/WK-05-D7.json`,
`research/kestrel/runs/2026-12-31-KH-move-rich-days/NOTES.md`,
`research/kestrel/runs/2026-12-31-KQ-partial-pooling/NOTES.md`.
