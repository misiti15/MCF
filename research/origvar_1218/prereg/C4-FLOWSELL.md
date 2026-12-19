# C4-FLOWSELL pre-registration (F1218 swarm, written 2026-12-19 ~02:00 ET BEFORE any variant was scored)

Educational only - not financial advice. Research only: nothing here changes a setup, config or account.

## Source material re-read
docs/RESEARCH.md sec. 5 (MarcoFlow follow-the-drop short n=8,857, signed-volume pressure as a feature);
research/bdi/fullday (RW3-FD / RW5-FD modules); research/bdi/mf3swarm1020/NOTES.md (87 configs, 0 qualified: the family is a
down-tape bet, every config loses on up sessions; live autopsy: 09:50-10:15 entries -0.43R vs 11:00-15:00 +0.25R, QQQ<0 at
entry +0.02 vs QQQ>=0 -0.38, below VWAP +0.09 vs above -0.24, top ADV tercile +0.09 vs bottom -0.35; in-sample, n=125);
research/workbench/UPDAY/RW5-...-FD/RESULTS.md (SPY-since-09:50 skip gate is most of the up-day fix; SPY exit small);
top-10 benchmark (benchmark.json): RW3-FD / RW5-FD T1 combined -0.080 / -0.076, SPY-up days -0.34 / -0.41, down days +0.02..+0.14.

## Mechanism (all variants)
Gap-down name with net selling flow (MarcoFlow heat bearish, 19-bar buyPressure negative). A short relief pop (RSI5 high)
is supply meeting trapped overnight buyers / institutions still distributing; when the pop fails the drop continues.
The fade works when the tape is not rising (down/flat days) and when the pop stays BELOW session VWAP (no reclaim =
buyers still under water). Short only, ETB names only (book enforces >= 90% ETB). Covers down days, not up days.

## Engine / rules (fixed)
2-year backtest (top-10 benchmark engine bench_var/bench10, unchanged, via f1218/data/engine/run_bench.py), LR8 + 1.2 bp
borrow, testing book (cap 100, cost filter 0.15R, <= 3 lots/symbol, price >= $5, shorts ETB >= 90%); arena view (-2R
latch) for information. T1 FIT = 2024-10 + 2025-03..09, CHECK = 2025-10..2026-10; T2 = 2023-01-03..2024-09-13 (472 names).
Locked block 2024-11-01..2025-02-28 never read. Entries bar close >= 09:50 (all windows below start >= 09:50), flat 15:55.
All variants: GEOM t1s1 (R = 0.25 x daily ATR), no time stop (hold 400 -> flat 15:55, as the parents run live),
first hit per symbol-session (no refire, as the parents' live behaviour of one entry per symbol-day).

## Variants and grid (10 configs total; parents and controls are references, not configs)
| id | kind | rule (on top of what is stated) | grid |
|---|---|---|---|
| FS1-rw3-vwap-spy | Workbench copy of RW3-FD (PROMISING, top-10), 2 changes | RW3-FD mask (heat<=-20, bp<-0.35, rsi5>80, gap<0, ADV>=95M, 09:50-15:00) + (1) close below session VWAP (vwapDistPct<0) + (2) skip while SPY since the 09:50 close > S | S in {0.00, +0.20} -> 2 |
| FS2-rw5-vwap-qqq | Workbench copy of RW5-FD (PROMISING, top-10), 2 changes | RW5-FD mask (heat<=-30, bp<-0.15, rsi5>80, gap<0, ADV>=95M, 09:50-15:00) + (1) close below VWAP by at least D (vwapDistPct <= D) + (2) QQQ below its own session VWAP (qqq_vwap <= 0) | D in {0.0, -0.5} -> 2 |
| FS3-failpop | fresh angle (MF3/RW lineage) | gap <= G; heat<=-20; bp<-0.15; RSI5 > 80 on one of the previous 3 bars (same session) and now RSI5 < 65 and close < previous close (pop rolled over); close below VWAP; SPY since 09:50 <= +0.20; ADV>=95M; window 10:15-14:30 | G in {-1.5, -3.0} -> 2 |
| FS4-followdrop | fresh angle (MarcoFlow follow-the-drop) | gap <= -2.0; fromOpen <= F (the drop extends intraday); volumeRatio >= 1.5 (rvol); bp < -0.35; RSI5 > 70 (pop); close below VWAP; QQQ from open < 0; ADV>=50M; window 10:00-14:30 | F in {-1.0, -2.5} -> 2 |
| FS5-late-liquid | fresh angle (autopsy: late entries + liquid names) | RW5 core (heat<=-30, bp<-0.15, rsi5>80, gap<0) + close below VWAP + ADV >= A; window 11:00-15:00 | A in {$200M, $400M} -> 2 |

References (scored, not configs): REF-RW3-FD, REF-RW5-FD (faithful parent modules, hold 400).
Random-entry controls (scored, not configs): CTL-a gap<0, ADV>=95M, 09:50-15:00 random minutes; CTL-b gap<0, ADV>=95M,
below VWAP, 10:15-14:30 random minutes. Short, t1s1, hold 400, first hit. Each variant is compared with its control by
tod-matched resampling of the booked control trades (same split, same n; 50 draws) -> "excess vs random".
Total configs this cluster: 10 (<= 24). Job-level counts are kept by the coordinator.

## Pass bar (fixed, PLAN.md tiers via run_bench.py score)
TIER A = all PLAN.md conditions (T1 comb avg >= -0.0383, check >= -0.0464, w/o best >= -0.0674 / -0.0781, R/session >=
-0.4862 / -0.5218, T2 avg >= -0.1048, >= 20 trades T1 check and T2). REALLY BAD = T1 comb <= -0.05 with day t <= -2, or
< -0.03 on fit, check and T2. Else TIER B "debatable / derived from <parent>" (parent = RW3-FD for FS1/FS3, RW5-FD for
FS2/FS5, RW3-FD for FS4 (same family, follow-the-drop chassis)). Admission also requires: >= 20 T1 check trades;
avg R >= its random control on T1 combined (excess >= 0) - a variant that does no better than random minutes in the same
intake is reported but NOT proposed. Pick per variant: the grid point with the best T1 FIT avg R (fit-selected; check and
T2 then read once). One finalist per variant at most.

## Addendum (before any walk / score; signals only counted)
- Control sampling P lowered after a 1-month signal count (CONTROL_NOTE.txt); controls are not configs.
- Every variant is compared with BOTH controls (CTL-a all-day gap-down, CTL-b below-VWAP 10:15-14:30), tod-matched; the
  admission bar uses the HIGHER of the two control means on T1 combined (stricter).
