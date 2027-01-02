Educational only — not financial advice

# WK-06 — Setup Generator: masked pick list beside the current one; pick-line tags (2027-01-02)

**Status: report + tags built (PR open, not merged); three switches wait as owner cards. No setup, seat, exit, sizing
or live filter changed.**

## What was built (code PR https://github.com/misiti15/MCF/pull/362, `claude/wk06-0102` → `claude/intraday-trading-system-witis4`, commit ddf40a982; full suite 1300 passed, 12 skipped)
| Piece | Where | Default |
|---|---|---|
| Tradability mask TRAD1 (one configuration, PREREG.md, pushed before any run) | `mcf/research/generator/tradability.py`; `--tradability` flag | **OFF** |
| Second pick list on the masked trades, same tier / score / rank / overlap / min-long rules | `apply.run(tradability=True)` → `rep["tradability"]`; `screen.evaluate(trad=True)` | OFF |
| Side-by-side seat-fill note | `mcf/research/generator/tags.py` `side_by_side()`; CLI `--note PATH` | printed with the flag |
| Pick-line tags: side, "PROT-17 family" on ORB-fail triggers, pre-live Session replay signal-days by day type (weight 0) | `tags.py`; new record fields `window_days`, `signal_days`, `signal_days_by_day_type` in `research/replay_prelive/run.py` | tags always available |
| Tests | `tests/test_generator_tradability.py` (14 tests) | |

- Builds on PR #355 (per-pick best-day share / w/o best day / w/o top 2 / day t): the same columns are printed for both
  lists (`robust_stats(trad=True)` for the masked list); nothing duplicated.
- **Live path: no.** The generator is a research tool run by a session; with the flag off every function returns what
  it returned before (test: default run never reaches the mask code; the ACCEL-K12 identity tests still pass).
  `--apply` writes modules / config / registry / ledger from the CURRENT list only, flag on or off.
- Day type = `mcf/report/daytype.py` bucket (SPY 09:50 → close: up > +0.3%, down < −0.3%, flat between). Known only
  after the close: display only, never a switch. Records written before this change carry only the total
  ("11/20 sessions, day-type split n/a").

## The mask (TRAD1) in plain words
A first signal is dropped when Live would plausibly refuse it: price under $5; the exact 0.15R cost filter (same
formula as the runner); predicted spread above 30 bp or 25% of the stop (GW17 proxy); shorts not easy to borrow
(proxy). What is left is scored on LR8-basis R. Expected to act mostly through the cost filter and LR8: GW17 (2-year
backtest) found the exact cost filter carries +0.029R of the +0.030R gate lift; the spread proxy adds ~0 and
over-blocks (AUC 0.756); the borrow proxy is weak.

## Smoke test (NOT a pick list; 2-year screen on a reduced panel)
The full 23-month panel was killed for memory on the shared machine (16 of 23 months loaded), so the end-to-end check
ran on 10 months (2025-09..2026-06), 1,500 specs, no seeds, dry run. Files: `side_by_side_smoke.md`,
`smoke_2027-01-02.json`. Configurations: 1 mask configuration; 1,500 specs scored (904 rankable).

| | Current basis | Masked basis TRAD1 |
|---|---|---|
| Tier-1 specs | 9 | 21 (5 of the 9 stay tier 1) |
| Picks (5) | 5 long / 0 short | 5 long / 0 short; 2 also on the current list |
| First signals the mask would drop, per pick | 19% / 20% / 20% / 40% / 47% | 20% / 40% / 54% / 72% / 84% |
| "PROT-17 family" picks | 0 | 1 |

What this says, and does not:
- **The flag, both lists, the tags and the note work end to end.** Nothing else can be read from a 10-month panel.
- **Mostly the cost filter**, as GW17 predicted: on the 5 current picks the cost rule drops 13–31% of first signals, the
  spread proxy 4–27%, price ≤ 1%, borrow 0% (all picks long).
- **A flaw to watch, seen here and not fixed (one configuration only):** the masked tier 1 is LARGER (21 vs 9), and 3
  of the 5 masked picks keep under half of their signals (54–84% dropped). The mask scores a spec on the trades that
  survive, so a spec can qualify on a small tradable corner while Live would refuse most of what it fires — the
  opposite of "new seats get reps". This is the by-construction caveat in practice. The forward bar (blocked share
  ≥ 15 points lower) is built to catch exactly this; if the full-panel batches show the same, the honest next step is
  a NEW pre-registered configuration that also caps a pick's dropped share, not a tweak to TRAD1.
- All 5 picks on both lists are long: `--min-long 5` on a batch of 5 (card WK-06B).

## Checked from the records (Session replay (pre-live), weight 0, 20 sessions 12-01..12-29)
| Batch | Picks | Long | ORB-fail | Replay trades | Avg R | Setups negative |
|---|---|---|---|---|---|---|
| GEN-WEEKLY-1227 | 5 | 5 | 1 | 383 | −0.017 | 2 of 5 |
| GEN-EXTRA-1228 | 5 | 5 | 1 | 548 | −0.022 | 3 of 5 |
| GEN-EXTRA-1229 | 12 | 12 | 3 | 990 | −0.131 | 10 of 12 |

So 22 of 22 picks long and 5 of 22 ORB-fail-up, as the review said. Batch averages pool trades; per-setup robust
columns (w/o best day, best-day share, day t, w/o top 2) are in `research/replay_prelive/records.jsonl` and on card
WK-06C for the 5 ORB-fail picks. Rule changes inside the window: ARENA rulebook 12-02, HALT-SCALE 12-03.

## Owner cards (nothing applied without an answer)
- `cards/WK-06-pick-basis.json` — switch the pick basis after the bar is met? Recommended: seat masked-only picks in
  free seats for 2 batches so the bar can be scored on Live, then decide.
- `cards/WK-06-min-long.json` — conflict check vs owner 10-27 ("5 or more LONGs") and 12-29 (long-focused ask):
  alternate sides and cap one tape direction at half a batch? Generator shorts are also negative w/o best day
  (−0.017 since ARENA, Live): a reps fix, not an edge claim.
- `cards/WK-06-prot17-orbfail.json` — does a fresh ORB-fail pick count as the PROT-17 family returning? Live after
  11-20: 1,905 lots, +0.038 avg, −0.014 w/o best day, day t +0.02 — no evidence either way.

## Measured next week
- Next weekly batch run with `--tradability --note`: both lists printed in the seat-fill note (full panel; run it
  alone on the machine, ~6 GB).
- Signal-days per seat-day for the new picks (Live), share of picks tagged PROT-17, each pick's dropped share.
- Forward bar, scored ONCE after both batches reach 10 sessions (Live): blocked share ≥ 15 points lower AND ≥ 50% of
  picks signal within 3 sessions (this week 3 of 17). Live avg R w/o best day, best-day share, day t and w/o top 2
  shown beside it, not used as the bar.

## Honesty log
- No R is claimed. Every screen number here is **2-year screen**, reduced panel for the smoke test.
- The smoke test is the first and only masked run; the configuration was not changed after seeing it.
- `data/universe.csv` in the checkout is the 2026-10-05 build (3,803 of 4,947 symbols shortable + easy to borrow): the
  borrow rule is a hindsight proxy and was not exercised (no short picks).
- The spread proxy was fit with a static ADV; the mask feeds it the panel's point-in-time adv20.
