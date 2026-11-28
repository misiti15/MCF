Educational only — not financial advice.

# BD&I Saturday deep run 2026-11-28 (week 11-23..11-27: 4 sessions, 11-26 closed, 11-27 half day)

Live numbers are **paper** trades (engine label: Live), R after costs on the LR8 basis (`cost_r_lr8`). The locked
block 2024-11-01..2025-02-28 was never read. No config, setup, exit, assignment, decisions.json or ledger change was
made. The owner's provisional decisions from tonight's exploration (LATCH-OPEN, L3-OUT, B8, T1X2, CRYPTO swing,
COMPASS skip) are pending in the chat thread and were **not** applied or re-tested. Edits outside this folder: the
backlog lines (and the re-rendered BACKLOG.md) and research/owner_inbox/2026-11-28.md.

**Builds on, does not repeat:** origin/explore/2026-11-27 `exploration/` (MORNING_BRIEF, DECISIONS, MONDAY_PLAN,
findings/loss_anatomy, outside P1 PLOCK25, latchopen_monday, gapswitch, rw_target, edgehunt). Settled there and not
re-run here: no positive per-lot edge after costs; losses come from short "baskets"; gap-up short switch failed;
RW 1.25x target failed; wide-stop / hold-to-close failed; LATCH-OPEN replayed on the Monday roster.

**Configurations tried tonight: 8** (rework TP1, TP2; give-back SCP x4, SCB x2). Cumulative about **9,787**
(exploration ~9,680 + top5_1128 99 today + these 8). Clean passes: **0**. **One NEAR: TP1, the thin-print guard.** It passes 5 of 6 live
bars and beats a random same-day cut at the 100th percentile. It misses "largest single-setup worsening ≤ 3R" by
0.96R. Its 2-year lab half is the next step.

## Rule changes around these dates (research/ledger.jsonl): read every figure with these in mind
- **Inside the window:**
  - 11-21: cost-basis fix (QA), retire-at-20.
  - **11-23:**
    - ST7 Primary → On Deck (Primary = L3-fromopen, RW3, RW5, NM-ETF).
    - **BRAKE-BURST:** ≤ 30 new entries per setup per rolling 10 minutes, every account. Plus the brake watchdog.
    - Friday-review-1120 moves: FOOTRACE-EXIT 12, RETIRE-R3 12.
    - BEG-ORB / BEG-GNG testing admissions; Remedy-Q no-entry-after-12:30 testing copies.
    - PSHADOW (L3-rsi5hi, RW6); WW cluster / protect; no human loss alerts.
  - 11-27: GEN seed, GYH V1+V3, ROT-B3 (testing / Graveyard only); half-day flatten 12:55.
- **Earlier, still in force:**
  - 10-23 ST-A: no per-setup stop in the testing arena.
  - 10-29: Primary −2R per-setup latch (closed R).
  - 11-12: LR8 costs; −20R halt on cost R.
  - 11-17 TSZ1: testing half lots with 2x slots, so R is comparable and $ is not.
  - 11-19: Epoch 1. 11-20: stop rounding.
- **Effective 11-30, after the window:** ETF-STOP50 / AV50 for NM-ETF (Primary); Friday-review-1127 moves.
- The 25-session tests below (10-23..11-27) span all of the above.

## 1. Weekly discover workflow (bar cache refresh + backlog re-test)
- **Today's (11-28) scheduled run had not started by the last check** (~16:30 UTC; scheduled for 14:17 UTC).
  - GitHub cron has run 5-6 hours late on the last two Saturdays (11-14 at 19:13, 11-21 at 20:34 UTC), so this is
    not yet a failure.
  - Re-check Sunday, and dispatch by hand if it is absent. That is the owner's call: this run is read-only on GitHub.
