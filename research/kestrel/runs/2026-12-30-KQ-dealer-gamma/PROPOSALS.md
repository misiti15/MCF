Educational only — not financial advice

# KQ-05 Dealer gamma and afternoon momentum — PROPOSALS (nothing here is applied)

Run 2026-12-30-KQ. Kestrel proposes; it never applies. No setup, exit, config, rule, workflow, account, ledger or
backlog entry was changed by this run. Evidence: `NOTES.md` and `INTEGRATION.md` in this folder (verdict FAIL;
60 configurations). All numbers are from SPY 1-minute bars and SPY option open interest (OI): "2-year backtest"
for trade rows (this run's bar script, LR8 costs in), "measurement" for the rest. No Live trades.

**In plain words (4 lines).**
1. **No setup, no backlog card, no model feature is proposed.** The gamma estimate does not sort afternoon
   momentum from reversal, and every trade form lost after costs.
2. Five measurement / tool follow-ups are proposed as new open registry rows (KQ-23..KQ-27). None is a trade.
3. Four small process habits are proposed for future Kestrel studies (section C).
4. One thing is deliberately NOT proposed and is marked ask-first (section D).

## A. Setup and model proposals

### A0. None
- **Evidence (HOLDOUT, 247 sessions of 2026):** A1 coefficient −0.0117, day-clustered t −0.83 (w/o best day
  +0.0009, best-day share 107%, w/o top 2 days +0.0084; measurement). B1 −1.7 points per sd, t −0.39, sign opposite
  to DEV (w/o best day −0.0052, share 70%, w/o top 2 +0.0076; measurement). Designated trades (2-year backtest, LR8
  in): A10 114 trades, −0.168R, w/o best day −0.209R, day t −2.33, w/o top 2 days −0.225R; B9 64 trades, −0.082R,
  w/o best day −0.097R, day t −1.64, w/o top 2 days −0.112R (best-day share n/a, totals negative).
- **No Kestrel-M feature either:** the day-size lean (C1 forecast lift +2.42%, Clark-West t 1.89, w/o best day
  +1.45%, best-day share 40%, w/o top 2 days +1.01%, n 247; measurement) failed its bar, halves with the prior
  day's return in the baseline (+0.99%, t 1.21) and the feed did not show the OI count in time on the one evening
  checked. It is SPY-only; Kestrel-M scores single-stock lots.
- **What would have to be true to revisit direction:** a different information source for dealer positions (signed
  trades or a full index-option book, not public same-day SPY OI), available before 09:50 and shown to be so, and
  a control for the morning move (NGR tracks it at +0.73).

## B. Research follow-ups (added to REGISTRY.md as open lane-Q rows; measurement or tool only)

| row | one line |
|---|---|
| KQ-23 | Honest t for a regression when one session holds the weight (tool): the Newey-West t read −3.08 where a leverage-robust t read −1.86 |
| KQ-24 | Yesterday's signed move as a day-size input: it took half of the gamma lift; test it on its own against the KQ-01 range forecasts |
| KQ-25 | When does a "known before the open" number really arrive? A logged pre-open stamp check of vendor fields, starting with option OI |
| KQ-26 | The 15:59 bar is not the close: how far the official close sits from the last regular bar, and which late-day results depend on it |
| KQ-27 | Day size from start-of-day option positioning, re-registered on new sessions (range forecast only; needs KQ-25 first) |

## C. Process habits proposed for Kestrel studies (wording for KESTREL.md is the owner's / charter keeper's call)

1. For any regression with an interaction term on intraday returns, print the leverage-robust t, the session
   bootstrap p and the leave-two-out coefficient next to the Newey-West t, and say which one was registered.
2. Compute returns from a dividend-adjusted prior close; keep raw prices only where they are compared with strikes
   or quotes.
3. State which price is "the close" (last regular bar or official close) in the pre-registration.
4. Score a holdout from one script, and report a near-miss with its range across reasonable error settings, never
   as "missed by a hair".

## D. Not proposed, on purpose

- **A gamma-based day-type switch, or a gamma gate / filter / sizing tilt on existing setups.**
  **Rule 26 guardrail: ask the owner first.** Prior results that argue against it: research/outsider_1222
  r03_rod_momentum_gated (2-year backtest, check block: 1,352 trades, −8.1 bp per trade, day t −4.82, FAIL) and the
  first-half-hour -> last-half-hour family (−6.8 bp, day t −4.1); regime / Compass on-off switches 0 of 74
  (regime_switch); and this run (0 of 3 primaries, 0 of 18 secondaries, all 18 trade rows negative after LR8).
  This run measured; it does not ask for a switch.
- **A scheduled live OI pull.** KQ-25 would need a small logged read before 09:25 ET on some sessions. Whether any
  job is scheduled is the owner's decision; this run created none.
- **A last-half-hour SPY fade.** The lean is 2.5-3.3 bp before costs (day t −1.95 to −2.57, n 352 / 247;
  measurement); the fade loses −0.044R (DEV, 352 trades, w/o best day −0.058R, day t −0.86, w/o top 2 −0.072R) and
  −0.063R (HOLDOUT, 247 trades, w/o best day −0.074R, day t −1.39, w/o top 2 −0.083R) after LR8 (2-year backtest,
  post hoc).
