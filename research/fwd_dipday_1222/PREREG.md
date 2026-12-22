# FWD-1221 scoring step — pre-registration (written 2026-12-22, before the score is computed)

*Educational only — not financial advice. Research only: report only, nothing trades differently.*

Owner yes 2026-12-22 to FWD-1221: add the missing scoring step to the dip-day forward log and score it **exactly once**.

## Source of the bar (unchanged, not re-tuned)

`research/forward/dip_day/RULE.md`, frozen 2026-11-16. Nothing in that rule is changed here; this step only computes it.

- Unit: one live setup-trade (run_id = 1) of the families `IDX<n>`, `LD<n>`, `NM-ETF-late-dip*` in the ten intraday
  journals; R = pnl_adj / (|entry − stop| × shares).
- Window: sessions 2026-11-13 onward, up to and including the last session in the log when scored (2026-12-21;
  the 10th DIP day was 2026-12-15). 2026-12-22 is not in the log and is not added (the score is taken once, now).
- PASS requires all three:
  1. avg R (DIP) − avg R (OTHER) > 0;
  2. Welch t of that difference ≥ 1.5;
  3. avg R on DIP days without the best DIP day (best = highest summed family R that day) > avg R on OTHER days.
- Any one missing → **close the question** (logged; no re-tune on the same forward data).

## Cost basis

Every session in the window is on/after 2026-11-12 (costs.live_model.effective_from), so the LR8 basis
(`mcf.costs.cost_r_lr8`) equals the journal's booked pnl_adj. The scorer re-checks that equality row by row.

## Data check before the score

The trade rows in `forward.csv` are re-pulled from the live journals (git `origin/<data branch>:journal.db`, run_id 1)
for every logged date. If the re-pull differs, the re-pull (live journal) is used and the difference is reported.

## Shown alongside (descriptive only, not part of the bar)

- DIP vs OTHER avg R per family (IDX / LD / NM-ETF-late-dip);
- avg R w/o best DIP day, avg R w/o top-2 DIP days;
- day-clustered t (t of the per-session mean R, DIP vs OTHER sessions; and the per-session DIP − OTHER Welch t);
- best DIP day share of DIP-day total R.

Configurations tried: 1 (the frozen rule). No other cut is scored as a verdict.
