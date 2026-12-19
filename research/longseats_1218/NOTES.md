Educational only — not financial advice.

# Long seats what-if: reserve seats for market-gated longs (research, 2026-12-18 data)

Report only. Nothing in live config, setups, accounts or trading was changed, and there is no ledger entry.

Owner request (12-18): "Run the long seats what-if with gated longs." The question: in the nightly "Primary candidates" top-10 group, what if 2 of the 10 seats were kept for the best-ranked **market-gated longs**? These are long setups whose own rules only let them buy when the market is up.

## The short answer

- **With the group's normal bar, the reserved seats would have stayed empty every night.** That covers all 21 sessions, 11-19..12-18. Not one market-gated long had ≥ 20 live trades AND avg R w/o its best day > 0 on any night. It is still true tonight (pick for 12-21).
- **The reason: every one of these longs is a "one big day" record.** Some show a nice total, for example GEN-261205-07 (+15.5R from 42 trades) and GEN-261125-05 (+22.9R from 199 trades). Take out their single best day and both go negative (−0.49R and −0.09R per trade). The w/o-best-day test screens out exactly that profile.
- **V1 (8 + 2) and V3 (9 + 1) "beat" today's rule, but not because of longs.** No long ever took a seat. The group simply ran with 8 or 9 members, so the gain is only what seats 9-10 lost: −7.6R since ARENA, and −47.5R over 11-19..12-18, of which −35.0R was L3-gap-slope-fromopen-FD on 11-25. That is a "smaller group" effect seen after the fact, not a long-seats result. Don't read it as support for the idea.
- **With a looser bar (V2: just avg R > 0 overall), the long seats got filled and lost money.** The reserved seats made −44.9R since ARENA, and **−38.3R of that came on UP days**. GEN-261202-03 alone lost −38.4R on up days. The group went from +55.4R to +18.2R. Being up-gated did not make these setups win on up days.
- **Counting breadth-up gates too (V1b, sensitivity):** one breadth-gated long, GEN-261023-02, qualified on 11 of 13 nights since ARENA. It made +1.9R while seated: −1.9R on up days and +3.8R on down days. That is basically flat.
- **Verdict: no evidence for reserving long seats.** The longs that pass the group's own bar don't exist yet, and the ones that would sneak in on a looser bar lost money, mostly on up days. The sample is tiny (see below).

## What "market-gated long" means here (decided from rules, never from results)

A setup counts as a market-gated long if it is long-side and its own module has an index-up context condition: `spy_fo > x` or `qqq_fo > x` with x ≥ 0. In setup names these show up as SPYup / SPYgtX / QQQup / QQQgtX. Workbench copies count when their module keeps the context column. All four copies with such names do (e.g. GEN-261027-03-…-WB1/WB2, GEN-261029-01-…-WB1, GEN-261125-05-…-WB2). The rule was read from each module's `CONDS` (config `module:` path), with the GEN name token as a fallback. **33 setups** qualify.

Not counted (main definition):
- IDX* / LD* index dip-buys. Their gate is the index being DOWN.
- `intraday_momentum`. It trades both sides (45 long / 42 short lots).
- NM-*-spyup / qqqup setups. They are shorts.
- ST7Q-…-qqqbelowvwap-long. Its gate is down.

**Breadth-up sensitivity (V1b):** also counts 24 long setups gated on breadth up (`breadth > x` or `breadth_open > x`, x ≥ 0.5; tokens BRvwgt / BRopgt).

## Variants (pre-registered, all reported; 5 configurations, 3 scoring windows)

| | Rule |
|---|---|
| V0 | Today's rule: top 10 eligible by C20, re-picked nightly |
| V1 | Top 8, plus 2 reserved seats for the best C20-ranked market-gated longs not already in the top 8 that pass the SAME bar (≥ 20 live trades, avg R w/o best day > 0, not Graveyard origin). Fewer than 2 → seats stay EMPTY, never refilled, bar never lowered |
| V2 | **Looser bar — for comparison only**: as V1, but the reserved seats need ≥ 20 trades and avg R > 0 overall |
| V3 | Top 9 + 1 reserved seat, V1 bar |
| V1b | Definition sensitivity: V1 with breadth-up gated longs counted too |

