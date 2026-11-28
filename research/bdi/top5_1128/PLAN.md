# top5_1128 pre-declaration: execution variants of the top live setups (twenty-first run, Saturday weekly)

*Educational only - not financial advice.*

Written 2026-11-28 after the live ranking (`live_rank.py`, live paper trades only), the Part A live bucket reads and
while the signal cache was being built (signal times only, no R read), **before any history configuration below was
scored**. Results go in `NOTES.md`; this file is not changed afterwards.

## 0. Settled questions (not re-tested tonight; cited where relevant)
From the exploration night 11-27/28 (`origin/explore/2026-11-27`, exploration/MORNING_BRIEF.md + findings/):
no positive edge per lot after costs (findings/edgehunt.md, metrics.md); the RW3/RW5 1.25x target fails under LIVE-L
costs (findings/rw_target.md); the gap-up short switch fails (findings/gapswitch.md); wide-stop (stop >= 1% / 2% of
price) and hold-to-close arms fail (findings/edgehunt.md). Therefore the usual **G01 "stop x1.5" row is dropped for every
setup** (wide-stop family), no hold-to-close row is scored, **G04 "target x1.5" is dropped for the RW3 copy** (target
family settled for RW3), and no gap-up on/off switch is scored.

## 1. Selection (live, rule 7: paper)
Sessions 2026-11-20, 11-23, 11-24, 11-25, 11-27 (5; 11-26 market holiday, 11-27 half day). Primary + On Deck (`testing`,
old Testing 1) + Testing A (`testing2`, old Testing 2) journals, run_id 1, R on the LR8 cost basis (`fetch_live.py`),
S6 and GEN-* out, "-FD" / "-WBn" / "-RQa" copies are their own setup. Last 3 runs = top5_1121, top5_1110, top5_1109.

- **Out - tuned in the last 3 runs, no setup / exit change since** (engine-wide stop rounding 11-20, burst brake 11-23
  and moves are not setup changes): L3-gap-slope-rsi5hi-FD (364, top5_1121), L3-gap-slope-lowdist-FD (201, top5_1109),
  NS3V1-am-widestop-short (172, top5_1121), RW1-FD (89, top5_1109), MF4-h40-open-flowsell (60, top5_1121),
  L3-gap-slope-fromopen-FD (57, top5_1110), NM-AR-AM (40, top5_1109), RW3-FD (35, top5_1110), NM-MF3-FD (26, top5_1121),
  RW5-FD (25, top5_1110).
- **Out - pdl lineage exhaustively tuned (pdl1030/b/c):** CWT14-failbrk-pdl-p05-R2A-long (67).
- **Out - not coverable by the gates1021 harness:** L3-gap-slope-fromopen-FD-WB4 (155; SPYEXIT exits not modelled),
  ULT-13-st7-sharp-long (22; geom S), NM-ETF-late-dip-di-long (20; not a frame-geometry lab setup), MF2-FD-WB3 (13; WB3
  exits, C3-WB), ULT-HV1 (10), RW6G1-FD-WB3 (9; 1-minute VWAP-band guard).
