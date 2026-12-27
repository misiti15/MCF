# Kestrel KNOWLEDGE — what MCF has learned (compact memory)

*Educational only — not financial advice.* Seeded 2026-12-26. One lesson per line, each with its source. Keep ≤ ~600
lines: when a lesson is superseded, edit or delete the line (say what replaced it) rather than add a contradiction.
Numbers are Live (paper) after LR8 costs unless the line names another source (docs/GLOSSARY.md terms).

## 1. The goal and how progress is judged
- North star: find intraday moves across 3,000+ names, long and short, before they happen, in high numbers, and turn
  them into setups; Move Hunt + capture rate; "every day is a winning day in some way". (docs/BDI_CHARTER.md)
- While the per-lot edge is negative, progress = Stage 1: no day worse than ~−20R, 20-session floor ≥ −40R, median day
  > −2R, R per lot trending up with its day t. Green days are not judged yet. (docs/RESEARCH_RULES.md rule 41)
- Testing H (ex-Primary) is the scoreboard; arena / Graveyard totals are never a verdict on MCF. (CLAUDE.md 2026-11-20)
- Since ARENA (12-02) every account except the Graveyard runs one rulebook: 1R = 0.125% equity, −2R per-setup daily
  stop on closed R, −20R halt, SHOCK-V, cost filter 0.15R. Results straddling 12-02 mix rule regimes. (CLAUDE.md ARENA;
  ledger 2026-12-02-arena-*)

## 2. The hard facts about edge and cost
- MarcoFlow lost in every clean era (2,123 paper trades, 31.8% wins); a signal's win rate is not the trade's: ~0.25%
  lost between signal and fill/exit. (MARCOFLOW_CONTEXT.md)
- MarcoFlow's "never-worked" trades (never > +0.15% in favour) lost more than the whole book; winners gave back ~2/3 of
  their peak. (MARCOFLOW_CONTEXT.md)
- ~1.3M intraday configurations (10-10) found no stock-specific edge after costs. (docs/BDI_CHARTER.md purpose;
  research/swarm1010)
- Outside setups: median +0.5 bp gross per trade vs 5.8 bp cost; 54% positive before costs (a coin flip), 21% after;
  fit did not predict check (Spearman −0.16). (research/outsider_1222/REPORT.md)
- Early MCF Live: 28,097 trades at −0.125R after costs (−3,500R), 3 of 33 sessions green. (research/outsider_1120)
- LR8 charges ~0.029R per trade more than the tape shows in all 18 account/size/time groups — conservative on paper;
  real-money cost unknown because paper copies the quote. (research/explorer/2026-12-24-A-cost-audit)
- LR8 has no size term: at 10x today's size 12% of entries would exceed the displayed quote (70% at 50x). (explorer
  TOPICS A21 from A5)
- Paper fills at the NBBO with no impact, queue or borrow fee: paper P/L is an upper bound. (docs/RESEARCH.md §2)
- Published intraday edges win 17-55% and make money on payoff; a 90% win rate implies negative skew. (docs/RESEARCH.md §3)
- Gap mechanisms made −0.008R/trade live vs −0.140R for the rest (7/20 vs 4/115 robust); 89 unconditioned GEN setups
  lost −776R → mechanism + day-type condition required on new setups. (docs/BDI_CHARTER.md C3-MECH)

## 3. What works (as far as it goes)
- Primary 10-06..11-19: only the three gap-down shorts made money (L3-gap-slope-fromopen-FD, RW3-FD, RW5-FD: 530
  trades +73.4R; other 24 setups −161R) — and they rest on two days (−9.7R without 10-22 and 11-12). (research/
  whatworks_1120/REPORT.md)
- The spread ≤ 25%-of-stop gate is the strongest filter: blocked −0.41R vs taken −0.12R (t −4.16). (PROT-01,
  docs/PROTECTED.md)
