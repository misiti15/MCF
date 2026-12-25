Educational only — not financial advice

# A9 pre-registration: the signal-to-fill funnel (Explorer-A, 2026-12-25)

**Question.** Of all signals the testing setups fired since ARENA (12-02), how many reach a fill, which gate stops the rest, and does
any gate stop signals that would have made money after costs?

**Known before writing (not blind).** Block counts by reason since 12-02 (all ten accounts, incl. Graveyard): no borrow 3,511;
spread too wide 3,093; daily stop 5,735; cost filter 2,840; spread share of stop 1,057; burst 906; halted 498; size 252; opposite side
221; lot cap 220; missed 130; max positions 94. The Mon/Thu blocked audit (research/ops/blocked_audit.md) prices each block type for
2-3 sessions at a time with raw what-if sums and has usually found that the gates save money. SPREAD-FLOOR 12-17 and STOPFLOOR found
tight-stop / wide-spread trades lose more. **No pooled, corrected result over the ARENA window has been computed by this run.**
New here: one engine for blocked AND taken signals, checked against Live, real quotes in the cost, one signal counted once,
day-clustered tests, and a mask for signals a second gate would have stopped anyway.

## Data
- Live journals (run 1 signals and trades) and recorded quotes of the ten accounts, 2026-12-02..12-24, state branches as of 12-24.
- Release bar packs bars-2026-12 (1-minute). **12-02 and 12-15 packs are partial**: both days are out of every R number (15 sessions
  remain) and in the counts (17 sessions). 12-24 is a half day: every headline also without it.
- No Alpaca calls. No locked block. R = after costs. Accounts: Testing A-H + Setup Generator (the verdict); Graveyard beside it, never pooled.

## One signal = one opportunity
Setup x symbol x side x date, first row of that day. "Taken" if any row that day was submitted, else its FIRST blocking reason.
A blocked-then-taken opportunity counts as taken, and is listed as "delayed" in the funnel. The same setup in two accounts on one day counts once.

## Yardstick R (label: "Yardstick", an offline estimate, never Live)
Existing engine `mcf.backtest.engine.simulate`, zero engine slippage, on the pack bars. Entry at the open of the first 1-minute bar
starting at or after the signal's journal time, the signal's own stop and target, the setup's own time exit where its config has one, flat at
the runner's flatten time. Then: half the quoted spread at entry and on every exit except targets, plus the LR8 cost (`mcf.costs.pnl_adj`)
for the shares the risk rule gives (at least 1). Spread = the row's own recorded quote; if none, the median quote of that symbol in the same half
hour, then that day, then the median of names in the same price and dollar-volume bucket. R basis = |signal ref price - stop|.
- **Calibration first:** the same yardstick on TAKEN opportunities against their Live R. Usable if mean bias is within +/-0.05R and correlation
  >= 0.80. If the yardstick is above Live, that bias is subtracted from every blocked R. If it is below, nothing is added back.
  If not usable, the study cannot PASS and all R numbers are labelled exploratory.

## Gates scored (6, Holm-corrected)
SPREAD (wider than 30 bps), SPREAD-STOP (spread over 25% of the stop), COST (stop-exit cost over 0.15R), DAILY-STOP (both the closed and
the open version), BURST, HELD (opposite side, lot cap, twin, max positions). Described only: no borrow (cannot be traded, never a "loss"),
halted, size, missed, crosscheck / quote faults, price already through.

## Tests, per gate
1. Mean yardstick R of the blocked opportunities, day-clustered t, w/o best day, w/o top 2 days, best-day share, share of days positive.
2. Paired: blocked minus taken in the same setup and day (cells with both), averaged per day, day-clustered t.
3. Mask: how many blocked signals would a LATER gate have stopped anyway (spread, spread-stop, cost, borrow, from the quote and that
   morning's universe file)? Test 1 repeated on the unmasked ones; this version decides, since only those would have become trades.
4. MDE: the smallest mean R each gate's test could have seen (80% power). Printed with, never after, the verdict.
5. Per family (>= 20 unmasked blocked opportunities on >= 5 days): description only, never a per-setup rule.

**A gate is COSTLY** if, on unmasked opportunities: mean > 0, Holm p < 0.05, w/o best day > 0, best-day share < 50%, and all hold without 12-24.
**A gate EARNS ITS KEEP** if mean < 0 with Holm p < 0.05 and it stays < 0 without its worst day. Otherwise **NOT SHOWN**, with its MDE.

## Verdict of the study
- PASS: the yardstick is usable and at least one gate is COSTLY (a finding worth a pre-registered forward test).
- PROMISING: usable, no gate COSTLY, but one meets every COSTLY bar except the Holm p (raw p < 0.05).
- FAIL: usable and neither. "The gates are not where profit is lost" is then the finding.
- INFRA: yardstick not usable.

## Not allowed (rule 26)
No gate change, no live per-setup filter, no entry cap, no earlier or later stop, no raw what-if sums quoted as a rule's cost. The -2R daily stop, burst
brake and cost filter are owner choices; this study describes. Any PROPOSAL is at most a pre-registered forward read.

## Honesty
Planned configurations: 6 gates x 2 (all / unmasked) = 12, plus 6 paired = 18. Every further one is counted. A critic may tighten this in
AMENDMENTS.md before scoring, never loosen it.
Rule changes inside the window (12-02..12-24): ARENA 12-02; 25-seat cap 12-07; ROT-B5 12-09; GEN-BATCH-10 / ROT-B6 12-15; WBDEPLOY-1216 12-17;
FRIDAY-1218 / ROT-B7 12-21; any others found in the ledger are added by the funnel track.
