# TURNS_1130 Addendum A — setups frozen and self-checks added (written after FIT, before CHECK / T2)

*Educational only — not financial advice.*

Written after the FIT-only stage (`fit_out.txt`, `setups_fit_out.txt`) and **before any CHECK or T2 outcome was read**.
Committed and pushed before `score_oos.py` and `setups.py ... oos` were run.

## What FIT showed (selection data only)
- Clock I: the label trade (±0.5 ATR) is negative after LIVE-L on FIT for both directions (DOWN −0.081R, UP −0.159R;
  cost about 0.10R). No indicator's top quintile is clearly positive after costs on FIT (best: dist_open +0.009).
- The strongest FIT predictors of the turn label are speed (fewer bars since the high = more turns), time of day
  (earlier = more turns), stretch size and volume vs its time-of-day norm. These can predict "a big move either way"
  rather than direction, because y = 0 also includes "neither barrier hit by 15:55" (42-45% of events on FIT).
- Clock D: DOWN events (long next open, ±1 ATR over 5 days) gross +0.112R / net +0.021R on FIT; UP events (short) net
  −0.198R. Indicators are weak on clock D (FIT AUC ≤ 0.53).
- Setup exploration: 16 trigger candidates (8 per direction) on FIT, all negative after LIVE-L (−0.086 to −0.222R).

## Setups frozen (2, not 4: nothing on FIT was positive, so only the best per direction is scored once, for the record)
Selection rule applied: highest FIT net R per direction with n ≥ 1,000.
| Name | Direction | Trigger (first bar k = 0..12 after the stretch bar) | FIT net R (n) |
|---|---|---|---|
| SET-L1 | DOWN → long | `speed0 <= 6 and higher_low == 1` (stretch reached within 30 min of the session high, then the last 2 bars made no new low) | −0.086 (4,906) |
| SET-S1 | UP → short | `speed0 <= 6 and brk3 == 1` (mirror: fast rise, then a close below the low of the prior 3 bars) | −0.112 (4,089) |
Geometry as in PREREG (swing stop ± 0.10 ATR, at least 0.25 ATR; 2R target; 15:55). Pass bars as in PREREG.

## Self-checks added before OOS (disclosed; they do not change any pass bar)
1. **Decided-only AUC.** For every indicator, AUC among events that hit a barrier (turn vs against, "neither" dropped)
   and AUC for "any barrier hit". An indicator that "calls the turn" must work on the decided-only view; one that only
   predicts "any barrier hit" is a volatility / time-left effect.
2. **Unbiased setup control.** The pre-registered random-k control draws k on the *same events*. For confirmation
   triggers this control is biased: an event is only in the set because the bounce happened later, so a random earlier
   k profits from that future information (FIT: random-k on L-brk3 events +0.011R vs −0.116R for all events at k = 0).
   The pre-registered control stays as the bar; a second control is reported next to it: random k on **all** events of
   the direction (`all-events random-k`), which uses no future information.

Configs: 92 single tests + 8 models + 16 FIT setup candidates (the 2 frozen setups are among them) = **116**.
Cumulative ≈ 9,790 → ≈ 9,906. Bar max(1.5, sqrt(2 ln N)) = 4.29.

*Educational only — not financial advice.*