**Engine:** "Live lots, walk-forward re-selection", the same as research/repick_cadence_1218. It uses the closed live lots of every non-Graveyard account, LR8 R after costs, identical signals once. Membership is decided the night before each session from prior lots only, using the card's own code (`_wf_proven` / `per_setup` / `graveyard_origin`, C20 rank). No new simulator.

**Checks:** V0 reproduces the repick study's nightly group on every night (asserted in the script) and its +55.41R / 452 trades since ARENA. Journals are as of the 12-18 EOD commit.

**Scoring:**
- Group R per session = the sum of the members' closed lots that session.
- Up / down day = SPY 09:50→close (research/repick_cadence_1218/spy_days.csv; > 0 = up).
- Paired difference = same-day R minus V0's, with its t.
- "Sessions for t = 2" = how many sessions it would take to reach t = 2 at the observed mean and spread.

## Results

R after costs. Day t = day-clustered t. Best-day share is blank when total R ≤ 0, and ">100%" when the best day is bigger than the total.

### Window 1: since ARENA, 12-02..12-18 (13 sessions: 5 up, 8 down/flat)

| Variant | Total R | Avg R | Trades | Green % | Median day | Worst day | w/o best day | Best-day share | Day t | Up-day R | Down-day R | Diff vs V0 (t) | Nights 0/1/2 seats filled |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 today | +55.4 | +0.123 | 452 | 54% | +1.4 | −11.1 | +20.6 | 63% | 0.30 | +9.4 | +46.0 | — | — |
| V1 8+2 | +63.0 | +0.182 | 347 | 69% | +0.9 | −8.0 | +26.3 | 58% | 0.38 | +4.3 | +58.7 | +7.6 (0.53) | 13 / 0 / 0 |
| V2 looser bar (comparison only) | +18.2 | +0.035 | 525 | 54% | +0.9 | −26.4 | −18.5 | >100% | 0.60 | −34.0 | +52.1 | −37.3 (−0.80) | 0 / 3 / 10 |
| V3 9+1 | +61.0 | +0.147 | 415 | 62% | +1.4 | −9.9 | +26.2 | 57% | 0.32 | +9.4 | +51.7 | +5.6 (1.64) | 13 / 0 (1 seat) |
| V1b breadth too | +64.9 | +0.172 | 378 | 69% | +0.9 | −8.0 | +28.3 | 56% | 0.70 | +2.4 | +62.5 | +9.5 (0.68) | 2 / 10 / 1 |

### Window 2: 11-19..12-18 (21 sessions: 10 up, 11 down/flat)

| Variant | Total R | Avg R | Trades | Green % | Median day | Worst day | w/o best day | Day t | Up-day R | Down-day R | Diff vs V0 (t) | Nights 0/1/2 filled |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 today | −55.2 | −0.062 | 892 | 48% | −0.6 | −60.5 | −90.0 | −0.62 | −83.3 | +28.1 | — | — |
| V1 8+2 | −7.7 | −0.012 | 642 | 52% | +0.3 | −24.2 | −44.4 | −0.85 | −41.1 | +33.4 | +47.5 (1.07) | 21 / 0 / 0 |
| V2 looser (comparison only) | −94.3 | −0.109 | 868 | 43% | −1.8 | −58.7 | −130.9 | −1.40 | −121.1 | +26.9 | −39.1 (−0.49) | 0 / 7 / 14 |
| V3 9+1 | −42.9 | −0.052 | 828 | 52% | +0.9 | −54.4 | −77.7 | −0.63 | −76.6 | +33.8 | +12.3 (1.81) | 21 / 0 (1 seat) |
| V1b breadth too | −5.8 | −0.009 | 673 | 52% | +0.3 | −24.2 | −42.5 | −0.66 | −43.0 | +37.2 | +49.4 (1.12) | 7 / 13 / 1 |

### Window 2 without 11-25 (20 sessions: 9 up, 11 down/flat)

