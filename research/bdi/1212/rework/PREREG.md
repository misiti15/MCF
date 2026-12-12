Educational only — not financial advice.

# BD&I Saturday 2026-12-12 — rule-18 rework round: pre-registration (written before any score below)

## Which failed idea, and why this one
Candidates were the failed / parked backlog lineages with a mechanism (C3-MECH) and a named, untested salvage:
- **SQZR (FINRA crowding) — chosen.** REWORK-1205 SQZR2 (crowded names after a >= 10% jump, fade day 2) failed with the
  WRONG sign (LIVE-L −0.326, t −3.0): big up days in crowded names are squeezes. Its named salvage is SHVOLI1
  (backlog `scout-1205-shvol-intraday-short`): keep the crowding signal but cap the prior up day at +1..+5% (no
  squeeze days) and require today's tape to confirm (below open and VWAP, SPY not up). Mechanism: Hu, Jones, Zhang &
  Zhang (JFE 2025) — short-sale flow predicts lower returns; the prior-day FINRA short-volume ratio is a public pre-open
  proxy for that flow. Data on disk (research-data finra_shvol_2024/2025/2026.parquet, non-locked files only).
- Not chosen: ER earnings fade (REWORK-1205: right sign, +0.045 ATR gross, the neighbourhood ER3/ER4/ER6 already tried,
  no salvage named); MAC10F (post-hoc, may not be scored on the window that suggested it); TP1 (closed 11-30);
  PMTURN / IDXLOW / SECGAP / RSHOD (index-state families that reduce to day direction, no salvage named).
- Guardrails: none of the CLAUDE.md "stop doing" items is touched (no CWT12/14 variant, no execution tune, no gate on a
  proven setup, no day-type switch: SPY fromOpen <= 0 is an entry context condition from the backlog spec, the same
  point-in-time `spy_fo` column LabStrategy uses live).

## Rule (from the backlog spec; T1 trigger written out here because the T3/T2 bench frames are not on this machine)
- Universe: lab universe, adv20 >= $95M, price >= $5. ETB history is not available: every name counts as shortable
  (optimistic; disclosed).
- Day t-1 (the symbol's prior session in the lab daily table): SVR = shortvolume / totalvolume with totalvolume >= 100k;
  rank SVR across the lab universe that day. Prior-day return close(t-1)/close(t-2) − 1 in [+1%, +5%].
- Day t: short at the close of the FIRST 5-minute bar with tod 0950..1100 where fromOpen < 0, vwapDistPct < 0 and
  spy_fo <= 0. One trade per symbol-day. Exit geometry t1s1 (lab brackets), flat 15:55. Production + time-of-day costs
  (gates.lab_trades).
- **Configs (2):** SH10 = SVR top 10% of the day; SH20 = SVR top 20%.
- **Controls (reported, not counted):** CTRL-ALL = the same trigger on every name with the +1..+5% prior day, no SVR
  condition (the backlog's falsifier: edge over it must be > 0); CTRL-LOW = SVR bottom 10% (dose-response, info);
  random-entry = same symbol-days, short at a random bar 0950..1100 (200 draws), percentile.

## Engine and data
E2 2-year screen: lab frames (research/history2y, read-only) + gates.lab_trades; label **2-year screen (E2)**.
Sessions 2024-10-01..2026-10-09 (FINRA files end 2026-10-09), locked block 2024-11-01..2025-02-28 never read (lib
refuses it; the *_lockedblock FINRA files are not downloaded; asserted in the script).
Splits: TRAIN <= 2025-12-31, VALID 2026-01-02..2026-10-09.

## Bars (set now)
Lineage SQZR: 12 configs before tonight + 2 = N 14 -> day-clustered t bar = gates.t_required(14) = 2.30.
PASS needs all: n >= 60; day t >= 2.30; TRAIN and VALID avg R > 0; avg R w/o best day > 0 and w/o top 2 days > 0;
best-day share < 50%; avg R − CTRL-ALL avg R > 0; random-entry percentile >= 90%. A pass means "Workbench-style
admission review next" (testing arena only, label "debatable / derived" if applicable), never a live change tonight.
Finalists (n >= 50, avg R > 0, w/o best day > 0, best day < 50%) are all reported.
