# SETUP PULSE 1229: pre-registration (written and pushed BEFORE any scoring)

**Educational only — not financial advice.** Research only: no live switch, no config / setup / exit / assignment change,
no orders, no PR. Owner idea and approval typed in chat 2026-12-29 ("Study tonight"): an override of the 12-28 research
hold and of guardrail rule 26 (day-type on/off switches) **for a study only**.

## Idea (owner)
Many of our short setups need several indicators to line up before they fire, and they do well on bad market days. Use
the cumulative firing of the setups' own signals early in the session as a market gauge:
- short signals active early → bad market day → longs need not play;
- short signals quiet → likely an up day → shorts off, longs more active.

## What is already known (cited, not re-tested)
- `research/compass2_1216/RESULTS.md`: the W60 Compass's rest-of-day call was right 52.6% of 485 days vs always-long
  52.1% (43% vs 41% in the live era). V1-ANCHOR950 is a lead on early-reversal days only. A "longs only on UP" switch
  would have cut GEN-261023-07 by −102R and GEN-261020-09 by −62R (our two biggest long setups buy dips on DOWN reads).
- `research/compass_rd_1126/CONDITIONAL.md`: the day's close side flips nearly every setup's edge, but the point-in-time
  state at entry captures only a tenth to a fifth of it; N = 4,762 configurations, nothing cleared the bar.
- Rule 26 prior results on day-type switches (REGSW random-switch warning: turning off part of a losing list "saves" R
  whatever the reading is). This study therefore scores the reading against its mirror image, not only the raw saving.

## Data (what was looked at before writing this: schema and signal COUNTS only, no outcomes)
- **Source: Live** (GLOSSARY). The `signals` table of the 10 account journals (`journal.db` on the `mcf-data*` branches,
  fetched 2026-12-29 after the close), run kind `paper` only. A signal row = the setup's full trigger fired. Status
  `submitted` = fired and sent; `skipped` / `rejected` = fired but **blocked** (not shortable, spread, cost filter,
  halt, −2R latch, burst brake, caps ...). 136,051 rows; non-Graveyard 89,152.
- **Near-misses are NOT recorded** (checked: the journals hold only full signals; the `polls/` logs are bar-fetch
  telemetry). No near-miss feature is built; none is invented.
- Shadow and what-if rows are excluded. Session replay / 2-year screen signals: not used in this lean pass (if ever
  added, a separately labelled source, never blended).
- Identical signals are counted once across accounts (setup | symbol | minute), as `footrace.live_trades` does.
- Market exposure of a signal = side × beta sign of the symbol (inverse / long-vol ETPs flipped; compass_gate classes);
  exposure 0 (non-equity) dropped. "Short" / "long" below always means market exposure.
- Signals exist only from 09:50 (the system never enters earlier), so "cumulative from 09:50" = all signals so far.
- Main book = the 9 non-Graveyard accounts. Graveyard = a separate sensitivity cell only.
- SPY 1-min bars (Alpaca SIP GET, raw; `research/compass2_1216/c2_fetch.py` code, live-era window only). Locked block
  2024-11-01..2025-02-28 never requested.
- **Sample: the live era only, 59 sessions 2026-10-06..12-29, 57 full days (half days 11-27 and 12-24 out). This is a
  small sample; every number below is a lead at best.** The setup list grew a lot inside the window (accounts added
  10-19, 11-05, 11-12; ARENA rules from 12-02; see the ledger), which is why every feature is read against its own
  trailing level, never as a raw count.

## Features (all point-in-time: signals with 09:50 <= time < T only)
- `share(T)` = short signals / (short + long signals), deduped.
- `nS(T)` = number of DISTINCT short setups with >= 1 signal; `nL(T)` likewise for long setups.
- Trailing level = the median of the same feature at the same T over the previous 10 full sessions (at least 5 needed;
  the first 5 sessions 10-06..10-12 are warm-up with no call).

