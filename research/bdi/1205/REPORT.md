# BD&I Saturday deep run — 2026-12-05

Educational only — not financial advice. Research and reporting only: no config, ledger, assignment, account or order
change; Alpaca not called; journals read as copies (deleted after). Locked block 2024-11-01..2025-02-28 not read.

## 1. Discover workflow (dispatched 10:33 ET, run 47536925521)
- **Finished OK at 10:58 ET.** Mine 20 min; bar cache refreshed to the last session (lab cache 1,226 symbols, 121
  sessions 2026-06-15..2026-12-04; 1,220 symbols topped up from 11-28); backlog re-tested: 400 runnable, 66 scored,
  334 skipped (non-lab / not runnable on the cache), 1 mask error (`rw-vf2_rsis3_fast10`: missing feature `rsis_3`,
  housekeeping). Not re-dispatched.

## 2. Rule-18 rework round — research/rework_1205/REPORT.md
- 10 configs, 0 finalists, 0 passes. Earnings fade: right sign, too small (+0.045 ATR gross, −0.021 LIVE-L).
  SQZR2 crowded day-2 fade: wrong sign (−0.326 LIVE-L, t −3.0). SQZR2 ran on FINRA data already on research-data,
  so BORROW-FREE was not needed for it.

## 3. Scout (light scan) — 2 new backlog ideas, both with a mechanism
- `scout-1205-shvol-intraday-short` (SHVOLI1): prior-day FINRA short-volume ratio top decile + modest up day -> short
  after 09:50 (Hu-Jones-Zhang-Zhang, JFE 2025: shorting flow predicts lower returns). Data on disk; no owner pick needed.
- `scout-1205-premkt-rvol-inplay-950` (PMRV1): stocks in play ranked by pre-market relative volume, trade the 09:50
  range break. **Needs PREMKT.**
- Skipped (no new mechanism or already covered): overnight-to-intraday reversal (= ER / FAMC tonight), volume shocks ->
  overnight returns (not intraday), opening-hour drift (before 09:50).

## 4. Week scorecard 11-30..12-04 (live paper journals, run 1; trade R after costs on the LR8 basis; day = ET date of
entry_time, journals' mixed +00:00 / -05:00 stamps normalised; account R = $ after costs / $125 (1R = 0.125% of $100k))

**Rule changes inside the window:** 11-30 ETF-STOP50/AV50 (NM-ETF, H only) + Friday-review-1127 moves; **12-02 ARENA**
(ledger 2026-12-02-arena-*: one rulebook, 1R = 0.125%, −2R per-setup stop in every account, SHOCK-V, ARENA-MAP moves of
26 setups, TOP30 priority, Primary -> Testing H, On Deck -> Testing G); **12-03 HALT-SCALE-1202** (−20R account halt
removed in Testing A-H, the −2R stop counts closed + open R, catastrophe backstop 2.5R x setups) and ROT-B4 (6 setups to
the Graveyard). So 11-30/12-01 and 12-02..12-04 are run under different rules; both halves shown.

| account | trades | trade R | account R | avg R | avg R w/o best day | best-day share | day t | median day | R 11-30..12-01 | R 12-02..12-04 |
|---|---|---|---|---|---|---|---|---|---|---|
| **Testing H** (old Primary) | 275 | −17.8 | −3.9 | −0.065 | −0.147 | — | −0.80 | −8.2 | −6.1 | −11.7 |
| Testing G (old On Deck) | 151 | −12.6 | −2.1 | −0.083 | −0.130 | — | −1.39 | −1.6 | −2.9 | −9.7 |
| Testing A | 233 | −54.3 | −3.5 | −0.233 | −0.283 | — | −3.39 | −10.6 | −29.8 | −24.5 |
| Testing B | 114 | +6.1 | +0.7 | +0.053 | −0.084 | 198% (`1 day`) | +0.43 | −0.9 | −0.4 | +6.5 |
| Testing C | 190 | −8.8 | −0.9 | −0.046 | −0.083 | — | −0.69 | −2.4 | −14.0 | +5.2 |
| Testing D | 332 | −18.8 | −1.8 | −0.057 | −0.092 | — | −1.27 | −5.2 | −2.9 | −15.9 |
| Testing E | 234 | −49.7 | −6.9 | −0.213 | −0.249 | — | −3.23 | −8.7 | −11.6 | −38.1 |
| Testing F | 242 | −50.7 | −3.0 | −0.210 | −0.250 | — | −4.04 | −10.9 | −19.2 | −31.5 |
| Setup Generator | 384 | +26.6 | +0.8 | +0.069 | −0.009 | 107% (`1 day`, 12-03) | +0.72 | −5.0 | −14.2 | +40.8 |

Graveyard: no stats (owner rule). Best-day share "—" = total negative.
- **Testing H:** days +2.1 / −8.2 / −10.0 / +11.2 / −13.0 (2 of 5 green). L3-gap-slope-fromopen-FD −17.6R / 91
  (w/o best day −0.265) is the whole week's loss; RW5 −6.0, RW3 −3.0; ULT-05-withgap-cont-long +6.0 / 46 (w/o best day
  −0.053), CWT05-flush +1.3 / 5.