- Wider short stops beat tight ones (−0.187 / −0.074 / −0.045 by tercile; 40 of 64 setups better wide). (PROT-10)
- The money in the gap-down core is earned before 13:00 (+0.207 vs −0.148 after). (PROT-08)
- The "extension" conditions matter: RW3 without RSI5 > 80 lost −0.148 on 488. (PROT-09)
- Brakes (−2R latch, −20R halt, caps, twin block) are insurance, ~neutral on R. (whatworks_1120 #4)
- The research process that works: strict pre-declared costs-in swarms (6 of 12 positive live); volume sources
  (Generator, CWT, NS, MarcoFlow MF) went 0-3 positive of 11-64 each. (whatworks_1120 #3; PROT-04, PROT-17)
- Of published setups, ORB-15 on stocks in play (stop at the far side of the range) and gap-and-go met the top-10 live
  standard in the beginner study. (research/beginner_1120)
- Exits: hold to the set stop / target. 0 of 3,836 exit/lock rules, 0 of 18,144 break-even rules and riding to 15:55
  (−0.004R) changed nothing for the better. (giveback_1119, owner1120 BE-NO, tod_1216)
- Since ARENA (12-02..12-24, 17 sessions, 6,966 arena lots) the loss rate is −0.027R per lot against −0.173 before
  (before costs +0.005 vs −0.124); worst arena day −125R vs −1,202R; account-days at −20R or worse 5.9% vs 27.9%;
  Testing H has no day worse than −13R (6 of 40 before). Risk is contained; edge is not found. (fable_review_1226/
  STRENGTHS.md §1)
- The −2R per-setup stop saved 32.5R net 12-03..12-24; keep as is. (bdi/sat_1226 §3)
- The books pay when the tide matches the side (shorts on SPY-down days +0.238R per lot, longs on up days +0.134,
  since ARENA) and lose on the other side; market-adjusted, every cell is negative: tide, not picking. (STRENGTHS §6)
- Watch list, not contenders: GEN-261019-10 FlowShift PM short (positive before and after 12-02, raw and
  market-adjusted), RW6-ns2-up3-short-FD, GEN-261029-06, GEN-261020-09 (adjusted only). (STRENGTHS §7)

## 4. Who moves vs which way (the Move Hunt core)
- WHO moves is visible at 09:50: earnings day (~12x), a wide 09:30-09:50 range (~4x), gap, volume surge and ATR% pick
  the top-25 movers 2-17x better than chance. WHICH WAY is ~1.2 : 1 at best. (research/movehunt_1209/REPORT.md)
- A simple 09:50 score finds 23% of the day's biggest movers in 50 names (random ~4-5%). (research/movehunt_1127)
- Big-mover features at 09:50 incl. premarket: PASS for size, not direction. (research/overnight_1207/OV-06)
- Speed / stretch / volume predict big moves (AUC 0.73-0.77) but not direction. (research/turns_1130)
- Entry triggers add nothing over a random bar in the same names (89/90 opening-drive configs lost to random); fixed
  0.25-ATR lab exits cut 1-ATR moves short. (movehunt_1209)
- Live capture of catalogue moves was ~5.5% (58 of 1,050, 11-02..12-03); finalists would lift it to ~14% at a loss.
  (movehunt_1209)
- Direction of 09:50 big movers / news gaps: FAIL. SPY direction at 12:00: FAIL beyond drift. (gapnews_1127, pmdir_1127)
- Two Move Hunt leads alive: earnings gap-down opening-range-break short (needs SSR-aware fills, dated borrow, owner
  call on the earnings blackout) and the SX4 lone-mover short (forward only). (movehunt_1209)
- 64% of tradable top moves decide by 09:45, but entries stay ≥ 09:50 (owner rule); study what is knowable then.
  (docs/BDI_CHARTER.md C3-MECH)
- Big event gaps (earnings/news ≥ 5% with extreme early volume) move 10-30x the cost — the one outside family worth
  more work; s51 +154 bp on 39 trades, t 1.45, half from one day. B6 then FAILED on 2,850 trades (2016-2026, dead
  tickers in). (outsider_1222; explorer 2026-12-24-B-earnings-gap)

## 5. Families and ideas that failed (do not repeat without a new mechanism)
- Up-day long mechanisms: 0/16 and 0 of 3,358 configs. (upday_1127, upday_1218)
- Up-day shorts: the 6 profitable pool shorts were a few market-reversal days; no factor makes an up-day short pay.
  (explorer 2026-12-23-B-upday-short-edge)
- Tradable-short recheck: 2 of 111 pool shorts survive on ETB common stock, both fail 2021-24 (all 111: 0.000R before,
  −0.128R after costs) — the picking years, not funds or fills. (explorer 2026-12-26-B-tradable-shorts)
- Sector leaders vs laggards −1.25 bp/day; failed-morning followers −2.8 bp; spike-reversal give-back 2.8 bp vs 2.2 bp
  cost (t 0.73); flat-day behaviours +0.2 / +0.8 / −0.4 bp vs a 9 bp cost. (explorer B4, B5, B11, B14)
- Signal pile-ups: SPY +5.5 bp the setups' way next hour 2021-24 (t 2.26) but +0.7 bp in 2023-24; both SPY trades lost.
  (explorer 2026-12-25-B-signal-pileups)
- Stock vs sector-ETF residual reversion: fails, costs. (pairs_1127, residmap_1127)
- Index open-dip family on 10 years: no robust region; forward dip-day FAIL. (idxdip_1127, fwd_dipday_1222)
- Opening drive 09:35-09:45 entries: not worth the extra cost. (opendrive_1127)
- Regime / Compass on-off switches: 0/74. Live per-setup condition filters from short samples: 0/31, 8 made it worse.
  (regime_switch; rule 26 STOP2-2)
- Structural entry caps in Primary cost L3 −2.8 to −31.6R. (rule 26 STOP2-1)
- Crypto (BTC → lagging alts +38 bp/1h before costs): costs kill every setup. (crypto_found, crypto_r1-r3)
- Options as an MCF overlay: 0 of 206 cells. (options_1206)
- Order flow from SIP trades + quotes (OFI, trade-sign imbalance, micro-price): FAIL. (steady_1201/round6)
- Honest 3-6 indicator rule stacks incl. Hurst/entropy/everything-stack: 0/5, lose after costs. (steady_1201/rules,
  round7)
- Spread-across-days filter in the generator: 0 of 925 profitable random setups pass. (explorer 2026-12-23-B-spread-filter)
- Workbench copies / CWT14 / heat-fade / NS: return only through a mechanism change. (PROT-17)

## 6. Prediction and models (lane M)
- Hunch v2 CMB2 met its thin ship bar: 52.10% vs 51.60% always-down on 20 untouched sessions (+0.50 pp, day t 1.24);
  top-40 names per bar +1.26 pp (t 3.5); much of it is bid-ask bounce — label accuracy, not a trading edge. Helped:
  inside-bar micro inputs, beta/peer-residual reversal, index lead-lag, per-ticker intercept; regime switches and
  calibration layers did not. (research/hunch/v2_1209/REPORT.md)
- Meta-label gate on MCF's setups: 0/8; walk-forward AUC 0.49-0.53; MCF's own signals (Compass, setup agreement, C20,
  big-move inputs, heat) add nothing. (research/steady_1201/round5)
- Pooled ML trading model on bars: 0/8, none close. (research/steady_1201/model)
- Calling a setup's future at session 15/20: every method incl. b4 ML = "call everything REMOVE" (5/6, 6/6); too few
  setups with 33+ sessions (6 TEST); re-run late Jan/Feb 2027 with ~40. (research/factory_tier_1220/NOTES.md)
- A live record predicts little: pre-ARENA slope −0.06 (R² 0.002); "ignore the record" (prior ≈ −0.10) fits best;
  after ARENA slope +0.28, k ≈ 530, prior ≈ 0 — too young. k = 150 is too soft. (research/decay_1222/NOTES.md)
- Composite score of all testing ranks the most-vetted setups modestly better: +0.36 at 5 live days → +0.22 at 15.
  (research/composite_1219)
- Rookie top-10% cards are no better later than the bottom half. (research/rookie_1219)
- **Kestrel-M v0** (47,822 Live lots, 36 OOS sessions): no lift — per-session rank corr +0.015 (t 0.59), top-decile gap
  +0.003R (t 0.05), = baselines = random; p_win sorts win RATE (42% → 53%) but not R; Brier skill −4.5%.
  (research/kestrel/model/V0_RESULTS.md)
- **Leak lesson (corrected 12-26):** `trades.meta` is NOT rewritten: its entry fields are present on 100% of lots for
  every exit reason. The exit step APPENDS tokens (`;touch_fill` = target fill, `;costs=lr8`, `;exit_parts=`), and a
  parse cut at one suffix (or none) fails on exactly the target fills, so "missing" = "hit its target". Parse with
  `mcf.research.meta.entry_meta` (or cut at the first `;` after the JSON), or use `signals.info`. 35 scripts checked:
  1 old trap (bdi/eu1103/open/latency.py), Kestrel-M v0 fixed. (fable_review_1226/out/meta_*.txt; replaces the
  "rewritten at exits" wording of PLAN.md addendum A)
- Off-live sources get 0 ranking weight (SRCV1); 2,000 screen trades are not 275 live trades. (CLAUDE.md effective
  sessions; research/src_value)

## 7. Process and measurement lessons
- Verdict clock: median ~21 sessions from seat to verdict; slow setups are slow because signals are rare (none on 77%
  of days); live information, not ideas, is the bottleneck. (explorer A8, A10; accel_1222)
- 58% of seat-sessions are silent; account placement can add at most ~1.5% active days; the silence is real (1.15% of
  no-signal setup-days hid a trigger). (explorer A1, A11)
- No entry rule was shown to block money-making signals; the spread rules block losers (−0.17R, −0.30R per signal).
  (explorer 2026-12-25-A-signal-funnel)
- Replay / FASTSIG match ~90-94% with 5-14% extra trades; replay is a filter, never a record (rule 21). (fastval_1222,
  explorer A2)
- 12 of 13 positive records at verdict day leaned on one big day; 179/200 pool setups have best-day share ≥ 50%.
  (explorer A36 note, B3)
- Good-average-day vs bad-average-trade can differ in sign (B14 plunge): always show both averages. (explorer B14/B55)
- Data gaps to respect: half-day bar files 12-02 / 12-15, borrow records missing on 5 of 17 sessions, 38 Compass marks
  lost, Testing B 12-14 bar holes; Alpaca's asset list omits ~3,159 dead tickers that still have bars (survivorship).
  (explorer A17, A26, A49, B29)
- 2025-04-03..04-11 made most older-period winners; re-score without it before believing a 2-year result. (explorer
  B18, B25)
- Multiple testing: count every configuration; bar t ≥ max(1.5, √(2 ln N)); rank by total R not avg R (PBO 0.74 vs
  0.24). (swarm1010; rule 33)
- Running research configuration count passed ~80,700 by 12-06 (+66,000 GEN pool). (options_hold_1206; gen_pool_1222)
- Market-adjusted R (lot R minus side × beta × SPY over the holding minutes; `mcf/analytics/madj.py`) is the faster
  score: sessions to see +0.05R per lot fall ~~25 → 9 (arena), ~120 → 15-20 (one side), median setup 361 → 237~~ 50 → 18 (arena), ~230 → 31-40 (one side), median setup 708 → 465 (80% power, per-symbol prior-session beta with leveraged / inverse ETF prior; corrected 12-27); the
  long/short daily link falls −0.87 → −0.37. On it the arena is ~~−0.072R~~ −0.069R per lot (day t −3.95) since ARENA: the market
  added ~~+0.045R~~ +0.042R per lot by luck of the tape (its day t 0.2-0.3). Use it for every pooled verdict. (KQ-09,
  fable_review_1226/out/madj_out.txt)
- Positive control: with today's gates a true +0.20R setup passes path-to-live step 1 within 60 sessions 30-39% of
  the time (120: 51-66%) and is sent to the Graveyard first 1-2%; a +0.05R one is retired first 20-29%; a no-edge one
  passes 2-3% by 60 sessions. The gate is sound and slow for small edges: aim at ≥ 0.20R. (KQ-11,
  fable_review_1226/out/positive_control_out.txt)
- `sessions_needed(sd of the per-day mean, edge)` and `detectable_edge` in `mcf/analytics/madj.py` are the shared
  minimum-detectable-effect calculator; quote one of them with every verdict. (KQ-06)

## 8. Data rules
- Live journals: `git show origin/mcf-data*:journal.db`, run_id 1, kind 'paper', closed lots; LR8 via
  `mcf.costs.cost_r_lr8`; identical signals across accounts count once (strategy|symbol|date|HH:MM). (research/
  decay_1222/load.py)
- Never read the locked block 2024-11-01..2025-02-28. (RESEARCH_RULES rule 19)
- Alpaca: SIP feed, GET only, keys from the environment, never printed; IEX volume is ~2-4% of the tape — never use it
  for RVOL/ADV. (MARCOFLOW_CONTEXT.md; docs/RESEARCH.md §2)
- MarcoFlow: read-only via mcf/marcoflow.py; never tick/heartbeat/secret endpoints. (CLAUDE.md)
- Source labels exactly: Live, Shadow, Session replay, 2-year backtest, 2-year screen, 2-year replay. (docs/GLOSSARY.md)
- Easy-to-borrow short universe in every research screen (live shorts are ETB-gated; L3 shorts 56-60% ETB-blocked).
  (RESEARCH_RULES rule 28)
- Alpaca news history starts 2026-04-29 in this account. (research/earnings_cal_1222)

## Open questions Kestrel is chasing
1. **Size is predictable, direction is not** — can a move-size forecast (who moves, how far) be turned into a setup
   whose direction comes from a mechanism rather than a guess? (lanes H, M: KM-08, KH-01, KH-05)
2. Is there any entry-time information in MCF's own lots once the stop/target geometry is removed (move label instead
   of R)? (KM-01, KM-02, KM-05)
3. Can a within-setup ranker help any setup without becoming a short-sample filter (report only)? (KM-03)
4. Do catalysts that arrive DURING the session (news, filings, crypto shocks) give direction that pre-open
   catalysts did not? (KH-02, KH-03, KH-07)
5. Can we forecast how many big moves a day will have (move-rich days) without a day-type switch? (KH-08)
6. Are our t-stats honest given shared days across setups, and how many leaderboard records survive a haircut?
   (KQ-02, KQ-03, KQ-06)
7. Up-day shorts (owner 12-22): what do the catalogue's big down-moves on up days have in common at 09:50/10:30? (KH-06)
