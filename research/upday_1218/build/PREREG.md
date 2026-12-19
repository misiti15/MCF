# UP1218 build-out - gated LONG setups, pre-registration (written 2026-12-19 BEFORE any scoring)
Educational only - not financial advice.

Owner request 12-18: new LONG setups whose FIRST rule is the up-continuation day gate, then the auto generation.
Gate status (Study A/B): DEBATABLE - 0/240 and 0/46 passed; tested here only as a pre-declared on/off gate.

## Rule #1 of every setup (the gate)
SPY-OPN60: every SPY 1-minute close 09:30-10:29 > SPY 09:30 open (exact 1-min rule; day flags from
work/studyA obs, SPY/UP/OPN60). Entries only at bar close tod >= 1030. No entries 09:30-09:50 in any case.
(SPY-OPN45 fallback is NOT in the grid; reported only if a finalist needs an earlier start - none planned.)
Deployment note (not a pass condition): the live lab frame only carries spy_fo at 5-minute closes; the module uses the
5-min proxy "every SPY 5-min close from the 09:50 bar through the 10:30 bar has spy_fo > 0". Its agreement with the exact
1-min gate and the proxy-gated result of each finalist are reported (counted as extra configs).

## Setups (all long, frames = research/history2y lab frames, 5-min bars, values at bar close; first qualifying bar per
symbol-day; min ADV20 $50M point-in-time; close >= $5; |gap| < 20%)
| id | mechanism | mask (after the gate) | window (bar close) |
|---|---|---|---|
| UP-VWAPPB | strong name pulls back to session VWAP on an orderly up tape; VWAP defended by buyers | fromOpen >= 1.0, gap >= 0, 0 <= vwapDistPct <= 0.25, rsi5 <= 40, sma20_slope_pct > 0 | 1030-1400 |
| UP-HODBRK | new high of day after the decision time with volume: breakout follow-through when the tape is not fading | dist_hod_atr <= 0.02, fromOpen >= 1.0, volumeRatio >= 1.5, 0.3 <= vwapDistPct <= 2.5 | 1030-1300 |
| UP-RSDIP | relative-strength leader's first sharp dip, still above VWAP (leaders get bought on up days) | fromOpen >= 1.5, rsi5 <= 30, vwapDistPct > 0, pricePosition <= 0.5 | 1030-1430 |
| UP-GAPHOLD | gap-up that held its gap through the first hour in a liquid name (post-gap drift) | gap >= 2.0, fromOpen >= 0, vwapDistPct > 0, ADV20 >= $100M | 1030-1100 |
| UP-PDHBRK | crosses above the prior-day high after the decision time (multi-day breakout) | dist_pdh_atr <= 0 on this bar and > 0 on the prior bar, fromOpen > 0, volumeRatio >= 1.2 | 1030-1400 |
| UP-TRENDPM | midday trend leaders ride the afternoon index drift of orderly up days | fromOpen >= 1.0, vwapDistPct >= 0.5, sma20_slope_pct >= 0.1, buyPressure > 0, flow3 > 0 | 1200-1400 |

## Grid (24 configs, fixed): 6 setups x 2 exits {t1s1, t1s05} (lab outcomes, R = 0.25 daily ATR, flat 15:55)
x gate {ON (OPN60 days only), OFF (all days, same mask = the ungated twin)}. t bar = sqrt(2 ln 24) = 2.52.
Extra counted configs: proxy-gate re-run of each finalist (<= 6).

## Engine and costs
2-year backtest, lab-frame outcome engine (mcf.research.gates.lab_trades, as research/history2y/rescore.py), costs =
LR8 research basis: entry (1c + 1 bp) x time-of-day multiplier, exit 1c + 1 bp except target fills, +2c on stops.
Locked block 2024-11-01..2025-02-28 never read (lib refuses it). Splits: TRAIN 2024-10 + 2025-03..12 /
VALID 2026-01-01..10-05 / FWD 2026-10-06..end. Data ends where the frames end.

## Statistics per config
n, active days, trades/active day, avg R, avg R w/o best day, w/o top-2 days, best-day share, day-clustered t,
green-day %, per split; gated-minus-ungated difference (same mask) with Welch t over days; vs RANDOM = every-name long
(same filters, same exit) at the same (date, bar): excess R per trade and its day-clustered t.

## Pass (pre-declared)
Finalist (useful gated long): gate-ON avg R > 0 after costs AND gate-ON avg R w/o best day > 0 AND gate-ON > gate-OFF in
TRAIN and VALID AND excess vs random > 0 AND day-clustered t >= 2.52. Below the t bar but the other 4 hold = "lead".
Admission (owner 11-19 rule): Tier A thresholds on T1 (combined avg R >= -0.0383, w/o best day >= -0.0674, >= 20 trades
in 2025-10-01..2026-11-04); T2 (cache_fresh) is NOT available in this container -> Tier A "not fully scorable"; report
engine difference (no 1-min walk / book). REALLY BAD (never admitted): avg R <= -0.05 with t <= -2, or < -0.03 on
TRAIN, VALID and FWD. A setup that is neither = "debatable"; it needs a promising parent to be admitted - these are new
hand-built setups, so the parent must be named (or it is NOT admitted).