| Variant | Total R | Avg R | Trades | Green % | Median day | Worst day | w/o best day | Day t | Up-day R | Down-day R | Diff vs V0 (t) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 today | +5.4 | +0.006 | 825 | 50% | +0.4 | −24.2 | −29.5 | −0.28 | −22.8 | +28.1 | — |
| V1 8+2 | +11.7 | +0.019 | 615 | 55% | +0.3 | −24.2 | −25.0 | −0.60 | −21.7 | +33.4 | +6.3 (0.37) |
| V2 looser (comparison only) | −74.9 | −0.089 | 841 | 45% | −1.4 | −58.7 | −111.6 | −1.07 | −101.7 | +26.9 | −80.2 (−1.23) |
| V3 9+1 | +11.5 | +0.015 | 766 | 55% | +1.2 | −24.2 | −23.4 | −0.30 | −22.3 | +33.8 | +6.2 (1.76) |
| V1b breadth too | +13.6 | +0.021 | 646 | 55% | +0.3 | −24.2 | −23.1 | −0.40 | −23.6 | +37.2 | +8.3 (0.49) |

Best-day share is not meaningful here: the totals are near zero or negative (V0 +5.4R with a best day worth 6.5× that). The full columns are in `results.csv`.

### Gated longs that ever sat in a reserved seat (11-19..12-18)

