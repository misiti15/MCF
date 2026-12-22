Educational only — not financial advice

# FWD-1221 — dip-day forward log, scored once (2026-12-22)

**Verdict: FAIL on all three parts of the bar → the question is closed** (frozen rule, research/forward/dip_day/RULE.md,
11-16; no re-tune on this forward data). Report only; nothing trades differently.

Source: **Live** (run_id 1, the ten intraday journals, data branches as of 2026-12-22), journal pnl_adj. Every session is
on/after 2026-11-12, so LR8 basis = booked basis (checked row by row: max diff 0.0R). Window: 26 sessions 2026-11-13 ..
2026-12-21, **10 DIP / 16 OTHER**. Configurations tried: 1 (the frozen rule). Pre-registration: PREREG.md (commit f66da42).

## Result vs the frozen bar

| Bar part | Needed | Live journals (scored) | Log file only (forward.csv) |
|---|---|---|---|
| DIP avg R − OTHER avg R | > 0 | **−0.089** (−0.006 vs +0.084) | −0.36 (−0.03 vs +0.33) |
| Welch t | ≥ 1.5 | **−0.84** | −3.22 |
| DIP avg R w/o best DIP day > OTHER avg R | yes | **−0.119 vs +0.084 → no** | −0.171 vs +0.333 → no |
| Trades | | DIP 147 / OTHER 70 | DIP 121 / OTHER 24 |

**Data gap found:** the log missed **72 family trades** that are in the live journals (mostly late-day NM-ETF-late-dip
lots and Graveyard rows, all dates; no row in the log is missing from the journals, matched R within 0.0001). OTHER days
were hit hardest (24 → 70 trades), which is why the "+0.33R on other days" headline shrinks to +0.08R. The score uses the
journals (live wins). Both bases fail; the verdict does not depend on the gap.

## Robustness columns

- DIP total R −0.80; best DIP day 2026-11-25 = +15.3R (the DIP total is negative, so the best-day share is not meaningful:
  without it DIP days are −0.119R/trade; w/o top 2 DIP days −0.263R/trade). OTHER w/o best day +0.023R/trade.
- **Day-clustered t** (per-session mean R): DIP sessions t +0.46 (10 sessions), OTHER sessions t +0.38 (16);
  DIP − OTHER on session means t **+0.20**. At the day level there is no difference either way — the trade-level
  gap is carried by a few heavy NM-ETF days.

## Dip-day vs other-day by dip-buy family (trade level; day-clustered in brackets)

| Family | DIP n / avg R | OTHER n / avg R | diff (Welch t) | session means DIP / OTHER |
|---|---|---|---|---|
| IDX (IDX1/2/3/5) | 12 / **+1.59** | 0 / — | — | 3 sessions +1.36 / none |
| LD (LD1-LD8) | 49 / −0.006 | 22 / +0.008 | −0.014 (−0.07) | −0.23 (10) / +0.04 (7) |
| NM-ETF-late-dip (+WB1, WB4) | 86 / −0.228 | 48 / +0.119 | −0.347 (−3.77) | +0.07 (8) / +0.03 (14) |

- IDX only traded on DIP days (its trigger *is* an index dip), so it cannot speak to "dip day vs other day"; it is the
  only family with a strong DIP-day number, from 3 sessions / 12 trades (well under any verdict reps).
- NM-ETF-late-dip is worse on DIP days per trade, but not per session: it piles many losing lots into a few DIP
  afternoons (11-19, 11-24 flatten losses).
- Per-setup table: out/by_setup.csv.

## Rule-change context inside the window (research/ledger.jsonl)

- 11-17: NM-ETF-late-dip-di-long-WB1 / -WB4 copies start (counted, as the rule includes any suffix).
- 11-30: ETF-STOP50 / AV50 (NM-ETF-late-dip-di-long, Primary only: half-stop burst lots when SPY < VWAP).
- 12-02: ARENA-U2 (1R = 0.125% everywhere, −2R per-setup latch in every account, SHOCK-V, cost filter).
- **Confound:** 9 of the 10 DIP days fall before 12-02 and 13 of the 16 OTHER days after it, so DIP vs OTHER is partly
  "old rules vs ARENA rules". R per trade is size-free, but the −2R latch and cost filter apply mostly to OTHER days.
  This does not rescue the bar (DIP days are not better under either regime), but it is a reason not to read the
  NM-ETF trade-level gap as a dip-day effect.

## Files

- score.py — the scoring step (re-pulls the journals, checks the log and LR8, scores once).
- out/score.json, out/by_family.csv, out/by_setup.csv, out/by_session.csv, out/trades_scored.csv,
  out/log_vs_journal_diff.csv (the 72 missed rows).
- PROPOSALS.md.