## Variants: 6, counted (2 readings × 3 decision times)
| id | reading at T | call |
|---|---|---|
| A-1000 / A-1030 / A-1100 | **SHORT-SHARE**: `share(T)` vs its trailing median | above → DOWN; below → UP; equal or no signals → no call |
| B-1000 / B-1030 / B-1100 | **SHORT-BREADTH** (the owner's wording): `rS = nS(T) / trailing median nS(T)` | `rS >= 1.25` → DOWN ("shorts priming"); `rS <= 0.75` → UP ("none triggering"); else no call |

No threshold is fitted. Nothing else is tried. Sensitivity cells on the best variant only (reported, never eligible to
be picked; counted: +2): (i) fired-only (status `submitted`) instead of fired + blocked; (ii) the Graveyard's signals
alone. Total configurations counted for this study: **6 variants + 2 sensitivity cells = 8** (plus 5 fixed baselines).

## Targets
- **(a) SPY**: return from T (last 1-min close before T) to the 15:59 close. Per session: hit (call sign = return sign,
  called days only) and signed bp captured (call × return; no call = 0).
- **(b) Book R**: closed Live trades (LR8 basis, `mcf.costs.with_cost_r`, identical signals once, non-Graveyard) with
  entry time >= T. `L` = long-book R, `S` = short-book R that session.
  - Hypothetical switch (shorts off when the pulse says UP, longs off when it says DOWN): `switch = −S` on UP calls,
    `−L` on DOWN calls. Shown as "R of the trades the switch would have removed", never as "R lost / saved by a rule".
  - **With-minus-against `W = call × (L − S)`** = the switch minus its mirror image (longs off on UP, shorts off on
    DOWN). This removes the "any switch helps a losing list" effect and is the R measure that is judged.
- Every R / bp series is reported with its sum, per-session mean, best-day share, mean w/o top 2 days and the
  day-clustered t (one value per session).

## Split
- 52 usable full sessions (10-13..12-29). **CHOOSE = the first 26: 2026-10-13..11-17. SCORE = the last 26:
  2026-11-18..12-29.** SCORE is read once.
- Rule changes inside the windows (ledger) are listed in RESULTS; note 12-02 ARENA sits inside SCORE.

## Baselines (same T, same sessions; fixed)
always-long, always-short (the era fell, so always-long alone would flatter any short-leaning reading), SPY momentum
(sign of SPY 09:50 → T), W60 Compass gate side at T and V1-ANCHOR950 gate side at T (`c2_lib.w60` / `v_anchor` on the
`c2_panel` 15-min mark panel; side = the last confirmed reading at marks <= T, none before one).

## Pick rule (CHOOSE only)
The variant with the highest mean signed SPY bp captured per session on CHOOSE, eligible only if that mean is > 0 and
above always-long's on CHOOSE. Tie → earlier T. None eligible → "no variant chosen"; all six are still reported on
SCORE, and the per-setup table is then shown for the top CHOOSE variant, labelled as not chosen.

## Pass bar (SCORE, once; all must hold)
1. SPY: bp captured minus always-long > 0 with day t >= 1.5, AND hit rate on called days >= 55%, AND above the SPY
   momentum baseline's captured bp.
2. Book: `W` > 0 with day t >= 1.5 and best-day share < 50%.
3. Confound ("already falling"): on all 52 usable sessions, OLS of the SPY return T → close on (SPY 09:50 → T) and the
   reading's continuous value (A: `share − trailing median`; B: `ln rS`): the reading's coefficient keeps the idea's
   sign (negative) with |t| >= 1.5 once SPY-so-far is in. Also shown: hit rate on days when the pulse call disagrees
   with the momentum sign.

A pass earns only a journal-only forward shadow beside the Compass; a testing-account field test needs a passing forward
score and the owner's yes. A fail is reported as a fail.

## Per-setup effect (remedies rule), best variant
Top 10 long and top 10 short setups by Live trades with entry >= T in the usable sessions (non-Graveyard): R of the
trades the switch would have removed, per setup, how many setups improve / get worse and by how much, CHOOSE and SCORE.

## Files
`sp_extract.py` (journals → signals / trades), `sp_fetch.py` (bars), `sp_score.py` (everything above), `RESULTS.md`.
