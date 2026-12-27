# REPLAY-FILTER-1227 — pre-registration: can Session replay rule OUT likely-bad setups?

*Educational only — not financial advice. Research only: no config / setup / weight change, no orders, no owner
messages. Committed BEFORE any scoring; not edited after. Source names per docs/GLOSSARY.md (Live, Session replay,
Shadow, 2-year backtest). Costs: LR8 (`mcf.costs`) on every R. The locked block 2024-11-01..2025-02-28 is never read.*

## Question (owner 2026-12-27)

If the Setup Generator makes ~100 new setups, can a **Session replay** record mark the ones most likely to be BAD
live, so they need not take live seats? This is a pass/fail **exclusion gate**, not a ranking: the replay weight in
rankings stays 0 (config/effective_sessions.json, SRCV1). Prior evidence (not re-scored here): src_value 1226
Spearman replay -> later live ~+0.05 over the whole range (research/src_value/1226/NOTES.md); weekly recheck 97.3%
match, +9.2% extra trades, +0.024R/trade rosier than live (research/replay_cal/weekly/2026-12-24); Fable 12-26 live
first-half laggards later beat leaders (+0.033R vs -0.025R, research/kestrel/fable_review_1226/). This study asks
about the bad TAIL, which a whole-range Spearman can miss.

## The trap and how the splits avoid it

The weekly replay is **as-live**: each setup is replayed only on the sessions it actually traded live
(research/replay_weekly/RUN.md). Replay vs live on the same sessions agrees ~97% by construction; that is never
evidence here. Every test compares a replay record with live R on **later, non-overlapping sessions**.

| Split | Replay record (predictor) | Live outcome (later, disjoint) | What it tests | Data (existing files only) |
|---|---|---|---|---|
| **B (primary, generator-relevant)** | Session replay snapshot, window **2026-09-01..2026-10-21** (`docs/live/replay.json` on claude/intraday-trading-system-witis4, the "Session replay (snapshot)" source of src_value) | Live trades of the same setup on sessions **>= 2026-10-22** (journals `origin/mcf-data*` `journal.db`, run kind paper, to 2026-12-24); additionally reported restricted to setups whose first live trade is after 2026-10-21 ("B-new": replay fully pre-live = the generator case) | A replay made before / apart from the live record | per-setup aggregates (trades, avg R, wo_best if present) |
| **A (secondary)** | Weekly as-live Session replay, window **2026-11-17..2026-12-17** (`docs/live/replay.json` on origin/claude/replay-weekly-1217; per-setup also research/replay_cal/weekly/2026-12-17/per_setup.csv) | Live trades on sessions **2026-12-18..2026-12-24** (5 sessions, 12-24 a half day) | An early replay record (~= the early live record) vs the later live record | per-setup aggregates + journals |

Split A carries a **Live benchmark**: the same flags computed on the setup's own Live record 11-17..12-17. Replay is
only "worth more than live" for this purpose if it beats that benchmark; matching it is the expected result (replay ~=
live on those sessions). Split A is short (5 later sessions) and is reported as such; it cannot pass alone.

Rule-change context: ARENA (one rulebook, -2R per-setup stop everywhere, SHOCK-V) from 2026-12-02, HALT-SCALE 12-03;
split B's live window crosses it; split A's live window is all post-ARENA. Read the flagged-vs-kept DIFFERENCES (same
days, same rules), not levels.

Eligibility: a setup enters a split if it has >= 10 replay trades in the predictor window AND >= 10 live trades in the
outcome window (setups merged across accounts / moves as the leaderboard does; `-WB` / `-FD` copies are separate
setups). Graveyard included only if in the replay file. Setups replayed with 0 trades are listed, not flagged.

## "Bad" flags (3, fixed)

All on the predictor window's replay record, R after LR8 costs.

- **F1 — bottom quartile:** replay avg R in the bottom 25% of eligible setups in that split (ties go in).
- **F2 — clearly negative:** replay avg R <= -0.05 with >= 20 replay trades.
- **F3 — mechanical:** replay trades per replayed session > 15 (the high-churn profile behind the burst brake /
  GY-LIFE volume class) AND replay avg R <= 0. (If per-session counts are missing for a setup, F3 = not flagged and
  the count of such setups is reported.)

## Live outcome measures (outcome window only)

1. Per-setup later live avg R (LR8); group = equal-weight mean of setups, and pooled per trade (both shown).
2. **Market-adjusted R:** each live trade's R minus the mean R of all live trades that session in the same direction
   (long / short) across all accounts in the outcome set; then averaged as in 1.
3. **Day-clustered paired t:** for each session, mean R of flagged-group trades minus mean R of kept-group trades
   (sessions where both traded); t of those daily differences.
4. Flagged and kept group: total R, avg R w/o best day, best-day share, avg R w/o top 2 days, day-clustered t of each
   group's own daily mean (WW-CLUSTER).
5. Classification: "later-bad" = later live avg R <= 0; "later-good" = later live avg R > 0 AND avg R w/o best day > 0.
   Report precision (share of flagged that are later-bad) vs base rate, and **false discards** (count and share of
   later-good setups that the flag would have thrown out, named).

## Pass bar ("the filter works") — all must hold, per flag, per split

1. Flagged minus kept, equal-weight later live avg R <= **-0.05R**, and market-adjusted difference <= -0.05R.
2. Day-clustered paired t <= **-2.0** (Bonferroni is not applied to the bar; the 15-configuration count is reported
   and a pass at |t| < 2.9 is labelled "nominal only").
3. Flagged group's later avg R w/o best day <= 0 (the losers stay losers without their best day).
4. Precision >= base rate + 15 percentage points, AND false discards <= 25% of later-good setups.
5. >= 8 flagged setups and >= 8 kept setups with outcome trades.

Verdicts: **WORKS** = passes in split B (primary) AND in B-new or A with the same sign; **PROMISING** = passes B only,
or passes bars 1, 3, 4 with t between -2.0 and -1.5; **NO EVIDENCE** = otherwise. In split A, a flag that passes but
whose Live benchmark passes equally is "replay ~= live, no added value". A WORKS verdict would support a proposal to the
owner for a gate on Generator output (exclusion only, weight still 0); it would not change anything by itself.

## Configurations (all reported)

3 flags x (B, B-new, A) = 9 replay configurations + 3 Live-benchmark configurations in split A = **12**, plus 3
descriptive F1 cut variants (bottom 10% / 20% / 33%, sensitivity only, never a verdict) = **15 total**. Every one is
reported, passing or not.

## Limits stated up front

- Per-trade, per-session replay runs are not stored in the repo (only per-setup aggregates); no replay is re-run in
  this 35-minute window. Measures that need per-session replay counts (F3) use replay sessions from the aggregate
  file; the paired day t uses LIVE outcome trades only (available per trade from the journals).
- The snapshot replay (09-01..10-21) ran on the lab universe with the replay engine of that time (pre-calibration);
  that is exactly the "replay before live" situation a new Generator setup would face, but its fidelity is lower than
  today's 97% engine. A NO EVIDENCE result on B is therefore not final on the calibrated engine; the clean follow-up
  is to replay the next Generator batch on past sessions BEFORE they go live and score them after >= 15 active days
  (pre-registered separately; not part of this file).
- Group results never count toward On Deck / Primary minimums (Session replay weight 0).

Educational only — not financial advice.
