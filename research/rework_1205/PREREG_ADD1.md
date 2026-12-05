# REWORK-1205 addendum 1 — SQZR2 crowded day-2 fade (PRE-REGISTRATION, before any SQZR2 score)

Educational only — not financial advice. Written ~11:45 ET 2026-12-05, before any SQZR2 number is computed (the ER1-ER6
T3 run is still in progress; none of its numbers has been read).

## Why it is testable without BORROW-FREE
FINRA Reg SHO daily short-sale volume is ALREADY on the research-data branch (finra_shvol_2019..2026.parquet, the
locked-block rows in separate files that are never downloaded). It is the free stand-in the data survey ranked first
for borrow. So SQZR2 (backlog `scout-1123-day2-jump-fade-si`, status idea, test_needed "FINRA files not on disk") can be
run now. Real borrow fees / shares available (iBorrowDesk) still need BORROW-FREE and are not used.

## Mechanism
Liquid stocks that jump >= 15% in one day reverse the next day; per the source (SSRN 2019361) nearly all of it sits in
the most-shorted names (-3.25% vs -0.30%): forced short covering pushes the jump, and it fades once covering is done.
SQZR1 (parent, parked, 8 configs, 2-year lab) had no crowding input and came out as an SPY-direction bet.

## Rule (backlog rule_spec, unchanged)
- Universe: bench frames (5-minute, T3 / T2), non-ETP names (data/universe.csv name regex as SQZR1), adv20 >= $95M,
  price >= $5, shorts only where the 2026 ETB snapshot >= 0.9 (testing-book rule, as rounds 5/6).
- J1 = close(t-1)/close(t-2) - 1 >= +J (daily, known pre-open).
- Crowding: FINRA short-volume ratio SVR = shortvolume / totalvolume on day t-1 (published the evening of t-1) in the top
  C of all names in the FINRA file with totalvolume >= 100k shares that day.
- Trigger T1: first 5-minute bar 09:50..11:00 with fromOpen < 0 and below VWAP; and SPY fromOpen <= +0.5% at that bar.
- Exit geometry t1s1 (stop 0.25 x daily ATR, target 1R) else flat 15:55 (frame labels, round-4 r4lib.outcomes engine);
  LIVE-L decides (+1.2 bp borrow), LR8 and gross shown. One trade per symbol-day.

## Configs (4): J {10%, 15%} x C {top 10%, top 20%} -> S2-J10-C10, S2-J10-C20, S2-J15-C10, S2-J15-C20.
Gates: as PREREG.md (T3 finalist: n >= 50 ... ; T2 once; pooled day t >= 2.0). Lineage N = 8 (SQZR1) + 4 = 12 ->
sqrt(2 ln 12) = 2.23, so the pooled bar is 2.23. Fewer than 50 T3 trades = no verdict (reported, not a finalist).
Round configs total: 6 + 4 = 10.
