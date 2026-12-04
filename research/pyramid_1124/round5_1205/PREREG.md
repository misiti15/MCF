Educational only — not financial advice

# Pyramid round 5 (2026-12-04/05 night) — pre-registration (written and pushed BEFORE any candidate is scored)

Research only: no config, setup, account, order, ledger or assignment change. Locked block 2024-11-01..2025-02-28 is
never read (every bar read goes through a date filter that drops it; asserted on every table).

## 0. Engine, data, costs, windows (all lanes)
- **Engine = the WB-TOP30-1204 pipeline** (research/workbench/wb_top30_1204/code: each setup's live module + live YAML
  block -> raw qualifying bars on research/history2y lab frames -> first-hit / refire chain -> **1-minute exit walk**
  (solo_1130 walk_ext rules: stop first, gap-through at the worse of open/stop, target only when traded through by
  >= $0.01, flat at the 15:55 open) -> testing-account book (100 lots/setup, <= 3 per symbol, stop-cost filter 0.15R,
  -2R per-setup daily latch, shorts ETB >= 90%, price >= $5). No new simulator (ENG1-A). This replaces round 4's 5-minute
  label engine for every lane tonight (lane 1 reports the difference).
- **1-minute caches.** T1: the GET-only SIP 1-minute cache rebuilt on 12-04 by WB-TOP30 for the lab universe
  (1,226 names, 2024-09-16..2026-12-03), read with the locked-block filter. T2: rebuilt tonight with GET-only SIP
  (round 4's prep scripts, 2 workers): the same 488-name list (484 retained T2 names + UVXY/VXX/TLT/GLD),
  2022-10-03..2024-09-13; T2 lab frames + context + 09:35-09:45 head rows built from it with history2y/build_frames.py
  unchanged. Lane 3 adds HYG/LQD/IEF 1-minute bars (GET-only, two requests per window that skip the locked block).
- **Costs: LIVE-L decides** (primshorts_1126 cells_live.json, per price bucket x exit kind, + 1.2 bp borrow on shorts);
  LR8 (bench10 add_r, the 2Y bench's basis) and gross shown. The -2R latch runs on the LIVE-L R.
- **Windows:** T2 = 2023-01-03..2024-09-13 (clean: never used for selection of anything scored tonight);
  2Y = 2024-10-01..2026-10-08 minus the locked block (= FIT 2024-10 + 2025-03..09 and CHECK 2025-10..2026-10-08 of the
  WB bench); LIVE-era replay = 2026-10-09..2026-12-03. For every GEN setup 2Y is in-sample (the generator mined it).
- **Card statistics per window:** n, sessions traded, trades/session, avg R (LIVE-L, LR8, gross), win% vs break-even
  win%, day-clustered t, avg R w/o best day, w/o top-2 days, best-day share, green-day %, by year, median hold minutes,
  random-entry control (label engine t1s1/t05s1 at R = 0.25 ATR: 50 draws of a random eligible symbol at the same date
  and bar, same side, same min_adv -> percentile; approximate for hold geometries, said so), correlation of daily R with
  the Primary-short proxy book (L3-fromopen + RW3 + RW5, same pipeline as-is) and R on that book's 10 worst days.

## 1. Lane T (consultant, HIGH PRIORITY) — out-of-sample T2 bench, AS-IS, no tuning (5 configs)
Each setup exactly as its live module + live YAML block (window, min_adv, refire, geometry) in the WB bench:
- T1 `GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short`
- T2 `GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long`
- T3 `GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long`
- T4 `NM-ETF-late-dip-di-long` — its own ETF list: 100 of its 124 ETFs are in the T2 list (the same 100 as in the T1
  lab universe); the 24 missing names are skipped, not approximated.
- T5 `NM-RWN5-ns3-mon-weakrs-short-WB3` — Monday-only: low power (expect ~20-40 T2 trades), stated on its card.
Caveat: breadth / breadth_open context in T2 comes from the 472-name T2 universe (T1: ~1,200 names).
**Rule (fixed now). HOLDS-T2** = T2 LIVE-L avg R > 0 AND w/o best day > 0 AND w/o top-2 days > 0 AND best-day share
< 50% AND day-clustered t >= 1.5 AND >= 30 trades. **TIER A** = HOLDS-T2 + T2 LR8 avg > 0 + random pct >= 95 + 2Y
LIVE-L avg > 0 and w/o best day > 0. **TIER B** = T2 LIVE-L avg > 0, w/o best day > 0, best-day share < 50%, but t < 1.5
or < 30 trades. Else FAIL. A setup that HOLDS-T2 is flagged as the testing-exposure priority (consultant).

## 2. Lane 1 — BearDiv family on 1-minute exits + the W2 FIT weakness (1 new config; 5 re-checks not counted)
Re-checks (already counted in round 4, re-run on the 1-minute walk, FIT / CHECK / T2): B1 = GEN-261021-01 as-is
(t1s1); B2 = B1 window 10:00-11:00; B3 = B1 with rvol_day <= 0.60, window 10:00-12:00; W1 = B1 with R = 0.5 ATR, t1s1;
W2 = B1 with R = 0.5 ATR, no target, flat 15:55. Question: does exit realism change round 4's verdict (B1-B3 FAIL,
W2 lead)? Answered by the same tier rule as round 4 (PREREG round4 section 2).
**New config W2-R (mechanism, fixed now):** W2 only when SPY's prior-session close <= SPY's 20-day SMA of daily closes
("no dip-buy regime"). Mechanism: in a persistent up-trend (SPY above its 20-day mean) intraday weak tapes are bought
into the close, so a hold-to-close fade of a failed new high loses; FIT (2025-05..09 rally) should be where it hurts.
**Verdict rule:** the FIT weakness is "mechanism-backed" only if (i) W2's trades in the up-trend regime (prior close >
SMA20) have avg R < 0 in at least 2 of the 3 windows (FIT, CHECK, T2) AND (ii) W2-R beats W2 on avg R in each of FIT,
CHECK and T2. Otherwise: "noise / not explained". W2-R itself is scored with the round-4 tier rule.

## 3. Lane 2 — the cost wall: restructure for low cost per R (12 configs)
Population (rule uses only the published as-is 2Y bench, never a restructured number): the WB-TOP30 parents
(blocks_live.json, 58) with >= 300 as-is 2Y bench trades and as-is 2Y **gross** avg R > 0; ranked by as-is 2Y gross
avg R w/o best day; the top 12 (fewer if fewer qualify) are the 12 configs. Lane-T setups are allowed.
**Restructure (one spec for all, 2 parts):** stop at 2x the parent's risk distance (R = 0.5 ATR for 0.25-ATR geometries;
stop_scale 2 for structural stops), NO target and NO trail, flat 15:55 (time stop / SPY exit as the parent).
Mechanism: under LIVE-L the target-exit cell is the most expensive ($100+: 0.104R + 1.9 bp/width) and the market-exit
cell the cheapest; holding to the close lets the gross edge in bps grow with time while only one cheap exit is paid.
**Scoring:** 2Y leg (in-sample, report) and T2 (deciding). Same tier rule as lane T (HOLDS-T2 / TIER A / B / FAIL), plus
the restructure must beat its own as-is parent on T2 LIVE-L avg R (else "restructure does not help"). Breakdown by
price bucket (5-20 / 20-50 / 50-100 / 100+) shown for each.

