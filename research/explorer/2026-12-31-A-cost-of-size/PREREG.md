# PREREG — A21 cost of size (Explorer-A, written 2026-12-31 ~09:45 ET, before any scoring)

Educational only — not financial advice. Research only: no orders, config, setup, exit, seat, sizing or workflow changes.
Measurement only. This is not a sizing proposal (rule 26: sizing tilts) and not an execution / limit-entry project.

**Question.** LR8 (`mcf/costs.py`) has no size term. If every Live order were 5x, 10x or 25x today's shares, how much extra
cost per trade (in R, R kept at the scaled risk so the unit is unchanged) does the SIP tape suggest, on market entries and on
stop exits, and which setups / kinds of names could carry the size?

**Why not a repeat.** A5 (2026-12-24-A-cost-audit) only counted entries above the displayed quote (0.3% at 1x, 12% at 10x,
70% at 50x) and priced nothing. research/sizing_1115 is about risk per trade, not market capacity. No study prices size.

**Seen before writing.** A5's NOTES, build README and puller. No size-cost number has been computed.

## Data
- Live (paper, run 1) lots in the 9 testing accounts (A-H + Setup Generator), entry dates 2026-12-02..12-30 (ARENA rulebook:
  1R = 0.125% of equity = today's size). Half day 12-24 kept and flagged. Graveyard not used. Locked block untouched.
- Rule changes inside the window come from research/ledger.jsonl and are listed in NOTES.md (known: 12-02 ARENA, 12-03 halt scale).
- **Sample, fixed before any pull** (seed 2112): per setup, up to 25 random entries (all if fewer) and up to 8 random stop
  exits. Pooled numbers are re-weighted to the full population (inverse sampling share per setup). The pull runs in market hours,
  so it is one throttled process at <= 50 requests / minute, GET only, tick windows around sampled fills only (no bulk bars).
- Per sampled event from SIP: NBBO (with sizes) prevailing 0.25 s after the submit clock (`signal_time`; for stops, after the
  first eligible print at/through the stop, A5's rule, else the paper exit clock), and all eligible prints for the next 300 s.

## Estimators (the tape cannot show our own impact, so three readings, lowest to highest; none is "the" answer)
Q = k x Live shares, k in {5, 10, 25}; k = 1 is the check row (must be about 0). Cost is signed so that positive = worse for us,
divided by the journal risk per share -> R per trade. Entry and stop-exit legs are reported separately and added
(stop leg x the Live share of trades that end at a stop).
- **S, sweep bound.** Shares up to the displayed size on the side we take fill at the touch; the rest pay one more quoted
  spread (min $0.01). Extra R = excess share x max(spread, 0.01) / risk per share.
- **P10, patient order.** The order joins the tape at 10% of every eligible print from the submit clock until Q is done
  (cap 300 s; the unfilled rest is priced at the last print and counted). Each child crosses half the submit-time spread.
  Extra R = side x (tape VWAP over that stretch - submit mid) / risk per share - the same number at k = 1.
  This holds the drift while we wait (do our entries chase?) but no impact of our own.
- **M, textbook model (information only, labelled "model").** Square-root rule: 1.0 x daily volatility x sqrt(Q / average daily
  volume), from daily data already in the repo or data branches; skipped and said so if those inputs are missing.

## Verdict rule (pre-registered)
Reference = A5's measured cushion of LR8 over the tape, +0.029R per trade (Live vs SIP, 11-12..12-23).
Ranges: session-clustered bootstrap (2,000), 90%, weighted.
- **PASS** (size fits inside today's cushion): at 10x the pooled extra cost has an upper bound < 0.029R on BOTH S and P10.
- **PROMISING:** that holds at 5x on both but not at 10x, or at 10x on only one of the two.
- **FAIL:** at 5x the pooled extra cost point estimate is >= 0.029R on both.
- **INFRA:** fewer than 1,500 entries usable, or k = 1 check row beyond +-0.005R.
"Can carry size" (list, no setup is judged, no record cited as a verdict): a setup with >= 20 sampled entries whose 10x extra
cost is < 0.029R on both S and P10 (point estimate; range shown). Also by price, dollar volume of the minute, spread / stop,
time of day, side, and account.

## Configurations planned: 14
Headline 6 (S and P10 at 5x / 10x / 25x). Secondary 8: P25 and P100 at 10x; S with two extra spreads at 10x; same-symbol
same-minute orders of all accounts added together at 10x (S and P10); odd-lot prints dropped at 10x (P10); M at 10x; 50x on S
(to line up with A5). Everything beyond is marked [added], counted, and carries no verdict.