**V1 and V3 (the real bar): none.** Since ARENA, the seats V1 gave up (V0's seats 9-10) made −7.6R in total: +5.1R on up days and −12.7R on down days.

**V2 (looser bar, comparison only):**

| Setup | Gate | Account(s) | Nights in seat | R in seat | Up-day R | Down-day R | Trades on down days |
|---|---|---|---|---|---|---|---|
| GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | SPY > +0.25% | gen | 6 (12-04..12-11) | −39.7 | −38.4 | −1.2 | 4 |
| GEN-261021-02-BarRngATRge0p14-PDLdistlem0p045-OPEN-SPYgt0p5-t1s1-long | SPY > +0.5% | gen | 4 (11-19..11-24, pre-ARENA) | −44.7 | −44.7 | 0.0 | 0 |
| GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | QQQ > +0.6% | explore1, primary | 17 (11-19..12-14) | −1.6 | +3.8 | −5.3 | 13 |
| GEN-261125-05-RSI2ge100-PDLdistlem0p043-SMA20slopelem0p45-LAM-SPYgt0p5-holdtr-long | SPY > +0.5% | gen | 4 (12-15..12-18) | +4.1 | +4.1 | 0.0 | 0 |
| GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long | QQQ > +0.3% | gen | 3 (12-14..12-16) | −0.8 | −0.8 | 0.0 | 0 |
| GEN-261205-07-RSIslopelem14-OPEN-SPYgt0p5-hold-long | SPY > +0.5% | livelab | 1 (12-18) | −3.9 | −3.9 | 0.0 | 0 |

V2's reserved seats since ARENA: **−44.9R in total, −38.3R on up days, −6.6R on down days (17 down-day trades)**. Over 11-19..12-18: −86.6R.

**V1b (breadth-up counted):**

| Setup | Account(s) | Nights in seat | R in seat | Up-day R | Down-day R | Trades on down days |
|---|---|---|---|---|---|---|
| GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | gen, livelab | 14 (11-27..12-18) | +1.9 | −1.9 | +3.8 | 5 |
| GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | — | 1 (12-18) | 0.0 (no trades) | — | — | 0 |

For the pick after 12-18 (session 12-21), V1b would seat GEN-261022-02 only (avg R w/o best day +0.006). GEN-261023-02 has just slipped below the bar (−0.006).

### What the reserved seats cost on down days

- **V1 / V3:** nothing. The seats were empty, so nothing traded on down days.
- **V2:** −6.6R on 17 down-day trades since ARENA, mostly GEN-261028-05. The bigger cost was on up days.
- **V1b:** +3.8R on down days (5 trades).

The up-gated longs mostly sit out down days, as expected, so the down-day cost is small. The damage came on the up days they were meant to win.

## Why no gated long passes the bar (current full records, to 12-18)

Of the 33 index-up gated longs, 24 have ≥ 20 live trades (3 of them Graveyard origin). **All 24 have avg R w/o best day ≤ 0.** The best C20 scores:

| Setup | Trades | Total R | Avg R | Avg R w/o best day |
|---|---|---|---|---|
| GEN-261205-07 (SPY > 0.5%) | 42 | +15.5 | +0.37 | −0.49 |
| GEN-261125-05 (SPY > 0.5%) | 199 | +22.9 | +0.12 | −0.09 |
| GEN-261205-17 (SPY > 0.25%) | 42 | −1.4 | −0.03 | −0.65 |
| GEN-261028-05 (QQQ > 0.6%) | 56 | −2.5 | −0.05 | −0.25 |

This answers the owner's earlier question ("what is the harm in including setups that thrive on up days?"). So far the ones we have don't thrive on up days in general. They thrive on one or two big up days. On the other up days they lose.

## How big a sample would a verdict need?

- **V1 / V3 (the real bar):** the long-seats idea can't be judged at all yet. The seats were never filled, so there is no long-seat sample. A verdict first needs gated longs that pass the bar, then roughly 20+ sessions with a seat filled and both up and down days in the mix.
- **The "smaller group" side effect:** at the observed spread it would take about 20-26 sessions (V3) to 70-570 sessions (V1) to reach t = 2. It was not pre-registered as a question, and with 5 configurations tried one |t| ≈ 1.6-1.8 is unremarkable.
- **V2's loss:** reaching t = 2 would take about 53-344 sessions, depending on the window.
- **Overall:** every day t is below 2 and every paired t is below 2. 13 and 20-21 sessions are a tiny sample.

## Is it hindsight? Guardrail context (rule 26)

- **Not a day-type switch.** This is a fixed seat reservation, not a classifier that turns things on or off by day type. "Market-gated" comes from each setup's own rules, which are already checked live, not from its results. Seat eligibility uses only lots before each night. So the selection itself is not hindsight.
- **Not a live filter from short samples.** It adds no new per-setup filter. It reserves room for setups that already carry their own gate.
- **The hindsight risk is in reading V1 / V3's gains.** They come only from dropping V0's seats 9-10. "Use a top 8" is not what was tested, and picking it now because seats 9-10 happened to lose (mostly L3-gap-slope-fromopen-FD on 11-25) would be choosing a rule after seeing the answer.

## Rule / config changes inside the windows (research/ledger.jsonl effective dates)

- **Window 1 (12-02..12-18):**
  - 12-02 ARENA-U2, HS-SCALE-SHOCK, ARENA-MAP, TOP30, T1X2, SR1202
  - 12-03 HALT-SCALE-1202, ROT-B4, Gen weekly batch, OPT-EMAIL
  - 12-07 FRIDAY-1204, L3-COPIES, SEATFILL-1204 (+FIX), SEATFILL-1206, GY-ARCHIVE-1206, Gen extra batch
  - 12-09 ROT-B5
  - 12-10 SEATFILL-1209
  - 12-11 OPS-POLL-A1210
  - 12-14 FRIDAY-1211
  - 12-15 GENMOVE-1214, ROT-B6, OPS-POLL-A1214, GEN-BATCH-10
  - 12-17 ST1-REVIVE, WBDEPLOY-1216
  - Reporting only: MARKS-DROP3, BAR-LEVELS-30-15
- **Window 2 adds (11-19..12-01):**
  - 11-19 C3-NS5, C3-EXIT100, C3-ROT, C3-WB5, GY-ARCHIVE-20, DQ-P4, U9-TGT, U9-ETB
  - 11-20 ultimate_1119 admissions, BATCH trim, GY-FOOTRACE, rotation block 2
  - 11-23 BRAKE-BURST, BRAKE-WATCHDOG, ST7-MOVE, Remedy-Q, beginner_1120, Friday review 11-20
  - 11-27 ROT-B3, GYH V1+V3, Gen seed
  - 11-30 ETF-STOP50, Friday review 11-27
- Before 12-02 the accounts ran under the old Primary / On Deck sizing and halt rules, with no −2R per-setup stop in the testing accounts. That is part of why 11-25 was so large.

## Files

- `run.py`: the study. Run it from a checkout of `claude/intraday-trading-system-witis4` with this folder and `research/repick_cadence_1218/` copied in: `python research/longseats_1218/run.py [--trades lots.pkl]`. It reads the mcf-data* journals read-only and imports the repick study's helpers.
- `results.csv`: every variant × window. Includes trades, median day, best-day share, paired t, sessions for t = 2, nights 0/1/2 filled, reserved and displaced R by up / down day.
- `daily.csv`: per-session R and the reserved members for every run.
- `seats.csv`: every gated long that sat in a reserved seat.
- `gated.json`: the gated-long universe with the evidence for each gate, and the groups for 12-16..12-21.

Configurations tried: 5 (V0, V1, V2, V3, V1b), 3 scoring windows. Engine: Live lots, walk-forward re-selection.

Educational only — not financial advice.
