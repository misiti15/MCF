Educational only — not financial advice

# GW10 targets — why did winners stop paying in the holiday week? (PREREG)

Written 2027-01-02 (UTC) BEFORE any per-week excursion, target or decomposition number was computed (only the journal
schema, the ledger, code history and the REVIEW.md headline figures were looked at). Research only: no config, setup,
exit, seat or rule change follows from this study; any proposal is a proposal.

## Question
REVIEW.md (research/week_review_1231) reports for the holiday week 12-28..12-31 (A–H pooled, Live): targets hit on 10% of
lots (26% / 21% the two weeks before), flattened lots −10R (+112R / +356R), win rate 35%, 41% of lots never reached +0.25R.
Is the drop (a) the market, (b) the mix of setups traded, or (c) mechanical?

## Data (source: Live only unless labelled)
- Journals: run 1 (kind paper), closed lots, 9 non-Graveyard state branches (Testing H/G/A/B/C/D/E/F + Gen), copies
  fetched 2027-01-02 ~01:22 UTC (scratchpad gwa_data, shared read-only with GW1/GW4/GW5). Window 2026-12-02..12-31 (ARENA).
- R = LR8 net (`mcf.costs.cost_r_lr8`, parsed `trades.meta` as cost input); gross R = journal `r_multiple`.
- Entry-time quotes (bid/ask/spread/stop_cost_r) from `signals.info` joined on broker_order_id (trades.meta is rewritten
  at target exits). Geometry: entry fill, stop, target from trades (set at entry).
- Excursions REBUILT from stored 1-min SIP packs (Releases bars-2026-12, 1min-<day>.parquet), per KNOWLEDGE 2026-12-30
  (journal mfe_r/mae_r are contaminated): bars from the minute AFTER the entry minute through the exit minute;
  MFE_held = max(bar-path favourable excursion, realised gross exit excursion), MAE_held likewise floored;
  MFE_day = favourable excursion from the minute after entry to 15:55 ignoring the exit (what the tape offered);
  reach_tgt_day = price traded THROUGH the target (by max(2¢, 0.03%)) any time before 15:55 ignoring the stop;
  time to MFE_held (min). Missing pack minutes are filled by Alpaca GET 1-min bars if a pack is partial.
- ATR: 14-day ATR from the daily packs (1day-<day>.parquet) as of the prior session (no look-ahead).
- SPY: 1-min bars; per session RTH range % (high−low / open), 09:50→15:55 range %, 13:00→close move %, |09:50→close| %.
- Longer record for (a) frequency: SPY 1-min/daily 2024-09-16..2026-12-31 EXCLUDING the locked block 2024-11-01..2025-02-28.

## Weeks
W1 12-02..12-04, W2 12-07..12-11, W3 12-14..12-18, W4 12-21..12-24, W5 (holiday) 12-28..12-31. "Prior" = W3+W4
(the REVIEW's comparison weeks); W1–W4 also shown. Books: AH (A–H pooled, every lot) = primary; Gen separate; AH dedup
(identical signals once) as a robustness line.

## Pre-registered decomposition (outcome: target-hit rate TGT; secondary: flatten-R sum, win rate, share MFE_held < 0.25R)
1. Per-week table: TGT, stop %, flatten %, R by exit reason, win %, MFE_held / MAE_held quantiles (25/50/75), share
   MFE_held < 0.25R (rebuilt) vs the journal-based share (brief.py definition), time-to-MFE median, target distance
   (R and ATR) median, stop distance (ATR) median, hold minutes median, entry window (09:50–11:00 / 11–13 / 13–15 / 15+),
   side, account. Also reach_tgt_day and MFE_day.
2. (b) MIX — Kitagawa shift-share with setup (strategy) as the cell: Δ TGT (W5 − prior) = composition term
   Σ (share_W5 − share_prior)·(rate_prior ⊕ rate_W5 averaged) + within term Σ (avg share)·(rate_W5 − rate_prior). Setups
   new in W5 (no prior lots) form one cell "NEW" (pure composition). Same for flatten R per lot. Plus: within-setup
   comparison for setups with ≥ 5 lots in both periods (count improve / worsen).
3. (a) MARKET — session-level: rank correlation of session TGT (AH) with SPY 09:50→15:55 range and with the cross-section
   "tape" = median MFE_day in ATR of all lots that session. Fit session TGT ~ SPY 09:50→15:55 range (OLS, 21 sessions, W5
   sessions excluded from the fit); W5 residual vs fit. Matched look: earlier sessions with SPY 09:50→15:55 range ≤ the W5
   median ("low-range") vs the rest.
   Within-lot check: reach_tgt_day (tape offered the target at all) W5 vs prior; if reach_tgt_day falls as much as TGT,
   the tape didn't offer the move; if reach_tgt_day holds but TGT falls, stops came first (path / mechanism).
4. (c) MECHANICAL — each vs its W1–W4 range:
   (i) target distance in R / ATR within setup (median of per-setup W5/prior ratio, setups ≥ 5 lots both periods);
   (ii) missed targets: price traded through target (max(2¢,0.03%)) between entry and exit but exit_reason ≠ target;
   (iii) stop slippage: gross R of stop exits minus −1 (median, mean);
   (iv) entry slip vs decision quote (ask for longs / bid for shorts) in R and bps;
   (v) exit_reason label set per week (new / vanished labels), flatten time;
   (vi) code / config / ledger changes effective 12-24..12-31 touching execution, exits, targets, fills (from git log and
   research/ledger.jsonl; EXT-SL-1229 specifically);
   (vii) journal mfe_r empty rate per week (measurement fault in the 41% figure?).
   Flag "broken" if any of (i)-(v) moves outside the W1–W4 range by more than 2 SE of the weekly figure, or (vii) is the
   source of > 1/3 of the "never +0.25R" figure.

## Attribution verdict (fixed)
- A cause "explains" the drop if its term accounts for ≥ 50% of the TGT gap (W5 − prior): MIX = composition term share;
  MARKET = gap predicted by the SPY-range fit (W5 fitted − prior fitted) / actual gap, and / or reach_tgt_day falls ≥ 50%
  as much as TGT; MECHANICAL = any flag under (c).
- Multiple causes can be reported; none ≥ 50% = "unexplained / mixed".
- If (a): frequency of such tapes = share of 2-year sessions (locked block out) with SPY 09:50→15:55 range ≤ the W5
  threshold; implication for green days estimated from the ARENA session-level fit only (stated as descriptive).

## Configs
Descriptive decomposition; configurations counted = 1 decomposition × 4 outcomes + 1 market fit (range measure fixed:
SPY 09:50→15:55 range) + 1 alternative range measure (RTH range) reported as a robustness line = 6. No thresholds tuned.
Robust columns (avg R, w/o best day, best-day share, day t, w/o top 2 days; mcf/analytics/robust.py) for any setup cited.

## Guardrails
Any proposal touching day-type switches, daily trade caps, sizing tilts or exits of gap-down short fades is
"GUARDRAIL — owner must ask". Mechanical faults = ops fixes (proposal only here).