- No account is positive without its best day. Arena total (no Graveyard) −180R / 2,155 trades.

## 5. Give-back review (peak = max mark-to-market of the day from the per-poll snapshots; give-back = peak − close)
| account | week give-back | open winners stopped | open losers | entries after the peak | twins | late flatten |
|---|---|---|---|---|---|---|
| Testing H | 53.5 | −24.8 | −9.4 | −19.3 | −0.4 (8 lots) | −2.9 |
| Testing G | 30.1 | −17.2 | −2.4 | −10.5 | −2.8 | +7.7 |
| Testing A | 58.9 | −23.3 | −5.0 | −29.6 | 0 | −6.9 |
| Testing B | 18.6 | −13.0 | −4.3 | −1.3 | 0 | +6.1 |
| Testing C | 39.4 | −20.8 | −4.9 | −13.7 | −1.1 | −6.7 |
| Testing D | 46.6 | −16.2 | −2.9 | −25.6 | −1.1 | −0.1 |
| Testing E | 57.2 | −5.4 | −2.8 | −47.4 | −1.2 | −3.6 |
| Testing F | 54.4 | −8.7 | −4.3 | −30.5 | +0.9 | +9.4 |
| Setup Generator | 61.7 | −32.8 | −7.3 | −17.3 | 0 | +119.5 |
- **Testing H by day:** 12-02 peak +7.5R at 13:34 -> close −10.0 (open winners −15.6R, mostly L3-fromopen); 12-04 the
  day peaked at 09:46 (0.0R) and all 50 trades came after it (−13.0); 11-30 / 12-03 gave back 7.1 / 7.5 from peaks at
  15:00 / 13:53. Biggest single sources all week: GEN-261125-04 (Gen) −25.8R open winners lost, L3-fromopen (H) −14.4,
  RW7-gapdn-bounce-early-short-FD (F) −34.7R from entries after the peak.
- **Twin cap: did not bind anywhere** (0 twin-cap rows; live twins 0-8 lots per account, −0.4R in H).
- **−2R per-setup stop (corrected what-if: unfillable dropped, first signal per name-day, spread + 0.05R haircut;
  + = the blocked signals would have made R):** Gen +1.5, A +2.4, B +1.9, C +29.7, D +0.4, E +8.6, F −22.2, G +0.7,
  H +5.1 -> net about +28R of missed winners this week, two thirds from one name-day cluster (C 12-04 L3-rsi5hi-WB5).
  It saved 22R in F on 12-03 (RW7). Closed-only stop 11-30..12-02 ≈ +1R either way; closed + open (from 12-03)
  carries nearly all of it. One week, two days of the new version: an insurance cost so far, not a verdict.
- **Remedy tested (pre-registered giveback/PLAN.md): P1 TRAIL-LATCH** (a setup stops new entries after its closed R
  peaks >= +P and falls back D): live journals 11-12..12-04, 13,009 trades, 214 setups.
  - P1a (+3R peak, 2R fall): +4.7R total, 0.6% of lots, both halves + (+3.0 / +1.7) but +1.2 w/o its best day and
    **no better than cutting the same number of that setup's lots at random (random +5.0R)**; 3 setups better (+7.5R),
    3 worse (−2.8R, worst RW7-early −2.2R). FAIL.
  - P1b (+2R peak, half the peak): −8.0R; 5 better (+14.3R) / 4 worse (−22.3R, RW7-early −18.7R). FAIL.
  - **0 proposals survive.** The give-back is mostly losing setups losing after the peak (E/F/A), which the −2R stop and
    the PILE-SHADOW card already address; open winners stopped is the second bucket and the stop-cluster breakeven /
    pause tested on 11-28 failed. No new guardrailed item proposed.

## 6. Next week (12-07..12-11)
- **Mon 12-07:** first session of SEATFILL-1204 (10 new setups in Testing B / E: 5 Tier A Workbench copies, 1 Gen
  graduate, 3 GENX shorts, 1 wider-stop short; the PYR4W2 copy is off). Watch only for faults: fills, latch, first-day
  errors; no verdicts before 15 active days / 30 trades. Also live from 12-07: L3-COPIES to the Graveyard,
  Friday-review-1204 (4 FOOTRACE exits), GEN extra batch.
- **Start guards** first real test at 09:05 / 09:21 / 09:36 — check every account was polling before 09:50.
- **NVDL check Mon 10:00.** **FR-PLAN-SYNC due by the 12-09 close** (footrace plan copy on the code branch).
- **Research direction:** stop mining bar recipes (6 searches + tonight = 0 passes in ~57,000 configs/cells). Next:
  (1) SHVOLI1 on T3/T2 (FINRA on disk, 2 configs); (2) if PREMKT is answered yes, the pre-market backfill and PMRV1 /
  D2PM rework; (3) if BORROW-FREE is yes, the FINRA/iBorrowDesk squeeze-long test; (4) keep the FAMC forward shadow
  running. Every new idea is judged on T3 -> T2 -> 2024-26 with LIVE-L before it takes a seat.