- **Last completed: the 11-21 scheduled run [44946961963](https://github.com/misiti15/MCF/actions/runs/44946961963),
  success, 59 min.**
  - Discovery: 1,500 symbols (5.36M decision bars).
  - **Bar cache refreshed:** 1,226 symbols, 112 sessions 2026-06-15..2026-11-20 (locked block excluded).
  - **Backlog re-test:** 391 runnable, 66 scored, 325 skipped. 323 had no lab module, and the same 2 entries as last
    week were broken.
- **Housekeeping fixed tonight:** `mh-1029-earnings-sympathy`.
  - Its `module` pointed at a hold-geometry lab file whose `sympathy.parquet` is not in git, so the re-test errored
    on it every week.
  - Its `module` is now null, with a note, so it is skipped cleanly. Nothing about trading changes.
- **Still open:** `rw-vf2_rsis3_fast10` needs an `rsis_3` column in the lab feature set. That is a feature-code
  change; it is noted on the entry and was not done tonight.
- store-bars: every nightly run this week succeeded (latest 11-28 03:30 UTC, 46103204982).

## 2. Rule-18 rework round (pre-registered in `rework/PLAN.md` before scoring)
**Choice.** `nightly-1124-thin-open-print-guard` (parked).
- It was folded into GAPDEF-1124, which tested gap-*size* thresholds and failed by cutting L3 / RW7 winners.
- Its notes name the open next step: the thin-print guard alone.
- Excluded: everything settled by the exploration, last Saturday's reworks, and this week's failures that named no
  salvage.

**Engine.** The GAPDEF-1124 live engine, unchanged except the configs.
- Data: 10 live journals, run 1, 10-23..11-27 (25 sessions). The gap-down short family, every account copy, with
  identical signals counted once.
- R = pnl_adj / $ risk (LR8).
- Gaps: GAPDEF's SIP file plus 441 new symbol-days from Alpaca (market-data GET).
- The 2-year lab half was **not run**: the bench10 lists are not on this machine.
- Label: live paper journals.

| config | rule | removed (of 4,441) | removed avg R | ΔR | ΔR w/o best day | best day | sessions + | setups better / worse | largest worsening | Primary |
|---|---|---|---|---|---|---|---|---|---|---|
| **TP1** | skip when the first-print gap and the first-minute VWAP gap differ in sign or by > 1 pp | 188 (4.2%) | −0.232 | **+43.6** | **+31.8** | 11-25, 27% | 16/24 | **12 (+50.4) / 6 (−6.8)** | −3.96 (L3-lowdist, On Deck, 12 lots) | 45 lots, +15.0R |
| TP2 | skip when the setup's own gap rule fails on the VWAP gap | 205 | −0.181 | +37.1 | +6.6 | 11-25, **82%** `1 day` | 12/22 | 14 (+41.2) / 4 (−4.1) | −1.96 | 59 lots, +6.1R |

- **TP1 controls** (`tp_control_out.txt`). They were added after the result, so they are labelled post-hoc.
  - Day-clustered t of the daily ΔR: 2.39 over 25 sessions.
  - Random same-day removal of the same lot count per account-day (500 draws): mean +18.5R, p90 +31.0R. **TP1 sits
    at the 100th percentile.**
  - 74 of the 188 removed lots won (+47.8R). The guard does give up winners, but the lots it removes are worse than
    the other lots taken the same day.
- **Verdict:**
  - TP1: **NEAR.** It fails only the ≤ 3R largest-worsening bar, by 0.96R.
  - TP2: FAIL (one-big-day).
  - Lineage: 3 + 2 = 5 configs.
- **What TP1 is and is not:**
  - It is not a live change. It needs the 2-year bench10 lab half, with removed trades worse than kept trades in both
    FIT and CHECK.
  - It is a data-quality guard against a false gap from a thin print, not a per-setup condition filter, so STOP2 (2)
    does not bar it.
  - It is not a size cut either: it removes 4% of lots.
- **Per setup** (`rework/tp_out.txt`, `tp_setups.csv`):
  - Biggest gains: L3-fromopen +13.2R (On Deck / Primary), RW7 +9.3R, L3-fromopen-WB4 +8.1R, RW3S +5.4R.
  - Worse: L3-lowdist (On Deck) −4.0R; five others −0.4 to −0.8R.

## 3. Move Hunt scan: new setup ideas (`scan/NOTES.md`)
- **Capture 11-23..11-27: 10 of 200 big moves (5%), +2.0R.** Long 4/100 (+1.3R), short 6/100 (+0.7R). Last week
  was 5.5%.
- **Misses:**
  - No setup signalled: 67. Traded outside the move: 40. Blackout: 34. Wrong side only: 21.
  - Skipped: 28 (ETB 8, spread / stop-cost 13, **burst brake 5**, latch 2).
  - 133 of the 200 were decided by 09:45.
- **Filed (backlog, status idea, untested): `mh-1128-brake-queue-k6-priority`.**
  - BRAKE-BURST (from 11-23) keeps the first 30 entries per setup per 10 minutes, in arrival order.
  - It dropped 5 big long movers: ZBRA on 11-25; VRTX, MO, HONA and PANW on 11-27.
  - The idea: let the K6 09:50 big-mover ranker (MOVEHUNT_1127; about 10x chance at top 20 on 11-27) choose which
    lots the brake keeps.
  - Test: a paired what-if on the run-2 brake skips vs the lots taken, same count.
- **Evidence added, not refiled:** the 11-24 defensive rotation (medtech, REITs and utilities decided at 09:35;
  0/25 caught) → `mh-1121-defensive-rs-weak-open`.
- **Not filed:**
  - Crypto complex: parked, and the CRYPTO card is pending.
  - 11-25 vol / inverse ETPs: cap-etp is on the do-not-re-run list.
  - Afternoon ag-processor cluster: the peer-cluster mechanism already failed.
- **Data note:** reverse-split leveraged ETPs (NVDQ, NVD, SNDQ, CORD) appear in the library as −48..−66% "gaps".

## 4. Week scorecard 11-23..11-27 (`week.py` → `week_out.txt`, `week_scorecard.csv`)
- Live engine; R after costs (LR8).
- Alpaca $ = the sum of each account's `reports/pl_reconcile` day P/L. Account R = $ ÷ 0.25% of equity (display only).
- Primary is the scoreboard; the rest is context. Graveyard: no stats.

| account | R | trades | avg R | w/o best day | green days | R by day 23 / 24 / 25 / 27 | Alpaca $ |
|---|---|---|---|---|---|---|---|
| **Primary** | **−59.2** | 105 | −0.564 | −0.737 | 1/4 | +0.5 / −11.7 / **−42.3** / −5.7 | **−$3,472.58** |
| On Deck | −403.7 | 711 | −0.568 | −0.606 | 0/4 | −3.0 / −5.2 / **−390.8** / −4.7 | −$6,217.71 |
| **Testing (all)** (A-F) | −901.4 | 3,478 | −0.259 | −0.367 | 1/4 | +57.3 / −95.8 / **−799.5** / −63.3 | −$8,281.92 (TSZ1: $ not comparable with pre-11-17) |
| Setup Generator | +12.7 | 319 | +0.040 | −0.082 | 2/4 | +10.4 / −12.5 / +30.2 / −15.4 | +$816.86 |

**Primary** (rule changes: 11-23 ST7 out and BRAKE-BURST; 10-29 latch; 11-12 LR8 / −20R halt)
- −59.2R on 105 trades. **11-25 alone was −42.3R**, and the −20R halt fired.
- Dollars: journal $ with the LR8 add-on −$3,755; Alpaca −$3,472.58.
- Since 10-23: 8 of 25 days green, −147.0R.
- Per setup:
  - **L3-gap-slope-fromopen-FD** (Gap-Down Recovery Fade): −47.0R / 50, avg −0.940, w/o best day −0.983. On 11-25,
    −35.0R (35 lots, 32 stopped).
  - **RW3-gapdn-rsi5pop-flowsell-short-FD** (Gap-Down Pop Fade, Heavy Selling): −11.0R / 28, w/o best day −0.665.
  - **RW5-heat30-flowsell-rsi5pop-gapdn-short-FD** (Gap-Down Pop Fade): −4.5R / 19, w/o best day −0.357.
  - **NM-ETF-late-dip-di-long** (Late-Day ETF Dip Buy): +3.4R / 8, w/o best day +0.200, `1 day` 88%. AV50 starts 11-30.

**On Deck**
- L3-rsi5hi −213.4R / 360 and L3-lowdist −146.9R / 201, almost all on 11-25. The arena has no per-setup stop (ST-A).
- Best: NM-HL-T75 +2.1R (`1 day`); ST7 +1.9R / 7 in its first On Deck week.

**Testing (all)**
- 11-25: −799.5R.
- The losses were led by the L3 workbench / Remedy-Q copies and by RW7:
  - Testing A, L3-fromopen-WB4: −153.0R.
  - Testing C, L3-rsi5hi-WB5: −168.0R.
  - Testing B, L3-rsi5hi-WB4: −129.8R.
  - Testing F: L3-lowdist-WB4 −125.3R, RQa-1230 −103.6R, RW7 −85.9R.
- Testing D was flat (+1.2R).
- Best:
  - Testing A, GEN-261023-07: +85.1R (`1 day` 107%).
  - Testing D, GEN-261027-10: +43.1R (`1 day` 134%).
  - Testing A, NM-AR-AM-gapdown-capitulation: +19.9R / 32 (w/o best day +0.656, `1 day` 54%).
  - Testing F, CWT14-pdl-lowvol-WB3: +13.5R / 98 (`1 day` 92%).
- Every top record this week is `1 day`.

## 5. Weekly give-back review (`giveback.py` → `giveback/giveback_week.csv`, `giveback_setups.csv`, `caps_week.csv`, `giveback_out.txt`)
**Method**, as in 1121:
- The curve is the runner's per-poll marks (realised + open, after costs). Give-back = day peak − close.
- The peak→close move is split into: lots open at the peak, entries after the peak, twins (same symbol and side
  entered by another setup ≤ 3 min earlier), and late flatten.
- Live engine; descriptive. Graveyard excluded.

**Primary (total give-back 73.2R)**

| day | peak (time) → close | give-back | open lots at peak (winners / losers) | entries after peak | what gave it back | max entries / 10 min |
|---|---|---|---|---|---|---|
| 11-23 | +5.4 (12:49) → +0.5 | 4.9 | −4.6 / −1.6 | +1.2 (12) | open RW5 −2.3; late flatten −2.5 | 6 |
| 11-24 | never above 0 → −11.7 | 11.7 | 0 | −11.7 (25) | RW3 −7.0 (rotation day; latch blocked 86 signals, what-if −5.4R) | 7 |
| 11-25 | +6.1 (11:39) → −42.3 | **48.4** | **−35.0** / −5.8 | −5.0 (4) | **L3 basket: 30 lots open before the 12:00-13:00 stop cluster, −30.9R**; RW3 −2.8 after | 11 |
| 11-27 | +2.6 (11:27) → −5.7 | 8.3 | −5.1 / −1.4 | −1.7 (3) | L3 PANW 3 lots stopped together −2.9; half-day flatten −2.8 | 3 |

- **What gave it back:**
  - Open winners stopped: −44.6R (61%).
  - Open losers: −8.8R.
  - Entries after the peak: −17.2R.
  - Twins: 0.
  - Late flatten: −6.4R (counted inside the other buckets).
  - Exploration's loss_anatomy names the same mechanism: one short setup's basket, stopped together by one broad move.
- **Per-setup −2R latch** (Primary only; the arena has had none since ST-A):
  - It blocked 122 signals (45 first-per-name) worth **−32.5R** (first-per-name −26.4R). **So it saved about
    26-33R this week:** 11-25 L3 +27.7R, 11-24 +5.4R; it cost 0.7R on 11-27.
  - Last week it cost 2.8R.
  - It could not stop the 11-25 basket itself: the lots were already on before closed R reached −2R. That is the
    LATCH-OPEN card's point (pending, not re-tested here).
- **−20R halt (11-25):** blocked 517 first-per-name signals worth −364.7R (engine what-if), so it saved R.
- **Twin cap:** **did not bind in any account this week** (0 blocked signals). Neither helped nor hurt.
  - Twins in the tail: Primary 0, On Deck −15.9R, Testing F −13.4R, Testing E +7.0R.
- **BRAKE-BURST (new 11-23):**
  - It did not bind in Primary (max 11 entries in 10 min across all setups).
  - In the arena, its blocked signals (first per name, engine what-if) were worth: On Deck −498R, Testing C −187R,
    Testing A −178R, Testing F −131R, Gen −52R. So it saved about 1,046R there.
  - It **cost Testing D +235R** (GEN-261027-10 lunch flush buy +287R).
  - Net: about +810R saved, nearly all on 11-25. Slot effects are not modelled.
  - It also dropped 5 Move Hunt big movers (§3).
- **Other accounts (week give-back):** On Deck 427.4R (after-peak −353.5R from 502 entries on 11-25), Testing F
  329.2R, C 216.1R, B 208.0R, A 189.3R, E 110.9R, D 65.7R, Gen 64.0R. 11-25 is 80-95% of each.

**Proposals: tested remedies** (pre-registered in `giveback/PLAN.md`; live paper journals; no bench run tonight).

*SCP stop-cluster pause* (backlog `nightly-1104-midday-index-turn-short-cluster`; never run before)
- SCP-S: after a setup's 3rd stop inside 10 minutes, no new entries for that setup for 30 / 60 min.
- SCP-A: the same after 5 same-side stops in the account.
- Open lots are untouched.
- Data: 25 sessions, 9 accounts, 18,000 lots (`scp.py` → `scp_out.txt`).

| config | lots removed | ΔR | ΔR w/o best day | w/o 11-25 | vs random same-day cut | top-decile winners removed | setups better / worse | largest worsening | Primary |
|---|---|---|---|---|---|---|---|---|---|
| SCP-S30 | 2,358 (13.1%) | +952.8 | +119.4 | +119.4 | **59th pct** | 7.5% | 46 (+1,072) / 26 (−120) | −12.1 | 15 lots, −1.9R |
| SCP-S60 | 2,555 (14.2%) | +957.4 | +124.7 | +124.7 | 36th | 8.8% | 45 / 29 | −18.2 | −1.9R |
| SCP-A30 | 3,636 (20.2%) | +1,059.6 | +94.4 | +94.4 | 0th | 15.4% | 97 / 75 | −20.6 | −20.5R |
| SCP-A60 | 4,458 (24.8%) | +1,178.1 | +195.2 | +195.2 | 0th | 21.9% | 105 / 79 | −93.4 | −8.1R |

- **All 4 FAIL.** The pass needed: ≥ 90th percentile vs random, ≤ 10% of lots removed, ≤ 5% of top-decile winners
  removed, and no setup worse by more than 5R.
- The gain is real on paper (+953R, 87% of it from 11-25), but a random cut of the same lots on the same days gains
  as much (mean +947R).
- Same verdict as LATCH-OPEN's control, FSTOP-U and the exploration: it finds the bad days; it does not pick worse
  lots.
- In Primary it would have **cost** 1.9-20.5R, because RW3 recovers after stop clusters.

*SCB stop-cluster breakeven* (added to PLAN.md before scoring; `scb.py` → `scb_out.txt`)
- At the same trigger (a setup's 3rd stop in 10 min), that setup's open lots marked ≥ +0.25R / +0.50R get a
  breakeven stop. Nothing is blocked.
- Data: 11-12..11-27 (11 sessions, marks after costs), 9 accounts, per-poll marks; 9,445 of 10,854 lots had marks.
  The control is the same rule at a random time on the same account-day (200 draws).

| config | lots touched | booked at breakeven | ΔR | ΔR w/o best day | w/o 11-25 | winners cut | vs random time | setups better / worse | Primary |
|---|---|---|---|---|---|---|---|---|---|
| SCB-25 | 409 | 112 | +10.1 | −8.6 | −8.6 | 41 (10%, −41.2R) | 60th pct | 20 (+30.4) / 10 (−20.3) | 5 lots, +3.2R |
| SCB-50 | 253 | 34 | +2.6 | −3.5 | −3.5 | 12 (5%, −12.3R) | 56th pct | 8 (+10.2) / 8 (−7.6) | 3 lots, +2.1R |

- **Both FAIL.** The effect is small, negative without 11-25, no better than a random-time breakeven, and SCB-25 cuts
  10% of the lots it touches that would have won.
- Polls are 2-6 minutes apart, so this is optimistic both ways.
- The open-winner give-back is a trailing-exit question, and those classes already failed on 11-19.

**Give-back proposals surviving: 0 of the allowed 2.**
- The honest reading after two Saturdays and tonight's exploration: Primary's give-back is one setup's basket stopped
  together (L3 on 11-25).
- Every intraday stand-down we can test is a size cut on bad days.
- What is left that is *not* a size cut:
  - TP1's thin-print guard (a data fault; 100th percentile vs random).
  - The pending LATCH-OPEN / L3-OUT cards, which the owner already has.

## 6. Plan for next week
- **Discover:** confirm today's run, or dispatch it Sunday. Add the `rsis_3` lab feature (housekeeping) so rw-vf2
  scores. Scope a lab-module path for the 323 skipped entries: the weekly re-test still sees only about 17%.
- **TP1 lab half:**
  - Run the bench10 2-year family lists with first-print vs first-minute-VWAP gaps (gapdef_lab.py plus the TP1 rule).
  - Pass = removed trades worse than kept trades in FIT and CHECK, with a per-setup report.
  - If it passes, it becomes a Friday-epoch candidate (a data-quality guard on all gap-down family setups), with a
    skeptic review (rule 27).
- **Monday 11-30:** AV50 starts for NM-ETF. Read day 1 of whatever the owner confirms from the exploration cards
  (LATCH-OPEN / L3-OUT / B8 / T1X2) as rule changes, not as setup quality.
- **Move Hunt:** pre-register `mh-1128-brake-queue-k6-priority` as a paired what-if on the run-2 brake skips (no live
  change). Keep logging capture: 5% two weeks running.
- **Give-back:**
  - No new book rules. Keep the weekly latch / halt / brake / twin-cap what-ifs.
  - BRAKE-BURST's Testing D cost (+235R blocked on a winning GEN long) is the one place where the brake clearly hurt.
    Watch whether it repeats before raising anything.
- **Already queued by the exploration (not duplicated here):** paired WB4 / RQa vs Primary reads, the gross-first
  search, the capture-rate study, and TAGS2 / PAIRED-CARD if approved.

Scripts: `week.py`, `giveback.py`, `giveback/scp.py`, `giveback/scb.py`, `rework/tp.py`, `rework/tp_control.py`,
`backlog_updates.py` (+ `backlog_new.json`, `backlog_notes.json`). Pre-registrations: `rework/PLAN.md`,
`giveback/PLAN.md`.

Educational only — not financial advice.
