# Blocked-signal audit (owner 2026-10-22: "We don't want setups sitting unused because of hiccups")

*Educational only — not financial advice. Read-only audit of the five intraday accounts, run Mon/Thu after the close.
Intended blocks are reported, never changed here. Replays are replays, not live results.*

Method: `research/ops/pollspeed1022.md` (decision bars a poll never saw). Scripts: `research/ops/blocked1026_audit.py`
(poll logs `polls/<date>/*.jsonl.gz` via `mcf.execution.runner.read_poll_log`, journals `run_id=1` signals and
`run_id=2` what-if trades, frozen `setups/<date>.json`; output `blocked1026_results.json`) and
`research/ops/blocked1026_replay.py` (full-coverage replay of the same sessions with `python -m mcf.replay run
--as-live --universe live --fills costs`, current code = GX1 clock gate; output `blocked1026_replay.json`).
"Net" = what-if R after the production cost model ($0.01/sh + 1 bps per side, no slippage on target exits, +$0.02/sh
on stops). Coverage = share of the account's lab decision bars (5-minute bars 09:50–15:00 × symbols with bars) that a
poll evaluated, *including* bars before a late start; "own" = from the account's first poll.

## Running table

| audit | sessions | coverage % Primary / T1 / T2 / Graveyard / Gen (own window) | never fired (broken) | unintended blocks (count, what-if net R) | value |
|---|---|---|---|---|---|
| **2026-10-26** (first) | 10-22, 10-23, 10-26 | 10-22: 99.3 / 95.3 / **63.7** / 92.1 / **52.6** · 10-23: 99.3 / 99.8 / 91.9 / 93.2 / 93.0 · 10-26: **84.1 / 84.1 / 77.4 / 83.9 / 57.1** (own 99.9 / 99.9 / 91.9 / 99.7 / 99.9) | 83 of 182 enabled (P 2, T1 13, T2 19, GY 0, Gen 49); **broken 0**: 55 rare on these days (replay 0 too), 28 lost to coverage / old gate | broker rejects 12 (+2.4R), "missed: triggered" 6 (+3.1R), crosscheck 1 (+0.3R), job crash 1 (Primary 10-23, 4.1 min, **fixed PR #117**), late start 10-26 (all accounts 10 of 63 decision bars, Gen 27) | unintended skips +5.8R net (19 signals); 10-26 late-start replay **−105R / −$1,495** over 593 trades (would have lost; Primary −12.6R / −$140, missed1026 old gate −1.5R / −$26) |
| **2026-10-29** | 10-27, 10-28, 10-29 (GX1 clock gate) | decision minutes of 77: 10-27 77 / 77 / 77 / 77 / 77 · 10-28 77 / 77 / **76** / 77 / **76** (handover 5.7 / 5.8 min, 14:35 bucket) · 10-29 77 ×5 (99.8% overall; polls < 90%: T2 70-82%, GY 72-82%, Gen 59-69%, non-lab only) | 67 of 209 enabled (P 0, T1 7, T2 10, GY 0, Gen 50); **broken 0** (load failures 0; rare by design / regime-gated / young; GEN-261020-09 low odds but fires in replay) | broker rejects 12 (8 bracket leg past base −8.4R, 4 buying power +2.5R), crosscheck 1 (−0.4R), no quote 1 (+0.9R), missed-triggered 0, crash 0; missed 14:35 bucket T2 / Gen 10-28 (≈ 1-5 signals); Gen 8 unbooked (HK-RECON-GEN) | unintended skips **−5.4R net** (14 signals, would have lost); place in line 212, −60.8R, no change; ETB +40.6R (T1 L3 2x ETFs), rest saved money; no fix, no decision |
| **2026-11-02** | 10-30, 11-02 (GX1; Testing cost filter from 10-30; R2A legs T2 from 11-02) | decision minutes of 77: 10-30 **75 ×5** (handover 11.2-13.8 min, 14:40 + 14:45 decisions; standby setup-python ~10 min) · 11-02 77 / 77 / 77 / **76** (GY 14:30, slow 16 s poll) / 77 (759 / 770 = 98.6%; polls < 90%: T2 79 / 77%, GY 80% on 10-30, Gen 76 / 66%, non-lab minutes only) | 67 of 209 enabled (P 1, T1 8, T2 18, GY 0, Gen 40); **broken 0** (load failures 0; R2A short leg idle by its regime: 11-02 was a long-leg day, spy_prng present) | broker rejects 50, all buying power (GY 38 on 11-02 −2.6R, Gen 12 on 10-30 +8.0R); crosscheck / no quote / missed-triggered / crash / data-stale 0; 11 missed decision minutes (≈ 31,000 symbol-minutes, not priceable); Gen 39 unbooked (HK-RECON-GEN); Primary −2R latch one lot late 11-02 (HK-LATCH, −1.0R) | unintended skips **+5.4R net** (50 signals); place in line 204, −70.1R, no change; Testing cost filter 91 skips −29.8R saved; ETB −282R saved overall (T2 +36.5R); no fix, no decision |
| **2026-11-05** | 11-03, 11-04, 11-05 (7 accounts from 11-05; UNI1 T2 from 11-04, ROLL1 from 11-05) | decision minutes of 77: 11-03 **76 / 76 / 76 / 76** / 77 (14:30 hand-over) · 11-04 **76** / 77 / 77 / **76** / 77 (14:30) · 11-05 **74 / 75 / 74 / 75 / 74**, Explore 1 **75**, Live Lab **75** (14:40 + 14:45 outage gap 12.7-14.8 min; 10:05 P / T2 130-s fetch; 10:10 Gen) (1,286 / 1,309 = 98.2%; polls < 90%: GY 78-85%, Gen 82 / 73 / **47%**, T2 85% 11-03, E1 77%, LL 81%) | 63 of 252 enabled (P 0, T1 6, T2 14, GY 0, Gen 20, E1 13, LL 10); **broken 0** (load failures 0; ROLL1 42: 19 fired day 1, 23 index / breadth gated on a crash day; IDX dip met, no 20% bounce, checked on SIP bars) | crosscheck 13 (+18.3R, Gen MU complex 11-05), buying power 83 (+15.9R: GY 59 11-03, Gen 20 at 14:50 halt-restart #152), bracket 36 (−8.1R), missed-triggered 1 (−1.1R); 23 missed decision minutes (14 outage #151, 6 at 14:30 hand-over, 3 slow fetch / poll); restart catch-up entries 61 (backlog); Gen 69 unbooked (#154) | unintended skips **+25.0R net** (133; +12.1R without the halt-restart 20); place in line 261, +0.3R, no change (Gen +11.1R, 1 day); costliest intended GY ETB +32.1R, T1 split-tape +14.9R; −2R stop −368R saved; no fix, no decision (14:30 hand-over alignment queued) |
| **2026-11-09** | 11-06, 11-09 (both bot-dispatched; 11-06 change-over 14:38, 11-09 08:50 start + self-hand-over 14:39; EXPO1109 GEN temp moves 11-09) | decision minutes of 77: 11-06 77 / 77 / **76** / **76** / **76**, Explore 1 77, Live Lab **76** (14:35 bucket at the 14:38 change-over) · 11-09 **76** (P, 14:30 bucket at the self-hand-over) / 77 ×6 (1,073 / 1,078 = 99.5%; 08:50 start polled from 09:30:01 = 0 lost; polls < 90%: GY 70 / 67%, Gen 53 / 63%, E1 78% 11-09, LL 82 / 82%, non-decision minutes only) | 71 of 211 enabled (P 0, T1 2, T2 2, GY 0, Gen 44, E1 11, LL 12); **broken 0** (load failures 0; two up days: breadth < 0.5 / SPY- / QQQ-down gated GEN, IDX no dip, LD breadth, CWT04 / CWT05 / CWT13-z075 crash-day setups; moved GEN-261019-03 / -261026-02 in T1 p0 0.40 / 0.87) | buying power 1,025 (Gen 785 −131.7R, GY 240 +3.9R; HK-GEN-BP), bracket 16 (+6.7R), crosscheck 8 (−0.1R), missed-triggered 4 (T1 orb20_a 11-09, −1.1R); 5 missed decision minutes (≈ 48 signals, not priceable); data-stale / outage / crash / failed flatten / unbooked 0 | unintended skips **−122.3R net** (1,053; −51.1R gross; would have lost — Gen BP rejects saved money); place in line 387, −22.1R, no change (GY +14.8R, mostly twin heat_fade, split days); costliest intended Primary ETB +34.2R (L3-fromopen-FD), max positions per setup +84.1R (Gen GEN-261021-02 / GY CWT12 coil); no fix, no decision |
| **2026-11-12** | 11-10, 11-11, 11-12 (10 accounts from 11-12; rename 11-11/12: T1 = On Deck, T2 = Testing A, E1 = Testing B, LL = Testing C; D / E / F new 11-12; TEAM-6 Primary from 11-11; from 11-12: LR3 / LR8 cost-in R latches + live cost model, LR5 position check, halts −300R in testing / Gen, Gen / GY sizing + caps REPV) | decision minutes of 77: 11-10 77 ×7 · 11-11 P **76** (14:30 bucket, hand-over) / OD 77 / A 77 / GY **76** (14:30) / Gen **74** (14:40-14:50 + 15:00, 5.8-min polls) / **Testing B 51 (66.2%, runner lost 12:18 → 14:30, 132.6 min, OPS-EX1-RUNNER)** / C 77 · 11-12 P 77 / OD 77 / A 77 / GY **76** (14:35, 4.2-min hand-over) / Gen **74** / B 77 / C 77 / D / E / F 77 (1,813 / 1,848 = 98.1%; polls < 90% of 384: OD 84-86%, A 84% 11-12, GY 68-83%, Gen 53-70%, B 49-85%, C 71-74%, P 88% 11-10) | 66 of 254 enabled (P 0, OD 1, A 4, GY 0, Gen 31, B 8, C 10, D 5, E 5, F 2); **broken 0** (load failures 0; Gen 31 = SPY- / QQQ-down-margin and breadth-gated: no "ltm" context setup fired on any of the 3 days; B / C / D / E / F = IDX / LD index-turn, CWT04 / LIQ-pdl crash-day, 2 GEN graduates 1 day) | buying power 762 (Gen 394 −163.5R, GY 368 −2.0R; **0 on 11-12 after the REPV sizing change**), bracket 9 (+1.6R), crosscheck 10 (+2.1R), missed-triggered 2 (OD orb20_a, +0.2R); LR5 position_mismatch 0 (no skips, health [] in all 10); data-stale / outage / failed flatten / unbooked / halt skips 0; 35 missed decision minutes (26 Testing B runner loss ≈ 2.5 signals; 9 hand-over / slow Gen poll) | unintended skips **−161.7R net** (783; −113.3R gross; would have lost — Gen BP rejects saved money); place in line (other setup) 307, +11.5R, no change; Primary L3-gap-slope-fromopen-FD 30-lot cap 648 skips +362.5R on 11-12 (intended); costliest other intended Primary ETB +139.3R, GY spread +120.8R; no fix, no decision |
| **2026-11-16** (lean, outage-delayed) | 11-13, 11-16 (11-13 manual start 09:46, run hit its time limit ~15:41 → Gen / GY flatten_failed = HK-FLAT-1113) | decision minutes of 77, 10 accounts (P / OD / A / GY / Gen / B / C / D / E / F): 11-13 **72** ×10 (09:30-09:50, late start; then max gap 1.8-4.2 min) · 11-16 **76** ×8 (14:25 at the hand-over, OPS-HANDOVER) / 77 C, F; longest gap 2.0 / 2.4 / 3.3 / 4.3 / 3.1 / 3.8 / 4.3 / 3.0 / 3.5 / 2.7 min, none > 5; nothing < 90% | zero signals since 11-12 (enabled 11-16): P 0 / OD 0 / A 9 / GY 0 / Gen 9 / B 6 / C 9 / D 10 / E 13 / F 6 = 62 of 204; 36 are GEN setups enabled in their account only from 11-16 (new); rest rare (IDX / LD index-dip & breadth-turn gated, POD breadth thrust, CWT04 backside dormant, ST5 / NM-PM rare); broken 0 (not re-checked, lean) | 11-13: OD missed-triggered 3, Gen bracket reject 1 · 11-16: GY **position mismatch 12** (10 untracked 11-13 lots still at the broker, TYL…WTS) + bracket reject 1; crosscheck 0, buying power 0; not priced (lean) | no setup fix; carried GY 10 / Gen 4 broker positions = HK-FLAT-1113 still open (owner) |
| **2026-11-19** | 11-17, 11-18, 11-19 (10 accounts; 11-17 TSZ1 testing half size + 15 WB copies + shadow run 3; 11-18 GY-BENCH; 11-19 C3 Epoch 1, EXIT100, ROT / ROT2, U9-TGT, U9-ETB bulk borrow list; hand-over now 14:15) | decision minutes of 77: **77 in all 30 account-sessions (2,310 / 2,310 = 100%)**; longest gap 2.3-4.8 min, nearly all at the 14:15 hand-over, none > 5; 0 missed at the hand-over (11-16: 8 of 10); polls of 384 below 90% (non-decision minutes only): OD 72-83%, A 80-84%, GY 67-74%, Gen 83-85%, B 66-79%, C 77-86%, D 76-85%, E 74-90%, F 68-72%, P 86% 11-19 | 76 of 266 enabled (P 0, OD 0, A 5, GY 22, Gen 11, B 5, C 4, D 13, E 10, F 6); **broken 0** (load failures 0; SPY- / QQQ-up gated: no SPYgt / QQQgt setup fired in any account since 11-12; GY 22 mostly GY-BENCH guests from 11-18; IDX index-dip, LD breadth-up, CWT04 crash-day, WB copies of rare parents; only GEN-261022-10 p0 0.06 unexplained, watch) | 26 signals: bracket 14 (11-17 12:05 fast tape 8), crosscheck 6, U9-TGT quote guard 5 (new 11-19, replaces bracket rejects: 0 on 11-19), missed-triggered 1; data-stale / outage / crash / mismatch / flatten_failed / unbooked 0; **bug: U9-ETB once-per-day set not restored at the 14:15 hand-over → 38 duplicate ETB rows (P 33, OD 5) — fixed (housekeeping)** | unintended **+0.1R gross / −1.0R net**; place in line 103, +10.1R (GY heat_fade_short-FD 14 = same trades taken by its twin), no change; costliest intended GY twin +14.6R (not lost), Testing B ETB +7.9R, E spread +5.2R; GY 120R halt 11-17 (owner design) 1,532 skips −40.0R net; saved: GY −2R latch −362.6R, cost filter −199.6R, ETB −226R; no decision |
| **2026-11-23** (lean) | 11-20, 11-23 (10 accounts; from 11-20 ultimate_1119 9 in Testing A-F, FOOTRACE-EXIT, GY foot race, stop rounding, ROT block 2; 11-23 BRAKE-BURST, BRAKE-WATCHDOG act, PSHADOW, ST7-MOVE, Remedy-Q copies, BEG-ORB / BEG-GNG) | decision minutes of 77: **77 in 19 of 20 account-sessions; Graveyard 11-23 75 (14:05 + 14:20 buckets polled 1 min late)** (1,538 / 1,540 = 99.9%); longest gap 2.9-4.7 min (14:15 hand-over) except GY 5.4 min (11-20 10:25) / 5.8 min (11-23 14:00); data-stale 0; polls of 384 below 90% (non-decision minutes): GY 180 / 186 (47-48%), Testing B 248 / 253 (65%), Gen 275 / 309, C 287, A 297 | 61 of 235 enabled (P 0, OD 1, A 3, GY 26, Gen 7, B 2, C 3, D 12, E 3, F 4); **broken 0** (load failures 0, every module exists; SPY- / QQQ-up / breadth gated, GY guests and young 2-session setups; watch ULT-14-snap long + short, Testing F, 2 sessions, both sides 0, backtest 69% of sessions traded → p0 ≈ 0.1) | 15 signals: crosscheck 7 (GY 4, B 3), U9-TGT quote guard 4, bracket leg past base 3 (unpriced), missed-triggered 1 (F BEG-ORB); GY 2 decision minutes 11-23 (≈ 4 signals at that minute on other days); outage / crash / mismatch / flatten_failed / unbooked 0 | unintended **−1.5R gross / −2.3R net** (nothing lost); place in line 81, −4.9R, no change; costliest intended GY −2R latch 11-20 RW3S 248 +202.2R net (refires), B max per setup +36.4R; saved: ETB −238.6R (Primary 49 −29.6R), GY halt 11-20 −144.1R, burst brake 293 −56.6R; **PSHADOW 0 trades = genuine ETB** (21 inverse / levered ETFs, none shorted anywhere); no fix, no decision |
| **2026-11-26** (lean, Thanksgiving) | 11-24, 11-25 (10 accounts; no ledger change effective 11-24 / 11-25 — last 11-23 BRAKE-BURST / PSHADOW / ST7-MOVE, next 11-27 GYH V1+V3 / GEN seed / ROT-B3; 11-25 SPY V-turn squeeze day) | decision minutes of 77: **77 in 19 of 20 account-sessions; Testing A 11-25 76 (14:19 bucket, 5.8-min gap 14:15:24 at the hand-over = OPS-HANDOVER; ≈ 2 signals at that minute on 11-24)** (1,539 / 1,540 = 99.9%); longest gap elsewhere 2.9-4.7 min, nearly all at the 14:15 hand-over; data-stale 0; polls vs Primary (313 / 340): 11-25 A 66%, GY 78%, D 79%, Gen 82%, OD / C / E 83-84%, F 89%, B 92%; 11-24 GY 73%, E 83%, OD / D 88% (non-decision minutes, OPS-POLL) | 62 of 231 enabled (P 0, OD 1, A 3, GY 21, Gen 3, B 3, C 6, D 14, E 5, F 6); **broken 0** (load failures 0, every module exists; two breadth-up days: BRoplt setups fired 43 signals in all 10 accounts vs BRopgt 1,256, QQQ lagged SPY: QQQgt 0 anywhere vs SPYgt 375 / QQQltm 240; short ST3 / ST5 / ST6 / NS3 / NS3V1 quiet after 11-23's 134 / 75 / 27 / 11 while every long ST fired; GY guests; 11-23 watch ULT-14-snap long + short fired 11-24, GEN-261022-10 fired 11-20 / 11-23 → cleared) | 28 signals: crosscheck 9 (+3.7R; OTLY / SHOE gaps 11-24 in 4 accounts, 2 stale quotes 421 / 1,025 s), missed-triggered 7 (−3.6R; F BEG-ORB 5, OD orb20_a, C orb20_a-WB3), U9-TGT 6 (−0.1R), **position mismatch 4 (On Deck phantom SOXX +12 sh, 11-25 12:50-14:10, −2.2R gross / −2.2R net = T1X2)**, not tradable 1 (GY AKAN), no quote 1; + Testing A 14:19 decision minute (not priceable); outage / crash / flatten_failed / unbooked 0 | unintended **−2.7R gross / −3.8R net** (nothing lost); place in line 131, −19.2R, no change; costliest intended Testing D burst brake 315 +209.1R net (GEN-261027-10 209 +276.6R, 11-25), GY burst brake +81.0R, GY spread +28.5R, OD max per setup +30.4R; saved: Primary −20R halt 11-25 517 setup-symbols −404.1R net (first signal each), burst brake overall −1,324.5R, ETB −770.9R, cost filter −730.7R; no fix (audit-script classes only), no new decision (T1X2 open) |
| **2026-11-30** (lean) | 11-27 (half day, close 13:00: 41 decision minutes 09:30-12:50), 11-30 (10 accounts; ledger: 11-27 GYH V1+V3 / GEN seed / ROT-B3, 11-30 AV50 / ETF-STOP50 (Primary NM-ETF) + Friday-review 11-27 moves) | decision minutes: **41 / 41 (11-27) and 77 / 77 (11-30) in all 20 account-sessions (1,180 / 1,180 = 100%)**; 14:16 hand-over (46430906258 → 46491951281): last old poll 14:15:13-20, first new 14:18:05-14:19:41, gap 2.8-4.3 min, 0 decision minutes lost; longest gap Testing A 5.3 min (14:30:30 → 14:35:50, slow 5-min poll cycle, 14:35 bucket polled 50 s late, not lost) and 5.0 min 11-27 10:30; data-stale / outages 0; polls vs Primary (374 on 11-30): Gen 68%, E 69%, OD 74%, GY 74%, A 77%, F 83%, B / D 86%, C 94% (non-decision minutes, OPS-POLL) | 79 of 204 enabled (P 0, OD 1, A 5, GY 14, Gen 16, B 7, C 6, D 12, E 11, F 7); **broken 0** (load failures 0, every module exists; half day shut every window from 13:00 (PM / LATE setups had 1 session); 11-30 SPY-down / breadth-open-low day (SPYgt 4, BRopgt 0, BRoplt 59 signals anywhere); GY 13 GYH V1+V3 arrivals and Gen 6 GEN-261125 seeds are 2-session; QQQgt fired 72 (was 0 for weeks → cleared); watch Gen GEN-261021-08 (QQQgt0p6 LUNCH) 0 signals in 23 sessions, p0 ≈ 0.14) | 11 signals: missed-triggered 7 (+1.9R net; OD orb20_a 2 +2.5R, F BEG-ORB 5 −0.6R), U9-TGT 3 (+0.4R, 1 priced), GY connection dropped on submit 1 (RDW 14:55, +0.25R; no stray broker position at the 15:54 check); **On Deck phantom SOXX (T1X2) still held, 0 SOXX signals this period → 0 blocked**; crosscheck / buying power / bracket / mismatch / flatten_failed / unbooked 0 | unintended **+3.0R gross / +2.5R net** (11); place in line 36, −6.2R (E 25 −9.2R NS3 vs ULT-05 opposite side), no change; costliest intended GY ETB +9.2R, OD ETB +6.4R, E burst brake +4.3R; saved: −2R latch −51.7R, cost filter −47.3R, spread −38.8R + −22.4R vs stop, lot cap −20.1R, burst brake −12.4R; no fix (audit-script class only), no decision |
| **2026-12-03** | 12-01, 12-02, 12-03 (10 accounts by display name; ledger: 12-02 ARENA-U2 rulebook / SHOCK-V / ARENA-MAP 26 moves / TOP30 / Primary → Testing H, On Deck → Testing G / T1X2 SOXX sell / board shadows; 12-03 HALT-SCALE-1202: −20R halt dropped in Testing A-H, per-setup −2R stop counts open R, 2.5R × setups backstop; **12-03 started late 09:59 via session-guard — GitHub schedules silent 21:21 ET 12-02 → ~11:00 ET**) | decision minutes of 77: 12-01 **77 ×10** · 12-02 77 ×9, **Testing A 76** (11:55 bucket, slow cycle, 5.7-min gap ~11:00-11:06; ≈ 16 signals at that minute on other days) · 12-03 **69 ×9, Testing A 64**: 7 lost in every account to the 09:30-09:59 **scheduler outage** (first poll 10:02:58-10:04, unintended, not a setup bug; 3-112 signals per account at those minutes on 12-01 / 12-02, GY most), **the 15:35 bucket in all ten** (one poll skipped 15:34:1x → 15:36:30, 2.2-2.4 min, simultaneous; 0 signals at that minute on 12-01 / 12-02), and Testing A 5 more (11:10 / 11:40 / 12:10 / 14:30 / 14:40; 177 polls vs H 317, gaps to 6.6 min, OPS-POLL) (2,224 / 2,310 = 96.3%; without the outage 2,294 / 2,310 = 99.3%); hand-over 12-01 / 12-02 14:15 (2.7-5.4 min, 0 lost), 12-03 ~14:00 (2.1-3.4 min, 0 lost) | 78 of 242 enabled (H 2, G 6, A 4, GY 11, Gen 16, B 7, C 3, D 9, E 10, F 10); **broken 0** — live load failures 0: the audit's 6 (Gen GEN-261202-01..05 "file not found", GY heat_fade_short-FD `_regime_common`) are audit-worktree artifacts (modules are on the default branch; GEN-261202-01 / -03 and heat_fade_short-FD traded); NF = 2-session ARENA-MAP arrivals and the 12-02 GEN seed (p0 0.62-0.89), IDX / LD index-dip & breadth gated, CWT04 crash-day; watch Gen GEN-261020-09 (life 371, last 11-25, p0 0.15) and Testing F's 5 GEN with life 20-175 silent 3 sessions (p0 0.02-0.18 each) | 34 signals: missed-triggered 13 (+2.8R net; F BEG-ORB 11 incl. 4 on 12-03 = triggers 09:50-10:00 during the outage, G orb20_a 2), U9-TGT 10 (−1.5R), crosscheck 9 (−10.5R; JEM halted 12-03 in H / GY / D 3.3-9.9% off, RETO in E, 1 stale quote 661 s), bracket 1 (GY JEM "trading halt"), **position mismatch 1 (Testing G SOXX 12-02 11:40 = T1X2 sell day, −0.65R net; 0 on 12-03)**; buying power / no quote / flatten_failed / unbooked 0 | unintended **−7.3R gross / −10.9R net** (34, nothing lost); place in line 63, −8.4R, no change; intended: **per-setup stop on open R (new 12-03) 288 skips +26.2R net** (H +24.9, A +23.6, D +23.5, E +0.5, F −46.3: mixed, 1 session), burst brake 341 +108.6R (GY +68.5, Gen +40.1); saved: cost filter 543 −177.7R, ETB −32.1R, lot cap −25.8R, spread vs stop −25.3R, closed-R setup stop −25.1R; SHOCK-V / backstop skips 0; no fix (audit-script classes + per-account mode only), no decision |
| **2026-12-07** | 12-04 Fri, 12-07 Mon (10 accounts by display name; ledger: nothing effective 12-04; effective 12-07 the Friday review 12-04 moves (FOOTRACE-EXIT 4 to GY, RETIRE-R3 4), L3-COPIES to GY, SEATFILL-1204 / -1204-FIX / -1206, Gen extra batch GEN-261204-*, GY-ARCHIVE-1206; HALT-SCALE-1202 rules all period; **12-04 GitHub schedule skipped, session started by hand 09:43 ET**; 12-07 first run ended ~14:24, standby took over) | decision minutes of 77: 12-04 **73 ×10** (09:30 / 09:35 / 09:40 / 09:45 buckets lost to the late start, first polls 09:46:05-09:47:58; ≈ 200,000 symbol-minutes, but entries start 09:50 and 12-07 had 0 signals at those minutes → ≈ 0 lost) · 12-07 **77 ×10** (1,500 / 1,540 = 97.4%; from 09:50 **100%**); longest gap 12-04 GY 4.5 min (11:00), A 4.4 (14:40), 12-07 A 5.0 / E 4.5 (14:20, the 14:24 hand-over), rest ≤ 3.7; hand-over 0 lost; data-stale / outages 0; polls vs Testing H (305 / 321): 12-04 GY 64%, G / Gen / E / F 79-81%, A 88%; 12-07 B 75%, E 78%, GY 83%, F 85%, Gen 89% (non-decision minutes, OPS-POLL) | 102 of 235 enabled (H 5, G 5, A 5, GY 16, Gen 21, B 14, C 7, D 9, E 16, F 4); **broken 0** — two SPY / QQQ-down, breadth-low days: every SPYgt / SPYup / QQQgt / QQQup / BRopgt / BRvwgt setup had 0 signals in all ten accounts on 12-04 and 12-07 (12-03: SPYgt 442, QQQgt 278, BRopgt 186) while SPYltm 97 / 76, QQQltm 144 / 99, BRoplt 69 / 215, BRvwlt 50 / 220 fired; 1-session 12-07 arrivals (GEN-261204-*, GEN-261205-*, moves); IDX / LD / CWT04 / NM-RW* index-gated; the audit's 19 load failures (GEN-261202 / -261204 / -261205 modules) are worktree artifacts — they load clean from the default branch; 12-03 watch cleared (Testing F's five GEN and Gen GEN-261020-09 fired); watch ULT-HV2-shock-snap-etf-long-K (D, 0 in 11 sessions) and LIQ-pdl-sweep-open15-vwap-long (E, 0 in 12), both shock / sweep-day by design | 26 signals: missed-triggered 23 (Testing F BEG-ORB 17, Testing G orb20_a 6; 15 at the 09:50 first decision poll 09:52:38-09:52:58; +1.9R gross / +1.4R net, 20 priced), crosscheck 1 (GY WING 2.09%, +2.35R), U9-TGT 2 (GY, +0.2R); broker rejects / buying power / mismatch / flatten_failed / unbooked 0; + 12-04 late start (not priceable, ≈ 0); watchdog 12-07 14:11 startup_failure + 14:21 stuck queued (GitHub side, off the trading path; 15:33 catch-up OK) | unintended **+4.5R gross / +4.0R net** (26); place in line 26 (all opposite side held), −0.7R, no change; costliest intended: open-R per-setup stop 540 skips +90.4R net (first signal per setup-symbol ≈ +55R; C L3-gap-slope-rsi5hi-FD-WB5 12-04 +28.1R), closed-R per-setup stop 535 +143.1R net but refires (first per symbol ≈ +36R; GY L3-rsi5hi-FD +33.2R / heat_fade_short-FD +26.9R 12-04; H L3-fromopen-FD 93 refires on 14 symbols +50.7R → −1.0R first per symbol), cost filter +17.5R; saved: ETB 660 −113.7R, GY burst brake −41.6R, price below minimum −14.4R; SHOCK-V / backstop 0; no fix, no decision |
| **2026-12-10** | 12-08 Tue, 12-09 Wed, 12-10 Thu (10 accounts by display name; ledger: ARENA 12-02, HALT-SCALE-1202 all period, **ROT-B5 from 12-09** (Testing A lane 46 shadow-only setups), **seat fill PR #309 from 12-10**; 12-10 08:35 pre-open run skipped by GitHub, hand-dispatched 08:51; Gen SHOCK-V halt 12-10 10:04) | decision minutes of 77: 12-08 77 ×8, **Testing H / B 76** (14:25 bucket at the 14:24 hand-over, 2.2-2.3 min) · 12-09 77 ×9, **Testing A 75** (14:35 / 14:55: slow standby cycles 5.4 / 5.9 min) · 12-10 77 ×8, **Graveyard 76** (14:30, hand-over 5.6 min), **Testing A 70 (90.9%)**: 10:40 / 10:55 / 11:25 / 11:45 / 12:05 / 14:05 lost to slow decision cycles + 14:30 at the hand-over (6.6 min) (2,298 / 2,310 = 99.5%); **cause found (OPS-POLL-A1210): the shadow lane's 46 `only` setups are scanned on every other poll (budget guard, poll_n even) and add 75-130 s to those decision polls → cycle 310 s vs 182 s; the parity locks onto the :x0 polls → "10-minute" pattern; fix PR (deadline guard), see section**; polls vs Testing H below 90%: 12-10 A 64%, GY 69%, B 79%, E 84%; 12-09 Gen 78%, E / F 88%; 12-08 Gen 89% (decision cycles 140-260 s in every account) | 50 of 226 enabled (H 2, G 4, A 1, GY 6, Gen 9, B 7, C 7, D 4, E 7, F 3); **broken 0** — up-gated GEN (SPYgt / QQQgt / BRopgt / BRvwgt) silent since 12-03 on a down / breadth-low week (12-10 SPY −1.6%), IDX / LD index-dip & breadth-turn, CWT04, 4-session ROT-B5 arrivals; the audit's 19 load failures (GEN-261202 / -261204 / -261205 modules) are worktree artifacts (on the default branch; GEN-261205-03 / -04 / -16 and GEN-261202-02 / -03 traded); watch LIQ-pdl-sweep-open15-vwap-long (E, 0 in 15 sessions, sweep-day by design) | 40 signals: missed-triggered 31 (Testing F BEG-ORB 25 −18.3R net, Testing G orb20_a 6 −2.0R; 28 triggered 09:50-09:52, the first-poll timing), U9-TGT 5 (+1.9R, 4 priced), crosscheck 4 (−0.4R: SOXL H, FWONK A, SHAZ GY, EFX Gen); broker rejects / buying power / mismatch / flatten_failed / unbooked / data-stale 0; + 12 decision minutes (8 Testing A slow cycle ≈ 35 signals ≈ +2R at the day's rate, partly taken on the next bucket; 4 at hand-overs), not priceable | unintended **−17.0R gross / −18.8R net** (40; would have lost); place in line 15, +3.8R, no change; costliest intended: closed-R per-setup stop +81.4R net (Testing A GEN-261026-07 12-10 122 +52.4R), ETB +81.1R (GY L3 copies +58.5R, H L3-fromopen-FD +28.1R; 12-10 down-day shorts), Testing A spread filter +37.4R / spread vs stop +21.8R (GEN-261020-10 12-10); saved: open-R stop −226.5R (B GEN-261029-01-WB1 12-09 −224.6R), burst brake −202.5R (GY −120.7R, Gen −94.7R), cost filter −124.8R, Gen SHOCK-V halt 257 −59.8R; backstop 0; **fix: housekeeping PR (shadow `only` scan deadline guard)**, no decision |
| **2026-12-14** | 12-11 Fri, 12-14 Mon (10 accounts by display name; ledger: 12-11 OPS-POLL-A1210 shadow deadline guard (PR #311) + HUNCH-V2 (research only), 12-14 Friday review 12-11 moves (FOOTRACE-EXIT 2 to GY, RETIRE-R3 2); HALT-SCALE-1202 all period; 12-11 up day (SPYgt 605 / BRopgt 200 signals), 12-14 breadth-down (BRvwlt 302 / BRoplt 189)) | decision minutes of 77: 12-11 77 ×8, **Testing A 75** (14:30 at the hand-over: first standby poll 14:29:44 ran 80 s; 14:40: standby 14:35 decision poll 382 s), **Testing B 76** (14:30, hand-over 4.5 min) · 12-14 77 ×8, **Testing A 75** (same two, same times), **Testing B 73 (94.8%)** (10:10 / 10:15 / 10:20 / 10:25: runner silent 10:08:03 → 10:27:32 = OPS-HANG-B1214, known) (1,531 / 1,540 = 99.4%; nothing < 90%); **cause of Testing A's 14:40 loss found (OPS-POLL-A1214): the PR #311 guard has no cost memory on the standby run, so its first decision-poll lane scan ran unguarded (~170 s: live entries done 14:38:03, "shadow: 53% of poll time" at 14:40:54) → fix PR, see section**; hand-overs 14:25 (2.8-5.1 min), 0 lost elsewhere; polls vs Testing H below 90%: 12-11 B 83%, A 85%, GY 87%, Gen 89%; 12-14 B 83%, Gen 84%, E 88% (non-decision minutes, OPS-POLL); data-stale / outages 0 | 48 of 222 enabled (H 0, G 2, A 2, GY 4, Gen 11, B 6, C 5, D 6, E 10, F 2); **broken 0** — 12-11 up day cleared the up-gated GEN watch (SPYgt / QQQgt / BRopgt silent 12-04..12-10 all fired); the rest IDX / LD index-dip & breadth-turn, NM-RWN5 / NM-RWR1 index-gated shorts, LATE breadth-gated GEN, POD breadth-thrust; the audit's load failures (Gen GEN-261202 / -261204, B / E GEN-261205) are worktree artifacts (modules on the code branch, checked); watch LIQ-pdl-sweep-open15-vwap-long (E, 0 in 17), GEN-261021-04-…-WB2 (B, 0 in 6; parent 1 signal in Gen in the same days) and GEN-261028-04-…-WB3 (E, 0 in 6; parent 3 in Testing A, 14:00-14:15) — rare, not broken | 19 signals: U9-TGT 10 (+1.6R, 3 priced; SMID 12-14 in H / GY ×6 + 3 others), missed-triggered 9 (+1.7R: F BEG-ORB 7, G / GY orb20_a 1 each; all at the 09:50-09:55 first polls); crosscheck / broker rejects / buying power / mismatch / flatten_failed / unbooked 0; + 9 lost decision minutes (B 4 ≈ 2-7 signals at those minutes on 12-11; A 4 + B 1 at 14:30 / 14:40, 0 signals at those minutes on the other day); Testing D 12:03 state push rejected 3× by GitHub ("fatal error in commit_refs_rules"), later pushes fine | unintended **+3.7R gross / +3.3R net** (19); place in line 21, −0.4R, no change; costliest intended: per-setup stop on open R 411 skips +100.0R net (Testing A GEN-261026-07 PM short 12-14 196 one-per-symbol skips +95.6R, live that day +0.9R; also 12-10 +52.4R closed-R), ETB +55.1R (GY L3 copies +27.9R, H L3-fromopen-FD +12.8R); saved: cost filter −180.1R, Gen −20R halt 234 −175.2R (12-11 197), spread −75.0R / −33.2R, closed-R stop −22.5R, lot cap −16.3R; backstop / SHOCK-V 0; **fix: housekeeping PR #315 (in-scan deadline for the shadow lane, merged 18:03 ET)**, no decision |

| **2026-12-17** | 12-15 Tue, 12-16 Wed, 12-17 Thu (10 accounts by display name; ledger: from 12-15 GENMOVE-1214, ROT-B6, OPS-POLL-A1214 in-scan shadow cut (PR #315), GEN-BATCH-10 (A 4 / F 4 / C 2); from 12-17 ST1-REVIVE (GY → G), WBDEPLOY-1216 (5 WB copies to A / C / D ×2 / F) + reporting-only MARKS-DROP3 / BAR-LEVELS-30-15; HALT-SCALE-1202 all period; **12-17 late start: trade run 50080164037 created 09:48 ET, first polls 09:53-09:55 (OPS-SCHED-0847, owner asked)**) | decision minutes of 77: 12-15 77 ×9, **Graveyard 76** (15:00 bucket at the 14:55:30 → 15:01:03 hand-over, 5.5 min; 7 GY signals at that minute on the other two days) · 12-16 **77 ×10** · 12-17 **72 ×9, Testing A 71** — 5 lost in every account to the late start (the 09:30-09:50 buckets; only the 09:50 bucket is inside the lab windows: 13 signals at that minute across the ten accounts over 12-15 / 12-16, GY 9), Testing A also the 15:25 bucket (15:20 bar) at the 15:23 → 15:26 hand-over (run 50080164037 → 50133281760; 0 Testing A signals at that minute on the other days) (2,258 / 2,310 = 97.7%; without the late start 2,308 / 2,310 = 99.9%; per account 95.2-95.7%, nothing < 90%); longest gap 5.5 min (GY 12-15 hand-over), 12-17 GY 5.3 min (14:05); stale polls 0; polls vs Testing H below 90% (non-decision minutes, OPS-POLL): GY 74% / 66% (12-15 / 12-17), B 77% 12-17, Gen 84% / 82%, A 81% / 89%, F 88% 12-17 | 25 of 234 enabled (H 1, G 3, A 1, GY 1, Gen 4, B 2, C 2, D 4, E 4, F 3); **broken 0** — every audit load failure (29 GEN-261202 / -261204 / -261205 modules) is a worktree artifact: each module is on the code branch and each of those setups fired; 3 are 1-session WBDEPLOY arrivals (12-17, late start); NM-RWN5 / -WB3 are Monday-only (no Monday in the window); IDX1 / IDX2 / IDX3 / IDX5, LD4 / LD5 index-dip / breadth-turn, CWT04 ×2 crash-day, POD breadth thrust, QQQgt / BRop-gated GEN; watch LIQ-pdl-sweep-open15-vwap-long (E, 0 in 20 sessions; 2 live trades ever, 11-05 in C) and RW6G1-…-FD-WB3 (A, 0 since 12-10 after 46 signals; GY's RW6G1 sibling fired) — rare, not broken | 37 signals: missed-triggered 31 (−6.5R gross / −9.6R net: F BEG-ORB 20, GY orb20_a 10, C orb20_a-WB3 1; 26 of 31 at the first 09:50-09:57 polls = known first-poll timing), crosscheck 4 (+0.1R: GY XENE / NN 2.7-2.8% off, Gen BCPC / C SGP stale quotes 515 / 340 s), U9-TGT 2 (−0.9R, GY 12-17); broker rejects / buying power / no quote / mismatch / flatten_failed / unbooked 0; + 52 lost decision minutes (late start 50, hand-overs 2; not priceable); 12-17 hand-over dropped two −2R latches fired on open marks (H GEN-261028-05, E GEN-261023-09; neither re-entered = OPS-LATCH-HANDOFF, owner) | unintended **−7.0R gross / −10.4R net** (37, nothing lost); place in line 43, −11.9R (GY 28 −7.0R), no change; costliest intended: per-setup stop on open R 710 skips +98.0R net (H ULT-05 12-16 91 skips +78.8R vs live −7.7R that day; G GEN-261029-06 12-15 134 +62.2R vs live +7.7R) against the closed-R stop's −100.5R saved (GY 226 −99.6R); ETB 570 +63.7R (H L3-fromopen-FD +18.6R, G CWT09 +11.9R, GY L3 copies +34.0R on 12-16 / 12-17 within GY's +11.0R); saved: cost filter 650 −205.6R, burst brake −30.9R (E GEN-261023-09 12-16 153 −59.0R), spread vs stop −29.0R; SHOCK-V / backstop 0; no fix, no decision |
| **2026-12-21** | 12-18 Fri, 12-21 Mon (10 accounts by display name; ledger: nothing effective 12-18; from 12-21 FRIDAY-1218 (FOOTRACE-EXIT 8 to GY, RETIRE-R3 6), ROT-B7 (6 to GY), ORIGVAR-1218 (C5-NMW-S-short, C), GEN-WEEKLY-1220 (G 3 / D 1 / B 1), GEN-FILL-1221 (G 3 / D 2 / B 2 / C 2); HALT-SCALE-1202 all period; **both sessions started by dispatch after GitHub missed the pre-open schedules: 12-18 run 50319542007 created 09:49:50 ET (first polls 09:53-09:55), 12-21 run 50822753345 created 09:30:21 ET (first polls 09:33-09:35) — OPS-SCHED-0847**; 12-21 low-range holiday lull) | decision minutes of 77: 12-18 **71 ×7 (H, A, GY, Gen, C, D, F), 72 ×2 (G, B), Testing E 69** — 5 lost everywhere to the late start (09:30-09:50 buckets; only 09:50 is in the lab windows: 7 signals at that minute on 12-21, GY 5), the 15:25 bucket in H / A / GY / C / D / E / F (slow ~25-s fetch at 15:25-15:26 near the end of run 50319542007; outside the lab windows, 0 signals at that minute on 12-21), Gen 13:35 and E 13:55 (64.5-s fetches; 0 signals there on 12-21), E 15:10 (6.2-min gap 15:05 → 15:11) · 12-21 **76 ×9** (09:30 bucket only, late start; outside the lab windows), **Graveyard 71** — also lost 10:35, 11:05, 13:25, 14:05 (lab) and 15:05 (6.8-min 14:57-15:06 relay 50822753345 → 50886137434): GY's post-decision poll gap went from 2.7 min median (12-18) to **4.9 min (p90 5.4; 43 of 66 decision polls > 4.5 min)** after the 12-21 moves took it from 51 to 60 enabled setups (fetch also 3.4 → 6.9 s), so any cycle over 5 min skips the next bucket (GX1 has no catch-up); 0 GY signals at those minutes on 12-21 vs 26 on 12-18 → ≈ 5-15 signals lost on the lull, not priceable; no other account > 3.5 min (OPS-POLL-GY1221, housekeeping) (1,465 / 1,540 = 95.1%; 1,465 / 1,480 = 99.0% without the late-start buckets; per account 92.2% GY - 96.1%, nothing < 90%); longest gap 6.8 min (GY 12-21 relay), E 12-18 6.2 min; stale polls 0; polls vs Testing H below 90%: **GY 52% (150 / 286) 12-21**, F 80% 12-18 | 78 of 262 enabled (H 2, G 6, A 4, GY 10, Gen 11, B 9, C 7, D 11, E 12, F 6); **broken 0** — all 44 audit load failures are worktree artifacts (every module on the code branch); 16 are 1-session 12-21 arrivals (10 GEN-WEEKLY-1220 / GEN-FILL-1221 picks, p0 0.54-0.81 each; 6 FRIDAY-1218 / ROT-B7 moves into GY); the rest context-gated GEN on two quiet days, IDX1 ×2 / IDX2 / IDX3 / IDX5, LD1 / LD3 / LD4 / LD5 / LD6, CWT04 crash-day, POD breadth thrust, ULT-14 / ULT-HV2 / NM-RWN4; watch LIQ-pdl-sweep-open15-vwap-long (E, 0 in 22 sessions; min_adv $95M) and the two WBDEPLOY copies GEN-261022-05-…-WB2 (C) / GEN-261022-10-…-WB2 (D), 0 in their 3 sessions (PM BRoplt-gated; parent GEN-261022-05 also 0 since 12-15); RW6G1-…-FD-WB3 fired again (watch closed) | 15 signals: missed-triggered 14 (−0.2R gross / −1.1R net: F BEG-ORB 12, GY orb20_a 2 (+2.1R); 12 of 14 at the first 09:50-09:57 polls, 2 at 10:06 / 10:11 F; 12-21 F 3 = nightly), U9-TGT 1 (G FWD 12-18, unpriced); crosscheck / broker rejects / no quote / mismatch / flatten_failed / unbooked 0; + 75 lost decision minutes (late starts 60, GY slow cycles 4, hand-over / fetch 11; not priceable) | unintended **−0.2R gross / −1.1R net** (15, nothing lost); place in line 47, +10.9R net (+0.23 avg; GY 36 +5.0R, GEN-261029-01 6 +7.4R; scattered, max 8 per setup) — no change; costliest intended: opposite side held 46 +10.5R (GY 34 on 12-18), size < 1 share +1.6R, burst brake +0.9R; everything else saved: closed-R per-setup stop 1,113 −605.4R (H L3-gap-slope-fromopen-FD 572 on 12-18 −324.8R, GY L3 copies 505 −277R), ETB 460 −208.8R, cost filter 380 −145.5R, spread filter −85.3R, open-R per-setup stop 303 −58.4R, spread vs stop −53.8R, lot cap −31.7R; SHOCK-V / backstop / Gen −20R 0; no fix tonight, no decision (OPS-POLL-GY1221 housekeeping) |
| **2026-12-24** | 12-22 Tue, 12-23 Wed, 12-24 Thu **half day** (close 13:00, flatten 12:55: 41 decision minutes 09:30-12:50) (10 accounts by display name; ledger: no setup / rule change effective 12-22..12-24 — the 12-24 entries ACCEL-K12 / ACCEL-LEDGER / FASTVAL-1222 / INV-1214-close are generator speed, record-only or research; ACCEL-LATESTART from 12-28; HALT-SCALE-1202 all period; **all three trade runs dispatched 08:51 ET (no scheduled pre-open run any day, OPS-SCHED-0847) — no late start: first poll 09:30:00-02 in all 30 account-sessions**) | decision minutes (exact-minute measure of every earlier audit): **1,948 / 1,950 (99.9%)** — 77 ×20 on 12-22 / 12-23 except **Graveyard 12-22 76** (14:30 bucket at the 14:25 hand-over, first poll inside it 14:31:26), 41 ×10 on 12-24 except **Gen 40** (11:10 bucket: 434-s gap 11:05:13 → 11:12:27 from two 135-s `git push` connect timeouts = OPS-GEN-PUSH-1224). **New bucket measure: 1,950 / 1,950 evaluated (100%)** — both buckets were decided late (1.4 / 2.5 min), not lost (GX1 decides the latest completed 5-min bucket at any poll inside the next 5 minutes). Longest gap 2.5-4.6 min elsewhere (14:25 hand-over); stale polls 0; nothing < 90% | 75 of 242 enabled (H 2, G 6, A 6, GY 11, Gen 12, B 9, C 9, D 6, E 11, F 3); **broken 0** (load failures 0 against the code branch; context gates (BR / SPY / QQQ) fired every day); half day removed 1 of 3 sessions for PM / LATE windows | missed-triggered 14 (GY orb20_a 7, F BEG-ORB 5, C orb20_a-WB3 2; 13 at the first 09:50-10:08 polls), U9-TGT 2; broker rejects / crosscheck / no quote / mismatch / flatten_failed / unbooked 0; in-session push failures 12-22 8 + 12-23 2 were fast rejects (no gap) | unintended **16 signals, −7.9R gross / −9.3R net** (would have lost); place in line 27 −8.1R, no change; costliest intended: spread filter 298 +6.8R (GY 106 +10.2R), max positions per setup 41 +5.3R (GY GEN-261029-01); saved: cost filter −118.8R, ETB −116.9R |
| **2026-12-31** (lean) | 12-28 Mon, 12-29 Tue, 12-30 Wed, 12-31 Thu — four sessions, the Mon 12-28 audit did not run (10 accounts by display name; ledger: from 12-28 ROT-B8, GEN-WEEKLY-1227, ACCEL-LATESTART (alert only); from 12-29 GY-MOVE-1228, GEN-EXTRA-1228; from 12-30 GEN-EXTRA-1229; HALT-SCALE-1202 all period; first poll 09:30:01-03 in all 40 account-sessions, no late start) | decision minutes (exact-minute measure): **3,069 / 3,080 (99.6%)**; bucket measure **3,080 / 3,080 evaluated (100%)** — 11 buckets decided 1.1-3.0 min late, none lost: **Graveyard 12-29 70 / 77** (11:05, 13:05, 13:20, 13:35, 13:50, 14:05, 14:15; its post-decision cycle was 4.6 min median, p90 5.5, 36 of 77 cycles > 4.5 min, 173 polls = 50% of Testing H; fetch 6.2 s vs 4.7 s on 12-28 / 12-30; 62 setups + 231 shadow signals; one-day recurrence of OPS-POLL-GY1221, 12-28 / 12-30 / 12-31 back at 3.1-3.4 min), GY 12-28 76 (14:30), Testing G 12-28 76 (13:50, 5.4-min gap 13:47 → 13:53), Testing C 12-28 / 12-30 76 (14:30 / 14:15). Longest gap 6.2 min (GY 12-29), GY 5.5 / 5.0 / 5.1 on the other days (hand-over), G 5.4, all others ≤ 4.8; stale polls 0; nothing < 90% (lowest GY 12-29 90.9% exact, 100% bucket) | 102 of 266 enabled (H 3, G 10, A 12, GY 15, Gen 14, B 11, C 10, D 10, E 10, F 7); **broken 0** — 68 are up-day context gates (SPY / QQQ / breadth "gt") on four flat-to-down sessions (Gen: 0 up-gated setups fired 12-29..12-31 vs 8 on 12-23; down-gated ones fired every day), 17 of those 68 are GEN arrivals of 12-27..12-29 with 2-4 sessions (p0 0.11-0.73), the other 34 IDX1 ×2 / IDX2 / IDX3 / IDX5, LD1 / LD3 / LD4 / LD5 / LD7, CWT04 a25 ×2, NM / ULT / ETF rare-by-design; load failures 0 on the code branch (5 in the JSON = export artifact); watch LIQ-pdl-sweep-open15-vwap-long (E, 0 in 30), IDX2-spy075-0945-3x-trail (G, 0 in 36), GEN-261026-01-…-BRopgt0p5-holdtr-short (A, quiet since 12-21), CWT13-vwapstretch-z075-short / NM-HL-T75-pm-long (GY, quiet since 12-23 / 12-22) | missed-triggered 14 (GY orb20_a 7, F BEG-ORB 6, C 1), crosscheck 3 (GY 12-30 1, 12-31 2), U9-TGT 1 (GY 12-29); broker rejects / no quote / mismatch / flatten_failed / unbooked / crashes / data outages 0 | unintended **18 signals, −8.3R gross / −10.1R net** (would have lost); place in line 23, +2.3R net (GY 16 −3.1R; Gen 3 +4.0R of which one trade +3.9R), no change; costliest intended: burst brake 50 +16.5R (Testing E GEN-261205-04 49 on 12-30), opposite side held 20 +6.1R, size < 1 share 44 +3.5R; saved: cost filter 560 −234.9R, ETB 503 −167.6R, open-R per-setup stop 478 −72.6R, closed-R stop 163 −47.0R, spread vs stop −43.7R, spread filter −41.1R; SHOCK-V / backstop / Gen −20R 0; no fix, no decision |
Last audit: **2026-12-31**. Next: Mon 2027-01-04 (session 01-04; 01-01 market closed).

## 2026-12-31 — answer first (sessions 12-28 Mon, 12-29 Tue, 12-30 Wed, 12-31 Thu; 10 accounts by display name; lean)

*Educational only — not financial advice. Source: Live journals (run 1 signals, run 2 what-if trades priced gross and after
the LR8 cost basis) and poll logs of the ten data branches, read only; script research/ops/blocked1231_audit.py, numbers
research/ops/blocked1231_results.json. What-if sums are not "a rule cost us R" figures. The Monday 12-28 audit did not run,
so this one covers four sessions. Rule changes inside the window (research/ledger.jsonl): from 12-28 ROT-B8, GEN-WEEKLY-1227,
ACCEL-LATESTART (alert only); from 12-29 GY-MOVE-1228, GEN-EXTRA-1228; from 12-30 GEN-EXTRA-1229. Arena totals are not a
verdict on MCF.*

- **Coverage: fine everywhere, nothing below 90%.** Decision minutes seen at the exact minute 3,069 / 3,080 (99.6%); every
  5-minute bucket was evaluated (3,080 / 3,080) — 11 were decided 1.1-3.0 min late, none lost. First poll 09:30:01-03 in all
  40 account-sessions (no late start). The one soft spot: **Graveyard 12-29**, 70 / 77 at the exact minute, 173 polls (half of
  Testing H's 346), decision cycle 4.6 min median (p90 5.5; 36 of 77 cycles > 4.5 min), fetch 6.2 s against 4.7 s the days
  around it. It is a one-day return of OPS-POLL-GY1221 (same 62 setups on 12-30 / 12-31 cycled in 3.3 min), so the cause
  looks like slow data that day rather than the lineup. Other late buckets: GY 12-28 14:30, Testing G 12-28 13:50 (5.4-min
  gap), Testing C 12-28 14:30 and 12-30 14:15. Longest gap 6.2 min (GY 12-29 hand-over); GY 5.0-5.5 min on the other three
  days, everyone else ≤ 4.8 min. Stale polls 0.
- **Never fired: 102 of 266 enabled, broken 0.** The week explains it: 68 of them need an up day (SPY / QQQ / breadth "greater
  than" gates) and the four sessions were flat to down — in Gen no up-gated setup fired on 12-29, 12-30 or 12-31 (8 did on
  12-23), while the down-gated ones fired every day, so the gates themselves work. 17 of those 68 are generator arrivals of
  12-27..12-29 with only 2-4 sessions behind them (chance of zero by their own screens 11-73%). The other 34 are rare by design
  or quiet:
  the index-dip setups (IDX1 ×2, IDX2, IDX3, IDX5), breadth / index-turn (LD1, LD3, LD4, LD5, LD7), CWT04 crash-day ×2,
  NM / ULT / ETF specials. Every module loads from the code branch (the 5 load failures in the JSON are an artifact of this
  run's code export, which left out the symbol-list sidecar files). Watch, no action: LIQ-pdl-sweep-open15-vwap-long
  (Testing E, 0 signals in 30 sessions), IDX2-spy075-0945-3x-trail (Testing G, 0 in 36; needs SPY −0.75% by 09:45),
  GEN-261026-01-…-BRopgt0p5-holdtr-short (Testing A, quiet since 12-21), CWT13-vwapstretch-z075-short and NM-HL-T75-pm-long
  (Graveyard, quiet since 12-23 / 12-22) — the same names the nightly inactive-check already carries.
- **System errors / unintended blocks: 18 signals, what-if −8.3R gross / −10.1R after LR8 — they would have lost.**
  "Missed: triggered" 14 (−5.2R / −6.8R: Graveyard orb20_a 7, Testing F BEG-ORB-orb15-inplay-stopOR 6, Testing C 1; the
  stop-entry was already through at the first poll), price crosscheck 3 (−3.5R / −3.7R, all Graveyard: 12-30 1, 12-31 2 —
  stale bar vs quote, working as designed), quote past target (U9-TGT) 1 (+0.4R, Graveyard 12-29). Broker rejects, no-quote,
  position mismatch, flatten failures, unbooked orders, job crashes, data outages: 0 in all ten accounts.
- **Place in line: 23 signals lost to another setup holding the symbol, +2.3R net in total — no change suggested.**
  Graveyard 16 (−3.1R; ST7Q 3 to its ST7 twin −3.8R), Gen 3 (+4.0R, of which a single GEN-261125-08 trade is +3.9R),
  Testing D 2 (+0.4R), A 1, B 1; H / G / C / E / F 0. Nothing repeats often enough, or beats its own live average on more
  than one trade, to justify an order or cap change.
- **Intended blocks that cost the most (one line each, no change):**
  1. **Burst brake** — 50 skips, +16.5R net what-if, almost all one setup on one day (Testing E
     GEN-261205-04-…-LAM-SPYltm0p5-holdtr-short, 49 on 12-30, +16.4R).
  2. **Opposite side held** — 20 skips, +6.1R (Gen 3 +4.0R).
  3. **Size < 1 share after the liquidity cap** — 44 skips, +3.5R (Graveyard 20).
  Saved: cost filter 560 −234.9R (Gen 61 −54.3R, Testing G 63 −40.1R), not shortable / ETB 503 −167.6R (Graveyard L3 copies
  165 −70.0R), open-R per-setup stop 478 −72.6R (Testing A GEN-261026-07 90 −40.7R), closed-R per-setup stop 163 −47.0R,
  spread vs stop 194 −43.7R, spread filter 267 −41.1R, twin held 3 −3.8R, lot cap 3 −1.5R. SHOCK-V, the 2.5R × setups
  backstop and Gen's −20R halt blocked 0.
- **No bug fix, no owner decision.** OPS-POLL-GY1221 gets a note (one-day recurrence 12-29, nothing lost; re-check at the
  next audit before reopening anything).

*Educational only — not financial advice. What-if prices are not live results.*

## 2026-12-24 — answer first (sessions 12-22 Tue, 12-23 Wed, 12-24 Thu half day; 10 accounts by display name)

Script `research/ops/blocked1224_audit.py` (= blocked1221_audit.py with the dates set, 12-24 as a half day (41 decision
minutes 09:30-12:50, flatten 12:55, close 13:00), strategy modules read from the code branch (`MCF_CODE`), plus a bucket
measure and the post-decision cycle per account-session; one account per run, merged into `blocked1224_results.json`).
Same fixed audit cost model as every earlier audit (not LR8). **Rule changes inside the window** (research/ledger.jsonl on
the code branch): none that touch setups, exits, rosters or caps — the 12-24 entries ACCEL-K12 (generator speed, identical
picks), ACCEL-LEDGER (record only), FASTVAL-1222 (research only) and INV-1214-close; ACCEL-LATESTART starts 12-28.
Rosters = the 12-21 moves (FRIDAY-1218 / ROT-B7 / ORIGVAR-1218 / GEN-WEEKLY-1220 / GEN-FILL-1221). HALT-SCALE-1202 all period.
Holiday-week tape; 12-24 a half day.

- **Coverage: 1,948 of 1,950 decision minutes (99.9%) on the exact-minute measure; every bucket evaluated (100%) on the
  new bucket measure. No late start, nothing below 90%.**
  - **Starts:** all three trade runs (51074339998, 51348532953, 51598553252) were dispatched at 08:51 ET — GitHub ran no
    scheduled pre-open trade run on any of the three days (OPS-SCHED-0847, already with the owner; ACCEL-LATESTART alert
    from 12-28). Because 08:51 is before the open, every account polled from 09:30:00-02 in all 30 account-sessions: 0
    buckets lost to a start. Hand-over 12-22 / 12-23 at ~14:25 (2.9-4.6 min, standby runs 51147136877 / 51416380800); no
    hand-over on the half day; last polls 15:54 / 12:54 everywhere.
  - **Gen 12-24 (known, OPS-GEN-PUSH-1224):** 434-s gap 11:05:13 → 11:12:27 from two in-session `git push` attempts that each
    failed after ~135 s ("Failed to connect to github.com port 443", log 11:09:17 / 11:11:32). The 11:10 decision minute was
    never polled, but the 11:12:27 poll (latest bar 11:11) still decided the 11:05-11:10 bucket under GX1 → evaluated 2.5 min
    late, not lost (0 Gen signals 11:04-11:20 on 12-24; 3 at 11:10 on 12-22 / 12-23).
  - **Did it recur? Not as a gap.** In-session push failures on the other days were fast server-side rejects with no
    poll gap: 12-22 eight "remote: fatal error in commit_refs_rules" (H 2, G 3, Gen 2, B 1), each followed by a failed
    `pull --rebase` ("unstaged changes"); 12-23 one in H and one HTTP 403 in Testing D (12:21 ET). Longest gap on 12-22 /
    12-23 in any account 4.6 min (at the hand-over). Later pushes and every final push succeeded (all journals and poll
    logs complete on the data branches). Only the 12-24 connect timeouts blocked the loop.
  - Graveyard 12-22: the 14:30 decision minute was not polled at the 14:25 hand-over (4.4-min gap); first poll inside the
    bucket 14:31:26 → decided 1.4 min late, not lost.
  - **Method note (new):** every earlier audit counted a decision minute as missed when no poll saw that exact minute. GX1
    decides the latest completed 5-minute bucket at any later poll inside the next 5 minutes, so a bucket is lost only when
    no poll lands in [k, k+4]. Earlier "lost" buckets from slow cycles / hand-overs may partly have been late instead;
    earlier figures are left as published. Both measures are in the results JSON (`decision_missed`, `bucket_lost`, `bucket_late`).
  - **OPS-POLL-GY1221 stays closed:** Graveyard post-decision cycle median 2.9 / 3.1 / 3.3 min (p90 3.5 / 3.6 / 3.5) on
    12-22 / 12-23 / 12-24 vs 4.9 on 12-21; decision polls > 4.5 min 1 / 1 / 0 (12-21: 43).
  - Polls vs Testing H below 90% (non-decision minutes only, OPS-POLL): Graveyard 83% / 86% (12-22 / 12-23), Testing F 83% /
    88%, Testing D 88% 12-22, Testing A 89% 12-22. Stale polls 0; data-stale pauses / outages 0; bar-fetch "connection
    aborted" batches (12-22: B 4 at 10:13, D 1 at 10:04, C 1 at 14:14; 12-24: B 2 at 11:14) were retried in the poll (no gap).
- **Never fired: 75 of 242 enabled, broken 0** (H 2, G 6, A 6, GY 11, Gen 12, B 9, C 9, D 6, E 11, F 3).
  - Load failures 0 (modules read from `claude/intraday-trading-system-witis4`; every module exists). Context gates work:
    BR / SPY / QQQ-gated setups fired on each of the three days (e.g. 12-24 BRopgt 10, BRvwgt 9, SPYgt 7, QQQgt 5).
  - The half day closed at 13:00, so setups with PM / LATE windows (13:00-15:00 starts) had 2 chances, not 3: 25 of the 75.
  - Rare by design: IDX1 (B hold / C trail), IDX2 (G, 0 live ever in 31 sessions), IDX3 (F), IDX5 (E) index-dip; LD3 (B),
    LD4 (D), LD5 (F), LD7 (C) breadth-turn; CWT04 backside (A a15-vwaptest, B lh-a15, E lh-a25, G vwaptest-a25) crash-day;
    GEN-POD1022-01 / -02 / -03 (Gen); ULT-HV1 (G), ULT-HV2 (D), ETFDISP (G), NM-RWN4 / RWN5 (D), RWN5-WB3 (G), NM-RWR4 (E),
    NM-PM-gapdn (C), NM-ETF-late-dip-WB1 (B), CWT12-flag-s1 (C), RW6G1 (B). The GEN setups are context-gated with own-screen
    3-session chance of zero 0.14-0.88.
  - Recent arrivals (in their first 4 sessions): GEN-261220-02 (D), GEN-261221-08 / -18 (C), GEN-261221-14 (G); in the
    Graveyard since 12-21: GEN-261023-10 (0 in its 4 sessions there; lunch, breadth-gated), ST7Q (1 signal 12-21).
  - Watch (rare, not broken): **LIQ-pdl-sweep-open15-vwap-long** (Testing E, now 0 in 25 sessions there; min_adv $95M,
    no context gate) and **GEN-261022-05-…-WB2** (Testing C, 0 in its 6 sessions; parent GEN-261022-05 in Testing B
    0 since 12-15; both PM BRoplt-gated, only 2 PM sessions this period). GEN-261022-10-…-WB2 (D) fired — watch closed.
- **Unintended blocks: 16 signals, −7.9R gross / −9.3R net what-if (would have lost).**
  - missed-triggered 14, −8.7R gross / −10.1R net: Graveyard orb20_a 7 (−7.6R), Testing F BEG-ORB-orb15-inplay-stopOR 5
    (−1.1R), Testing C orb20_a-WB3 2 (−1.4R); 13 of 14 at the first 09:50-09:58 polls (known first-poll timing), GY HUBG
    10:08 (10:05 trigger).
  - U9-TGT quote guard 2, +0.8R gross / +0.8R net: Testing C CWT05-flush-m075-v3-long CDNA 12-23, Testing D
    CWT14-failbrk-orl-p10-long-WB5 PAYX 12-22 (target passed at quote).
  - Broker rejects (bracket, qty, buying power, not tradable, dropped connection), crosscheck, no quote, position mismatch,
    flatten_failed, unbooked orders, job crashes / exceptions in the session logs: 0. Lost decision buckets: 0 (2 late).
- **Place in line:** 27 signals lost to another setup, −8.1R net (worse than the accounts' live averages) — Graveyard 21
  −7.3R (L3-gap-slope-fromopen-FD-RQa-1230 5 −5.5R behind GEN-261020-07; GEN-261029-01 5 +3.0R, n = 5), others 0-2 each
  → no order or cap change.
- **Intended blocks that cost the most (one line each, no change):**
  1. **Spread filter** — 298 skips, +6.8R net what-if (Graveyard 106 +10.2R: ULT-05-withgap-cont-short 20, GEN-261029-01 13;
     Testing H 22 +6.9R; Gen −8.6R). The costliest intended block, small per skip (+0.02R).
  2. **Max positions per setup** — 41 skips, +5.3R (all Graveyard GEN-261029-01-ORBfailUp-…-QQQgt0p3-hold-long, 12-23 26 /
     12-24 15; the same setup also took 66 burst-brake skips that saved −18.6R).
  Saved: cost filter 379 −118.8R (H GEN-261029-05 68), not shortable / ETB 425 −116.9R, spread vs stop 124 −44.4R, burst
  brake 67 −18.6R, closed-R per-setup stop 39 −12.8R, price below minimum 9 −8.3R, opposite side 24 −5.7R, lot cap 8 −5.5R,
  size < 1 share 30 −4.0R, open-R per-setup stop 74 −2.4R. SHOCK-V, the 2.5R × setups backstop and Gen's −20R halt blocked 0.
- **No bug fix tonight, no owner decision.** OPS-GEN-PUSH-1224 (housekeeping watch) updated: the blocking connect timeout
  did not recur on 12-22 / 12-23; the other push failures were fast rejects (fix question unchanged: non-blocking or
  short-timeout in-session push). OPS-SCHED-0847 (pre-open schedule dropped 3 of 3 days, dispatch 08:51 covered it) stays
  with the owner.

*Educational only — not financial advice. What-if prices are not live results.*

## 2026-12-21 — answer first (sessions 12-18 Fri, 12-21 Mon; 10 accounts by display name)

Script `research/ops/blocked1221_audit.py` (= blocked1217_audit.py with the dates set; one account per run, merged into
`blocked1221_results.json`). Same fixed audit cost model as every earlier audit (not LR8). **Rule changes inside the window**
(research/ledger.jsonl on the code branch): nothing effective 12-18; from 12-21 FRIDAY-1218 (FOOTRACE-EXIT 8 arena setups to
the Graveyard, RETIRE-R3 6), ROT-B7 (6 more to the Graveyard), ORIGVAR-1218 (C5-NMW-S-short into Testing C), GEN-WEEKLY-1220
(5 GEN picks: G 3 / D 1 / B 1) and GEN-FILL-1221 (9 GEN picks: G 3 / D 2 / B 2 / C 2). So the 12-21 roster differs from 12-18.
HALT-SCALE-1202 all period. 12-21 was a low-range holiday lull (SPY range 0.70%).

- **Coverage: 1,465 of 1,540 decision minutes (95.1%); 1,465 / 1,480 (99.0%) without the late-start buckets. No
  account-session below 90%** (Graveyard 92.2% lowest over the two sessions).
  - **Both sessions started late by dispatch** (GitHub missed the pre-open schedules; OPS-SCHED-0847, already with the owner):
    12-18 run 50319542007 created 09:49:50 ET, first polls 09:53-09:55 → the 09:30-09:50 buckets lost in every account; only
    the 09:50 bucket is inside the lab windows (7 signals at that minute on 12-21: GY 5, H 1, D 1). 12-21 run 50822753345
    created 09:30:21 ET, first polls 09:33-09:35 → only the 09:30 bucket lost (outside every lab window). The nightly's
    "every bar from 09:50" holds for 12-21 except the Graveyard (below).
  - **NEW — Graveyard decision cycle at the 5-minute cliff on 12-21 (unintended):** it lost the 10:35, 11:05, 13:25 and 14:05
    buckets (lab windows) plus 15:05 at the 14:57 → 15:06 relay (6.8 min, as in the nightly). Cause: after a decision poll the
    next poll came 4.9 min later (median; p90 5.4 min; 43 of 66 decision polls > 4.5 min) vs 2.7 min on 12-18; the Graveyard
    went from 51 to 60 enabled setups with the 12-21 moves (14 in, 5 out) and its fetch also doubled (3.4 → 6.9 s, a slower
    runner). When a cycle runs past the next bucket's minute, GX1 evaluates only the latest bar (no catch-up), so that bucket
    is skipped. 0 GY signals at those minutes on 12-21 (26 at the same minutes on 12-18, a 5x busier day) → ≈ 5-15 signals
    lost, not priceable. GY polls 150 vs Testing H 286 (52%). No other account had a post-decision gap > 3.5 min.
    Housekeeping item OPS-POLL-GY1221 (Claude): check 12-22 / 12-23; if it repeats, a scan-cost fix the way PR #311 / #315
    fixed Testing A (no setup change). The nightly's "all 10 accounts covered every decision bar" missed this (it misses the GY
    buckets after 10:30).
  - 12-18 other lost buckets: 15:25 in H / A / GY / C / D / E / F (a ~25-s fetch at 15:25-15:26 near the end of run
    50319542007; outside the lab windows; 0 signals at that minute on 12-21), Gen 13:35 and Testing E 13:55 (64.5-s fetches),
    Testing E 15:10 (6.2-min gap 15:05 → 15:11). 0 signals at those minutes on 12-21. Stale polls 0, data-stale / outages 0.
  - Polls vs Testing H below 90% (non-decision minutes, OPS-POLL): Graveyard 52% 12-21, Testing F 80% 12-18.
- **Never fired: 78 of 262 enabled, broken 0** (H 2, G 6, A 4, GY 10, Gen 11, B 9, C 7, D 11, E 12, F 6; two quiet days).
  - All 44 audit load failures (GEN-261202 / -261204 / -261205 / -261220 / -261221 modules, C5-NMW-S-short) are worktree
    artifacts: every module is on `claude/intraday-trading-system-witis4` (checked all 44).
  - 1-session 12-21 arrivals (16): 10 of the 14 new GEN picks (G GEN-261220-03 / -04 / -05, GEN-261221-14; B GEN-261220-01;
    C GEN-261221-08 / -18; D GEN-261220-02, GEN-261221-02 / -07; own-screen chance of zero in one session 0.54-0.81 each);
    6 setups moved into the Graveyard (MF2-open-rsimidhi-flowsell, GEN-261125-04, GEN-261026-04, GEN-261020-08,
    GEN-261023-10, GEN-261028-01).
  - Rare by design: IDX1 (B hold / C trail), IDX2 (G, 0 live ever in 28 sessions), IDX3 (F), IDX5 (E) index-dip; LD1 / LD3
    (B), LD4 (D), LD5 (F), LD6 (C) breadth-turn; CWT04 backside vwaptest (G) crash-day; GEN-POD1022-01 / -02 / -03 (Gen);
    ULT-14-snap-short (F), ULT-HV2-shock-snap-etf-long-K (D), NM-RWN4-ns2-spyup05-notfri-short (D), orb20_a-WB3 (C, last
    12-17), GEN-261023-09-…-WB4 (B); the other GEN setups are context-gated (breadth / SPY / QQQ) with 2-session chance of zero
    0.39-0.87 from their own screens.
  - Watch (rare, not broken): **LIQ-pdl-sweep-open15-vwap-long** (Testing E, 0 in 22 sessions there; min_adv $95M, no context
    gate; 2 live trades ever) and the WBDEPLOY copies **GEN-261022-05-…-WB2** (C) and **GEN-261022-10-…-WB2** (D), 0 in their
    3 sessions (PM, BRoplt-gated; parent GEN-261022-05 in Testing B also 0 since 12-15). RW6G1-ns2-up3-vwap2sd-short-FD-WB3
    (Testing A) fired again — watch closed.
- **Unintended blocks: 15 signals, −0.2R gross / −1.1R net what-if (would have about broken even).**
  - missed-triggered 14: Testing F BEG-ORB-orb15-inplay-stopOR 12 (−3.2R net), Graveyard orb20_a 2 (+2.1R); 12 of 14 at the
    first 09:50-09:57 polls (known first-poll timing), F 2 at 10:06 / 10:11 on 12-18. The 12-21 count (F 3) matches the nightly.
  - U9-TGT quote guard 1: Testing G FWD 12-18 (GEN-261020-08, price already through target; unpriced).
  - Broker rejects (bracket, qty, buying power, not tradable, dropped connection), crosscheck, no quote, position mismatch,
    flatten_failed, unbooked orders: 0. Plus 75 lost decision minutes (late starts 60, GY slow cycles 4, hand-over / slow
    fetch 11; not priceable).
- **Place in line:** 47 signals lost to another setup, +10.9R net (+0.23 avg, better than the accounts' live averages) —
  Graveyard 36 +5.0R (NS2-sma50break-overbought-short 8 −3.4R and L3-gap-slope-fromopen-FD-WB4 6 −1.5R behind GEN-261020-07;
  GEN-261029-01 6 +7.4R behind GEN-261029-08 / GEN-261022-08), Testing F 3 +2.5R, others 1-2 each. Scattered (no setup over 8,
  n tiny; NS2 and L3-…-WB4 left the Graveyard roster 12-21) → no order or cap change.
- **Intended blocks that cost the most (one line each, no change):**
  1. **Opposite side held** — 46 skips, +10.5R net what-if (Graveyard 36 +5.0R, 34 on 12-18). The only intended block that
     cost more than +2R this period.
  2. Size < 1 share after the liquidity cap 21 +1.6R; burst brake 10 +0.9R (Testing D CWT14-failbrk-orl-p10-long-WB5 12-21).
  Saved: closed-R per-setup stop 1,113 −605.4R (Testing H L3-gap-slope-fromopen-FD 572 skips on 12-18 −324.8R; Graveyard L3
  copies −RQa-1230 / -WB4 / -lowdist-WB4 505 −277R), not shortable / ETB 460 −208.8R, cost filter 380 −145.5R (Gen −29.8R),
  spread filter 318 −85.3R, open-R per-setup stop 303 −58.4R (Testing F RW7 81 −32.1R), spread vs stop −53.8R, lot cap
  −31.7R (GY L3-…-WB4 25). SHOCK-V, the 2.5R × setups backstop and Gen's −20R halt blocked 0.
- **No bug fix tonight, no owner decision.** New housekeeping item OPS-POLL-GY1221 (Graveyard decision cycle ≈ 5 min after
  the 12-21 moves). The open owner items that touch this audit are already in the inbox: OPS-SCHED-0847 (both sessions
  started by dispatch) and OPS-LATCH-HANDOFF.

*Educational only — not financial advice. What-if prices are not live results.*

## 2026-12-17 — answer first (sessions 12-15 Tue, 12-16 Wed, 12-17 Thu; 10 accounts by display name)

Script `research/ops/blocked1217_audit.py` (= blocked1214_audit.py with the dates set and the hand-over window widened to
14:00-15:40 for the 12-17 15:23 hand-over; one account per run, merged into `blocked1217_results.json`). Same fixed audit
cost model as every earlier audit (not LR8). **Rule changes inside the window** (research/ledger.jsonl): from 12-15
GENMOVE-1214 (GEN-261022-02 / GEN-261023-02 Gen → Testing C), ROT-B6 (7 arena setups to the Graveyard), OPS-POLL-A1214
(PR #315 in-scan shadow cut) and GEN-BATCH-10 (10 GEN picks into A 4 / F 4 / C 2); from 12-17 ST1-REVIVE (ST1-ordn-long-pm
Graveyard → Testing G) and WBDEPLOY-1216 (5 Workbench copies into A / C / D ×2 / F), plus reporting-only MARKS-DROP3 and
BAR-LEVELS-30-15. So each day's roster differs. HALT-SCALE-1202 (per-setup stop on open R, 2.5R × setups backstop, Gen −20R)
all period.

- **Coverage: 2,258 of 2,310 decision minutes (97.7%); 2,308 / 2,310 (99.9%) without 12-17's late start. No
  account-session below 90%** (12-17: 72 / 77 = 93.5% in nine accounts, Testing A 71 / 77 = 92.2%).
  - **12-17 late start (unintended, not a setup bug):** trade run 50080164037 was created 09:48 ET (GitHub cron lag, then
    the start waited for the owner's manual approval); first polls 09:53:21-09:54:50. Lost in every account: the 09:30-09:50
    buckets. Only the 09:50 bucket is inside the lab windows: 13 signals at that minute across the ten accounts on 12-15 /
    12-16 together (Graveyard 9; H, A, C, F 1 each), so ≈ 6-7 signals lost on 12-17, not priceable. OPS-SCHED-0847 (owner
    asked about an earlier start task); no change here.
  - **12-17 hand-over 15:23 → 15:26** (run 50080164037 ended 15:24, scheduled run 50133281760 took over): Testing A lost the
    15:25 bucket (its 15:20 bar); 0 Testing A signals at that minute on the other two days. Other accounts 2.5-4.1 min, 0 lost.
    The two −2R latches fired on open marks (Testing H GEN-261028-05, Testing E GEN-261023-09) were not carried to the new run;
    neither setup entered again, so 0 signals were let through — OPS-LATCH-HANDOFF, waiting on the owner, no code change tonight.
  - **Graveyard 12-15 lost the 15:00 bucket** at the 14:55:30 → 15:01:03 hand-over (5.5 min, OPS-HANDOVER class); 7 GY
    signals at that minute over 12-16 / 12-17 → ≈ 4 signals, not priceable. Other hand-overs 12-15 / 12-16 (~14:55) 3.3-5.4 min,
    0 lost. Longest gap otherwise 5.3 min (GY 12-17 14:05, as in the nightly). Stale polls 0, data-stale / outages 0.
  - Polls vs Testing H (294 / 282 / 266) below 90%, non-decision minutes only (OPS-POLL): Graveyard 74% (12-15) / 66% (12-17),
    Testing B 77% (12-17), Gen 84% / 82% (12-15 / 12-17), Testing A 81% / 89% (12-15 / 12-16), Testing F 88% (12-17).
- **Never fired: 25 of 234 enabled, broken 0** (H 1, G 3, A 1, GY 1, Gen 4, B 2, C 2, D 4, E 4, F 3).
  - The audit's 29 load failures (Gen GEN-261202 / -261204; A / B / C / E / F GEN-261205) are worktree artifacts as before:
    every module is on `claude/intraday-trading-system-witis4` (checked all 29) and all 29 setups fired this period.
  - 1-session arrivals (WBDEPLOY-1216, enabled 12-17 only, late start): GEN-261022-05-…-WB2 (C, 13:00-15:00),
    MF3-open-flowsell-rsi5hi-WB2 (D, 09:50-11:00 — its first bucket was lost to the late start),
    GEN-261022-10-…-WB2 (D, 13:00-15:00).
  - Rare by design: NM-RWN5-ns3-mon-weakrs-short (D) and -WB3 (G) are Monday-only (no Monday in the window);
    IDX1 (B hold / C trail), IDX2 (G, 0 live ever), IDX3 (F), IDX5 (E), LD4 (D), LD5 (F) index-dip / breadth-turn;
    CWT04 backside vwaptest (G) / lh (E) crash-day; GEN-POD1022-01 / -02 (Gen) breadth thrust (last 12-01);
    NM-RWR4-ns2-up3-qqqup-slopedn-short (E, last 12-14), ULT-14-snap-short (F, last 12-14), RW6G1-ns2-up3-vwap2sd-short
    (B, last 12-14); context-gated GEN with a 3-session chance of zero from their own screens: GEN-261029-05 (H, p0 0.81),
    GEN-261125-01 (Gen, 0.88), GEN-261021-08 (Gen, 0.77; last 12-03), GEN-261020-06 (GY, 0.13; last 12-14 — fired 2 in 9
    sessions, BRoplt-gated).
  - Watch (rare, not broken): **LIQ-pdl-sweep-open15-vwap-long** (Testing E, 0 in 20 sessions there; 2 live trades ever,
    11-05 in Testing C; no context gate) and **RW6G1-ns2-up3-vwap2sd-short-FD-WB3** (Testing A, 46 signals to 12-10, 0 in
    the 5 sessions since; the Graveyard's RW6G1 sibling and Testing B's parent fired to 12-14).
- **Unintended blocks: 37 signals, −7.0R gross / −10.4R net what-if (would have lost).**
  - missed-triggered 31 (−6.5R / −9.6R): Testing F BEG-ORB-orb15-inplay-stopOR 20 (−8.0R net), Graveyard orb20_a 10
    (−0.2R), Testing C orb20_a-WB3 1 (−1.3R); 26 of 31 triggered 09:50-09:57 before the first decision poll finished (known
    first-poll timing, as in every audit), 2 at 11:10 (ALKS, F + GY), 3 later 10:01-10:30 (F). The 12-17 count (F 5, GY 1)
    matches the nightly.
  - crosscheck 4 (+0.3R / +0.1R): GY XENE 12-16 (2.7% off) and NN 12-17 (2.8%), Gen BCPC 12-17 (quote 515 s old),
    Testing C SGP 12-15 (340 s). 12-17's Gen 1 / GY 1 match the nightly.
  - U9-TGT quote guard 2 (−0.8R / −0.9R): GY BTCZ and DUOL 12-17.
  - Broker rejects (bracket, qty, buying power, not tradable, dropped connection), no quote, position mismatch,
    flatten_failed, unbooked orders: 0. Plus the 52 lost decision minutes above (late start 50, hand-overs 2; not priceable).
- **Place in line:** 43 signals lost to another setup, −11.9R net (Graveyard 28 −7.0R — L3-gap-slope-fromopen-FD-RQa-1230 /
  -WB4 5 each +0.5R behind GEN-261022-01, GEN-261029-01 4 −1.4R; Gen 6 −4.0R; Testing A 3 −2.0R; others 1-2). The lost trades
  were worse than average → no order or cap change.
- **Intended blocks that cost the most (one line each, no change):**
  1. **Per-setup stop on open R** — 710 skips, +98.0R net what-if: Testing H ULT-05-withgap-cont-long 12-16 91 skips
     +78.8R (live that day −7.7R) and 12-17 86 +11.5R; Testing G GEN-261029-06 (LATE short) 12-15 134 skips +62.2R (live
     +7.7R); Testing B GEN-261205-21 12-16 108 +18.9R. Third audit running where this is the costliest intended block
     (12-03 +26.2R, 12-14 +100.0R); this period the closed-R per-setup stop saved −100.5R (Graveyard 226 −99.6R), so the
     per-setup stop as a whole is ≈ −2.5R net. Upper bound: hundreds of what-if entries would also meet slots / lot caps.
  2. **Not shortable / ETB** — 570 skips, +63.7R (Testing G +23.1R: CWT09-gapdn-vwaploss-g10-short +11.9R, GEN-261029-06 +10.3R;
     Testing H L3-gap-slope-fromopen-FD +18.6R on 12-16 / 12-17; Graveyard +11.0R in all, its L3 copies -WB4 / -RQa-1230 +34.0R
     on 12-16 / 12-17 offset by other setups; Testing F +8.7R).
  Saved: cost filter 650 −205.6R (Gen −82.3R), burst brake 267 −30.9R (Testing E GEN-261023-09 12-16 153 −59.0R; GY
  GEN-261019-06 12-16 43 +15.1R), spread vs stop −29.0R, lot cap −9.2R; spread filter +4.5R. SHOCK-V and the 2.5R × setups
  backstop blocked 0; Gen −20R halt 11 skips 12-15 (−3.4R).
- **No bug fix, no owner decision.** The two open owner items that touch this audit are already in the inbox:
  OPS-SCHED-0847 (start time) and OPS-LATCH-HANDOFF (latch state across a hand-over).

*Educational only — not financial advice. What-if prices are not live results.*

## 2026-12-14 — answer first (sessions 12-11 Fri, 12-14 Mon; 10 accounts by display name)

Script `research/ops/blocked1214_audit.py` (= blocked1210_audit.py with the dates set; one account per run, merged into
`blocked1214_results.json`). Same fixed audit cost model as every earlier audit (not LR8). **Rule changes inside the
window** (research/ledger.jsonl): from 12-11 the shadow-lane deadline guard (PR #311, `2026-12-11-ops-poll-a1210-shadow-deadline`)
and HUNCH-V2 (research only, no orders); from 12-14 the Friday review 12-11 moves (FOOTRACE-EXIT 2 to the Graveyard,
RETIRE-R3 2), so 12-11's roster differs from 12-14's. HALT-SCALE-1202 (per-setup stop on open R, 2.5R × setups backstop,
Gen −20R) all period. 12-11 was an up day (SPYgt 605 / BRopgt 200 signals across the ten accounts), 12-14 breadth-down
(BRvwlt 302 / BRoplt 189, SPYgt 95).

- **Coverage: 1,531 of 1,540 decision minutes (99.4%); no account-session below 90%.**
  - **Testing B 12-14 73 / 77 (94.8%)**: 10:10 / 10:15 / 10:20 / 10:25 lost while the runner was silent 10:08:03 → 10:27:32
    (OPS-HANG-B1214, already in the nightly: bar-fetch "Max retries" then a GET without a timeout). ≈ 7 signals at the
    day's rate; 1 / 0 / 1 / 0 at those minutes on 12-11. Not priceable (no signal row).
  - **Testing A 75 / 77 both days, the same two minutes:** 14:30 — the standby run's first poll started 14:29:36-44 and ran
    80 s (start-up, as OPS-HANDOVER); 14:40 — the standby's first decision poll (14:35:20) took **382 s** on both days (the
    morning run's decision cycles: median 151-171 s, max 287 s). **Cause found (OPS-POLL-A1214):** the PR #311 guard
    estimates the lane scan from the scans *this process* ran; the standby run starts at ~14:25 with an empty memory, so
    its first decision-poll scan of the 46 `only` setups ran unguarded on a full day of bars. Job log 12-14: live entries
    done 14:38:03, then "shadow: 53% of poll time > 10%" at 14:40:54 (≈ 170 s of lane work); later standby decision polls
    201-225 s (guard working once it has a cost). 0 Testing A signals at 14:30 / 14:40 on the other day → ≈ nothing lost
    in trades, but the minutes are lost.
  - Testing B 12-11 lost 14:30 at the hand-over (4.5 min). All other hand-overs 14:25 → 14:28-14:30 (2.8-5.1 min), 0 lost.
    data-stale 0, outages 0, `flatten_failed` / `position_mismatch` [] at both closes. Polls vs Testing H (301 / 299) below
    90%: 12-11 B 83%, A 85%, GY 87%, Gen 89%; 12-14 B 83%, Gen 84%, E 88% (non-decision minutes, OPS-POLL).
- **Never fired: 48 of 222 enabled, broken 0** (H 0, G 2, A 2, GY 4, Gen 11, B 6, C 5, D 6, E 10, F 2). The up day 12-11
  cleared the 12-10 watch: every up-gated GEN family (SPYgt / QQQgt / BRopgt / BRvwgt) fired again. Left: IDX1 / IDX2 /
  IDX3 / IDX5 and LD1 / LD3-LD8 (index dip by 09:45-09:55 and breadth turn; IDX2 0 live ever — its dip-by-09:45 is a subset
  of IDX3's, which fired twice), NM-RWN5 / NM-RWN5-WB3 / NM-RWR1 (index-gated shorts), ST5-pdbrkup / NM-PM (rare
  shorts), LATE / OPEN breadth-gated GEN (p0 0.6-0.9 for 2 sessions), POD breadth thrust. The audit's load failures
  (Gen GEN-261202 / -261204, Testing B / E GEN-261205) are worktree artifacts as before: the modules are on the code branch
  (checked GEN-261202-04, GEN-261205-03 / -16 / -24) and their siblings traded. Watch, rare by design:
  LIQ-pdl-sweep-open15-vwap-long (Testing E, 0 in 17 sessions there; 2 each in GY / C earlier),
  GEN-261021-04-…-WB2 (Testing B, 0 in 6; parent 1 signal in Gen over the same days) and GEN-261028-04-…-WB3 (Testing E,
  0 in 6; parent 3 in Testing A at 14:00-14:15 — the tune is stricter). Shadow rows (run 3) for these are session markers
  only, not signals.
- **Unintended blocks: 19 signals, +3.7R gross / +3.3R net what-if.** U9-TGT quote guard 10 (+1.6R, 3 priced; SMID 12-14
  in Testing H 1 and Graveyard 6, HUT GY, VKTX / PFG Testing D), missed-triggered 9 (+1.7R: Testing F BEG-ORB 7, Testing G
  and GY orb20_a 1 each; all triggered 09:50-09:55, before the first decision poll finished — known first-poll timing).
  Crosscheck, broker rejects, buying power, position mismatch, flatten_failed, unbooked 0. Plus the 9 lost decision minutes
  above. Seen in the job logs, no effect: Testing D 12-14 12:03 state push rejected 3× by GitHub ("fatal error in
  commit_refs_rules"; the retry's pull then refused because of unstaged changes), later pushes fine and the 15:5x status
  complete; scattered bar-fetch "Connection aborted" batches in H / B / C / E on 12-14 (retried, no coverage loss).
- **Place in line:** 21 signals lost to another setup, −0.4R net (Graveyard 14 −0.2R, Testing E 5 −2.1R GEN-261205-17 vs
  ULT-05 opposite side, B 1, D 1). Not material — no change.
- **Intended blocks that cost the most (no change):**
  1. **Per-setup stop on open R** — 411 skips, +100.0R net: Testing A GEN-261026-07 (PM short) 12-14 196 skips, one per
     symbol, +95.6R (its open lots marked −2R early in its window, then recovered; the setup closed the day +0.9R live).
     Second time in two audits for this setup (12-10: +52.4R on the closed-R stop). One setup, one day each; a what-if of
     196 entries would also have met slots / lot caps, so it is an upper bound.
  2. **Not shortable / ETB** — 235 skips, +55.1R (Graveyard L3 copies +27.9R, Testing H L3-gap-slope-fromopen-FD +12.8R).
  Saved: cost filter −180.1R (Gen −114.9R), Gen −20R account halt 234 skips −175.2R (12-11 197), spread filter −75.0R and
  spread vs stop −33.2R, closed-R per-setup stop −22.5R, lot cap −16.3R, burst brake −4.9R. SHOCK-V and the 2.5R × setups
  backstop blocked 0.
- **Fix (housekeeping, no setup / exit / config change):** PR #315 on `claude/intraday-trading-system-witis4`
  (merged 18:03 ET, 235579ba; live from session 12-15; check green, local suite 1,212 passed) — shadow lane in-scan deadline (`mcf/execution/shadow.py` `_scan_extras(..., until=)`): the `only` scan
  stops before the next symbol once live time + scan time reaches `shadow.extras_deadline_s` (200 s, unchanged), counted
  in `health.shadow.extras_cut`; symbols not reached are evaluated on the next poll, as when the whole scan is deferred.
  Closes the cold-memory hole of PR #311 on the standby run. Only Testing A runs `only` setups, so no other account
  changes; live decisions unaffected (shadow = SRCV1 weight 0). Tests `tests/test_shadow_cut_1214.py`. Ledger entry left
  to the nightly (another session holds the ledger / config tonight). **No owner decision.**

*Educational only — not financial advice. What-if prices are not live results.*

## 2026-12-10 — answer first (sessions 12-08 Tue, 12-09 Wed, 12-10 Thu; 10 accounts by display name)

Script `research/ops/blocked1210_audit.py` (= blocked1207_audit.py with the dates set; one account per run, merged into
`blocked1210_results.json`). Same fixed audit cost model as every earlier audit (not LR8). **Rule changes inside the
window** (research/ledger.jsonl): ARENA (12-02) and HALT-SCALE-1202 (12-03: per-setup stop counts open R, 2.5R × setups
backstop, Gen keeps −20R) all period; **ROT-B5 from 12-09** (re-score, 4 to the Graveyard, Testing A's rare lane re-picked
to 46 shadow-only setups); **seat fill (PR #309) from 12-10** (Testing A gained GEN-261020-10). So 12-08's roster differs
from 12-09's and 12-10's. 12-10: the 08:35 pre-open run was skipped by GitHub (hand-dispatched 08:51, sessions started on
time, first polls 09:30:00-09:30:02 everywhere); Gen halted at 10:04 when SHOCK-V fired.

- **Coverage: 2,298 of 2,310 decision minutes (99.5%).** Testing A 12-10 **70 / 77 (90.9%)**, the only account-session
  near the 90% flag; everything else 75-77.
  - **Testing A slow decision cycles = the shadow lane (OPS-POLL-A1210, cause found).** Testing A is the only account with
    shadow-only (`only`) setups: `shadow_setups_from: research/reps2/fastlane/lane.json`, 46 setups since ROT-B5. Its budget
    guard (shadow work > 10% of live poll time on an EMA over ALL polls) switched to "shadow-only setups every other poll" at
    09:53 on 12-10 and stayed there (job log; 12-08 / 12-09 it toggled on and off 5-7 times). Every other poll then also runs
    the 46-setup scan, and on a 5-minute decision poll that scan costs 75-130 s. Poll-log evidence (12-10, decision polls
    09:50-14:20): the poll after a scanned decision poll (even poll count) came **310 s** later (median, n = 24, max 406)
    at :x0 and 256 s at :x5, vs **228 / 182 s** after unscanned ones (n = 3 / 14). Because a slow cycle holds 5 polls, the
    parity locks onto the :x0 polls — the "every 10 minutes" pattern. Cycles over ~5 min skip the next decision minute:
    10:40, 10:55, 11:25, 11:45, 12:05, 14:05 (6 lost; 11 more were polled late in the same minute), plus 14:30 at the
    hand-over (14:25:24 → 14:31:59, the step running when the slot ended). 12-09: the standby run (throttle on from 14:38)
    lost 14:35 and 14:55 the same way (5.4 / 5.9-min cycles). 12-08: same parity split, smaller (166-194 vs 140 s), 0 lost.
    Why 12-10 was worse: a heavy down day (377 Testing A signals vs 125 / 27; entries take ~2.5 min on busy buckets, e.g.
    10:45:40-10:48:08 and 10:50:37-10:53:04) plus a dearer lane scan. The standby run "having no gaps" is time of day (fewer
    signals after 14:30), not a different machine. The shadow-only setups produced only 3-4 signals a day.
  - **Missed value (not priceable from the journal: a skipped decision minute leaves no signal row).** At Testing A's
    12-10 rate (377 signals over 70 polled decision minutes = 5.4 per minute; 27% taken at +0.25R net) the 6 slow-cycle
    minutes ≈ 32 signals ≈ 9 trades ≈ +2R; 12-09's two ≈ 3 signals. Part of it was delayed, not lost: the bucket after a
    missed one often carried a burst (10:41-10:49 92 signals, 14:3x 91), as the lab setups fire on the next 5-minute bar.
  - **Hand-overs:** 12-08 ~14:24 (1.9-2.4 min; Testing H and B lost the 14:25 bucket — last old poll 14:24:14 / 14:24:16;
    6 / 3 signals at that minute on the other days), 12-09 ~14:20-14:25 (1.6-5.5 min, 0 lost), 12-10 ~14:25-14:32 (3.0-6.6
    min; Testing A and the Graveyard lost the 14:30 bucket; 6 / 12 signals at that minute on the other days).
  - Polls vs Testing H (284 / 314 / 314): 12-10 A 201 (64%), GY 217 (69%), B 249 (79%), E 263 (84%); 12-09 Gen 244 (78%),
    E / F 276 (88%); 12-08 Gen 253 (89%). The 5-minute decision step takes 90-260 s in every account (Testing C fastest,
    ~95 s), so the 4 polls between decisions are what drop (non-decision minutes, OPS-POLL). data-stale 0, outages 0.
- **Never fired: 50 of 226 enabled, broken 0.** Up-gated GEN setups (SPYgt / QQQgt / BRopgt / BRvwgt) silent since 12-03
  across a down / breadth-low week (12-10 SPY −1.6%): Testing H GEN-261023-01, Testing A GEN-261028-01 (p0 0.42), GY 5,
  Gen 7, D GEN-261027-01 / -10 (p0 0.33), E GEN-261028-10; IDX / LD index-dip and breadth-turn setups (G, B, C, D, E, F),
  CWT04 backside, NM-RWR / NM-RWN index-gated shorts, 4-session ROT-B5 arrivals (B / E GEN-261027-03, GEN-261021-04-WB2,
  GEN-261028-04, Gen GEN-261204-03 p0 0.59). The audit's 19 load failures (GEN-261202 / -261204 / -261205 modules) are
  worktree artifacts as on 12-03 / 12-07: the modules are on the default branch and GEN-261205-03 / -04 / -16 and
  GEN-261202-02 / -03 traded this period. Watch (rare by design): LIQ-pdl-sweep-open15-vwap-long (Testing E, 0 signals in 15
  sessions). ULT-HV2-shock-snap-etf-long-K (12-07 watch) is no longer on the list.
- **Unintended blocks: 40 signals, −17.0R gross / −18.8R net what-if (would have lost).** Missed-triggered 31 (Testing F
  BEG-ORB-orb15-inplay-stopOR 25, −18.3R net; Testing G orb20_a 6, −2.0R; 28 of 31 triggered 09:50-09:52, before the first
  decision poll finished — the known first-poll timing; 12-10: G 1, F 5), U9-TGT quote guard 5 (+1.9R, 4 priced), crosscheck 4 (−0.4R: SOXL Testing H
  12-09 2.60%, FWONK Testing A 12-10 2.21%, SHAZ Graveyard 12-10 2.35%, EFX Gen 12-09 2.05%). Broker rejects, buying power,
  position mismatch, flatten_failed, unbooked 0. Plus the 12 lost decision minutes above (not priceable).
- **Place in line:** 15 signals lost to another setup, +3.8R net (Graveyard 11 +5.4R, all 2-signal setups; Gen 3 −0.4R;
  Testing D 1 −1.1R). Not material — no change.
- **Intended blocks that cost the most (no change):**
  1. **Per-setup stop on closed R** — +81.4R net over all accounts, mostly Testing A GEN-261026-07 (PM short) 12-10: 122
     skips +52.4R (one per symbol; the setup kept working on the one-way down day after its −2R stop). Graveyard +21.4R.
  2. **Not shortable / ETB** — +81.1R net: Graveyard +58.5R (L3-gap-slope-fromopen-FD copies, 12-10), Testing H +28.1R
     (L3-gap-slope-fromopen-FD), Gen +24.5R; day direction (12-10 down day), as the nightly also found.
  3. **Spread filter / spread vs stop, Testing A** — +37.4R / +21.8R (GEN-261020-10, 34 + 20 skips on 12-10).
  4. Per-setup stop on open R — Testing E GEN-261205-04 12-10 56 skips +42.4R, but −226.5R overall (saved).
  Saved: per-setup stop on open R −226.5R (Testing B GEN-261029-01-WB1 12-09 222 skips −224.6R), burst brake −202.5R
  (Graveyard GEN-261029-01 12-09 −136.4R, Gen GEN-261021-02 12-10 −94.7R; Testing A +12.9R), cost filter −124.8R (Gen
  −83.0R), Gen SHOCK-V halt 12-10 257 skips −59.8R. The 2.5R × setups backstop blocked 0.
- **Fix (housekeeping, no setup / exit change):** PR #311 on `claude/intraday-trading-system-witis4`, merged 18:02 ET
  (a66745b4; live from session 12-11; setup-freeze check green, local suite 1,205 passed — the 2 failures are a
  pre-existing footrace test that also fails on the base and a timing test that passes alone) — shadow
  `only`-scan deadline guard (`mcf/execution/shadow.py` `_extras_fit`; `shadow.extras_deadline_s: 200`): the scan is skipped
  on a poll whose live part plus the most expensive of its last 30 scans (~1 h) would exceed 200 s (counted in
  `health.shadow.extras_deferred`). Only Testing A runs `only` setups (BASE1 off since 12-02), so no other account changes.
  Cost: on slow decision polls the lane skips that bar (shadow reps, SRCV1 weight 0); live decisions come first, as the
  shadow-mode design says ("never reaches trading"). Tests `tests/test_shadow_deadline_1210.py`; ledger
  `2026-12-11-ops-poll-a1210-shadow-deadline`. Not fixed here, noted: `run()` sleeps `60 − now.second + 3` s with the
  pre-step `now`, so after a long decision step every account waits up to ~60 s longer than needed before the next poll
  (all accounts' live loop — left for a separate reviewed change). **No owner decision.**

*Educational only — not financial advice. What-if prices are not live results.*

## 2026-12-07 — answer first (sessions 12-04 Fri, 12-07 Mon; 10 accounts by display name)

Script `research/ops/blocked1207_audit.py` (= blocked1203_audit.py with the dates set; one account per run, merged into
`blocked1207_results.json`). Same fixed audit cost model as every earlier audit (not LR8). **Rule changes inside the
window** (research/ledger.jsonl): nothing effective 12-04; effective 12-07 the Friday review 12-04 moves (FOOTRACE-EXIT
4 arena setups to the Graveyard, RETIRE-R3 4), L3-COPIES (3 L3 copies to the Graveyard), SEATFILL-1204 / -1204-FIX /
-1206, the Gen extra batch GEN-261204-* and GY-ARCHIVE-1206. HALT-SCALE-1202 (per-setup stop on open R, 2.5R × setups
backstop in Testing A-H) applied on both days. So 12-07's roster differs from 12-04's.

- **Coverage: 1,500 of 1,540 decision minutes (97.4%); from 09:50, when entries start, 100%.**
  - **12-04 late start (unintended, GitHub side):** the scheduled trade run never started; the owner started the session by
    hand at 09:43 ET (run 47356882807), first polls 09:46:05-09:47:58 → the 09:30 / 09:35 / 09:40 / 09:45 buckets lost in
    all ten (≈ 200,000 symbol-minutes). 12-07 had 0 signals at those minutes in every account, so ≈ nothing lost. The
    Claude-task fallback (start 09:21 ET, hourly catch-up) was added that morning; 12-07 started 08:48 ET.
  - **12-07:** 77 / 77 in all ten. The first run ended ~14:24 and the standby run took over: the widest gaps were there
    (Testing A 5.0 min 14:20:26 → 14:25:28, Testing E 4.5 min) and no decision minute was lost. Longest gap elsewhere 2.5-3.7
    min; 12-04 longest Graveyard 4.5 (11:00), Testing A 4.4 (14:40).
  - Polls vs Testing H (305 / 321): 12-04 Graveyard 64%, G / Gen / E / F 79-81%, A 88%; 12-07 Testing B 75%, E 78%,
    Graveyard 83%, F 85%, Gen 89% — non-decision minutes only (OPS-POLL). data-stale 0, outages 0, unbooked 0.
- **Never fired: 102 of 235 enabled, broken 0.** Both sessions were SPY / QQQ-down, breadth-low days: every SPYgt /
  SPYup / QQQgt / QQQup / BRopgt / BRvwgt-gated setup had 0 signals in all ten accounts on 12-04 and 12-07 (12-03: SPYgt
  442, QQQgt 278, BRopgt 186), while SPYltm (97 / 76), QQQltm (144 / 99), BRoplt (69 / 215) and BRvwlt (50 / 220) fired —
  so the context gates work and the up-gated GEN silence is regime. Others: 1-session 12-07 arrivals (GEN-261204-*,
  GEN-261205-*, moved copies), IDX / LD / NM-RW* index-gated, CWT04 crash-day. The audit's 19 load failures (GEN-261202 /
  -261204 / -261205 modules) are worktree artifacts: those modules are on the default branch and load clean from it
  (build_strategies, 0 failures in Gen / Testing B / Testing E). 12-03 watch cleared: Testing F's five GEN and Gen
  GEN-261020-09 fired. New watch (rare by design, not broken): ULT-HV2-shock-snap-etf-long-K (Testing D, 0 signals in 11
  sessions) and LIQ-pdl-sweep-open15-vwap-long (Testing E, 0 in 12).
- **Unintended blocks: 26 signals, +4.5R gross / +4.0R net what-if.** Missed-triggered 23 (Testing F BEG-ORB 17, Testing G
  orb20_a 6; 15 of them at the 09:50 first decision poll, polled 09:52:38-09:52:58; +1.9R gross / +1.4R net, 20 priced),
  crosscheck 1 (Graveyard WING, 2.09% off, +2.35R), U9-TGT quote guard 2 (Graveyard, +0.2R). Broker rejects, buying power,
  position mismatch, flatten_failed 0. Watchdog 12-07: 14:11 startup_failure and the 14:21 run stuck queued (GitHub side,
  off the trading path; the 15:33 catch-up ran OK).
- **Place in line:** 26 signals lost to another setup, all "opposite side held", −0.7R net (avg −0.03R). Most lost: Testing F
  GEN-261023-10 4 (−2.4R, to the opposite-side GEN-261022-10), Gen GEN-261125-08 3 (+1.1R). Not material — no change.
- **Intended blocks that cost the most (no change):**
  1. **Per-setup stop on open R** — 540 skips, +90.4R net (all signals; ≈ +55R on the first signal per setup-symbol-day):
     Testing C L3-gap-slope-rsi5hi-FD-WB5 12-04 69 symbols +28.1R, Testing D L3-gap-slope-fromopen-FD-RQa-1230 +27.7R (12
     symbols, refires), Testing F RW7-gapdn-bounce-early-short-FD +15.0R 12-04 / −6.0R 12-07. Mostly 12-04 (`1 day`).
  2. **Per-setup stop on closed R** — 535 skips, +143.1R net, but mostly refires (≈ +36R first per symbol): Graveyard
     L3-gap-slope-rsi5hi-FD +33.2R and heat_fade_short-FD +26.9R (12-04); Testing H L3-gap-slope-fromopen-FD 93 refires on
     14 symbols +50.7R → −1.0R first per symbol; Testing A L3-…-WB4 likewise (+38.3R → class −7.9R first per symbol).
  3. Cost filter 182 +17.5R; spread vs stop 122 +10.7R; spread 362 +9.4R.
  Saved: ETB 660 −113.7R, Graveyard burst brake 168 −41.6R (12-04), price below minimum 17 −14.4R. SHOCK-V and the 2.5R ×
  setups backstop blocked 0.
- **No fix, no decision.** The late start is GitHub's schedule (fallback already in place); the 09:50 missed-triggered
  pattern of the stop-entry ORB setups is the known first-poll timing (+1.4R net over two sessions).

*Educational only — not financial advice. Replays and what-if prices are not live results.*

## 2026-12-03 — answer first (sessions 12-01 Tue, 12-02 Wed, 12-03 Thu; 10 accounts by display name)

Script `research/ops/blocked1203_audit.py` (= blocked1130_audit.py with the dates set, the ARENA display names, one
account per run — results merged into `blocked1203_results.json` so each journal / poll set was deleted before the next —
and two new intended halt classes, "scaled loss limit" (2.5R × setups backstop) and "shock-v failsafe" (SHOCK-V)). Same
fixed audit cost model as every earlier audit (not LR8). **Rule changes inside the window** (research/ledger.jsonl):
effective 12-02 ARENA-U2 (one rulebook, 1R = 0.125% of equity, −2R per-setup stop on closed R, −20R halt, 0.15R cost
filter in Testing A-H), SHOCK-V, ARENA-MAP (26 moves), TOP30, the rename Primary → Testing H / On Deck → Testing G, T1X2
(one SOXX sell) and the board shadows; effective 12-03 HALT-SCALE-1202 (Testing A-H drop the −20R halt, the per-setup
stop counts open R, a 2.5R × setups backstop). So 12-01's rules and roster differ from 12-02's and 12-03's.

- **Coverage: 2,224 of 2,310 decision minutes (96.3%); 2,294 / 2,310 (99.3%) without the 12-03 outage.**
  - **12-03 scheduler outage (unintended, not a setup bug):** GitHub schedules were silent from 21:21 ET 12-02 to about
    11:00 ET; session-guard started the run at 09:59, first polls 10:02:58-10:04 → the 09:30-10:00 decision minutes (7)
    lost in all ten accounts (70). Signals at those minutes on 12-01 / 12-02: GY 112, H 14, G 20, C 19, D 18, F 18, A 11,
    E 9, B 7, Gen 3 (rough guide to what was missed; not priceable). 4 of Testing F's BEG-ORB and 1 of G's orb20_a
    "missed: triggered" on 12-03 are triggers 09:50-10:00 inside the outage.
  - **15:35 bucket missed in all ten on 12-03:** one poll skipped everywhere at once (Testing G 15:34:15 → 15:36:30), gap
    2.2-2.4 min; 0 signals at that minute on 12-01 / 12-02. Shared cause (the run, not one account); one minute, no follow-up.
  - **Testing A slow cycle (OPS-POLL):** 12-02 lost the 11:55 bucket (5.7-min gap ~11:00-11:06; 16 signals at that minute
    on other days), 12-03 lost 5 more (11:10, 11:40, 12:10, 14:30, 14:40; 177 polls vs Testing H 317, gaps up to 6.6 min;
    ≈ 15 signals at those minutes on the other two days). Recurring since 11-25 (5.3-5.8-min gaps); 12-03 is the first
    session with more than one minute lost to it.
  - Hand-over 12-01 / 12-02 at 14:15 (2.7-5.4 min, GY / A widest), 12-03 at ~14:00 (2.1-3.4 min) — 0 decision minutes lost.
    data-stale 0, unbooked 0.
- **Never fired: 78 of 242 enabled, broken 0.** The audit's load check reported 6 failures — all worktree artifacts: Gen's
  five GEN-261202-* modules are on the default branch (`claude/intraday-trading-system-witis4`) but not yet on the audit
  branch, and GY heat_fade_short-FD imports `research/heat/candidates/_regime_common.py`, outside the sparse checkout; live
  GEN-261202-01 / -03 and heat_fade_short-FD all traded, so the live runner loads them. Never-fired = 2-session ARENA-MAP
  arrivals (G 5, H 2) and the 12-02 GEN seed (p0 0.62-0.89), IDX / LD index-dip / breadth-turn setups, CWT04 crash-day.
  Watch: Gen GEN-261020-09 (371 lifetime signals, last 11-25, p0 0.15) and Testing F's five GEN with 20-175 lifetime
  signals silent for 3 sessions (GEN-261019-10 p0 0.02, -261022-10 0.06, -261022-03 0.09, -261020-06 0.13, -261023-10
  0.18; all last signalled 11-24..11-30, so not dead) — re-check Monday.
- **Unintended blocks: 34 signals, −7.3R gross / −10.9R net (nothing lost).** Missed-triggered 13 (+2.8R net; Testing F
  BEG-ORB 11 — the 09:50 first-poll pattern on 12-01 / 12-02 plus 4 outage triggers on 12-03 — and Testing G orb20_a 2),
  U9-TGT quote guard 10 (−1.5R), crosscheck 9 (−10.5R: JEM halted on 12-03, 3.3-9.9% off in H / GY / D; RETO 2.3-4.6% in
  E; 1 stale quote 661 s), bracket 1 (GY JEM, broker "trading halt"), **position mismatch 1 — Testing G SOXX 12-02 11:40,
  the T1X2 sell day (−0.65R net), 0 on 12-03 and the 12-02 close was mismatch-free.** Buying power, no quote,
  flatten_failed 0.
- **Place in line:** 63 signals lost to another setup, −8.4R net (GY 52) — no change.
- **Intended blocks:** the **new per-setup stop on open R (12-03)** blocked 288 signals, +26.2R net what-if — mixed:
  Testing H +24.9R (L3-gap-slope-fromopen-FD 63), A +23.6R, D +23.5R, E +0.5R, F −46.3R (saved). One session; read with
  care (1 day). The closed-R per-setup stop blocked 456 (−25.1R, saved). Burst brake 341 +108.6R (GY +68.5R, Gen +40.1R on
  12-01). SHOCK-V and the 2.5R × setups backstop blocked 0. Saved: Testing cost filter 543 −177.7R, ETB 756 −32.1R, lot cap
  −25.8R, spread vs stop −25.3R, spread −23.1R.
- **No fix, no decision.** The script changes are audit-only (per-account mode, new classes). The outage is already on
  record (session-guard); Testing A's slow cycle stays under OPS-POLL.

*Educational only — not financial advice. Replays and what-if prices are not live results.*

## 2026-11-30 — answer first (sessions 11-27 Fri half day, 11-30 Mon; 10 accounts; lean)

Script `research/ops/blocked1130_audit.py` (= blocked1126_audit.py with the dates set, a per-day decision-minute set — the
half day has 41 decision minutes 09:30-12:50, a full day 77 — the hand-over window widened to 14:00-14:50, and a new
class "broker error: connection dropped", unintended); output `blocked1130_results.json`. Same fixed audit cost model as
every earlier audit (not LR8). **Rule changes inside the window** (research/ledger.jsonl): effective 11-27 GYH V1+V3 (9
arena setups to the Graveyard), GEN seed (10 new Setup Generator setups), ROT-B3 (testing rotation block 3); effective 11-30
AV50 / ETF-STOP50 (Primary NM-ETF burst lots) and the Friday-review 11-27 moves — so the 11-27 and 11-30 rosters differ
from 11-25's.

- **Coverage: 1,180 of 1,180 decision minutes (100%)** — 41 / 41 on the half day and 77 / 77 on 11-30 in every account.
  **14:16 hand-over (46430906258 → 46491951281):** the old job's last poll 14:15:13-14:15:20, the new job's first
  14:18:05 (Primary) - 14:19:41 (Gen); gap 2.8-4.3 min in all ten, the 14:15 bucket polled by the old job and the 14:20 by
  the new one → 0 lost. **Testing A's 5.3-min gap at 14:30 (known)** is its slow cycle, not a hand-over: from 14:20 A polled
  only about every 5 min (14:20:43, 14:24:26, 14:25:28, 14:30:30, 14:35:50, 14:40:39); the 14:35 decision ran 50 s late but
  ran. Its 11-27 longest gap was 5.0 min (10:30). Poll counts vs Primary (11-30 374, 11-27 168): Gen 68%, E 69%, On Deck /
  GY 74%, A 77%, F 83%, B / D 86%, C 94% on 11-30 — non-decision minutes only (OPS-POLL). data-stale 0, outages 0, unbooked 0.
- **Never fired: 79 of 204 enabled, broken 0** (load failures 0, every module exists). The half day closed at 13:00, so
  every PM / LATE setup (window from 13:00 / 14:00) had one session, not two; 11-30 was a SPY-down, breadth-open-low day
  (SPYgt 4 signals anywhere, BRopgt 0, BRoplt 59), which gates the SPYgt / SPYltm / BRopgt setups (Testing E GEN-261026-05
  p0 0.23, D / E GEN-261026-03 0.27 — both BRopgt); GY's 13 lifetime-zero GEN are the GYH V1+V3 arrivals of 11-27 (2
  sessions) and Gen's 6 GEN-261125-* are the 11-27 seed. QQQgt setups fired 72 times (0 anywhere for weeks — cleared).
  Watch only: Gen GEN-261021-08 (QQQgt0p6, LUNCH) has 0 signals in 23 sessions (p0 ≈ 0.14), and it stayed silent on the
  first QQQgt day.
- **Unintended blocks: 11 signals, +3.0R gross / +2.5R net.** Missed-triggered 7 (+1.9R net: On Deck orb20_a SMMT / RETO
  11-30 +2.5R; Testing F BEG-ORB 5 −0.6R, the 09:50 first-poll pattern), U9-TGT quote guard 3 (+0.4R, 1 priced), **GY
  RDW 14:55 11-30 — the order submit lost its broker connection (`RemoteDisconnected`) and was journaled as rejected:
  +0.36R gross / +0.25R net what-if; the 15:54 position check found no stray RDW at the broker, so nothing was left behind;
  one-off, no retry added (a blind retry could double an order)**. **On Deck's phantom SOXX** (+12 sh, `unknown_symbol`,
  T1X2) is still held, but no setup signalled SOXX on 11-27 or 11-30 → 0 blocked this period. Crosscheck, buying power,
  bracket, position mismatch, flatten_failed 0.
- **Place in line: 36 lost to a different setup, −6.2R net, no change** (Testing E 25 −9.2R: NS3-failed-vwap-reclaim-short
  and ULT-05-withgap-cont-long blocking each other on opposite sides on 11-27; GY 6 +3.2R — CWT14-orl-p05 lost 3 to
  heat_fade +1.5R, n too small; A 3, C 1, F 1).
- **Most costly intended blocks (no change):** GY ETB 55 +9.2R net (GEN-261027-07 27); On Deck ETB 63 +6.4R
  (L3-rsi5hi 24, CWT09 30); Testing E burst brake 14 +4.3R (ULT-05 11-27); F ETB +3.1R. Primary's ETB 24 (L3-fromopen-FD 22)
  −3.9R and RW3 spread (DGX 54 bps) — both intended, already reported. **Saved money:** −2R latch 484 −51.7R (GY 467 −43.8R),
  Testing cost filter 116 −47.3R, spread filter −38.8R and spread vs stop −22.4R, lot cap 24 −20.1R, burst brake 263 −12.4R
  (Gen POD1022-01 127 on 11-27 −14.4R).
- **No production fix, no decision** (the connection-dropped class is in the audit script only; T1X2 already covers SOXX).

Educational only — not financial advice.

## 2026-11-26 — answer first (sessions 11-24 Tue, 11-25 Wed; 10 accounts; lean, Thanksgiving)

Script `research/ops/blocked1126_audit.py` (= blocked1123_audit.py with the dates set; `life` table built on the scratch
journal copies; two new classes: broker reject "asset not tradable", U9-TGT "stop passed at quote"); output
`blocked1126_results.json`. Same fixed audit cost model as every earlier audit (not LR8). **Rule changes inside the
window:** none effective 11-24 or 11-25 (research/ledger.jsonl; last 11-23 BRAKE-BURST, BRAKE-WATCHDOG, PSHADOW, ST7-MOVE;
next 11-27 GYH V1+V3, GEN seed, ROT-B3). 11-25 was the SPY V-turn squeeze day (shorts −1,483R across the accounts).

- **Coverage: 1,539 of 1,540 decision minutes (99.9%).** Only miss: **Testing A 11-25, the 14:19 bucket** — a 5.8-min gap
  from the 14:15:24 poll at the hand-over (nightly loop's finding, verified; OPS-HANDOVER); that minute held 2 A signals
  on 11-24. Every other account-session 77 / 77, longest gap 2.9-4.7 min, nearly all at 14:15. Poll counts vs Primary
  (11-24 313, 11-25 340): 11-25 A 225 (66%), GY 78%, D 79%, Gen 82%, On Deck / C / E 83-84%, F 89%, B 92%; 11-24 GY 73%,
  E 83%, On Deck / D 88%, rest ≥ 92% — non-decision minutes only (OPS-POLL). data-stale 0, outages 0, unbooked 0.
- **Never fired: 62 of 231 enabled, broken 0** (load failures 0, every module exists). Two breadth-up days explain most:
  BRoplt (breadth-open low) setups produced 43 signals in all ten accounts vs 1,256 for BRopgt, so the low-p0 Testing F
  GEN-261019-10 (0.08) / GEN-261022-10 (0.16) and GY GEN-261019-03 (0.16), all BRoplt0p5, are gated, not broken; QQQ lagged
  SPY (QQQgt 0 signals anywhere, SPYgt 375, QQQltm 240) → Gen GEN-261029-01 / -261021-08, GY / D QQQgt setups rare; the
  large-cap short families ST3 / ST5 / ST6 / NS3 / NS3V1 (A, C, E, On Deck) were silent after 134 / 75 / 27 / 11 signals on
  11-23 while every long ST fired (regime, both NS3 copies agree); GY 21 = guests and SPY / breadth-gated GEN; D 14 =
  2-4-session arrivals, LD4, NM-RWN4 / RWN5 (spy-up / Monday), CWT04-a25 (crash-day). 11-23 watch cleared: ULT-14-snap
  long and short fired 11-24, GEN-261022-10 fired 11-20 / 11-23.
- **Unintended blocks: 28 signals, −2.7R gross / −3.8R net (nothing lost).** Crosscheck 9 (+3.7R; OTLY 10:00 / SHOE 12:35
  11-24 in On Deck, A, C, F; stale quotes NVEC 421 s, AEHL 1,025 s), missed-triggered 7 (−3.6R; F BEG-ORB 5, On Deck
  orb20_a PINS, C orb20_a-WB3), U9-TGT 6 (−0.1R), **position mismatch 4 — On Deck's phantom SOXX +12 sh (broker 12, journal
  0, `unknown_symbol`, since 14:19) blocked L3-rsi5hi 12:50 / 13:25 / 14:00 and L3-lowdist 14:10 on 11-25: −2.2R gross /
  −2.2R net what-if (the block saved money; decision T1X2 already open, no new card)**, GY AKAN "asset not tradable" 1
  (−0.5R; halted after the morning universe build — one-off, broker refused safely), GY no quote 1 (−1.1R). Plus the
  Testing A 14:19 decision minute (not priceable). Nightly 11-25 counts were "crosscheck 1, missed 1, rejects 0"; the
  journals show crosscheck 3 (On Deck NVEC, E ZSL / AEHL), missed 3 (C 1, F BEG-ORB 2) and 1 broker reject (AKAN) that day.
- **Place in line: 131 lost to a different setup, −19.2R net, no change** (GY 81 −11.2R, D 16 −7.9R, A 15 +4.9R, F 9
  −3.4R, E 6, C 3, B 1; P / OD / Gen 0).
- **Most costly intended blocks (no change):** Testing D burst brake 315 skips +209.1R net (11-25: GEN-261027-10 209
  +276.6R — the V-turn long, `1 day`; NM-RWR1 106 −67.4R); GY burst brake 186 +81.0R; On Deck max positions per setup
  109 +30.4R (L3-rsi5hi); GY spread +28.5R; Gen ETB 21 +22.7R (GEN-261020-10). **Saved money:** Primary −20R halt 11-25
  (12:07) 5,383 rows = 517 setup-symbols, first signal each −364.7R gross / −404.1R net (matches the nightly −364.7R);
  burst brake overall 2,664 −1,324.5R net (On Deck 1,210 −817.5R, A 453 −390.9R); spread filter −1,104.9R; ETB −770.9R;
  cost filter −730.7R; −2R latch −518.3R (GY 842 −475.1R).
- **No production fix, no new decision** (T1X2 covers the SOXX mismatch; Testing A's gap is OPS-HANDOVER).

Educational only — not financial advice.

## 2026-11-23 — answer first (sessions 11-20 Fri, 11-23 Mon; 10 accounts; lean)

Script `research/ops/blocked1123_audit.py` (= blocked1119_audit.py with the dates set; journals trimmed to fit the scratch
budget, lifetime counts kept in a `life` table); output `blocked1123_results.json`. Same fixed audit cost model as every
earlier audit (not LR8), so periods stay comparable. **Rule changes inside the window** (research/ledger.jsonl): from
11-20 ultimate_1119 admissions (9 with a parent, Testing A-F), FOOTRACE-EXIT, GY foot race, stop rounding, ROT arena
block 2, RETIRE-R3; 11-23 BRAKE-BURST (≤ 30 new entries per setup in any 10 min, every account), BRAKE-WATCHDOG act,
PSHADOW (Primary no-order shadow of L3-gap-slope-rsi5hi-FD / RW6-ns2-up3-short-FD), ST7-MOVE (Primary → On Deck),
Remedy-Q Testing copies, Friday-review 11-20 moves, beginner_1120 BEG-ORB / BEG-GNG.

- **Coverage: 1,538 of 1,540 decision minutes (99.9%).** Only miss: Graveyard 11-23 14:05 and 14:20 buckets (the poll
  after each landed a minute late; longest gap 5.8 min at 14:00; those minutes held 3 / 1 GY signals on other days).
  GY polls only 180 / 186 of 384 a day (47-48%, 61-63 gaps > 3 min, 8 of 5.0-5.8 min on 11-23) and Testing B 248 / 253
  (65%) — GY's slow poll is the nightly loop's known item (OPS-POLL). Every other account-session 77 / 77, longest gap
  2.9-4.7 min at the 14:15 hand-over; data-stale 0, unbooked 0.
- **Never fired: 61 of 235 enabled, broken 0** (load failures 0, every module exists). GY 26 = guests and SPY- / QQQ-up
  (spy_fo / qqq_fo "gt") and breadth-up gated GEN setups, most 0 lifetime in GY; Gen 7 SPYgt / QQQgt / breadth-up (last
  fired 11-12 to 11-18); D 12 mostly 2-session arrivals (ULT-HV2, NM-RWN4, GEN SPYgt / BRopgt); B LD3, GEN-261029-03;
  C NM-PM-gapdn, CWT05-m075-v3 (crash-day); A GEN-261026-01 (BRopgt short, 0 in 6 sessions, inactive-check P 1.9%
  watch), GEN-261029-04, CWT14 R2A short (spy_prng regime). Watch: **ULT-14-snap long and short (Testing F)** — both
  sides 0 in their first 2 sessions while the backtest traded 69% of sessions (p0 ≈ 0.1); the SPY 60-min / since-09:50
  rows come from the per-bucket spy_fo context (present in live), so not called broken; re-check next audit.
- **Unintended blocks: 15 signals, −1.5R gross / −2.3R net (nothing lost).** Crosscheck 7 (−3.7R; Testing B
  GEN-261020-03 ×3 11-20 −4.1R, GY 4 +0.5R), U9-TGT quote guard 4 (+1.3R; GY MF4-FD 2, CWT13, C ULT-22), bracket leg
  past base 3 (C RW6, D / F GEN, 11-20, not priced), missed-triggered 1 (F BEG-ORB 11-23, +0.1R). No buying-power
  reject, no crash, outage, mismatch or failed flatten.
- **PSHADOW (new 11-23): 0 shadow trades is genuine, not a shadow-path bug.** The 28 shadow signals (L3-gap-slope-
  rsi5hi-FD 27 on 20 names, RW6-ns2-up3-short-FD 1 on AVS at 14:45) were all on inverse / levered ETFs (MSTZ, AAOZ,
  BMNZ, SMCZ, LITZ, CONI, GDXD, SPCQ, AVS …); none of those 21 symbols was shorted by any of the ten accounts that day
  (167 short signals on them, all skipped ETB). The shadow gate calls the same `broker.can_short` (bulk borrow list) as
  live, and the same run-3 shadow entered 36 shorts on ordinary names (SU, VTR, KMB, UNH …) in Primary on 11-23, so
  the ETB list does reach the shadow path. Side note (no trade or R effect): BASE1 shadow copies re-journal ETB skips
  every poll (BASE1:L3-fromopen-FD 490 rows on 47 names vs 47 for the live-deduped copy) — journal noise only.
- **Place in line: 81 lost to a different setup, −4.9R net, no change** (E 27 −4.4R: ULT-05 long 20 to NS3 short,
  opposite side; GY 26 +2.9R: MF5 6 = twin; B 12 −4.8R; A 8 +4.2R; D 5, F 2, C 1; P / OD / Gen 0).
- **Most costly intended blocks (no change):** GY setup −2R latch 11-20 RW3S-gapdn-flowsell-short-FD 248 skips +202.2R
  net what-if (refires on the same names after the latch; the whole GY latch +142.4R net); Testing B max positions per
  setup +36.4R (GEN-261022-05, 41, 11-20); Primary spread +26.7R (45, L3-fromopen 29 on 11-20); Testing E spread
  +25.7R (ULT-05 long 153). **Saved money:** not shortable/ETB −238.6R net over 779 (On Deck −83.3R CWT09, A −59.0R,
  F −46.3R, **Primary 49 on 11-23 −25.2R gross / −29.6R net**, L3-fromopen-FD 47 inverse / levered ETFs; ETB symbol-days
  166, 0 shorted by another account the same day); GY account halt 11-20 421 −144.1R; **burst brake (new 11-23) 293,
  −46.4R gross / −56.6R net** (GY 78 −54.9R GEN-261021-06, E 147 −8.8R ULT-05 long, D 65 +7.7R GEN-261029-06, A 3
  −0.7R); cost filter −79.0R; Gen spread −55.2R, GY spread −53.9R.
- **No fix, no decision.**

Educational only — not financial advice.

## 2026-11-19 — answer first (sessions 11-17 Tue, 11-18 Wed, 11-19 Thu; 10 accounts)

Script `research/ops/blocked1119_audit.py` (= blocked1112_audit.py with the dates set; adds the account halt as intended,
the U9-TGT quote guard as unintended timing like the bracket rejects); output `blocked1119_results.json`. Journals and poll
logs read from the data branches at the 16:00 EOD push. What-if R = run 2 with the audit's fixed cost model ($0.01/sh +
1 bp per side, +$0.02/sh on stops), same as every earlier audit, so periods stay comparable (not the LR8 live model).
**Rule changes inside the window** (research/ledger.jsonl): 11-17 TSZ1 (Testing A-F half-size lots, 2x slots, per-setup
cap 100), 15 Workbench copies, SPYEXIT on RW3-WB4 / RW5-WB4, shadow run 3, KILL-FLAT (GY / Gen adopted lots closed at the
open), promotion hold; 11-18 GY-BENCH (18 benched, 20 guests to 11-24), SRCV1, live quote recording; 11-19 C3 Epoch 1
(NS5 Primary → On Deck), EXIT100 (20 arena setups to the Graveyard), ROT / ROT2 family caps, GY-ARCHIVE-20, U9-TGT,
U9-ETB (bulk borrow list, refreshed every 60 min: 14,437 symbols loaded in Primary), DQ-P3 / P4. From 11-20: stop
rounding, FOOTRACE-EXIT, GY foot race, 9 ultimate_1119 setups — not in this window.

- **Coverage: 2,310 of 2,310 decision minutes polled (100%), all 30 account-sessions 77 / 77.** Longest gap 2.3-4.8 min,
  in nearly every account-session at the 14:15 hand-over (the 11-19 14:15 hand-over: Primary 2.8, On Deck 4.1, B 4.6,
  F 4.8 min); none > 5 min, no decision minute lost (11-16: 8 of 10 missed 14:25). data-stale polls 0, `data_outages`
  [], `flatten_failed` [], `position_mismatch` none, 0 positions at the close, 0 unbooked orders in all 10. Polls of 384
  below 90% are non-decision minutes only (the GX1 clock gate decides on 5-minute bars): OD 72-83%, A 80-84%, GY
  67-74%, Gen 83-85%, B 66-79%, C 77-86%, D 76-85%, E 74-90%, F 68-72%, Primary 92 / 100 / 86%.
- **Never fired: 76 of 266 enabled, broken 0.** Load failures 0 in all 10 freeze files, every module exists. P 0, OD 0.
  The index-up gates explain most: **no SPYgt / QQQgt setup fired in any account since 11-12** (5 weak-index sessions;
  SPYltm / QQQltm / BRoplt / BRvwlt setups fired 60-330 times a day), BRopgt (breadth-open up) fired only on 11-18 (34).
  Graveyard 22: the GY-BENCH guests (from 11-18, 4 never-traded Generator setups + lowest-exposure arena setups, 1-2
  sessions) — all SPY- / QQQ-up or breadth gated — plus CWT04-a25 and NM-RWR1. Gen 11: SPYgt / QQQgt / breadth-gated
  (GEN-261021-02 575 lifetime signals, GEN-261029-01 387, GEN-261028-02 393 — all last fired 11-12, the last up day).
  B-F 38: IDX2 / IDX3 / IDX5 (no SPY dip by 09:45 / 09:55), LD1 / LD4 (breadth-up), CWT04 a15 / a25 / lh (crash-day
  backside), LIQ-pdl, NM-RWR1 / RWR3 / RWR4 / RWN4 / RWN5 (SPY / QQQ-up gated), WB copies whose parents are also quiet
  (GEN-261023-09-WB4, NM-RWN5-WB3), GEN SPYgt / BRopgt setups. Lowest chance of a quiet streak: GEN-261022-10 (Testing F,
  breadth-open < 0.5, p0 0.06, last fired 11-16) — the only one its gate does not explain; 1 of 76 at 6% is within
  chance, watch it next audit.
- **Unintended blocks: 26 signals, +0.09R gross / −0.98R net (nothing lost).** Bracket leg past base price 14 (−6.8R
  net; 8 in one fast tape at 11-17 12:05 — On Deck MF2-FD 4 + RW1 1, Testing A MF2-WB3 2, F RW7 1, SPXL / STM / GLW /
  EWT stop legs), crosscheck 6 (+2.6R; 11-17 12:05 TTMI ×2, TECL, UVIX; 11-19 11:50 MSTZ / SQQQ), **U9-TGT quote guard 5
  (+1.8R; new 11-19: and 0 bracket rejects on 11-19, so the guard took over the bracket-reject case as designed)**,
  missed-triggered 1 (On Deck orb20_a NKE 11-17 09:52, +1.4R). No buying-power reject (HK-GEN-BP stays at 0), no
  crash, no outage, no failed flatten.
- **Bug found and fixed (housekeeping): the U9-ETB "one ETB skip row per setup / symbol / day" set lived only in memory,
  so the 14:15 hand-over job journaled every ETB skip again** — Primary 33 duplicate rows (all L3-fromopen inverse ETFs,
  first 10:30-13:15, again 14:17-14:52), On Deck 5 (L3-rsi5hi). No trade lost (the skip is right), but the duplicates
  are priced again in the what-if run: Primary's 11-19 ETB what-if reads −58.7R net on 74 rows vs **−38.2R on the 41
  real ones** (the root-cause note's "ETB saved about +33R" uses the real 40). Fix: `PaperRunner._restore_latches` rebuilds
  the set from today's journaled ETB skips (tests/test_restart_restore.py::test_etb_once_per_day_survives_restart).
- **Place in line: 103 lost to a different setup, +10.1R net, no change.** Graveyard 59 +13.4R, of which
  heat_fade_short-FD 14 +13.2R to its twin heat_fade_short (twin held) — the twin took the same 14 names in the same
  minute (+10.0R live), so no trade was lost; RW3S 13 +7.0R (to coil / GEN longs, opposite side). Others: Testing A 12
  −3.0R, F 9 −2.9R (RW7-FD 6 to CWT14-WB3), Gen 5 −1.6R, B 8 +1.6R, C 5 +1.3R, D / E 2 each, On Deck 1, Primary 0.
  Without the twin case the queue lost −3.1R over 89 signals: not better than average, so no setup_order change.
- **Most costly intended blocks (no change):** Graveyard twin held +14.6R (same trades taken by the twin, above);
  Testing B ETB +7.9R (32, L3-rsi5hi-WB4 19); Testing E spread +5.2R (71); Testing D ETB +3.3R; Graveyard account halt
  11-17 (120R backstop, kept at 120R by the owner on 11-11): 1,532 skips from 10:50, +23.1R gross but −40.0R net.
  Saved money: Graveyard −2R latch −362.6R (1,243), Testing A cost filter −76.0R, GY spread vs stop −65.2R, On Deck ETB
  −56.6R (L3-rsi5hi / lowdist inverse ETFs), Testing F ETB −44.8R, Primary ETB −38.2R real rows (11-19, L3-fromopen
  inverse ETFs = research/rootcause_1119, not double counted), Primary −2R latch −2.5R net (57; 11-19 L3 SPXS 14 /
  SQQQ 15 re-signals = the root-cause note's 29, not double counted). ETB cross-check on the new bulk list: 191
  ETB-skipped symbol-days, **0 shorted by another account the same day** (11-17 0 / 58, 11-18 0 / 61, 11-19 0 / 72).
- **No decision.** One housekeeping fix (above). OPS-HANDOVER: 0 decision minutes lost at the 14:15 hand-over in all 30
  account-sessions this window.

Educational only — not financial advice.

## 2026-11-12 — answer first (sessions 11-10 Tue, 11-11 Wed, 11-12 Thu; 7 accounts, 10 from 11-12)

Script `research/ops/blocked1112_audit.py` (= blocked1109_audit.py with the dates and the 10 accounts set; adds the LR5
"position mismatch" skip as unintended); output `blocked1112_results.json`. Reused, not redone: `research/bdi/nightly1110`,
`nightly1111`, `nightly1112`. No replay was run. Account names follow the owner rename of 11-11/12 (On Deck = old
Testing 1, Testing A = old Testing 2, Testing B = Explore 1, Testing C = Live Lab); Testing D / E / F ran their first
session on 11-12. **Rule changes inside the window** (research/ledger.jsonl): from 11-11 TEAM-6 in Primary (frozen to
11-13) and the EXPO1109 revert; from 11-12 LR3 / LR8 (Primary −20R halt and −2R latch count R after costs; pnl_adj uses
the live cost model), LR1 / LR4 / LR5 / LR7, Testing D / E / F wired and filled, account halt 120R → 300R in On Deck /
Testing A-F / Gen, Gen and Graveyard buying_power_multiple 3.8 → 1.8 / 1.6 with slots 300 and per-setup caps 150 / 75,
generic per-setup cap 10 → 30 in Testing B-F, Testing A back to the full universe, ODX-1 split-tape gate off in On Deck,
GEN-GRAD (5 Gen setups to D / E / F). The what-if R below uses the audit's fixed cost model on all three days (not the new
LR8 model), so the days stay comparable; run 2 what-if trades carry no $ (pnl 0), so values are in R only.

- **Coverage: 1,813 of 1,848 decision minutes polled (98.1%).** **Testing B 11-11: 51 of 77 (66.2%)** — the hosted
  runner lost communication (GitHub annotation, resource starvation, not code); last poll 12:18:13, resumed by the 14:29
  hand-over job at 14:30:49 (132.6 min, 26 decision minutes, ≈ 110,000 symbol-minutes, ≈ 2.5 signals at Testing B's
  rate); already logged as OPS-EX1-RUNNER. Hand-over misses: Primary 11-11 14:30 bucket (1.9-min gap), Graveyard 11-11
  14:30 and 11-12 14:35 (4.2-min gap), Gen 14:40 / 14:50 / 15:00 buckets on 11-11 and 11-12 (decision poll 5-6 min, max
  gap 5.9 / 6.3 min; those minutes held 2 / 0 / 0 Gen signals on other days) — 5 of 24 account-sessions (OPS-HANDOVER /
  OPS-POLL, both queued). Every other account-session 77 / 77, longest gap ≤ 4.2 min. data-stale polls 0, `data_outages`
  [], `flatten_failed` [], LR5 `position_mismatch` [] in all 10 on 11-12. Polls < 90% of 384 (non-decision minutes only):
  On Deck 321 / 329, Testing A 321 (11-12), GY 317 / 318 / 262, Gen 267 / 207 / 205, Testing B 188 (11-11), Testing C
  284 / 271, Primary 338 (11-10, 88%).
- **Never fired: 66 of 254 enabled, broken 0.** Load failures 0 in all 10 freeze files, every module exists. Gen 31 of 93,
  all context-gated: the SPY- / QQQ-down-margin ("ltm") setups and breadth < 0.3-0.5 windows — no "ltm" context setup
  fired in Gen on any of the 3 days while QQQgt / SPYgt / QQQup did (hundreds of signals), so the gate, not the code, held
  them; nearly all last fired 11-05 / 11-09. On Deck: GEN-261026-02 (late breadth_open, 1 day, p0 0.87). Testing A:
  CWT13-vwapstretch-z075-short (46 lifetime, last 11-06, crash-day pullback), GEN-261022-07 / -261026-03 (1 day, p0
  0.53 / 0.52), NS1-rsidip-rsi5pop-long (first day). Testing B / C / D / E / F 30: IDX (no index dip), LD (breadth-up /
  index-turn), NM-RWN4 / RWN5 (spy_fo), CWT04 / CWT05-m075-v5 / LIQ-pdl / NM-PM-gapdn (crash-day / rare), GEN-261026-03
  and GEN-261027-01 (graduates, 1 day, p0 0.52 / 0.38) — same rare-by-design list as 11-09.
- **Unintended blocks: 783 signals, −113.3R gross / −161.7R net (would have lost).** Buying power **762** (Gen 394
  −163.5R net — GEN-261029-03 165, GEN-261029-01 68, GEN-261026-10 37; GY 368 −2.0R — CWT12 coil k4 76, CWT14 orl p05 70
  / lowvol 58), all on 11-10 / 11-11 and **0 on 11-12**, the first session after the Gen / GY sizing change (REPV-1 /
  REPV-11) — HK-GEN-BP looks addressed; one more session to confirm. Bracket leg past base price 9 (+1.6R; GY 6, the same
  CWT05 flush signal in Testing C / D / F). Crosscheck 10 (+2.1R). "missed: triggered" 2 (On Deck orb20_a 11-11, +0.2R).
  LR5 "position mismatch" skips 0; account-halt / HALT-flag skips 0; no broker crash, failed flatten or unbooked order.
- **Place in line: 307 lost to a different setup, +11.5R net, no change.** Primary 9 (−0.2R; MF4 base to its -FD twin),
  On Deck 8 (−5.7R), Testing A 32 (−2.9R, opposite side: CWT14 pdl R2A short to its p10 long 21), **Graveyard 241
  +16.8R** — NS2-sma50break-overbought-short 69 +40.7R to its -FD twin / RW6 (twin by design), heat_fade_short-FD 46
  −22.9R, CWT14 orl p05 33 +6.8R; Gen 17 +3.5R. By reason (all, incl. own-setup stacking): lot cap 70 +3.2R, opposite
  side 137 −13.9R, GY max concurrent positions 296 −63.4R (11-12, new 300-slot sizing), max positions per setup GY 477
  +34.9R / Gen 147 −133.1R / Testing F 84 +6.4R. **Primary L3-gap-slope-fromopen-FD hit its 30-trade cap on 11-12: 648
  skips, +362.5R net what-if — intended** (the cap is the design; the day was its +31R driver, nightly1112).
- **Most costly intended blocks (no change):** Primary per-setup cap +362.5R (above); Primary not shortable/ETB +139.3R
  (864, L3-fromopen-FD, 557 on 11-12); GY spread filter +120.8R (761); On Deck spread +41.6R, Primary spread +38.9R; GY
  max per setup +34.9R; GY twin held +19.7R. Saved money: Gen max per setup −133.1R, On Deck ETB −123.7R (L3-rsi5hi-FD),
  GY −2R latch −91.4R (1,075), On Deck split-tape gate −81.8R (11-10 / 11-11; gate off from 11-12, ODX-1), GY max
  concurrent −63.4R, Gen ETB −51.6R, Testing cost filter −42.3R (On Deck −22.3R, Testing A −20.0R), Primary −2R latch
  −21.4R, Testing E ETB −18.3R / spread −12.2R (day 1).
- **No fix, no decision.** Every item has an owner (OPS-EX1-RUNNER, OPS-HANDOVER, OPS-POLL, HK-GEN-BP — watch 11-13 for
  BP rejects staying at 0).

Educational only — not financial advice.

## 2026-11-09 — answer first (sessions 11-06 Fri, 11-09 Mon; 7 accounts)

Script `research/ops/blocked1109_audit.py` (= blocked1105_audit.py with the dates set; empty place-in-line frames
guarded); output `blocked1109_results.json`. Reused, not redone: `research/bdi/nightly1106`, `nightly1109` (closes,
rejects, latches, hand-overs). No replay was run. **Both sessions were bot-dispatched** (GitHub's scheduler missed):
11-06 changed over at 14:38 to a scheduled run; 11-09 started 08:50, polled from 09:30:01 and self-handed-over at
14:39. Primary hit the −20R account halt ~10:55 on 11-06; the −2R latches fired on both days. **Rule changes inside the
window** (research/ledger.jsonl): from 11-09 EXPO1109 (5 GEN setups temporarily Gen → Testing 1 / 2, revert after the
11-10 close); ops fixes in effect from 11-06: #151 self-hand-over, #152 halt restore, #154 Gen booking. Both were up
days (SPY ≈ +1.0% / +1.4%), so the never-fired list leans on one regime (the mirror of 11-05).

- **Coverage: 1,073 of 1,078 decision minutes polled (99.5%).** The 5 misses are all at the hand-over: **11-06 14:35
  bucket (minute 14:39) in Testing 2 / Graveyard / Gen / Live Lab** at the 14:38 change-over (gaps 1.9-4.5 min), and
  **11-09 14:30 bucket (minute 14:34) in Primary** at the self-hand-over (14:34:13 → 14:36:01, 1.8 min; GX1 does not
  catch up an older bucket). Size ≈ 3,500 symbol-minutes each, ~48 signals at those accounts' signal rate (GY 24, Gen 16,
  P / T2 ~4), not priceable. Running tally of the hand-over miss since 11-02 (outage day excluded): **12 of 29
  account-sessions** (OPS-HANDOVER alignment idea still queued; Gen's 3.5-4.2-min decision poll makes a fixed slot end
  hard). **Late 08:50 start on 11-09: 0 coverage lost** — the run was polling at 09:30:01 in all 7, same as a normal
  start; its only cost is the earlier slot end (14:30) that put the hand-over next to the 14:30 decision. Longest gap
  per account ≤ 5.3 min (Gen 10:30 on 11-06, 4 gaps > 5 min that day, none on a lost decision); data-stale polls 0,
  `data_outages` [], `flatten_failed` [], phase `closed` in all 7. **Polls < 90% of 384:** GY 268 / 257 (70 / 67%), Gen
  203 / 243 (53 / 63%), Explore 1 300 (78%, 11-09), Live Lab 314 / 315 (82%) — non-decision minutes only. Decision poll
  → next poll (median): P 1.3-1.4, T1 1.7-1.8, T2 1.4-1.6, **GY 3.0-3.2 (was 1.9-2.7)**, **Gen 4.2 / 3.5** (11-05 4.3),
  E1 1.8-2.7, LL 2.5-2.6 min (watch, OPS-POLL: a decision is lost past ~6 min).
- **Never fired: 71 of 211 enabled, broken 0.** Load failures 0 in all 7 freeze files, every module exists. Gen 44 of
  93: all context-gated (breadth / breadth_open < 0.5, SPY- / QQQ-down, late windows) and nearly all fired through 11-05
  (bursty on down days: e.g. GEN-261019-04 0 / 20 / 0 / 41 / 53 on 10-29 .. 11-05); context setups did fire on both days
  at the 11-05 rate (Gen breadth 11 / 15 of 28, spy_fo 15 / 14 of 31), so nothing is stuck. T1: moved GEN-261019-03 /
  -261026-02 (1 day, screen odds of 0 0.40 / 0.87). T2: NM-MF3-qqqdn (QQQ-down gate) and NM-HL-T75-pm-long (57 lifetime,
  weak-day fires). Explore 1 / Live Lab 23: IDX (no dip), LD (breadth-up / index-turn), NM-RWN4 / RWR1, RW6G1, CWT04 /
  CWT05 / CWT13-z075 / LIQ-pdl (crash-day pullback setups; CWT04's last signals were ETB skips) — same as the 11-09
  low-rep review.
- **Unintended blocks: 1,053 signals, −51.1R gross / −122.3R net (would have lost).** Buying power **1,025** (Gen 785,
  −131.7R net — GEN-261026-10 172, GEN-261029-01 69; GY 240, +3.9R, 10:20-10:50 on 11-09) = HK-GEN-BP, queued; the
  rejects acted as a capacity cap that saved money. Bracket leg past base price 16 (+6.7R; GY 15 on 11-06, CWT14 legs on
  inverse / index ETFs). Crosscheck 8 (−0.1R; Gen OMH 7-11% on 11-09). "missed: triggered" 4 (T1 orb20_a NVDA / NVDL /
  NVDX / ST at 09:50-09:51 on 11-09, −1.1R). No broker crash, exception, failed flatten or unbooked order.
- **Place in line: 387 lost to a different setup, −22.1R net.** Primary 33 (MF4 non-FD 31 to its -FD twin, −27.7R),
  T1 7 (+1.2R), T2 12 (−0.3R), **Graveyard 216 +14.8R (+0.07 vs live −0.10)** — twin heat_fade_short-FD 63 +6.5R, CWT12
  coil k4 / k6 22 +11.7R; days split (11-06 twin held +16.6R, 11-09 −17.1R); Gen 121 −11.3R (−0.09 vs −0.17), Explore 1
  1 (+0.2R). **No setup_order or cap change suggested** (GY lead is a twin by design plus one big coil day).
- **Most costly intended blocks (no change):** max positions per setup +84.1R (495; Gen +59.6R GEN-261021-02 158 on 11-06,
  GY +46.6R CWT12 coil k4 167; Explore 1 −22.2R); Primary not shortable/ETB +34.2R (442; L3-fromopen-FD 349 on L3 ETFs);
  spread filter +16.4R overall (GY +23.8R, Primary −19.0R); opposite side held GY +12.2R; Primary account halt 11-06
  +3.9R (92). Saved money: split-tape short gate T1 −83.4R (121, 113 on 11-09), setup −2R stop −82.0R (722; GY −78.1R,
  Primary −3.9R), ETB −78.3R overall (GY −66.6R), twin held −27.0R (Primary MF4 −27.7R), Testing cost filter −22.9R,
  spread vs stop −16.3R, lot cap −6.1R.
- **No fix, no decision.** Every item already has an owner (HK-GEN-BP, OPS-HANDOVER, OPS-POLL).

Educational only — not financial advice.

## 2026-11-05 — answer first (sessions 11-03 Tue, 11-04 Wed, 11-05 Thu; 7 accounts from 11-05)

Script `research/ops/blocked1105_audit.py` (= blocked1102_audit.py with the dates set and Explore 1 / Live Lab added);
output `blocked1105_results.json`. Reused, not redone: `research/bdi/nightly1103`, `nightly1104`, `nightly1105` (polls,
handovers, closes, rejects, the 14:50 restart). SIP 1-min SPY / QQQ for 11-03..11-05 09:30-10:06 fetched read-only to
check the IDX triggers. No replay was run. **Rule changes inside the window** (research/ledger.jsonl): from 11-03 MF3-FD /
MF5-FD to the Graveyard, SO-1A (R2A legs outside T2's scale-out cap), RW3S added to Testing 2; from 11-04 DM-N3
(NS5-FD / ST4-FD / RW6G1-FD to the Graveyard) and **UNI1 (Testing 2 top-500 pool)**; from 11-05 **ROLL1 (42 setups to
Explore 1 / Live Lab)**. Ops fixes merged after the 11-05 close (in effect from 11-06): PR #151 self-handover, #152
HK-HALT-RESTART, #154 HK-GEN-BOOK (branch `claude/gen-reconcile-1105`, the Gen booking gap; not duplicated here). 11-05
was a crash day (SPY −4.1%, QQQ −5.2%), so the never-fired list and the block values lean on one regime.

- **Coverage: 1,286 of 1,309 decision minutes polled (98.2%).** The 23 misses: **14:40 + 14:45 in all 7 accounts on 11-05
  (14)** — the GitHub scheduler outage left no standby behind the 08:5x run (limit 14:35-14:40), replacement polled from
  14:49:59-14:50:07, gap 12.7-14.8 min (PR #151 now dispatches a successor); **14:30 at the regular hand-over (6)**: 11-03
  P / T1 / T2 / GY (gaps 3.8-4.8 min straddling 14:30), 11-04 P (14:29:10 → 14:31:03) / GY — with 11-02's GY one, **7
  account-minutes in 3 sessions, all at 14:30** (the slot ends ~14:28-14:30 and GX1 does not catch up an older bucket);
  **10:05 Primary / Testing 2 (2)** — two 130-s data fetches at 10:01-10:06 on 11-05 (crash open; all accounts saw them,
  the others still polled a 10:05 minute); **10:10 Gen (1)** — a 3.8-min poll. Size ≈ 23 × ~3,000-3,400 symbol-minutes,
  not priceable (≈ 5 signals at 14:30 in Primary on other days). Data-stale polls 2 (GY / Live Lab 10:08, non-decision);
  `data_outages` [], `flatten_failed` [], phase `closed` in all 7 at the 11-05 close. **Polls < 90% of 384:** 11-03 T2
  85.2 / GY 78.4 / Gen 81.5%; 11-04 GY 85.4 / Gen 73.2%; 11-05 GY 80.7 / **Gen 47.4%** / Explore 1 76.8 / Live Lab
  80.7% (P / T1 / T2 95-96%, the outage only). **Watch: Gen's decision poll is getting slower** — median time from a
  decision poll to the next poll 2.4 → 2.8 → **4.3 min** (p90 5.1; 9 gaps > 5 min on 11-05); a decision is lost once a
  poll runs past ~6 min (OPS-POLL).
- **Never fired: 63 of 252 enabled (setup-account pairs), broken 0.** Load failures 0 in all 7 freeze files, every module
  exists. **ROLL1's 42 on day 1: 19 fired, 23 not** — all index-direction or breadth gated, a crash day cannot open them:
  SPY-up / QQQ-up shorts (NM-RWN3 / RWN4 / RWN5 / RWR1 / RWR3 / RWR4), breadth-up longs (LD1 / LD4 / LD5), index dip +
  breadth turn (LD2 / LD6 / LD8, LD3 / LD7); **IDX1 / IDX2 / IDX3 / IDX5: the dip was met (QQQ −1.78% by 09:45, −2.27% by
  09:55; SPY −1.12% by 09:45) but no bar 09:50-10:05 closed 20% off the low (`find_trigger` on SIP bars: None for all
  four)** — rare by design, not broken; plus MF2-open-rsimidhi-flowsell (non-FD twin), RW6G1, NM-AMS-N1,
  NM-PM-gapdn-above-pdh (0-2 lifetime in T1 / T2). Testing 1 6 (IDX ×5 on 11-03/04: no dip, QQQ low −0.18 / −0.08%;
  LIQ-pdl-sweep 1 in 17), Testing 2 14 (LD ×8, NM-RWN5 / RWR4, NM-AMS-N1, CWT04 a25 ×2 dormant; NS5-FD 1 session before
  DM-N3), Gen 20 (breadth / breadth_open / qqq_fo gated or 14:00-15:00 windows; 3-session screen odds of 0 ≥ 0.13 for
  all), Primary / Graveyard 0.
- **Unintended blocks: 133 signals, +34.5R gross / +25.0R net** (+12.1R net without the 20 halt-restart rejects).
  Crosscheck 13 (+18.3R; **Gen 10 on 11-05 +19.9R**, the MU / MULL / MUU / RAM / WDCX bounce at 11:10, quote 2-5% above
  the bar — working as designed, and the what-if enters at the stale ref price, so it overstates); buying power 83
  (+15.9R: **GY 59 on 11-03** 10:50-11:20 +2.8R (GY-BP); Gen 24 on 11-05 +13.1R, **20 of them at 14:50 after the halt was
  not restored** (+12.9R; they would have been halted; fixed #152)); bracket leg past base price 36 (−8.1R; Gen 28
  −16.9R, GY 7 +8.4R, Live Lab 1); "missed: triggered" 1 (T1 orb20_a 11-03, −1.1R). **Unintended non-blocks:** the 14:50
  restart poll entered signals on the gap's bars (P 1, T1 5, T2 3, GY 15 (+11 at 14:55), Gen 32, Explore 1 4, Live Lab 1;
  backlog `nightly-1105-restart-catchup-entries`); Gen 69 lots unbooked on 11-05 (fixed #154, `claude/gen-reconcile-1105`).
  No broker crash, exception or failed flatten.
- **Place in line: 261 signals lost to a different setup, +0.3R net.** Primary 15 (−0.04 vs live −0.04; MF4 non-FD to
  its -FD twin), T1 4 (+1.2R), T2 27 (−0.12 vs −0.25; R2A short leg 12 +2.0R to its long leg, by design), Graveyard 157
  (−0.06 vs −0.18; CWT14 orl p05 24 −20.7R), **Gen 57, +11.1R (+0.19 vs live −0.51)** — but 4 trades on 11-04 carry 70%
  of it (+7.8R; without that day +3.3R over 53, +0.06) and n ≤ 6 per setup ("1 day"). **No setup_order or cap change
  suggested.**
- **Most costly intended blocks (no change):** split-tape short gate T1 +14.9R (151, all 11-04; RW7-FD 50); "size < 1
  share after liquidity cap" +13.8R (21; T2 15 +14.8R); Graveyard not shortable/ETB +32.1R (371; CWT09 g5 shorts on the
  crash) though ETB overall saved −62.0R (1,227); opposite side held +11.5R (150; Gen +11.1R); Primary −2R stop +5.4R
  (100, 80 on 11-05). Saved money: setup −2R stop −368.3R (2,305; Graveyard −373.7R), max positions per setup −145.2R
  (375; Gen −96.8R), spread vs stop −133.6R, spread filter −99.9R, **Testing cost filter −81.1R** (212; T1 −56.3R), Gen
  account halt −78.9R (1,061 skips on 11-04 / 11-05), lot cap −21.3R. UNI1 removes names before any signal, so it has
  no skip rows to price (nightly1105 tracks it as an owner flag).
- **No fix, no decision.** Every problem found already has an owner or a merged fix (#151 / #152 / #154, backlog
  restart catch-up, GY-BP). **Queued (housekeeping, OPS-HANDOVER):** the regular hand-over now loses the 14:30 decision
  minute in ~45% of account-sessions (7 of 15, 11-02..11-04); fix idea: end the slot ~20 s after a 5-minute decision poll
  (`job_deadline` aligned to a bucket boundary) so the 2-5-min gap falls between decisions — no decision rule changes;
  check against Gen's slow decision polls first.

### 1. Coverage per account and session (decision minutes of 77; longest gap; polls of 384)

| account | 11-03 | 11-04 | 11-05 | polls 11-03 / 04 / 05 |
|---|---|---|---|---|
| Primary | **76** (14:30) · 3.9 min (14:27:16 → 14:31:08) | **76** (14:30) · 1.9 (14:29:10) | **74** (10:05, 14:40, 14:45) · **14.8** (14:35:14 → 14:49:59) | 382 / 384 / 367 |
| Testing 1 | **76** (14:30) · 4.8 (14:29:12 → 14:34:02) | 77 · 2.5 | **75** (14:40, 14:45) · **14.8** | 381 / 384 / 364 |
| Testing 2 | **76** (14:30) · 3.8 | 77 · 2.6 | **74** (10:05, 14:40, 14:45) · **12.7** (14:37:16 → 14:49:59) | **327** / 354 / 368 |
| Graveyard | **76** (14:30) · 3.9 | **76** (14:30) · 2.4 | **75** · **14.8** | **301 / 328 / 310** |
| Generated | 77 · 3.2 (14:55; handover 14:35 3.2) | 77 · 3.9 (handover) | **74** (10:10, 14:40, 14:45) · **14.8**; 9 gaps > 5 min | **313 / 281 / 182** |
| Explore 1 | — | — | **75** · **14.8** | **295** |
| Live Lab | — | — | **75** · **14.8** | **310** |

First poll 09:30:00-02 everywhere. Decision-poll → next poll (median, min): Primary 1.2 / 1.4 / 1.5, T1 1.6, T2 2.3 / 1.8
/ 1.6, GY 2.7 / 2.1 / 1.9, **Gen 2.4 / 2.8 / 4.3**, Explore 1 2.6, Live Lab 2.5. Fetch median 5-10 s; 11-05 max 131-134 s
(10:01-10:06, every account).

### 2. Never fired (enabled, 0 journaled signals in the sessions they were enabled)

| account | enabled | never | which / why | broken |
|---|---|---|---|---|
| Primary | 10 | 0 | — | 0 |
| Testing 1 | 28 | 6 | IDX1 hold / trail, IDX2, IDX3, IDX5 (11-03 / 11-04, no dip: QQQ low −0.18 / −0.08%, SPY −0.04 / −0.05% by 09:55; moved to Explore 1 / Live Lab 11-05); LIQ-pdl-sweep (1 in 17) | 0 |
| Testing 2 | 46 | 14 | LD1-LD8 (breadth / index-turn gated; 0-4 in 11); NM-RWN5 / RWR4 (spy_fo / qqq_fo up; 19 / 6 before, last 11-02 / 10-26), NM-AMS-N1 (2); CWT04 lh-a25 / vwaptest-a25 (0 in 18, dormant); NS5-sma50-flush-FD (1 session, then DM-N3) | 0 |
| Graveyard | 33 | 0 | — | 0 |
| Generated | 93 | 20 | breadth / breadth_open / qqq_fo gated, 14:00-15:00 and 13:00-15:00 windows, $150M min ADV; 3-session screen odds of 0 ≥ 0.13 (lowest GEN-261020-06 0.13, -261029-09 0.15, -261023-03 0.25); GEN-POD1022-01 / -02 observation (0.85 / 0.73) | 0 |
| Explore 1 (day 1) | 21 | 13 | IDX1 hold, IDX2, IDX5 (dip met, no 20% bounce by 10:05); LD1 / LD3 / LD4 / LD8; NM-RWN3 / RWN5 / RWR4 (index-up shorts); MF2 non-FD, RW6G1, NM-AMS-N1 | 0 |
| Live Lab (day 1) | 21 | 10 | IDX1 trail, IDX3 (same); LD2 / LD5 / LD6 / LD7; NM-RWN4 / RWR1 / RWR3 (index-up shorts); NM-PM-gapdn-above-pdh | 0 |

### 3. System errors and unintended blocks

| what | account / when | count | what-if gross / net R | note |
|---|---|---|---|---|
| Crosscheck (bar vs quote > 2%) | Gen 11-05 10 (+19.9R; MU / MULL / MUU / RAM / WDCX ×7 at the 11:10 poll), 11-04 1; P 11-03 1; T2 11-05 1 | 13 | +18.83 / **+18.33** | as designed; what-if at the stale ref price overstates |
| Broker reject: insufficient buying power | GY 11-03 10:50-11:20 (CWT12 coil k4 15, MF5-FD 8) | 59 | +6.37 / **+2.80** | GY-BP (Graveyard capital in open lots) |
| Broker reject: insufficient buying power | Gen 11-05 14:02-14:03 4, **14:50 20** | 24 | +14.14 / **+13.14** (14:50: +12.9) | 14:50 = halt not restored (fixed #152) |
| Broker reject: bracket leg past base price | Gen 28 (11-05 26: inverse ETFs at the 11:10 bounce), GY 7 (11-05 CWT14 orl twins), LL 1 | 36 | −3.77 / **−8.13** | price past the 0.5R target / stop at submit; not a code bug |
| "missed: triggered" | T1 11-03 VCIG orb20_a | 1 | −1.05 / −1.11 | |
| Missed decision minutes | 14:40 + 14:45 all 7 (11-05 outage); 14:30 ×6 (hand-over); 10:05 P / T2 (130-s fetch); 10:10 Gen (slow poll) | 23 account-min (≈ 70,000 symbol-min) | not priceable | OPS-HANDOVER / #151 / OPS-POLL |
| Restart catch-up entries | 11-05 14:50 first poll, all 7 | 61 entries | (Gen 32: +30.65R real, nightly1105) | backlog nightly-1105-restart-catchup-entries |
| Submitted, not booked | Gen 11-05 | 69 | — | fixed #154 (claude/gen-reconcile-1105) |
| Data-stale polls / outages / crashes / failed flatten | GY, LL 10:08 (stale, non-decision) | 2 | — | |

### 4. Place in line (lost to a different setup holding the symbol)

| account | lost | net R (avg) | live avg net R | biggest | verdict |
|---|---|---|---|---|---|
| Primary | 15 | −0.55 (−0.04) | −0.04 | MF4-h40-open-flowsell 15 (to its -FD twin) | twins by design |
| Testing 1 | 4 | +1.22 (+0.31) | +0.01 | exhaustion_short-FD 3, RW6G1-FD 1 | n tiny |
| Testing 2 | 27 | −3.34 (−0.12) | −0.25 | R2A short 12 (+2.0R, to the long leg), RW3S-FD 5 (−5.4R) | negative; R2A by design |
| Graveyard | 157 | −8.65 (−0.06) | −0.18 | CWT14 orl p05 24 (−20.7R), NS2 non-FD 10 (+5.6R, to its -FD twin), CWT12 coil k4 13 (+2.7R) | negative after costs |
| Generated | 57 | +11.10 (+0.19) | −0.51 | GEN-261019-04 6 (+8.7R), GEN-261021-07 3 (+6.8R); 11-04 4 trades = 70% of R | 1 day; n ≤ 6 per setup |
| Explore 1 / Live Lab | 0 / 1 | — / +0.50 | | | — |

### 5. Intended blocks, cost this period (all accounts, what-if net R; no change)

1. **not shortable/ETB, Graveyard** — 371 skips, +32.1R (CWT09 g5 vwaploss 164 / bounce 116 on the crash); overall ETB saved −62.0R (1,227; Gen −59.9R, T2 −17.3R, Primary −10.5R).
2. **split-tape short gate, Testing 1** — 151 (11-04 only), +14.9R (RW7-FD 50, exhaustion_short-FD 22).
3. **size < 1 share after liquidity cap** — 21, +13.8R (T2 15 +14.8R, 11 on 11-05).
4. **opposite side held** — 150, +11.5R (Gen 57 +11.1R; T2 −4.7R).
5. **Primary setup −2R stop** — 100, +5.4R (80 on 11-05); Graveyard's −373.7R saved.
6. Saved money: setup −2R stop −368.3R (2,305), max positions per setup −145.2R (375), spread vs stop −133.6R (482), spread filter −99.9R (985), Testing cost filter −81.1R (212), Gen account halt −78.9R (1,061), lot cap −21.3R (39), price below minimum −8.8R (12). UNI1 pool: no skip rows (filtered before signals).

Educational only — not financial advice.

## 2026-11-02 — answer first (sessions 10-30 Fri, 11-02 Mon)

Script `research/ops/blocked1102_audit.py` (= blocked1029_audit.py with the dates set, the Testing cost filter as an
intended reason, and missed decision minutes sized in symbol-minutes and in the signals that minute carried on the other
session); output `blocked1102_results.json`. Reused, not redone: `research/bdi/nightly1030`, `nightly1102` (polls,
handovers, closes, rejects). No replay was run. **Rule changes inside the window** (research/ledger.jsonl): Testing 1/2
cost filter `max_stop_cost_r` 0.15 from 10-30; L3 pair promoted to Primary 10-30; NS3-FD / RW4-FD to the Graveyard and
PDL-1a R2A legs into Testing 2 from 11-02 (SO-1A scale-out exemption and MF3-FD / MF5-FD moves only from 11-03); earlier
and still in effect: GX1 lab clock 10-27, Primary ~$4,000 size 10-28 and −2R per-setup stop 10-29, BAR90 10-29.

- **Coverage: 759 of 770 decision minutes polled (98.6%).** 10-30: **every account missed the 14:40 and 14:45 decisions
  (75/77)** — run 41058369921 hit the 6-hour limit at 14:36-14:38 ET and the standby's `actions/setup-python` took
  ~10 min (cache not reserved), so polls stopped 11.2 (P) / 12.3 (T1) / 13.5 (T2) / 13.4 (GY) / 13.8 (Gen) min
  (OPS-HANDOVER regressed; 11-02 fine at 2.0-4.7 min). 11-02: Graveyard missed the **14:30** decision only: its 14:29:14
  poll saw minute 14:28, the next poll took 16.2 s and ended 14:31:07 with minute 14:30, and GX1 does not catch up an
  older bucket. Size: 11 account-minutes ≈ 31,000 symbol-minutes (≈ 2,800-2,950 symbols with bars each), **not priceable**
  (no signal computed); on the other session the same poll minutes carried P 16, T1 2, T2 5, GY 6 (+5 at 14:30), Gen 22
  signals, so roughly 50 signals were never evaluated, about two-thirds in Primary and Gen. No data-stale poll, no data
  outage, no flatten failure, no job crash or exception in any account. **Polls under 90%** (of 384): T2 303 / 297
  (79 / 77%), GY 309 / 348 (80 / 91%), Gen 292 / 253 (76 / 66%): the misses are bucket minutes 1-2 (only orb20_a /
  exhaustion_short / heat_fade use them) plus the handover; OPS-POLL residual, no lab decision lost to them.
- **Never fired: 67 of 209 enabled, broken 0.** Load failures 0 in all 5 freeze files (11-02), every module exists. All
  are rare by design, regime-gated or young (table 2). **PDL-1a R2A legs (Testing 2, day 1 11-02):** context `spy_prng`
  (SPY prior-day range / ATR, `mcf/strategies/lab_context.py` DAILY_COLS) was present — the long leg fired 31 (19
  trades, −2.97R; 12 spread-filter skips), so 10-30's SPY range was above the 0.7956 cut and the short leg was idle *by
  its regime*, not broken (pdl1a_lib: NaN would have given neither leg).
- **Unintended blocks: 50 signals, +9.4R gross / +5.4R net, all "insufficient buying power".** Graveyard 38 on 11-02
  (−2.6R; CWT14 orl p05 9, CWT12 coil k6 6; 10:40-10:50 ET) — its cash is in open lots (395 trades that day); Gen 12 on 10-30 (+8.0R; GEN-261026-02 / -06 ×4,
  14:35-15:00 ET) — plausibly lots of the 31 unbooked 10-30 entries holding buying power (HK-RECON-GEN; those 31 were booked
  11-02, 39 new ones are still `submitted`). Crosscheck 0, no quote 0, "missed: triggered" 0, bracket base-price rejects
  0 (10-29: 8). **One unintended non-block:** Primary's −2R latch was one lot late on 11-02 (4th SOXS short of
  L3-gap-slope-fromopen-FD at 12:45:39, 25 s after two stop fills that the 12:46:44 reconcile booked; −1.02R, −$87) —
  HK-LATCH (queued by nightly1102, a runner change; not done here). One Testing 2 intraday push failed 11:27 ET (GitHub
  `commit_refs`), later pushes landed.
- **Place in line: 204 signals lost to a different setup holding the symbol, −70.1R net.** Worse than the account's
  live average in Primary (4, −1.17 vs −0.37; L3-rsi5hi to L3-fromopen, MF4 to its -FD twin), Testing 1 (8, −0.68 vs
  −0.22; MF3 to its -FD twin) and Graveyard (153, −0.33 vs −0.24; heat_fade_long-FD 22 −19.4R to its non-FD twin).
  Slightly better but still negative: Testing 2 (8, −0.05 vs −0.22) and Gen (31, −0.28 vs −0.39); the one positive
  setup, GEN-261026-06 (5 lost, +2.9R, live −0.02R), has n = 5. **No setup_order or cap change suggested.**
- **Most costly intended blocks (no change):** not shortable/ETB in Testing 2 +36.5R net (185; CWT09 g10 vwaploss /
  bounce 113 on 10-30, a down day that suited shorts); spread vs stop +22.9R in the Graveyard; Testing 1 spread filter
  +8.1R; split-tape gate +2.6R (2). Everything else saved money: ETB overall −282.0R (1,039; **Primary −188.8R**, 324:
  L3-fromopen-FD 215), setup −2R stop −180.3R (615; Graveyard −162.6R, Primary −17.6R), spread filter −64.2R, max
  positions per setup −44.0R, twin held −39.2R, **Testing cost filter (first sessions) −29.8R over 91** (T2 CWT13 z05 25),
  opposite side −23.6R, lot cap −12.5R. Testing 2's scale-out cap (2/day) let 11 R2A trades run without the half-off on
  11-02 (exemption SO-1A from 11-03). No account daily stop, max-trades or max-concurrent skip.
- **No fix, no decision.** Buying power is the Graveyard's capital and Gen's booking lag (HK-RECON-GEN); the missed
  decisions are OPS-HANDOVER (10-30) and the GX1 no-catch-up rule (GY 14:30; changing it is a timing rule for the owner,
  one minute in 11 sessions, not worth a decision yet); HK-LATCH is queued.

### 1. Coverage per account and session (decision minutes of 77; longest gap; polls of 384)

| account | 10-30 | 11-02 | polls 10-30 / 11-02 |
|---|---|---|---|
| Primary | **75** (14:40, 14:45) · **11.2 min** (14:36:51 → 14:48:00) | 77 · 2.3 (14:30, handover) | 373 / 384 |
| Testing 1 | **75** · **12.3** (14:35:14 → 14:47:34) | 77 · 2.5 (handover) | 374 / 384 |
| Testing 2 | **75** · **13.5** (14:35:15 → 14:48:45) | 77 · 3.8 (handover) | **303 / 297** |
| Graveyard | **75** · **13.4** (14:35:18 → 14:48:40) | **76** (14:30) · 2.2 (handover 14:45, 2.1) | **309** / 348 |
| Generated | **75** · **13.8** (14:35:13 → 14:49:03) | 77 · 4.7 (handover) | **292 / 253** |

First poll 09:30:00-02 in every account and session; data-stale polls 0; status.json `data_outages` [], `flatten_failed`
[], phase `closed` at both closes (nightly1030 / nightly1102). Symbols with a bar at the decision poll ≈ 55-56% fresh in
every account (the rest are decided by their next bar).

### 2. Never fired (enabled, 0 journaled signals 10-30, 11-02)

| account | enabled | never | which / why | broken |
|---|---|---|---|---|
| Primary | 10 | 1 | NS1-rsidip-rsi5pop-long (09:50-11:30; 15 signals since start, last 10-29) | 0 |
| Testing 1 | 30 | 8 | IDX1 hold / trail, IDX2, IDX3, IDX5 (index dip by 09:45-09:55; 0 in 12 sessions, rare by design); RW6G1 (0 in 8, very rare by design; its -FD twin is in DM-N3); ST6-volspikeup-short-mid-FD (23 since start, last 10-28); LIQ-pdl-sweep (1 in 15) | 0 |
| Testing 2 | 48 | 18 | **CWT14-pdl-p05-R2A-short** (day 1; regime picked the long leg); LD1 / LD3-LD8 (breadth / index-turn gated; 0-2 in 9); NM-RWN4 / RWR1 / RWR4 (spy_fo / qqq_fo index-up gated; 9 / 0 / 6 before); NM-AMS-N1, NM-PM-gapdn-above-pdh (2 each, last 10-29); MF2-open-rsimidhi-flowsell (non-FD twin, 2); CWT04 lh-a25 / vwaptest-a25 (0 in 16, dormant); CWT05 flush m05 / m075 v5 (11 / 7 before, last 10-29) | 0 |
| Graveyard | 28 | 0 | — | 0 |
| Generated | 93 | 40 | all regime / window gated (breadth > 0.6-0.7 or < 0.3-0.35, SPY / QQQ from open beyond ±0.25-0.6%, 13:00-15:00 windows, $150M min ADV) or young (GEN-261028/29, 3-4 sessions). Screen odds of 0 signals in these 2 sessions ≥ 0.14 for all 40; the four with low lifetime odds (GEN-261019-02, -261020-01, -261020-05, -261027-01: 0.007-0.010) fired 3-48 times before, last 10-27..10-29 | 0 |

### 3. System errors and unintended blocks

| what | account / when | count | what-if gross / net R | note |
|---|---|---|---|---|
| Broker reject: insufficient buying power | GY 11-02 10:40-10:50 (CWT14 orl p05 9, CWT12 coil k6 6, ...) | 38 | +0.90 / **−2.60** | Graveyard capital in use |
| Broker reject: insufficient buying power | Gen 10-30 14:35-15:00 (GEN-261026-02 ×4, -06 ×4, -07 ×2) | 12 | +8.46 / **+7.99** | likely the 31 unbooked lots (HK-RECON-GEN) |
| Bracket leg past base price / crosscheck / no quote / missed-triggered | — | 0 | — | (10-29: 8 / 1 / 1 / 0) |
| Missed decision minutes (handover) | all 5 accounts 10-30, 14:40 + 14:45 | 10 account-min (≈ 28,000 symbol-min) | not priceable (≈ 45 signals) | OPS-HANDOVER: standby setup-python ~10 min |
| Missed decision minute (slow poll, no catch-up) | GY 11-02 14:30 | 1 (2,954 symbol-min) | not priceable (≈ 5 signals) | 16.2 s poll straddled the minute |
| −2R latch one lot late | Primary 11-02 SOXS (L3-fromopen-FD) | 1 entry that should have been blocked | −1.02R, −$87 (real) | HK-LATCH (queued) |
| Submitted, not booked | Gen 11-02: 39 entries | 39 | — | HK-RECON-GEN; 10-30's 31 booked 11-02 |
| Intraday push failed | T2 11-02 11:27 ET (`commit_refs`) | 1 | — | later pushes landed |
| Data-stale pauses / outages / job crashes / exceptions | — | 0 | — | |

### 4. Place in line (lost to a different setup holding the symbol)

| account | lost | net R (avg) | live avg net R | biggest | verdict |
|---|---|---|---|---|---|
| Primary | 4 | −4.66 (−1.17) | −0.37 | L3-gap-slope-rsi5hi-FD 2 (−2.1R, to L3-fromopen-FD), MF4-h40 2 (−2.5R, to its -FD twin) | worse; twins by design |
| Testing 1 | 8 | −5.44 (−0.68) | −0.22 | MF3-open-flowsell-rsi5hi 8 (to its -FD twin) | worse |
| Testing 2 | 8 | −0.38 (−0.05) | −0.22 | MF5 non-FD 4 (−2.7R, to its -FD twin); NM-HL-T75-pm-long 2 (+1.0R), CWT13 z05 1, NM-RWN3 1 (+0.9R) | n tiny |
| Graveyard | 153 | −50.85 (−0.33) | −0.24 | heat_fade_short-FD 38 (−9.2R), CWT14 orl p05 25 (−3.3R), heat_fade_long-FD 22 (−19.4R) | worse |
| Generated | 31 | −8.72 (−0.28) | −0.39 | GEN-261021-06 6 (−5.4R), GEN-261022-05 6 (−5.0R), GEN-261026-06 5 (+2.9R) | negative; n ≤ 6 per setup |

### 5. Intended blocks, cost this period (all accounts, what-if net R; no change)

1. **not shortable/ETB, Testing 2** — 185 skips, +36.5R (CWT09 g10 vwaploss / bounce on 10-30); overall ETB saved −282.0R.
2. **spread vs stop, Graveyard** — 151, +22.9R (overall +2.6R: Gen −21.3R).
3. **spread filter, Testing 1** — 22, +8.1R (overall −64.2R saved).
4. **split-tape short gate, Testing 1** — 2, +2.6R.
5. **Testing 2 scale-out cap (2/day)** — 11 R2A trades ran without the half-off on 11-02 (not a skip; SO-1A exempts R2A from 11-03).
6. Saved money: setup −2R stop −180.3R (615), max positions per setup −44.0R (219), twin held −39.2R (67), **cost filter
   −29.8R (91, first period)**, opposite side −23.6R (98), lot cap −12.5R (44), price below minimum −7.8R (8).

Educational only — not financial advice.

## 2026-10-29 — answer first (sessions 10-27, 10-28, 10-29; first three with the GX1 clock gate)

Script `research/ops/blocked1029_audit.py` (output `blocked1029_results.json`). Under GX1 a lab decision is taken only by
the poll whose latest completed minute is the bucket's 4th minute (poll record `exp % 5 == 0`, no catch-up of an older
bucket), so coverage is now **decision minutes polled of 77**, not the old bar-count % 5 measure. Reused, not redone:
`coverage1029.md` (Primary live = offline recompute 35/35 on 10-29, 92/92 since 10-27; earnings blackout removes 1,490
names), `research/bdi/nightly1027/1028/1029` (polls, handovers, rejects), `research/bdi/p2_1029` (low-rate tiers).
No replay was run (rule 21; another session is auditing the replay).

- **Coverage: 1,153 of 1,155 decision minutes polled (99.8%).** Every account polled 77/77 in every session except
  **Testing 2 and Gen on 10-28 (76/77)**: the handover #159 → #165 left a 5.7 / 5.8-minute gap and the 14:35 bucket
  (decided at the 14:40 poll) was never evaluated there. Size: 0-3 signals in T2 and 0-10 in Gen at that minute on the
  other days, so about 1-5 signals, value unknown (no signal was computed). OPS-HANDOVER has it; 10-29 was clean (checkout
  ~5 s). No data-stale poll, no data outage, no flatten failure, no job crash, no visible exception in any account.
  **Poll counts under 90%** (of 384 one-minute polls): Testing 2 82 / 70 / 82%, Graveyard 72 / 82 / 81%, Gen 65 / 59 / 69%.
  They skip bucket minutes 1-2, which only the non-lab setups (orb20_a, exhaustion_short, heat_fade_*) use; OPS-POLL.
- **Never fired: 67 of 209 enabled, broken 0.** Primary 0 of 11, Graveyard 0 of 24. All modules exist and
  `build_strategies` on each 10-29 freeze file loads every setup (LOAD_FAILURES empty in all 5). The 67 are rare by design
  or young (table 2); the one low-odds case, GEN-261020-09 (QQQ < −0.3% midday long, 0 in 8 sessions, screen odds of 0
  = 0.007, 0.04 without the 10-22 phase-lock and 10-26 late-start days), fired 56 times in the 10-26 replay of 10-22,
  so its code works; watch, not broken.
- **Unintended blocks are small and would have lost: 14 signals, −2.3R gross / −5.4R net.** Broker rejects 12: 8 bracket
  legs already past the broker's base price at submit (−8.4R net; Graveyard 5 of them are CWT14 orl twins on RWM / SDS at
  10:10 on 10-29) and 4 Graveyard "insufficient buying power" (+2.5R); crosscheck 1 (GY, quote 386 s old, −0.4R); no
  quote 1 (Gen, ConnectionError, +0.9R). "missed: triggered" 0 (10-26: 6). Primary: none. Plus the 10-28 missed bucket
  above and Gen's 8 entries of 10-29 still `submitted` with no trade row (booking, not a block: HK-RECON-GEN, due 10-30).
- **Place in line: 212 signals lost to another setup holding the symbol, −60.8R net.** Worse than the account's live
  average in Primary (4, −1.30 avg; MF4 to its -FD twin), Testing 1 (38, −0.50 vs −0.25) and Testing 2 (46, −0.70 vs
  −0.17; NS3-FD 22 to NS3V1). Graveyard's 120 were a little better than its average (−0.05 vs −0.19R) but still negative
  after costs, the better setups have n ≤ 9 each, and it is the Graveyard. Gen 4 (+1.8R). **No setup_order or cap change
  suggested.**
- **Most costly intended blocks (no change):** not shortable/ETB +40.6R net over 1,012 (T1 +101.2R: L3-gap-slope-fromopen-FD
  refiring on non-borrowable 2x single-stock ETFs MRNX / STXL / STXU / STXX ..., 380 skips on 10-29; Graveyard −47.2R and
  Gen −13.4R saved); opposite side held +9.3R (78). Everything else saved money: spread vs stop −101.7R (425), setup −2R
  stop −101.3R (477; Graveyard −98.6R; **Primary day 1 (10-29): 4 skips, −2.7R saved**), twin held −58.6R (94), max
  positions per setup −42.2R (258), spread filter −36.4R (560), lot cap −20.9R (72). No split-tape or account daily stop
  skips this period.
- **No fix, no decision.** Nothing here is a clear bug: the bracket rejects are price moving past a 0.5R target / stop
  between bar close and submit (re-anchoring = an exit change, and they were losers), buying power is the Graveyard's
  capital limit, the handover gap is OPS-HANDOVER's.

### 1. Coverage per account and session (decision minutes of 77; longest gap; handover gap)

| account | 10-27 | 10-28 | 10-29 | polls 10-27 / 28 / 29 (of 384) |
|---|---|---|---|---|
| Primary | 77 · 1.8 min (14:27, handover) | 77 · 3.0 (14:36, handover) | 77 · 1.8 (14:37, handover) | 384 / 383 / 384 |
| Testing 1 | 77 · 2.1 (handover) | 77 · 2.1 (handover) | 77 · 2.4 (handover) | 383 / 382 / 384 |
| Testing 2 | 77 · 3.3 (handover) | **76** (14:35 bucket) · **5.7 (14:36:19 → 14:42:00)** | 77 · 3.5 (handover) | **316 / 268 / 316** |
| Graveyard | 77 · 3.5 (handover) | 77 · 3.1 (14:55; handover 3.1 at 14:41) | 77 · 3.5 (handover) | **277 / 315 / 310** |
| Generated | 77 · 4.5 (handover) | **76** (14:35 bucket) · **5.8 (14:36:20 → 14:42:11)** | 77 · 4.3 (handover) | **248 / 227 / 264** |

First poll 09:30:01 in every account and session (no late start); data-stale polls 0; status.json at each close
`data_outages` [], `flatten_failed` [], phase `closed`. The longest gap is the 6-hour-limit handover every day. Primary's
signals match the offline recompute 92/92 over these sessions (coverage1029.md), the symbol-level check that the decision
minutes were really used.

### 2. Never fired (enabled, 0 journaled signals 10-27..10-29)

| account | enabled | never | which / why | broken |
|---|---|---|---|---|
| Primary | 11 | 0 | — | 0 |
| Testing 1 | 32 | 7 | IDX1 hold / trail, IDX2, IDX3, IDX5 (QQQ −1.0% / SPY −0.75% / −0.5% by 09:45-09:55: QQQ's lows were −0.21 / −0.53 / −0.69%, SPY −0.28%; 0 in 10 sessions, rare by design); RW6G1 (RW6 with a VWAP 2-SD band guard, very rare by design: 0 in 6, replay 0 on 10-22..10-26); LIQ-pdl-sweep (1 in 13, low tier p2_1029) | 0 |
| Testing 2 | 49 | 10 | CWT04 lh-a25 / vwaptest-a25 (0 in 14, dormant in p2_1029; the 2-year rate is carried by April 2025); LD1 / LD4 / LD8 (breadth thrust / SPY −0.30% dip + breadth turn: none on these days); NM-RWR1 (spy_fo-gated, 0 in 9); NM-RWN4 / RWN5 / RWR3 / RWR4 (fired 9 / 6 / 3 / 6 before, last 10-19..10-26; index-direction gated) | 0 |
| Graveyard | 24 | 0 | — | 0 |
| Generated | 93 | 50 | 18 young (added 10-27..10-29, 1-3 sessions); the rest regime- or late-window-gated (breadth > 0.7 / < 0.3, SPY / QQQ from open beyond ±0.25-0.6%, 14:00-15:00 windows, $150M min ADV). Screen odds of 0 signals over the sessions they were enabled ≥ 0.1 for 49 of 50; GEN-261020-09 0.007 (see above; replay fires it); GEN-POD1022-01 / -02 (observation, breadth thrust) 0.80 / 0.66 | 0 |

Screen odds = share of zero-signal days in the setup's last 60 screen sessions (`research/generator/expected_live.json`
counts60), else 1 − signal days / screen sessions; earnings blackout and universe differences ignored, so a guide only.

### 3. System errors and unintended blocks

| what | account / when | count | what-if gross / net R | note |
|---|---|---|---|---|
| Broker reject: bracket leg past base price | GY 6 (10-28 SCHA; 10-29 RWM ×3, SDS ×2 CWT14 orl twins at 10:10), T2 1 (10-29 PURR stop leg), Gen 1 (10-28 ORCL stop leg) | 8 | −5.69 / **−8.39** | price passed the 0.5R target (or the stop) between bar close and submit; H-1 / HK-1. Not a code bug |
| Broker reject: insufficient buying power | GY 10-28 SOXQ, XOP; 10-29 VTRS ×2 (twins) | 4 | +2.72 / **+2.47** | the Graveyard's cash is used up by its open lots at 11:00-11:30 |
| Crosscheck | GY 10-28 SLN (quote 386 s old > 300 s) | 1 | −0.28 / −0.44 | working as designed |
| No quote (ConnectionError) | Gen 10-28 HIMS | 1 | +0.95 / +0.92 | one transient |
| "missed: triggered" | — | 0 | — | (10-26: 6, late start) |
| Missed decision minute (handover) | T2, Gen 10-28 14:35 bucket | 1 bucket each | not priceable (≈ 1-5 signals) | OPS-HANDOVER; 10-29 clean |
| Submitted, not booked | Gen 10-29: 8 entries (TRV ×2, LITE, EVRG, TMF, USFD, AKAM, EQX) | 8 | — | HK-RECON-GEN (reconcile 10-30); T2's 2 of 10-27 were booked 10-28 |
| Data-stale pauses / outages / job crashes | — | 0 | — | |

### 4. Place in line (lost to a different setup holding the symbol: twin / lot cap / opposite side / max positions)

| account | lost | net R (avg) | live avg net R | biggest | verdict |
|---|---|---|---|---|---|
| Primary | 4 | −5.20 (−1.30) | −0.06 | MF4-h40-open-flowsell 3 (−4.3R, to its -FD twin) | worse; twins by design |
| Testing 1 | 38 | −18.89 (−0.50) | −0.25 | MF3-open-flowsell-rsi5hi 13 (−15.6R, to its -FD twin), exhaustion_short-FD 6 (−3.4R) | worse |
| Testing 2 | 46 | −32.08 (−0.70) | −0.17 | NS3-failed-vwap-reclaim-short-FD 22 (−20.7R, to NS3V1), MF5 non-FD 13 (−8.5R, to its -FD twin) | worse |
| Graveyard | 120 | −6.43 (−0.05) | −0.19 | heat_fade_short-FD 37 (−14.2R, to its non-FD twin), CWT14 orl p05 34 (−6.8R, to its p10 twins); better: CWT12-coil-k6 8 (+6.4R), heat_fade_long-FD 9 (+4.9R) | slightly better, still negative, n ≤ 9 per setup: no change |
| Generated | 4 | +1.78 (+0.45) | −0.40 | GEN-261022-07 2 (+1.8R) | n tiny |

### 5. Intended blocks, cost this period (all accounts, what-if net R; no change)

1. **not shortable/ETB** — 1,012 skips, +40.6R (T1 +101.2R, L3-gap-slope-fromopen-FD 482 refires on non-borrowable 2x
   single-stock ETFs; 65 symbols on 10-29; Graveyard −47.2R, Gen −13.4R saved).
2. **opposite side held** — 78, +9.3R (Graveyard +8.7R).
3. Saved money: spread vs stop −101.7R (425), setup −2R stop −101.3R (477; Primary's first day 4 skips −2.7R), twin held
   −58.6R (94), max positions per setup −42.2R (258, Graveyard), spread filter −36.4R (560), lot cap −20.9R (72),
   price below minimum −4.3R (6). Split-tape gate and account daily stop: 0 skips.

## 2026-10-26 — answer first

- **Coverage.** Outside the 10-26 late start (no scheduled trade.yml run; all accounts from ~10:39, Gen 12:02 — known)
  every account evaluated ≥ 99.7% of its decision bars on 10-26, except **Testing 2 at 91.9%** (266 polls vs 316;
  8.1% of symbol decisions skipped on 10-23 and 10-26 alike) — OPS-POLL stays open, no gap > 2.5 min. 10-22 is the
  pre-fix phase lock (T2 63.7%, Gen 52.6%, fixed 10-23). Below ~90%: T2 / Gen on 10-22, everyone on 10-26 (outage).
- **One crash, fixed.** 2026-10-23 10:47 ET Primary's job ended in `AlpacaBroker.can_short` (alpaca-py rejects asset
  exchange "TXSE", pydantic ValidationError); the next scheduled job took over after a 4.1-minute gap. Housekeeping
  fix merged before the 10-27 session (PR #117): raw `/assets/<symbol>` fallback, else "not shortable".
- **Never fired: none broken.** No module load errors (`build_strategies` LOAD_FAILURES empty in all accounts), every
  context column (breadth, breadth_open, spy_fo, qqq_fo, qqq_vwap) drives at least one firing setup, all modules exist,
  pinned ETFs (TQQQ, SPXL) are in the universe. The replay fires 28 of the 83 never-fired setups: Gen 18 (10-22 phase
  lock 178 signals, 10-26 before 12:02 75), T2 6 / T1 3 (1–5 each, 10-22..10-26 — the old bar-count gate; GX1 from
  10-27). The other 55 do not fire in the replay either: rare on these days (index-dip / breadth-turn / regime-gated
  designs, e.g. IDX1-5, LD1-8, NM-RW*, 31 GEN).
- **Unintended blocks are small:** 19 signals in 3 sessions, +5.8R net if taken. Broker rejects (12): a market bracket
  whose 0.5R target (once the stop) the price had already passed at submit — Alpaca refuses the order. Not a code bug;
  re-anchoring the bracket would be an exit change (not proposed: +2.4R over 10 priced).
- **Place in line:** 130 signals lost to another setup holding the symbol, −29.7R net (Graveyard 85, −30.4R). The
  lost trades were worse than average in every account except a handful (Primary 13, +2.9R; T2 13, +2.4R) — **no
  setup_order or cap change suggested.**
- **Most costly intended blocks (no change):** not shortable/ETB +92.5R (312; T1's L3 refire on non-borrowable 2x
  ETFs, 82 on 10-26, repeat symbols), lot cap +27.5R (96; T1 L3 self-stacking on 10-26), max positions per setup
  +12.2R (39, Graveyard). The spread filters saved −63.3R, twin cap −13.1R, opposite side −10.6R.

## 1. Poll coverage per account and session

| account | session | polls | first poll | longest gap (at) | gaps > 3 min | data-stale polls | decision bars missed (own window) | late-start bars | coverage % |
|---|---|---|---|---|---|---|---|---|---|
| Primary | 10-22 | 379 | 09:30 | 1.9 min (09:50) | 0 | 0 | 0.7% | 0 | 99.3 |
| Primary | 10-23 | 382 | 09:30 | **4.1 min (10:44, job crash)** | 1 | 0 | 0.7% | 0 | 99.3 |
| Primary | 10-26 | 316 | 10:39 | 1.5 (11:00) | 0 | 0 | 0.1% | 10 | 84.1 |
| Testing 1 | 10-22 | 351 | 09:30 | 2.4 (09:50) | 0 | 0 | 4.7% | 0 | 95.3 |
| Testing 1 | 10-23 | 383 | 09:30 | 1.8 | 0 | 0 | 0.2% | 0 | 99.8 |
| Testing 1 | 10-26 | 316 | 10:39 | 1.5 | 0 | 0 | 0.1% | 10 | 84.1 |
| **Testing 2** | 10-22 | 157 | 09:30 | **17.5 (09:50)** | 40 | 0 | **36.3%** | 0 | **63.7** |
| **Testing 2** | 10-23 | 321 | 09:30 | 2.4 | 0 | 0 | 8.1% | 0 | 91.9 |
| **Testing 2** | 10-26 | 266 | 10:39 | 2.1 | 0 | 0 | 8.1% | 10 | 77.4 |
| Graveyard | 10-22 | 329 | 09:30 | 2.3 | 0 | 0 | 7.9% | 0 | 92.1 |
| Graveyard | 10-23 | 331 | 09:30 | 2.3 | 0 | 0 | 6.8% | 0 | 93.2 |
| Graveyard | 10-26 | 316 | 10:38 | 1.6 | 0 | 0 | 0.3% | 10 | 83.9 |
| **Generated** | 10-22 | 126 | 09:30 | **32.6 (09:50)** | 53 | 0 | **47.4%** | 0 | **52.6** |
| Generated | 10-23 | 330 | 09:30 | 2.5 | 0 | 0 | 7.0% | 0 | 93.0 |
| Generated | 10-26 | 233 | **12:02** | 1.7 | 0 | 0 | 0.1% | **27** | 57.1 |

status.json health at each close: `data_outages` [], `outage_actions` [], `data_stale` none, `flatten_failed` [] in all
accounts and sessions. Missed decision bars of the poll gaps cannot be priced from the journal (no signal was
computed); the replay below gives their size, and earlier evidence (pollspeed1022, gx1clockgate1026) puts the trades
they add at about 0 R after costs.

## 2. Setups that never fired (enabled, zero journaled signals over the sessions they were live)

| account | enabled | never fired | replay fires (lost to coverage / gate) | replay 0 too (rare on these days) | broken |
|---|---|---|---|---|---|
| Primary | 14 | 2 | 0 | NS1-rsidip-rsi5pop-long, ST7-rsi50dn-long-pm-t1s1-FD (new 10-26) | 0 |
| Testing 1 | 35 | 13 | MF1-945-flowsell-vwapup 6 (10-26 before 10:39, window 09:50–10:30), NS3-failed-vwap-reclaim-short 1, ST8-volspikedn-long-pm-t1s1-FD 1 (10-23) | IDX1 ×2, IDX2, IDX3, IDX5 (index dip by 09:45/09:55 — none on these days; 10-26 window closed before the start), RW6G1-ns2-up3-vwap2sd-short, ST5, ST7, ST7Q (qqq_vwap), LIQ-pdl-sweep | 0 |
| Testing 2 | 48 | 19 | CWT05-flush-m05-v5-long 5, CWT05-flush-m075-v5-long 4, CWT04-backside-vwaptest-a15 2, CWT04-backside-lh-a15 1, NM-RWR3 1, NS3V1-am-widestop-short 1 | LD1–LD8 (breadth / index turn; none on these days), NM-RWN3, NM-RWN5, NM-RWR1, CWT04-backside-lh-a25, CWT04-backside-vwaptest-a25 | 0 |
| Graveyard | 22 | 0 | — | — | 0 |
| Generated | 63 | 49 | 18 setups, 286 replay signals: 10-22 phase lock 178 (e.g. GEN-261021-04 71, GEN-261020-09 56), 10-26 before 12:02 75 (GEN-261021-07 29, GEN-261026-04 12), 10-23 3 (GEN-261022-07) | 31 (incl. GEN-POD1022-01/02/03, live since 10-26 only, from 12:02) | 0 |

Checks for "broken": module files exist for every lab setup; `build_strategies` on each account config loads all
(LOAD_FAILURES empty); a firing setup exists for each context column in T2/Gen; TQQQ / SPXL / QQQ are in every
universe (SPY is added through the context symbols); `min_adv` of the never-fired setups is $0–500M (POD1022-01
$500M by design); the replay (same frozen setups, same code) also fires 0 for the 55 "rare" ones, so their masks are
not failing silently in live only. The replay universe is the lab universe ∩ live (~1,220 names), so the "rare" list
is an upper bound for names outside it.

## 3. System errors and unintended blocks

| what | account / when | count | what-if gross / net R | note |
|---|---|---|---|---|
| Broker reject: bracket target/stop already passed at submit | T1 1 (10-22), T2 6 (10-22 5, 10-23 1), GY 5 (10-22 1, 10-23 4) | 12 (10 priced) | +3.02 / **+2.39** | CWT14 failbrk 0.5R-target setups 10, ST1 1, CWT13 1 (stop side). Quote moved past the target between bar close and submit (7–25 cents). Journaled, not fatal |
| "missed: triggered at" (orb20_a stop entries) | T1: 10-22 ×2 (09:50 poll ran 2.4 min), 10-26 ×4 (late start) | 6 | +3.26 / **+3.08** | |
| Price crosscheck | T2 TSLL 10-22 09:50 (2.13% > 2%) | 1 | +0.40 / +0.34 | working as designed (stale bar vs quote) |
| **Job crash** (exception) | Primary 10-23 10:47 ET, `can_short` → alpaca-py ValidationError on exchange "TXSE" | 1 | — | 4.1-min handover gap (next scheduled job). **Fixed: PR #117** (merged 2026-10-26 evening, tests/test_can_short_txse.py) |
| Outage: no scheduled run 10-26 (known) | all accounts to ~10:39, Gen to 12:02 (numba crash, PRs #114/#116) | 10 / 27 decision bars | replay: **−105.0R, −$1,495** (593 trades: P 27 −12.6R −$140 · T1 101 −25.8R −$119 · T2 108 −33.4R −$467 · GY 263 −29.2R −$352 · Gen 94 −4.0R −$417) | GX1-gate replay, research cost model; Primary in missed1026.md (old gate) −1.5R / −$26. Avoided losses, not money left behind |
| Data-stale pauses / data outages | — | 0 | — | none in any account |
| Handover gaps between CI jobs | 10-22 15:07, 10-23 15:05, 10-26 none | 0 > 3 min | — | max 2.5 min (normal) |

## 4. Place in line (lost to another setup already holding the symbol: twin held / lot cap / opposite side / max positions, held by a different setup)

| account | lost | net R (avg) | biggest losers of the queue | verdict |
|---|---|---|---|---|
| Primary | 13 | +2.91 (+0.22) | MF4-h40-open-flowsell 7 (−0.6R, to its -FD twin), MF2-open-rsimidhi-flowsell 3 (+2.2R, to its -FD twin), MF4-FD 3 (+1.3R, to RW3/RW5) | twins by design; n tiny |
| Testing 1 | 18 | −4.81 | exhaustion_short-FD 5 (+0.25R), MF3-open-flowsell-rsi5hi 4 (−2.5R) | worse than average |
| Testing 2 | 13 | +2.44 | NM-MF3-qqqdn-gapdn-FD 3 (+2.7R, +0.90 avg vs its live +0.61; lost to NM-AR-AM-gapdown-capitulation-long), MF5 non-FD 3 (+1.6R, to its -FD twin) | n = 3; no change |
| Graveyard | 85 | −30.42 (−0.36) | heat_fade_short-FD 25 (−5.9R), CWT14-failbrk-orl-p05-long 22 (−8.9R), NS2-sma50break-overbought-short 16 (−3.3R) | worse than average |
| Generated | 1 | −0.61 | — | — |

No setup_order or cap change suggested: the queue's lost trades were not better than average anywhere with a sample
worth acting on.

## 5. Intended blocks that cost the most this period (one line each, no change)

1. **not shortable/ETB** — 312 skips, +92.5R net (T1 +82.2R: L3-gap-slope-fromopen-FD refiring on non-borrowable 2x
   single-stock ETFs CRWG / CWVX / NCLD / NBIG / NBIL, 82 on 10-26; repeated symbols, not tradable short anyway).
2. **lot cap** — 96 skips, +27.5R (T1 49 on 10-26, mostly L3 stacking on its own lots; Primary 15 on 10-22 +5.5R).
3. **max positions per setup** — 39 skips (Graveyard), +12.2R.
4. **setup daily loss limit (−2R)** — 694 skips, +3.7R net (T1 10-22 +50.5R before it was switched off that
   evening; Graveyard −24.4R and T2 −22.4R saved).
5. Saved money: spread filters −63.3R (387), twin held −13.1R (53), opposite side −10.6R (53), split-tape gate −4.5R (22).

Educational only — not financial advice.
