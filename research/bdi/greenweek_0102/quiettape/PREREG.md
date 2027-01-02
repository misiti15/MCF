Educational only — not financial advice

# GW16 quiettape — setups that pay on ordinary (quiet) tapes — PRE-REGISTRATION

BDI green-week wave, 2027-01-02. Research only: nothing here changes config, setups, exits, seats or rules.
Written and committed BEFORE any number below is computed. Part 2 is appended (and committed) before any 2-year
backtest number is computed.

## Part 1 — Live quiet-tape payers (descriptive screen)

Source: **Live**, journal run 1 (kind 'paper'), closed lots, the 9 non-Graveyard journals (Testing A–H + Gen), entry
sessions 2026-10-06..2026-12-31, pooled per setup id across accounts. R after costs on the LR8 basis
(`mcf.costs.cost_r_lr8`). Journals read from the data-branch heads of 2027-01-01 21:22 UTC.

Quiet session (primary, Q): SPY (high − low) over the 09:50→15:55 one-minute bars ÷ the 09:49 bar close ≤ 0.89%
(the GW10 definition behind "0.89% / 57.5% of the 2-year record"; half days: 09:50→12:55).
Secondary (Q30, the task's literal wording): SPY 09:30→15:55 (high − low) ÷ the 09:30 open ≤ 0.89%. Reported beside Q,
not used for the verdict. SPY = Alpaca 1-minute SIP bars (GET).

Eligible: ≥ 30 lots in the full record. A setup is a **quiet-tape payer** iff on Q sessions: avg R > 0 AND avg R without
its best Q session > 0 (both pre-registered by the task). Also reported and flagged (not part of the definition):
number of Q lots (flag "thin" if < 30), Q day t, Q best-day share, Q avg R w/o top 2 days, non-Q avg R; the full record
stats (n, sessions, avg R, w/o best day, best-day share, day t, w/o top 2 days — `mcf.analytics.robust` conventions).
"Robust quiet payer" = payer AND ≥ 30 Q lots AND Q day t ≥ 1.0 AND Q w/o top 2 days > 0.

Chance control: permute which sessions are labelled Q (same count, 500 permutations, seed 20270102) and report the
mean / p95 number of payers and robust payers under the permutation, against the observed count.

Rule-change context to be printed with the result: ARENA from 12-02 (1R = 0.125% equity everywhere, −2R per-setup stop
everywhere), plus seat moves from `research/ledger.jsonl` inside the window.

Configurations: 1 screen (no thresholds tuned).

## Part 2 — new mechanism setups for range-bound tapes

(appended before scoring)