## 4. Lane 3 — long-side direction source: cross-asset 09:50 state (6 configs)
New data angle (not in breadth_1125 / breadthgate_1127 / daytype_1127 / compassidx_1126 / index_1204, which used SPY,
breadth and setup books; steady_1201 round 7 used cross-asset features only for per-stock IC, never for the SPY
close; round 4 A' used UVXY only as a gate on stock candidates): credit (HYG), rates (TLT), vol (UVXY), sectors.
Decision at 10:15 ET (anchor rule: state measured from the 09:50 close; nothing at 09:30). r_X = X's return from the
09:49 1-minute close to the 10:14 1-minute close. Trade: long SPY at the 10:14 close, exit at the 15:55 open, no stop;
R = 1 x SPY 14-day ATR (prior days); LIVE-L market/market (+ the $100+ cell; over-charges SPY, said so); bps shown.
- X1 credit divergence: r_HYG > 0 AND r_SPY < 0.
- X2 vol not confirming the dip: r_UVXY < 0 AND r_SPY < 0.
- X3 offense leads defense: mean r(XLK, XLY, XLF, SMH) - mean r(XLU, XLP, XLV) >= +0.20%.
- X4 dip without flight to safety: r_TLT <= 0 AND r_GLD <= 0 AND r_SPY < 0.
- X5 risk-on composite: votes {r_HYG > 0, r_UVXY < 0, offense - defense > 0, r_TLT < 0, r_IWM - r_SPY > 0} >= 4.
- X6 risk-on composite with SPY lagging: X5 AND r_SPY <= 0.
**Rule:** PASS (direction-source candidate for a long gate) only if, on T2 (clean), the signal days' mean SPY
10:15->15:55 return (after LIVE-L) > 0 AND exceeds the all-days mean by a Welch t >= 1.5, with >= 40 signal days, AND
the excess is > 0 on FIT and on CHECK. Else FAIL. Reported per window with the unconditional baseline and a random-day
control (same count, 1,000 draws -> percentile).

## 5. Counting
Configs tonight: lane T 5 + lane 1 1 (W2-R; 5 re-checks not counted) + lane 2 12 + lane 3 6 = **24**.
Pyramid lineage ~460 -> ~484. Global trial count ~3,135,300 -> ~3,135,324. Lineage bar sqrt(2 ln N) ~4.3 shown next to
every t. Lane 4 (backlog / scout) only if time remains, pre-registered in an addendum pushed before its scoring.