- **Scored (next eligible by live count, 5 sessions):**
  1. MF3-open-flowsell-rsi5hi (38; On Deck -> Live Lab from 11-27, ROT-B3; last top-5 tune top5_1104 era). t1s1 short,
     09:50-11:00, ADV >= $95M.
  2. RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230 (22; Testing A from 11-23; **first top-5 tune**; Remedy-Q labelled
     live test - tonight's rows do not change it). t1s1 short, 09:50-12:30, ADV >= $95M.
  3. NM-HL-T75-pm-long (9; On Deck; last tuned top5_1106). t05s1 long, 13:00-15:00, ADV >= $125M.
  4. ULT-07-pm-volatile-dip-long (8; Testing A from 11-20; **first top-5 tune**). t05s1 long, 14:00-15:00, ADV >= $20M,
     refire cooldown 0.
  5. ST7-rsi50dn-long-pm-t1s1-FD (8; Primary -> On Deck 11-23; **first top-5 tune**). t1s1 long, 09:50-15:00, ADV >= $95M.
  None is a Primary setup now. A winner can at most be proposed as an **additional Testing setup**.

Rule changes in effect inside the Part B window (research/ledger.jsonl effective dates): ultimate_1119 admissions incl.
ULT-07 (11-20), stop-price rounding direction (11-20), FOOTRACE-EXIT / GY-FOOTRACE / ROT block 2 (11-20), BRAKE-BURST +
BRAKE-WATCHDOG act on all accounts (11-23), Remedy-Q copies incl. RW3-RQa (11-23), ST7-MOVE Primary -> On Deck (11-23),
PSHADOW (11-23), beginner_1120 admissions (11-23), GYH V1+V3, ROT-B3 (MF3 -> Live Lab) and the GEN seed (11-27). Already
in force: LR8 cost model (11-12; all live R here re-priced on LR8), TSZ1 testing half-size lots (11-17; R comparable, $
not). After the window: ETF-STOP50 / AV50 for NM-ETF and the Friday review 11-27 moves (11-30).

## 2. Harness, data, costs, splits (unchanged from top5_1121)
- Data: 2-year lab frames per `research/bdi/1104/DATA.md` (frames to 2026-11-04).
- Entries: gates1021 live-shaped signal rows rebuilt by `build_cache.py` from THIS checkout's config (to /dev/shm/t28/g).
  Exits: the top5_1028 simulator, unchanged; 0.25-ATR units; r divided by the stop multiple (same $ risk).
- **Parity gate:** each parent's simulated R must equal the cached production R (mean |d| < 0.002R).
- Costs: entry 1c + 1 bps x time-of-day multiplier; target limits free; stops +2c; market exits 1c + 1 bps; x3 on the
  extended tier (backtest cost model; LR8 for live rows only).
- Locked block 2024-11-01..2025-02-28 never loaded. TRAIN <= 2025-12; VALID 2026-01..03 + 2026-07..09-15; HOLD dropped,
  scored once only for a Testing candidate.
- Random control = gates1021 same-minute random entry (ADV >= $95M) at the parent geometry (c_short_t1s1 for MF3 / RW3-RQa,
  c_long_t05s1 for NM-HL / ULT-07, c_long_t1s1 for ST7).
- Compass on history (G17 / G18): W60 15-min compass from `research/bdi/top20/compass_2y.py` (rebuilt tonight).

## 3. Grid (one knob per row, relative to each parent; every row counts): 20 x 4 + 19 = **99 configurations**
| id | knob |
|---|---|
| G01 | **dropped** (wide stop; settled by edgehunt) |
| G02 | stop x0.75 (same $, target price unchanged) |
| G03 / G04 | target x0.75 / x1.5 (G04 not scored for RW3-RQa: rw_target settled) |
| G05 | half off at 0.5 x target distance, stop to break-even |
| G06 / G07 | time stop 30 / 60 min if best < +0.25R |
| G08 | clock exit: MF3 12:00, RW3-RQa 13:30, ST7 15:00, NM-HL / ULT-07 15:30 |
| G09 | limit entry 0.1 x stop better |
| G10 | next-bar entry |
| G11 / G12 | window halves: MF3 < 10:15 / >= 10:15; RW3-RQa <= 10:30 / > 10:30; NM-HL < 14:00 / >= 14:00; ULT-07 < 14:30 / >= 14:30; ST7 < 12:30 / >= 12:30 |
| G13 | CF: est. round-trip cost <= 0.15 x stop $ |
| G14 | skip price < $20 |
| G15 | first 5 per session |
| G16 | SPY side filter (shorts: SPY not above its open at signal; longs: SPY not below) |
| G17 | skip against a confirmed compass |
| G18 | half size against a confirmed compass (sizing, same trades) |
| G19 | ADV floor x1.2 (MF3 / RW3-RQa / ST7 114M, NM-HL 150M, ULT-07 24M) |
| G20 | re-entry cooldown: first signal per symbol-day only (identical to the parent for the four non-refire setups; counted) |
| G21 | **loser pattern as opportunity** (whole live record, one per setup): MF3 skip SPY flat (+/-0.10%) vs its open at signal (live SPY flat at 10:00 -0.41R n 45, 54% of losing R on 38%); RW3-RQa skip SPY flat at signal (live flat at 10:00 -1.18R n 6, 46% on 27%); NM-HL skip SPY above its open by > 0.10% at signal (live at 10:00 -0.27R n 34, 65% on 44%); ULT-07 skip SPY below its open by > 0.10% at signal (live -0.21R n 5, 99% on 62%); ST7 skip price $20-50 (live -0.42R n 14, 32% on 21%) |

- Beats parent: d R per parent signal > 0 in TRAIN and in VALID, and day-clustered t of the improvement >=
  max(1.5, sqrt(2 ln 20)) = 2.45 per setup (2.43 for RW3-RQa, N 19); study-wide N = 99 -> 3.03 reported too.
- **Testing bar (rule 22, BAR90):** beats parent, exp > 0 in TRAIN and VALID, day-clustered t (TRAIN+VALID) >=
  0.9 x max(1.5, sqrt(2 ln N_lineage)), WF >= 54% positive months, up and down sessions > 0, positive without the best
  day, beats random entries. Lineage N (conservative): MF3 base: MF family (largest MF lineage 935,064) + 20 = 935,084;
  RW3-RQa: RW3-FD 935,034 + 19 = 935,053; NM-HL-T75: 34,034 + 20 = 34,054; ST7-FD: 120,375 + 17 (top5_1103) + 20 =
  120,412; ULT-07: discovery count unrecorded, largest backlog lineage 935,084 + 20 = 935,104.
- No-strangle screen (BDI charter) reported for every filter row: keeps >= 70% of trades and >= 90% of top-decile winners.
- Only a variant meeting the Testing bar is scored once on HOLD (rule 18 rising bar) and proposed as a DECISION.
- Winners (beats parent) go to research/backlog.jsonl, tag `top5-tune`; the grid line per setup is logged as parked.
- Cumulative configuration count: ~9,680 (exploration 11-27) + 99 = ~9,779.

## 4. Part A (descriptive, tunes nothing, not in N)
Full 20 read live (weekly full pass; leaderboard as of 11-27, GEN-* out). Two-year second opinion (bt_lab1104 lists,
unchanged since 11-04) for the 7 of the 20 that have one: RW3-FD, RW5-FD, L3-fromopen-FD, NM-MF3-FD, ST7-FD, MF4 base,
RW7-FD. Compass at entry only on sessions with a recorded `mcf-data-compass` row (11-06 onward); earlier sessions "n/a".
