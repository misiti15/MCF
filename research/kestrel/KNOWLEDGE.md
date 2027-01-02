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
- 2026-12-28: "After LR8" on bar prints leaves out the spread (LR8 sits on top of paper fills that already pay the
  quote), and LR8-strict (1 cent a side) is right within ~2 bp only for penny-spread names under ~$30; above ~$50 it
  is 1.5-6x too low (COIN 4.8 bp charged / 15.8 measured, HUT 6.0 / 35.7, HOOD 5.6 / 8.6, MSTR 5.3 / 9.8). Crypto
  stocks: measured round trip (quote crossing + LR8) 18-19 bp vs 14 charged as LR8-strict and 6.7 as LR8; spread in
  bp does not shrink with price. In a bar study state a trade "at the quote" too. (Alpaca SIP quotes sample, 160
  holdout events, 2026-06..12; kestrel/runs/2026-12-28-KH-crypto-equity-lead/SKEPTIC_COSTS.md F1)
- 2026-12-30: Broad universe at the 09:51 entry (price $5+, ATR 1%+, $75M+ a day; repeat-mover names, which price and
  borrow like any eligible name): quoted spread 21-23 bp mean, 15-16 bp median, 48-52 bp at the 90th percentile, and
  about half that at 11:21 on the same names (12.3 / 8.6 bp). Crossing in and out + LR8 = about 21 bp against 3.6 bp
  (LR8) and 7.5 bp (LR8-strict) charged. LR8-strict falls with price (29 bp at $5-10, 3.9 bp at $250+) while the
  measured round trip does not (28 bp and 26 bp; lowest 15 bp at $20-50). With 1R = 0.25 x ATR14 (about 88 bp) a
  round trip is 0.21R. 37-39% of 09:51 entries fail the live spread gate (30 bp or 25% of the stop); passing entries
  average 10.3 bp (Live journals 9.3 bp). The displayed offer is about one MCF position. (Alpaca SIP quotes sample,
  4,422 name-sessions, 201 sessions, 2025-04..2026-12; kestrel/runs/2026-12-30-KH-repeat-movers/SKEPTIC_COSTS.md F1, F3)
- 2026-12-30: Noon and the close are cheaper than the open but not free: the 50 names a 12:00 who-moves ranker picks
  quote 13.9 bp mean / 9.8 median at 12:01 (0.15R at 1R = 0.25 x ATR14) and 10.4 bp at 15:55; other eligible names
  10.1 / 7.8 bp (paired +3.86 bp, 141 sessions, day t 8.2). Round-trip crossing 12.2 bp. A bar-study cost must be the
  charge per trade WITH the stop's slip: 0.064R LR8, 0.125R LR8-strict, 0.188R at the quote, 0.310R shadow fills B
  (no-stop levels 0.043 / 0.091 / 0.17R; real = 4.3x LR8, 2.0x LR8-strict). The 12:01 open print is the mid; a market
  order is 6.6-7.1 bp worse. 18.6% of the list fails the live spread gate (other names 8.8%). Break-even side accuracy
  with a 1R stop: 52.9% LR8, 56.2% LR8-strict, 59.5% at the quote, 66% shadow fills B. Displayed quote size changes
  unit (round lots to shares) inside 2025-26: no depth claim without a unit check. (Alpaca SIP quotes sample, 4,344
  name-sessions, 181 sessions; kestrel/runs/2026-12-30-KH-afternoon-movers/SKEPTIC_COSTS.md §2-3, §6)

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
- 2026-12-27: HOW FAR a liquid stock travels in the next 60 minutes is forecastable all day (forecast scoring on
  bars, not a trade or stop result): a HAR blend (yesterday / 5 / 20 sessions / today-so-far realised variance + the
  stock's own usual range for that hour) has 22.25% lower QLIKE than time-scaled ATR14 on 115 locked sessions
  2026-07-09..12-23 (2-year history bars + Live session bars; gate t 9.3; fair size 19-21% with a fresh ATR14 level;
  5 of 5 times, 3 of 3 liquidity thirds, both tiers; best day 3.3%); it also sorts stocks better (rank corr 0.826 vs
  0.790) and is larger on traded names (24.8%). KQ-01 PASS. (kestrel/runs/2026-12-27-KQ-vol-forecast/NOTES.md)
- 2026-12-27: One constant x ATR14 misprices the clock: the typical next-hour range is 0.40 / 0.30 / 0.23 / 0.18 /
  0.19 x ATR14 at 09:50 / 10:30 / 11:30 / 13:00 / 14:30, so 0.25 x ATR14 is ~0.6 of the coming hour at 09:50 and ~1.4
  at 13:00 (Live lots: 1.26R vs 0.77R). Of HAR's 39.6% gain over one-constant ATR14: clock 54%, own-hour profile 12%,
  opening range 13%, slope 2%, HAR itself 19% (11.1% over "ATR14 + own hour + opening range", t 9.8; 2.4% at 09:50).
  (kestrel/runs/2026-12-27-KQ-vol-forecast/NOTES.md, SKEPTIC_2.md)
- 2026-12-27: Range estimators: 5-minute bars over the last 60 minutes beat every 1-minute version (27% of 1-minute
  bars have high = low); Parkinson >= Garman-Klass > Rogers-Satchell; 12 of 22 fixed formulas lost to time-scaled
  ATR14. Parkinson / Garman-Klass add nothing at 09:50 and only 8.4% (t 3.4) / 5.4% (t 2.2) over the harder baseline;
  a third to half of their gain is the whole market's level that day. (kestrel/runs/2026-12-27-KQ-vol-forecast/NOTES.md)
- 2026-12-28: A mid-session company headline (Alpaca / fiscal.ai feed, first item of the day stamped 09:50-15:00,
  move already >= 0.10 ATR) adds NOTHING to an equal-size no-news move at the same minute: 60-min excess −0.0003 ATR
  on 2-year history bars (1,842 events, 93 sessions 2026-05-14..09-30, w/o top 2 days −0.0023, day t −0.08) and
  +0.0017 ATR on Live session bars (1,032 events, 53 sessions 2026-10-06..12-23, w/o top 2 −0.0044, day t +0.36;
  scored once); anything above ~0.006 ATR (2 bp) is ruled out; no headline type, side, size, batch hour or 5-min
  delay differs. Followed for 60 min it is −0.079R / −0.085R after LR8-strict (6.5 bp = 0.084R), the same as the
  no-news controls; before costs +1.6 / +0.9 bp. KH-02 FAIL (bar study, 422 configurations). (kestrel/runs/2026-12-28-KH-midsession-news/NOTES.md)
- 2026-12-28: Mid-session headlines do not flag the day's movers in advance: a headline came before the bulk of the
  move for 0.34 (DEV) / 0.23 (holdout) of the 50 daily catalogue movers, at or below chance; 31 of 50 moves start
  before 10:30 while 60% of headline events sit in the 14:00 batch, and 76% of headline-mover pairs have the
  headline after the move's extreme. The recall is in the news BEFORE the first decision (30.9% of movers vs 24.9%
  of other names had an earlier item, day t 5.8; descriptive, KH-10). (kestrel/runs/2026-12-28-KH-midsession-news/ANALYST_B.md §2, HOLDOUT.md §5)
- 2026-12-28: Lead only (DEV, post-hoc, not scored on the holdout): a headline name is ~1.3x as likely as an
  equal-move no-news name to be a top-50 mover of the NEXT 90 minutes (4.69% vs 3.57%, 4,610 events, 93 sessions,
  w/o top 2 days +0.92 pts, day t 2.86; t 1.63 once turnover is matched), in no direction. KH-11.
  (kestrel/runs/2026-12-28-KH-midsession-news/SKEPTIC_STATS.md §6)
- 2026-12-28: A bitcoin shock marks a nearby big move in a crypto stock but not its direction: same-direction
  3-sigma IBIT minutes flagged 94 of 255 crypto-stock catalogue moves vs 65.6 expected from random minutes of the
  same sessions (DEV, p < 0.001) and 51 of 97 vs 28.8 (holdout, p 0.0005), while opposite-direction shocks flagged
  91 and 46; in the 30 min BEFORE a move starts: 18 same vs 31 opposite, 20 vs 21. Crypto stocks are < 2% of the
  day's 50 movers (0.7-0.9 a session); precision lift nil (−0.18 / +0.10 pts). Catalogue overlap 57.7% (INFRA):
  descriptive. KH-15. (kestrel/runs/2026-12-28-KH-crypto-equity-lead/SKEPTIC_STATS.md F7; NOTES.md §5)
- 2026-12-30: Repeat movers are real: a name on the (rebuilt) catalogue in the last 5 sessions makes today's list
  6.50% vs 4.34% on DEV (51,414 name-sessions, 280 sessions, ratio 1.50) and 6.52% vs 3.98% on the holdout (26,658,
  141 sessions, ratio 1.64, day t 11.6; 8.5-10 with carry; ratio 1.54 on 2-year history bars, 1.80 on Live session
  bars). Yesterday's list (about 45 names) 10.9-11.1% (ratio 2.5-2.8), fading by lag to 1.2 at 5 sessions; 2
  appearances 8-9%; 3+ 15-19% (3-4 names a session, 40-45% not shortable). Recent, not a name type (a membership
  21-25 sessions ago gives 1.01); not earnings; holds on the stored Live Move Hunt list (ratio 2.0, 20 sessions). The
  189-name repeat list holds 26.5% of the day's movers (13 of 50 vs 8 by chance). Bar study. (kestrel/runs/2026-12-30-KH-repeat-movers/NOTES.md §2, §5)
- 2026-12-30: ...but it is not a 09:50 ranker feature and has no side. Added to a nine-fact 09:50 logistic, the flags
  change recall@50 by −0.03 points (DEV, 175 sessions, t −0.13) and −0.19 (holdout, 141 sessions, t −0.74; floor
  +1.0); best post-hoc rescue +0.80 (trees, 53 Live session-bar sessions, t 2.5; KH-17). The 09:50 facts (opening
  range, opening volume, gap) carry 52-66% of the lift; the rest (holdout +1.23 points, t 5.0 with carry) sits in
  names ranked 401+, a 3% hit rate. Direction relative to the prior catalogue move: excess over matched names
  +0.0004 ATR (DEV, 51,385 events) and −0.0019 (holdout, 26,640 events, day t −0.57), power to see 0.033R; 13.4% of
  the day's moves are on a repeat name on its prior side and 13.4% against it; 0 of 12 direction cells passed.
  Traded with the prior side: −0.11 to −0.17R after LR8-strict, −0.26 to −0.29R at the quote; the reverse loses too.
  KH-04 FAIL (bar study, 442 configurations). (kestrel/runs/2026-12-30-KH-repeat-movers/NOTES.md §2-3)
- 2026-12-30: Lead only (post-hoc, one fixed setting): boosted trees on the same nine 09:50 facts find more movers in
  50 names than the logistic: +2.62 points recall@50 on DEV (175 sessions, day t 6.4) and +1.25 on the holdout (141
  sessions, w/o top 2 days +1.04, t 3.4). Who only. KH-21. (kestrel/runs/2026-12-30-KH-repeat-movers/SKEPTIC_STATS.md §5)
- 2026-12-30: At 12:00 a 50-name who-moves list holds 27.6% of the afternoon's 50 movers (12.3 of 45.3 a session; best
  90-minute move from 12:00, 25 a side, ATR units) against 20.9% for the nine 09:50 facts carried forward: +6.67
  points recall@50 on the holdout (158,076 name-sessions, 141 sessions, w/o best day +6.36, w/o top 2 +6.19, best-day
  share 5%, day t 11.2, 9.2-9.8 with carry; DEV +7.01, 175 sessions; +6.06 on 2-year history bars, +7.67 on Live
  session bars; common stocks only +5.45). Random 4.5%, clock-and-ATR 7.6%, morning range alone 23.8%; 38% in 100
  names, 52% in 200. 77% of the afternoon list are fresh names (not on the morning list); a morning-list name makes it
  21.3% of the time vs 3.3%. Bar study. (kestrel/runs/2026-12-30-KH-afternoon-movers/NOTES.md §2, §4)
- 2026-12-30: ...but the noon list is 'the 09:50 facts + today's range' on names already moving, with no side. Fresh
  movers: +1.31 points (t 2.02 / 1.95, bar 2.04 missed; +0.19 w/o the 10 best days; DEV +0.52). Against a baseline
  FITTED the same way (nine 09:50 facts + four range facts) the 21-fact ranker adds −0.20 (DEV) and +0.78 (holdout, t
  2.5): volume-vs-norm and price-position facts add under 1 point; plain morning range finds 70% of carried movers,
  same as the ranker. About half the gain is a slow name property: today's noon list beats the 09:50 list on the NEXT
  session's afternoon movers by +3.10 points (t 6.3; DEV +1.95) = stale ATR14 unit; on the % label +1.13 (median
  session 0.00). Direction (continue vs reverse the 09:50-12:00 move, 12:01 to close, SPY-hedged, vs 5 matched names):
  −0.0069 ATR (DEV, 8,742 events) and −0.0027 (holdout, 7,040 events, day t −0.42; 0.05 ATR ruled out). Traded either
  way −0.18 to −0.19R at the quote (holdout post-hoc, day t −6). KH-05: WHO PROMISING 'carried names only'
  (measurement), WAY FAIL, TRADE FAIL; 283 configurations. (kestrel/runs/2026-12-30-KH-afternoon-movers/NOTES.md §1-4;
  SKEPTIC_STATS.md §2, §5)
- 2026-12-30: Bar capture overstates tradable capture by about a third: of the 12.3 afternoon movers a noon list
  flags, 9.1 pass the live spread gate and 8.3 remain once down-movers that cannot be market-shorted go (26.0% of
  flagged movers fail the gate vs 16.2% of other listed names: paired +7.9 points, 139 sessions, w/o top 2 +6.6, day t
  3.3). ATR-ranked lists favour names whose ATR is small next to their spread. The flags are not late (2.5% already
  running at noon; 56% of flagged moves start at 13:00 or later), which is why a 12:01 entry with a 1R stop is stopped
  40% of the time even with the side known (ceiling +1.23R before costs). KH-25, KH-28.
  (kestrel/runs/2026-12-30-KH-afternoon-movers/SKEPTIC_COSTS.md §5-6)
- 2026-12-30: Lead only (11 sessions): on 4 of 5 holdout FOMC afternoons the noon list found 8-10% of the movers
  instead of 27.6% (the 6 DEV FOMC sessions were normal). The one place the list visibly stops working; never a
  switch. KH-26. (kestrel/runs/2026-12-30-KH-afternoon-movers/SKEPTIC_STATS.md §4)
- 2026-12-31: The 09:50 who-moves list has no side, tested on the down side directly: 50 names hold 6.3 of the day's
  25 biggest down-movers (anchored at 09:50, ATR units; recall 25.2%, precision 12.6% vs base 2.15%) and 12.1% of the
  same names are on the UP list. Twelve side-aware facts (gap side, 20-minute move side, strength vs SPY and vs the
  sector fund, sector move, VWAP side, prior-day drop, run-up, restriction) add −0.79 points of recall@50 on the
  holdout (164,756 name-sessions, 141 sessions, w/o best day −0.89, w/o top 2 −0.98, day t −1.52; DEV −1.37, 175
  sessions; pooled −1.11, +2.0 excluded at t −5.3): "no lift in any form"; the same at 10:30 (−0.94), on SPY-up
  mornings (−1.62, 47 sessions) and on common stocks (−0.80). Down-movers sit at both ends of every side fact. 0 of 32
  facts separate the down list from the up list. Base rates beside it: yesterday's list scored today 9.1%, prior-close
  facts 11.4%, + the first 20 minutes 26.0% (+14.7 points, t 14.0). KH-06 FAIL (bar study, about 368 configurations).
  (kestrel/runs/2026-12-31-KH-down-moves-up-days/NOTES.md §1-3)
- 2026-12-31: Earnings marks WHO, not WHICH WAY: 20-22% of names that reported since the prior close land in the
  day's 25 down-movers and as many in the 25 up-movers (base 2.1%; n 1,632-1,932, 128-137 holdout sessions,
  decision-time-clean marks; excess per session w/o top 2 +17.4 to +21.7 points, day t 9.5). A bad first reaction
  (under the prior close at 09:49) gives down 18.3% / up 20.0%: −4.67 points on sessions with 3+ marks (836 marks, 66
  sessions, t −1.80 / −2.19), pooled −1.67 (t −1.17); no continuation and no bounce. At 50 names the mark adds 0.00
  points of recall (63% of earnings names are already listed), but inside the list an earnings name is a mover 30%
  a side vs 10% (KH-29). A live-ingested headline since the prior close: 41.6% of down-movers, 30.5% of matched
  controls, 41.0% of up-movers (44 sessions). (kestrel/runs/2026-12-31-KH-down-moves-up-days/NOTES.md §3; SKEPTIC_LEAK.md §4;
  SKEPTIC_STATS.md §2.4-2.5)
- 2026-12-31: Shorting the 09:50 list's shortable names at 09:51 (1R = 0.25 ATR, 90 minutes): +0.013R before costs,
  −0.109R after LR8-strict (5,585 trades, 141 holdout sessions, w/o top 2 −0.127, day t −2.83; DEV −0.182), −0.252R
  at the measured quote (2,248 sampled trades, t −5.79), no better than a matched random short (−0.032R, t −1.14;
  −0.113R vs other shortable names at the quote). Tradable capture is far below bar capture: of 6.3 flagged
  down-movers 5.0 are shortable and only 1.8 pass the live spread gate at 09:51 (1.6 with 1R left): 64% of the hits
  sit in gate-failing names, and precision is 9.3% among gate-passing names vs 15.5% among gate-failing (paired
  −4.5 points, t −3.07; DEV −8.9); break-even needs 24% hits. The 09:51 spread on listed names is 27 bp mean / 19 bp
  median (0.33R of the stop), twice the 11:21 spread; the 09:51 open print is a mid (a market short gets 13 bp
  less). KH-28, KH-31. (kestrel/runs/2026-12-31-KH-down-moves-up-days/SKEPTIC_COSTS.md §2-5; NOTES.md §4)
- 2026-12-31: A company headline before 09:50 (since the prior close) adds nothing to the 09:50 who-moves list: added
  recall@50 over the nine price facts −0.74 points (21.63% vs 22.37%, 239 vs 247 of 1,113 movers; 28,436
  name-sessions, 24 holdout sessions 2026-11-16..12-23, w/o best day −1.06, w/o top 2 −1.38, day t −0.95; DEV +0.45);
  +1.0 is rejected at the plain 5% level (upper bound +0.60); every weight 0.1-2.0 loses recall, a weight fitted on
  the holdout gives −0.72, a random tag of the same width −1.13; the same on 6 baselines and with headlines before
  09:00 only (−1.09). The tag is wide (288 names a session, 24% of liquid names, 5.2% movers vs 20.6% for the list).
  Against names with equal gap / opening range / early volume: +0.73 points (5.10% vs 4.37%, n 6,906, w/o top 2
  +0.47, t 2.02 / 1.77; about +0.5 after the matcher's bias), all of it in names already listed (outside the top 50
  −0.18, n 6,436; in % labels −0.59); non-results headlines +0.24 (t 0.73). Headline names make no larger range after
  09:50 than matched names (−0.012 ATR, t −1.87). Not a newsy-name trait either (5-session-shifted tag −0.49). KH-10
  FAIL in all lanes (bar study on Live session bars + live-ingested news, 153 configurations). (kestrel/runs/2026-12-31-KH-news-before-0950/NOTES.md §3-5; SKEPTIC_STATS.md §4-6)
- 2026-12-31: Results headlines on an off-season block (154 name-sessions, 24 sessions): 32.5% movers vs 11.8% for
  matched controls, but +8.4 points net of the matcher's own placebo (t 1.71 / 1.29) and +7.5 with equal price score
  (n 112, t 1.5); 50 of 52 such movers were already in the price list and 2 of the 62 results names outside it
  moved. Flagged movers pass the 09:51 spread gate less often than unflagged movers (51.3% vs 63.5%, −12.1 points,
  n 641, w/o top 2 −16.2, day t −2.53; Alpaca SIP quotes sample): 7.2 of 14.7 a session pass gate + borrow. KH-29, KH-34.
  (kestrel/runs/2026-12-31-KH-news-before-0950/SKEPTIC_LEAK.md §1; SKEPTIC_STATS.md §1; SKEPTIC_USE.md §3)
- 2027-01-01: The short-sale restriction (10% under the prior close: no short at or under the bid that day and the
  next) is NOT what caps short-side capture on the liquid ATR-ranked 25 down-moves: 4.66 points of move size are
  closed to a MARKET short at each move's best minute (Live session bars, 1,325 rows, 53 sessions, w/o best day
  4.11, w/o top 2 3.79, interval 2.78..6.54; DEV 5.05; 2-year bars 3.66; range 3.7-5.1); 9.6 / 12.6 points sit in
  names restricted at some minute of the move / session. Takeable for a market short: 95.3% restriction only, 89.4%
  with that morning's borrow flag, 85-87% on the stored Live catalogue, but 56% / 38% on %-ranked lists (liquid /
  wider universe, mostly funds). Zero on 28 of 53 days, top 5 days hold 43%, and it follows yesterday's trips
  (r 0.44). The spread gate binds instead: 42.7% of restriction- and borrow-free flagged movers pass it at 09:51
  (Alpaca SIP quotes sample, 110 names), about 2 names a session. Never say '95% takeable' without list, 'market
  short', 'best minute' and 'before the spread gate'. KH-16 lane A FAIL (bar study, 80 pre-registered, 761 rows).
  KH-36..KH-39. (kestrel/runs/2027-01-01-KH-short-restriction-ceiling/NOTES.md §1-2; SKEPTIC_COSTS.md findings 2-5; SKEPTIC_STATS.md F14-F15)
- 2027-01-01: A name that trips the −10% line neither stalls nor keeps falling: next 30 minutes vs matched 7-9.5%
  falls −0.0025 atr14 (1,544 trips, 111 holdout sessions, day t −0.15, interval −0.034..+0.029; with DEV −0.0008,
  −0.021..+0.019, 330 sessions); the same as at a +10% mirror and a −7% placebo where no rule exists; not halts.
  Day 2 (carried names vs near-misses) −0.024 pooled (t −2.17, 407 sessions): small, unsettled. Spreads do not
  widen at the trip (+1.9 bp, t 0.67). KH-16 lane B FAIL. (kestrel/runs/2027-01-01-KH-short-restriction-ceiling/NOTES.md §1, §3; SKEPTIC_STATS.md F6-F12)
- 2027-01-01: Of flagged 09:50 down-movers with 1R left, 16.6% (51 of 300, 52 Live-tier sessions, w/o best day
  15.0, w/o top 2 13.7, best-day share 16%, day t 3.66 vs 5 but 2.08 vs the 10-point bar) were closed to a market
  short at 09:51 under restriction + that broker's morning flag: a level, carried by inverse / leveraged funds (12
  of 13 borrow-only losses). Common stocks 9.2 (t 1.93), no more than the rest of their list (9.0); restriction only
  9.3 / 8.0 / 10.8 on three blocks; base rate of all liquid names 7.9%. Shorting the takeable rows: −0.093R on bar
  open + LR8, −0.287R at the quote (2,038 trades, 52 sessions, w/o top 2 −0.323, t −4.37). Not a correction factor
  for stock short lists. (kestrel/runs/2027-01-01-KH-short-restriction-ceiling/NOTES.md §1 item 5, §5; SKEPTIC_STATS.md F1-F5; SKEPTIC_LEAK.md findings 2-4)

- 2027-01-02: How MANY big moves a session will hold is rankable at 09:50, and the first-20-minute busy-name count
  does it alone: rank correlation with the actual count 0.50 (all names) / 0.64 (stock-specific, SPY removed) on 141
  holdout sessions (88 2-year history bars + 53 Live session bars; bar-built counts, no trade R); a 34-fact ridge
  reaches 0.62 / 0.78 but does not beat that count on error by the bar (MAE ratio 1.000, day t −0.00; 0.899, day t
  1.51, w/o best day and w/o top 2 positive, best-day share 15%). It is not index volatility restated (partial rank
  correlation 0.51 / 0.68 given SPY range facts). Earnings count, FOMC and calendar flags add nothing. KH-08 FAIL by
  the letter (59 configurations, holdout once). A count forecast only: never a switch, sizing dial or cap (rule 26).
  (kestrel/runs/2026-12-31-KH-move-rich-days/NOTES.md §1-§4)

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
- 2026-12-28: Crypto shock → crypto stocks, 1-minute: FAIL. After a 3-sigma IBIT minute after 09:50 the 18 crypto
  stocks (COIN, MSTR, HOOD, miners, treasuries) drift +1.8 bp beyond beta over 15 min on DEV (753 shocks, 254
  sessions, day t +0.91) and +2.0 bp on the holdout (431 / 128, t +0.68; −0.6 bp per shock); 86-91% of the implied
  move is made by the open 2 minutes later, 96-97% by +5 min; 0 of 15 trade-form rows positive after LR8-strict
  (−0.061R to −0.100R; −0.081R to −0.114R at the quote). The one repeating cell (4 sigma, 5 min: +4.8 / +6.3 bp,
  day t +2.69 / +2.27) is a joint bitcoin + SPY jolt (bitcoin-only +1.4 / +1.0 bp, t +0.52 / +0.27), Jun-Sep 2026
  only, 1/4-1/20 of its cost. Ether leg (ETHA) did not hold; spot BTC/USD as the clock gives the same null. With
  guild SC2 (IBIT 15-min shock → 9 crypto stocks, 30 / 60 min, 0 of 12; guild/1109) and mh-1121 (daily state, 0 of
  16) the lag is closed at every speed above one minute; a lead of seconds would be a latency project (rule 26).
  Bar study, ~343 configurations. (kestrel/runs/2026-12-28-KH-crypto-equity-lead/NOTES.md)
- 2026-12-30: Dealer gamma from real open interest → afternoon momentum or reversal: FAIL. A net gamma ratio from
  start-of-day, same-day-expiry SPY open interest at the 09:50 price (calls +, puts −) does not sort the last half
  hour or the afternoon: holdout 2026, 247 sessions, day's move x gamma coefficient −0.0117, t −0.83 (leverage-robust
  −0.60; bar 2.39); continue-or-reverse rate −1.7 points per sd, t −0.39, sign opposite to DEV (352 sessions). DEV's
  t −3.08 was April 2025 (−0.0117, t −0.53 without it). Trades after LR8 (2-year backtest): 15:30 momentum on
  low-gamma days −0.168R (114 trades, w/o best day −0.209R, day t −2.33), 12:00 momentum on high-gamma days −0.082R
  (64, −0.097R, t −1.64); all 18 trade rows negative; no pinning (50.4% of 228). Bonferroni 0 of 3,
  Benjamini-Hochberg 0 of 18; 60 configurations. The signal tracks the morning move (+0.73), so control for it.
  With outsider_1222 r03 (price proxy, −8.1 bp, day t −4.82) the Baltussen split is closed for public SPY data; a
  gamma switch or gate would be rule 26 ask-first anyway. (kestrel/runs/2026-12-30-KQ-dealer-gamma/NOTES.md)
- 2026-12-30: SPY's last half hour leans AGAINST the day's move, not with it: −2.7 to −3.3 bp to the 15:59 bar (day t
  −2.57 DEV / −2.30 holdout; 352 / 247 sessions), −2.5 to −2.6 bp to the official close (t −1.95 / −2.08), w/o best
  day −2.8 to −3.6 bp; −2.95 bp (t −2.53) without April 2025. Below cost: the fade loses −0.044R / −0.063R after LR8
  and the momentum trade −0.18R (day t −4.1 to −4.2; 2-year backtest). Measurement, not a trade.
  (kestrel/runs/2026-12-30-KQ-dealer-gamma/INTEGRATION.md §2)
- 2026-12-30: Day size from option positioning: a lean, not a result. Call-heavy mornings had a smaller 09:50 →
  close SPY range on both blocks (−0.107 / −0.144 per sd; negative in 28 of 28 re-fits) but the walk-forward lift
  failed its bar: +2.42% on the holdout, Clark-West t 1.89 (1.45-2.16 across error lags; w/o best day +1.45%,
  best-day share 40%, w/o top 2 days +1.01%; without the top 5 days −0.18%), and with the prior day's return in the
  baseline +0.99% (t 1.21). Needs new sessions and a timely feed (KQ-24, KQ-25, KQ-27).
  (kestrel/runs/2026-12-30-KQ-dealer-gamma/INTEGRATION.md §2, §8; SKEPTIC_2.md)
- 2026-12-31: Change-point detectors do not date a setup's decay meaningfully earlier than a rolling average
  (KQ-07, FAIL). Live, LR8, redraws of the 40 pre-ARENA sessions of 42 surviving setups, a planted −0.40R step,
  false alarms matched at 10% per 30 active sessions: the registered pair read −0.44 active sessions (−0.68 to
  −0.22; Page-Hinkley slower than a rolling-10 mean; −0.61 at −0.60R) against a bar of 2.0 faster; BOCPD is 1 to 3
  sessions slower than a rolling mean against the setup's own early level. Real record 12-07..12-23 (after ARENA
  12-02): the two primaries rang 0 and 1 times, 8 needed: untested, about 110 more sessions (KQ-28). 27
  configurations (20 + 7 post hoc). An acting per-setup alarm would be a rule 26 early-kill, ask first.
  (kestrel/runs/2026-12-31-KQ-changepoint-decay/NOTES.md)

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
- 2026-12-28: **Kestrel-M v1** (move target; same 47,822 Live lots, 36 OOS sessions): no lift, FAIL. The v0 features
  do not rank the signed 60-min move after entry: per-session rank corr +0.027, day t 1.24 (2.22 needed; 95%
  interval −0.02..+0.07), and no better on LR8 R than v0 (+0.013 vs +0.015; top decile −0.067R, −0.095 w/o best
  day, day t −1.57). They rank the SIZE of the move (+0.068, t 4.46), not its direction. A ranking big enough to
  pay (about +0.10) is excluded; a small one is not. (kestrel/runs/2026-12-28-KM-move-target/NOTES.md; research/kestrel/model/V1_RESULTS.md)
- 2026-12-28: R is the 60-min move squeezed at both ends, not hidden by it: per-session rank corr of LR8 R on the
  move +0.64 (0.48..0.78), about a third of R's variance. Upper bound (uses the future): the top tenth by TRUE
  60-min move books +0.76R per lot after costs (best-day share 9%), vs +1.40R ranking by R itself. The missing
  piece is a direction read, not the stop / target geometry. (kestrel/runs/2026-12-28-KM-move-target/ANALYST_C.md; SKEPTIC_STATS.md claims 14-15)
- 2026-12-30: **Kestrel-M v2** (never-worked label, best excursion < 0.15R; same 47,822 Live lots, 36 OOS sessions,
  34,656 scored): FAIL (mechanical). The full model ranks the label (per-session AUC 0.598, day t 8.73; 0.581 on the
  corrected label) but no better than the 8 stop / target / cost columns alone (0.600; difference −0.002, t −0.31,
  95% −0.019..+0.014); stop width in ATRs alone scores 0.608. No R value: flagged tenth −0.093R (−0.099 w/o best
  day, day t −5.40) vs −0.133R for the rest, gap +0.018R (t 0.66; −0.10R rejected, p 0.0001). ARENA from 12-02 is
  inside the window; from ARENA alone the gap is −0.050R (t −1.20, 17 sessions): open, underpowered.
  (kestrel/runs/2026-12-30-KM-never-worked/NOTES.md; research/kestrel/model/V2_RESULTS.md)
- 2026-12-30: Size of the never-worked class (Live, 10-06..12-24, both sides, journal MFE < 0.15R; uses the future):
  23.2% of lots, 43% of gross losses, −8,617R against −6,542R net for all lots; every other lot together +2,075R
  (+0.058R per lot, +0.052 w/o best day, best-day share 15%, day t 3.72). Flat by side (23.5% / 22.9%), by time of
  day (20-26%) and across 13 of the 15 largest families (17-26%; ULT 54% at −0.21R each); unchanged by ARENA.
  (kestrel/runs/2026-12-30-KM-never-worked/BUILD_CHECKS.md §6; ANALYST_C.md §1)
- 2026-12-30: In R units, never-worked is worst where it is rarest: by stop width in ATRs the tightest fifth is
  15.5% never-worked at −0.190R per lot (day t −3.42), the widest 37.7% at −0.089R (day t −5.09). A
  P(never-worked) flag picks wide-stop, near-target lots (median stop 2.30% vs 1.27%, target 0.18R vs 0.78R) whose
  never-worked lots lose −0.33R vs −0.87R; its rank corr. with LR8 R is +0.052 (t 2.31), the wrong sign for a
  warning. (kestrel/runs/2026-12-30-KM-never-worked/SKEPTIC_STATS.md §4; SKEPTIC_LEAK.md §5)
- 2026-12-31: **Kestrel-M v3** (within-setup ranking; same 47,822 Live lots, 36 OOS sessions, 1,576 setup-session
  cells of 5+ lots, 31,301 lots, 243 setups): FAIL. Rank skill inside cells +0.018 (day t 1.40) and +0.023 (t 1.92;
  inputs z-scored inside the setup); top quarter minus rest −0.010R (t −0.57) / +0.008R (t 0.54); a +0.05R gap is
  ruled out, a rank skill of 0.02-0.03 is not. Top quarters lose −0.143R / −0.129R (−0.152 / −0.133 w/o best day,
  day t −3.84 / −3.95). Setups with gap > 0 / < 0: 89 / 80 and 85 / 84 of 169 (random 44-58%). Report only, never a
  per-setup filter (STOP2). ARENA from 12-02 inside the window. (kestrel/runs/2026-12-31-KM-within-setup/NOTES.md; research/kestrel/model/V3_RESULTS.md)
- 2026-12-31: Inside a setup the only thing that ranks lots is entry friction per R of stop. The 8 geometry + cost
  columns alone: +0.043 (day t 4.51; Holm 0.022 over 329 cells), gap +0.030R (t 2.49), top quarter still −0.115R
  (−0.126 w/o best day, day t −2.75). On R from the decision's reference price +0.011 (t 1.17); without the quote
  columns +0.019; R gap −0.011R without GEN; win-rate gap −0.2 points. The 14 non-tape state columns add nothing to
  it (models without the two SPY columns = control: +0.044 / +0.043). Third run where geometry + cost is the whole
  story. (kestrel/runs/2026-12-31-KM-within-setup/SKEPTIC_LEAK.md §1-4; SKEPTIC_STATS.md §8)
- 2026-12-31: Size on offer inside setups (uses the future): a perfect within-setup ranker's top quarter beats the
  rest by +1.055R per lot (top quarter +0.637R, best-day share 6%, day t 19.1); rank skill converts at about 1.04R
  per unit, so +0.05R needs about 0.05. Clipped-R variance vs chance: between setups 7.3% vs 0.8%, setup x day 27.4%
  vs 4.3%, between symbols inside a cell 64.3% vs 91.5%. (kestrel/runs/2026-12-31-KM-within-setup/ANALYST_C.md §1-2)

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
- 2026-12-27: A fitted forecast's coefficients are stable (a 2025 fit scores the same 6-12 months later) but its
  LEVEL goes stale: the frozen ATR14 scale sat at 0.82 of realised variance on the holdout (0.62 at 13:00) and one
  session (2025-04-09) carried 13% of its 13:00 scale. Score any fitted forecast against a fresh-level baseline too
  (previous 20 sessions). (kestrel/runs/2026-12-27-KQ-vol-forecast/SKEPTIC_1.md)
- 2026-12-27: A pooled Live cut by "something / stop distance" can be a setup mix: active-vs-quiet pre-entry hour
  −0.059R pooled (day t −1.9) = −0.013R inside setups (t −0.5) = 0.000R inside setup x time (tight-stop setups fill
  one bucket). Cut inside setups from the start. (kestrel/runs/2026-12-27-KQ-vol-forecast/SKEPTIC_2.md §9)
- 2026-12-27: A range forecast does not sort Live R under ARENA: fifths of HAR forecast / stop distance (29,462 lots,
  53 sessions, R after LR8 costs) have stop-outs 12.8% → 53.3% but top-minus-bottom −0.179R (t −3.9) before 12-02 and
  +0.007R (t 0.1) from it (14 sessions); even the oracle split leaves every fifth negative. No follow-up flag;
  PROT-27's guard is not met by a forecast study. (kestrel/runs/2026-12-27-KQ-vol-forecast/NOTES.md §8)
- 2026-12-28: A move label that starts at the paper fill holds the entry slip: fill → next 5-min bar open is
  −0.010 ATR (about 0.04R, day t −18.8), the mirror of signal ref price → fill. From the next bar open the average
  lot's 60-min move is −0.009 ATR (day t −0.54), not different from zero. Start move labels at the first bar open
  after entry or the signal ref price; `spread_bps` and `stop_atr` forecast the slip, so a move model holding them
  is partly a cost model. (kestrel/runs/2026-12-28-KM-move-target/SKEPTIC_LEAK.md §4)
- 2026-12-28: Score lot-level rankings by session, nothing finer: one pooled rank slope had t 4.63 with lots
  independent, 3.62 clustered by symbol-day, 0.94 clustered by session (the market's hour moves every lot's label:
  rank corr +0.365 with side x SPY). (kestrel/runs/2026-12-28-KM-move-target/SKEPTIC_LEAK.md §5; SKEPTIC_STATS.md §4)
- 2026-12-28: One shuffled-label fit is not a null: the same recipe gave −0.028 and +0.012 on two shuffles; 30
  shuffles give sd 0.011 (range −0.029..+0.022). Use >= 30 seeds, and remember it measures fitting noise only, not
  whether a score holds across sessions. A t-near-1 fit moved by a quarter to a half when 0.07-0.4% of rows
  changed. (kestrel/runs/2026-12-28-KM-move-target/SKEPTIC_LEAK.md §6; ANALYST_B.md §5)
- 2026-12-28: Run every "descriptive proof" on the controls too: "94% of the move was made before the news stamp"
  was read as stale stamps by three reports, but matched no-news names show 93.9% and all 220,507 no-news movers
  94.9% (35 of the window's ~37 minutes lie before the stamp). (kestrel/runs/2026-12-28-KH-midsession-news/SKEPTIC_LEAK.md claim 5)
- 2026-12-28: A day t that gives every session equal weight can invent a lead where sessions are thin: "analyst-note
  moves fade" day t −2.15 / −2.08 is −1.06 / −1.07 with events pooled and clustered by session; a "best cell" +1.41
  is +0.49. Show the pooled, session-clustered t beside the day t for any sub-cell. At the full sample the two agree
  (se 0.0040 by session, symbol, both or none). (kestrel/runs/2026-12-28-KH-midsession-news/SKEPTIC_STATS.md §1-2)
- 2026-12-28: An equal-move, same-minute, same-liquidity control plus a shuffled-label null (>= 40 full re-matches)
  is a sharp, cheap event test: 93 sessions see 0.0096 ATR (3.4 bp, 0.039R), half an LR8-strict round trip, and the
  day t is well calibrated (null sd 0.96). A stock that has just moved costs ~2.4 bp more to trade than on a normal
  day, news or not. (kestrel/runs/2026-12-28-KH-midsession-news/SKEPTIC_STATS.md §4, §7; SKEPTIC_COSTS.md claim 10)
- 2026-12-28: Split every cross-asset shock by whether SPY jumped in the same minute: half of 3-sigma IBIT minutes
  coincide with a SPY 2-sigma minute, and all of KH-03's one repeating drift sat there (with SPY +6.1 / +10.3 bp,
  day t +2.70 / +3.01; without +1.4 / +1.0 bp). "Larger than after SPY shocks" as two point values is not a test
  (difference +3.6 bp, Welch t +1.05). (kestrel/runs/2026-12-28-KH-crypto-equity-lead/SKEPTIC_STATS.md F2; SKEPTIC_LEAK.md F2)
- 2026-12-28: A placebo condition needs its own power figure: "event minus the same clock minute on the prior 5
  sessions" had 19-46% power at t >= 1.5 (it needed +7.9 bp for 80%; the MDE had been computed for the drift, not
  the excess) and 20% of events had no placebo. Quiet minutes of the SAME session (or >= 5,000 random-minute draws)
  are the sharper control: same effect t +1.38 vs +2.28 / p 0.001. Also pick placebo minutes without looking at
  what followed them. (kestrel/runs/2026-12-28-KH-crypto-equity-lead/SKEPTIC_STATS.md F3; SKEPTIC_LEAK.md F1)
- 2026-12-28: Price an event entry at the NEXT bar's open, never at the event bar's close: 1x copies of the trigger
  (FBTC, GBTC, BITO vs IBIT) show a fake +0.6 / +0.75 bp 15-min "lead" from the shock bar's close (day t +4.33 /
  +3.69: a thinner fund's last print is earlier in the minute); at the t+2 open it is −0.03 / +0.03. A 1x-copy row
  is a cheap bar-timing floor for any lead-lag study. (kestrel/runs/2026-12-28-KH-crypto-equity-lead/SKEPTIC_LEAK.md F4)
- 2026-12-28: Short rows in a bar study: drop names under the short-sale restriction (10% under the prior close,
  that day and the next) as MCF's setup code does; 10-21% of "easy-to-borrow" crypto-stock short rows after
  down-shocks sat there and were the worst rows. Count statistic rows, not kinds of cut: KH-03's "190
  configurations" were 2,095 DEV / 308 holdout statistic rows (bar 3.8, not 3.2). Write holdout outcome tables only
  at the holdout step. (kestrel/runs/2026-12-28-KH-crypto-equity-lead/SKEPTIC_COSTS.md F3; SKEPTIC_STATS.md F4; SKEPTIC_LEAK.md F8)
- 2026-12-28: A t-stat that treats each lot as independent is roughly 4-7 times too big for the arena pool (6.6-6.8 on 31,831 Live lots over 57 sessions, 3.9 without the 11-25 session); on no-edge placebo worlds it 'finds' something 78-91% of the time (KQ-02, Live, resampled sessions, R after LR8; whole window pools two rulebooks). (kestrel/runs/2026-12-28-KQ-shared-day-t/NOTES.md)
- 2026-12-28: A t-stat that treats each setup-day as independent is about 1.3 times too big for the arena pool and 2.2-2.4 times too big inside longs or shorts alone; it false-alarms 14-25% on no-edge worlds (KQ-02, five independent builds agree within 3%). (kestrel/runs/2026-12-28-KQ-shared-day-t/NOTES.md)
- 2026-12-28: MCF's day-clustered t is not inflated by setups sharing a day and false-alarms about 5% at a 5% target when read against t(D-1) in worlds that redraw days one at a time (whole window 4.25 / 5.35% at 2,000 worlds, 5.0% at 200,000; pre-ARENA window 4.65 / 5.35%); in whole-window worlds that keep days in runs across the 12-02 ARENA change it false-alarms about 10% (9.35-10.7%), against about 6% in the pre-ARENA window (post hoc), so the registered 'already honest' result is NOT established for the pooled window (KQ-02). (kestrel/runs/2026-12-28-KQ-shared-day-t/NOTES.md)
- 2026-12-28: No session-clustered test on a per-lot (lot-weighted) average is shown calibrated on the arena record: day bootstrap 0.35% / 12.05%, session-clustered t 13.2%, whole-day sign flip 12.0% false alarms at a 5% target, because 3 sessions carry 76% of that average's session variance (11-25 alone: 2,278 lots, -1,202R); the two-way (setup and session) t reads 3.5 / 5.9% for the book but almost all on one side (5.7% too high, 0.2% too low); the same tests on one-number-per-day averages hold 4.2-5.6% (KQ-02). (kestrel/runs/2026-12-28-KQ-shared-day-t/NOTES.md)
- 2026-12-28: With shared days kept, 75 no-edge setups would show about 2.6 day t's above 2 (5-95% band 0-6, against 0-5 if setups were unrelated); the count is 1.1-1.25 times more variable than an independent reading; the arena board showed 1 above +2 and 9 below -2 (expected 2.3, p 0.008) — a statement about the pool, not about any setup (KQ-02, 57 sessions, two rulebooks pooled). (kestrel/runs/2026-12-28-KQ-shared-day-t/NOTES.md)
- 2026-12-28: A randomly assembled 'family' looks different from the rest of its side 52% of the time on a lot-level t; a day-paired t gives 6.0% and a day bootstrap of the daily difference 5.6% (KQ-02 PL4, 1,000 shuffles, Live, resampled sessions). (kestrel/runs/2026-12-28-KQ-shared-day-t/NOTES.md)
- 2026-12-28: Setups look almost unrelated on average day to day (+0.04 over 665 pairs) only because same-side links (+0.10 long-long, +0.21 short-short) and opposite-side links (-0.11) cancel; most of the side link is the market (falls to +0.03 / +0.04 / 0.00 market-adjusted); same family group stays at +0.29 (+0.16 adjusted) (KQ-02, analyst B only, not rebuilt by a skeptic). (kestrel/runs/2026-12-28-KQ-shared-day-t/NOTES.md)
- 2026-12-28: At 17 sessions the 5% line for a day t is 2.12, not 2.0; reading against a flat 2.0 costs about 1 point of extra false alarms (5.8-7.1% vs 4.6-5.9%), still inside 3-8% (KQ-02). (kestrel/runs/2026-12-28-KQ-shared-day-t/NOTES.md)
- 2026-12-30: A yes / no label with a threshold in R is partly arithmetic: a wide stop makes 0.15R far away and a
  target under 0.15R closes winners as 'never worked' (1,012 Live lots, 2.9%: 74% never-worked, 57% of those won,
  26% of the flagged tenth; without them AUC 0.598 → 0.570). Register a geometry-only control for EVERY label, drop
  or separate target-capped lots, and pair fill-built inputs (`stop_pct`, `stop_atr`, `tgt_r`, `log_price`,
  `dist_vwap_atr`) only with a label that starts after the fill. (kestrel/runs/2026-12-30-KM-never-worked/SKEPTIC_STATS.md §4; SKEPTIC_LEAK.md §3-4)
- 2026-12-30: A label shuffle inside each session is not an empty null: it keeps session mix (30 refits centred
  on AUC 0.517, 13 of 30 with day t >= 2). Shuffling over the whole training window gives 0.500 (sd 0.011, 0 of
  10). Use the whole-window shuffle as the leak / noise null. (kestrel/runs/2026-12-30-KM-never-worked/SKEPTIC_STATS.md §1)
- 2026-12-30: A setup's running rate ranks BELOW chance inside the setup (AUC 0.434, t −7.0): after a bad lot the
  rate rises for the setup's later lots. Use running records across setups only, never as an inside-setup score.
  (kestrel/runs/2026-12-30-KM-never-worked/SKEPTIC_STATS.md §3)
- 2026-12-30: 23.3% of Live lots have a twin (same symbol, side and entry minute under another setup); twins share
  the never-worked label 93.6% of the time (63.5% if independent). Lot counts overstate independent trades; the
  slope t was 22.8 by lot, 19.2 by symbol-day, 5.5 by session. (kestrel/runs/2026-12-30-KM-never-worked/SKEPTIC_LEAK.md §7; SKEPTIC_STATS.md §1)
- 2026-12-31: Lots of one (setup, session) cell share one tape, so any score that follows the session's path is
  biased inside cells: side x SPY drift ranks at −0.114 (day t −9.98; −0.136R) inside cells while its slope between
  a setup's sessions is +0.80R; it alone held v3's primary at t 1.40 (+0.044, t 3.66 without the two columns). Not
  a leak and not a signal to fade (the comparison group is known only after the session). Keep SPY drift, running
  counts and the clock out of models scored inside cells until a path-neutral measure exists (KM-20).
  (kestrel/runs/2026-12-31-KM-within-setup/SKEPTIC_LEAK.md §3; ANALYST_C.md §5)
- 2026-12-31: The −2R latch decides which later lots exist, so entry order alone 'ranks' inside cells where it
  binds: +0.054 (t 3.69), +0.047R on Graveyard-journal lots, +0.007 elsewhere; +0.051 (t 3.60) from ARENA, −0.002
  before. A selection footprint, never 'earlier lots are better' and never a cap. Show every inside-setup score
  with entry order taken out. (kestrel/runs/2026-12-31-KM-within-setup/PREREG.md Addendum A1; SKEPTIC_LEAK.md claim 16)
- 2026-12-31: In a book averaging −0.13R, a score can lift R by picking lots whose R sits nearer zero without
  picking winners (v3 W2: rank corr with |R| −0.046, t −4.46; gap +0.037R in losing cells, −0.030R in winning cells;
  win-rate gap 0). Register the win-rate gap and the |R| rank beside any R gap. Fitted scores are 1.4-2.0x as spread
  across sessions as random scores: take the detectable effect from the score's own spread or shuffled-target
  refits (v3: 0.034-0.038 rank skill, 0.043-0.051R, not 0.018 / 0.032R). A lot-level permutation p would have
  passed both v3 primaries (0.0025 / 0.0010); by session 0.083 / 0.029. (kestrel/runs/2026-12-31-KM-within-setup/SKEPTIC_STATS.md §2, §6, §8)
- 2026-12-31: Up-day shorts, from the moves instead of from a rule: on days that end up (32 holdout sessions, known
  only at the close) the day's down-movers carry the same marks as its up-movers (0 of 16 facts differ) and a short
  of the 09:50 list makes −0.389R after LR8-strict vs −0.335R for a random short (1,238 trades, day t −6.7): the
  tide on any short (−0.24R per +1% of SPY). Bar study. (kestrel/runs/2026-12-31-KH-down-moves-up-days/NOTES.md §5)
- 2026-12-30: A raw lift that adds nothing to a top-K list is not "absorbed" until it is measured in probability
  terms: fit the baseline, match it to each session's mover count, and compare the flagged names' actual rate with
  the expected one. Repeat movers: recall@50 gain zero, yet the 09:50 facts carried only 52-66% of the lift (the
  rest sat below rank 400). A 100-session fit made it look fully carried (+0.23 points, t 1.3); a cross-fit on 280
  sessions showed +0.73 (t 4.8). (kestrel/runs/2026-12-30-KH-repeat-movers/SKEPTIC_STATS.md §2.3)
- 2026-12-30: A holdout-only positive on a weak baseline is an artefact until a stronger learner agrees: flags on the
  %-ranked mover label were +1.17 points (t 4.39) on the holdout after +0.29 on DEV; with trees +0.18 (t 0.9), and
  continuous prior-move sizes alone add +3.0 to +3.4 points. Per-session rates of a persistent effect are serially
  correlated (lag-1 0.37): day t 13.7 became 9-10 with carry and session-and-symbol clustering. Count every holdout
  row printed (151 here: bar 3.2, not 1.67). (kestrel/runs/2026-12-30-KH-repeat-movers/SKEPTIC_STATS.md §2.1, §2.5, §7)
- 2026-12-30: A long / short gap in an unhedged trade form is the tape until a blind trade of the non-event names is
  shown beside it: "longs lose less" (DEV) reversed on the holdout, and "long prior-down repeats beat a blind long by
  +0.044R (t 2.57)" was beta (hedged and matched −0.0037 ATR, t −0.74). (kestrel/runs/2026-12-30-KH-repeat-movers/SKEPTIC_COSTS.md F2)
- 2026-12-30: A top-K gain over a baseline is only as good as the baseline's fit: the noon ranker beat the unfitted
  morning range by +3.78 points (t 6.6) and met its pre-registered condition, yet against the same facts fitted like
  the ranker it was +0.78 / −0.20. Register every baseline fitted the same way as the candidate. And test a same-day
  who-moves list against a next-session placebo (same list, tomorrow's movers): what survives there is a slow name
  property (stale unit), not today's information. (kestrel/runs/2026-12-30-KH-afternoon-movers/SKEPTIC_STATS.md §2,
  §5)
- 2026-12-30: sqrt(2 ln N) as a holdout bar is loose for small N (N = 8 gives 2.04 = family error about 15%;
  Bonferroni 2.50). A near-miss at such a bar (fresh names, t 2.02) was one session (36% of the sum) and one month;
  every stricter reading lowered it. Report a near-miss with its w/o-top-10-days value and never as 'a hair'.
  (kestrel/runs/2026-12-30-KH-afternoon-movers/SKEPTIC_STATS.md §1, §6; SKEPTIC_LEAK.md §3)
- 2026-12-30: On an interaction regression of intraday returns the Newey-West t overstated the evidence 1.5-2x
  when a crash week was in the sample (one session held up to 52% of the weight): t −3.08 became −1.86
  leverage-robust with a session-bootstrap p of 0.17, and a holdout secondary at −2.19 became −0.98 (92% one
  session). Read the slope w/o the top 2 sessions, the session bootstrap and the leverage-robust t first (KQ-23).
  (kestrel/runs/2026-12-30-KQ-dealer-gamma/SKEPTIC_2.md; INTEGRATION.md §4 S2-1)
- 2026-12-30: A near-miss on a forecast-lift test is soft until its settings are varied: Clark-West t 1.89 against a
  1.96 line ran 1.45-2.16 across error lags 0-20 and 1.50 without one session, and half the lift was a variable left
  out of the baseline (the prior day's return). Put yesterday's return and range in every day-size baseline; fix one
  p-value convention (one- or two-sided) for a Benjamini-Hochberg family and require lift > 0 for a forecast
  survivor; score a holdout from ONE script (here four scripts scored it once each: no harm found, but a stated
  deviation). (kestrel/runs/2026-12-30-KQ-dealer-gamma/INTEGRATION.md §4 S2-2..S2-5)
- 2026-12-31: A split by a day type known only at the close, of outcomes measured in the same window, is selection:
  "on up days only 37.8% of down-movers have 1 ATR left at 09:51 vs 58.4% on down days" (t −3.3, both blocks) became
  +4.1 points (t 0.71) and −7.0 (t −1.36) when split by the 09:50 SPY state; the 25th down move is simply smaller on
  up days (0.87 vs 1.07 ATR). And check that a decision-time "state" is a proxy at all: SPY up over the first 20
  minutes ends as an up day 23.4% of the time vs a 22.7% base (holdout; DEV 36.5% vs 30.9%).
  (kestrel/runs/2026-12-31-KH-down-moves-up-days/SKEPTIC_STATS.md §2.2-2.3; SKEPTIC_LEAK.md §7)
- 2026-12-31: A "side" gain needs the mirror list before it is believed: side-aware facts lifted the %-ranked down
  list by +2.87 points (t 5.08, holdout) and the UP list by +1.82 with the same weights; the lift came from the
  restriction flag and prior-day facts on unclassified leveraged products (common stocks +0.86 to +1.60, 0 since
  October). Register the mirror as a gated control, and show a strong single mark's value at the list length used
  (own earnings: +7.8 points vs controls, +0.00 at 50 names).
  (kestrel/runs/2026-12-31-KH-down-moves-up-days/SKEPTIC_STATS.md §2.1, §2.4)
- 2026-12-31: Three yardstick lessons from KH-10. (1) Adding ANY tag at a fixed weight to a ranked list costs recall
  by itself (random tag −1.13 points, sd 0.49): judge an added feature against a shuffled tag, not against zero.
  (2) A nearest-neighbour matcher inside coarse cells leans positive for a random mark (+0.19 points; one
  control-vs-control draw gave +0.48, se 0.41) and controls end up with a lower price score: two 'strong' rows
  (+20.7, +13.3) fell to +7.5 / +5.6 with a caliper on the score. (3) A fitting block in results season flatters
  every news row (matched lift +3.03 on DEV, +0.73 after; s9's own recall 32.4% on DEV vs 22.4-22.5% before and
  after). Also: a data floor written on distinct names instead of list rows stopped the first pass (INFRA); fixed by
  a dated PREREG amendment on counts only, before any score. (kestrel/runs/2026-12-31-KH-news-before-0950/SKEPTIC_STATS.md §4-5, §8; NOTES.md §1)
- 2026-12-31: How fast ANY sequential rule can flag a drop in one setup's record (Live, LR8, 20 configurations,
  redrawn pre-ARENA sessions; sd of session mean R 0.62): a sudden −0.40R step takes a median 12-14 active sessions
  (38-44% caught within 10, 65-74% within 20); −0.20R / −0.10R / −0.05R are caught within 20 sessions in 10-33% /
  4-18% / 3-13% of worlds. Minimum detectable single-setup drop 0.39R at 20 sessions, 0.32R at 30, 0.26R at 45;
  −0.10R needs about 302 sessions. Record length, not the detector. (kestrel/runs/2026-12-31-KQ-changepoint-decay/INTEGRATION.md §1, §5)
- 2026-12-31 (post hoc, KQ-07 skeptics): a rolling mean of raw R is a LEVEL rule, not a change rule. It matched the
  detectors only in worlds where every setup sat at a known +0.10R; on real levels (mean −0.107R, 1 of 42 that high)
  its threshold fires on 57% of unchanged setups per 30 sessions instead of 10%, and "rolling-10 mean <= 0" fires on
  89% of unchanged redraws. Like for like (rolling mean against the setup's own early level) CUSUM / Page-Hinkley
  lead by 0.5 to 1.2 sessions. When comparing sequential rules, match the false-alarm rate realised inside the timed
  window, not only the nominal one (5.3-8.8% for a nominal 10% halved the lead), and count first-monitored-session
  alarms apart (14 of 34). (kestrel/runs/2026-12-31-KQ-changepoint-decay/SKEPTIC_1.md; SKEPTIC_2.md; INTEGRATION.md §3)
- 2026-12-31 (post hoc, KQ-07 skeptic 1): a panel of setups with 16+ active sessions is survivors: arena series cut
  earlier and later found in the Graveyard averaged −0.247R over their first 10 active sessions vs −0.069R for those
  kept (KQ-30). Sequential thresholds also assume near-independent sessions (Live lag-1 −0.05): a synthetic +0.3
  doubles every family's false-alarm rate to 20-27% (KQ-31). (kestrel/runs/2026-12-31-KQ-changepoint-decay/SKEPTIC_1.md; SKEPTIC_2.md)
- 2027-01-01: Three yardstick lessons from KH-16. (1) Set a 'share not takeable' null from the base rate of the
  whole universe and of the rest of the same list, not a round number: C1's 5-point null sat under both (7.9%,
  11.9%). (2) LR8 on a bar-open entry is not the Live cost basis (LR8 sits on fills that already crossed the
  spread): show 'at the quote' as the cost-in line for bar studies (−0.093R vs −0.287R). (3) A ceiling read at each
  move's best minute is the kindest reading: show it at a fixed clock and 'any minute of the move' beside (4.4 /
  4.7 / 9.6 / 12.6 points); and ATR-ranked vs %-ranked lists differ 5-7x (4.7 vs 25-35). Also: a neighbour's
  skeptic number on the same holdout (KH-06: 10.3% restricted) makes a later 'first reading' a re-measurement.
  (kestrel/runs/2027-01-01-KH-short-restriction-ceiling/SKEPTIC_STATS.md F1; SKEPTIC_COSTS.md findings 5, 9; SKEPTIC_LEAK.md finding 3)

- 2027-01-02: Mechanism, information-source and family labels do not separate setups once the market is taken out.
  Live, LR8, market-adjusted R, 253 copy groups, 40 sessions before ARENA: spread between groups within a side 0.009 /
  0 / 0.041 R (placebo p 0.40 / 1.0 / 0.067), against a level of about −0.13 R for every group; on raw R the spread
  looks like 0.14 R (p 0.001) and that is shared market exposure. Forecasting the 21 ARENA sessions of December, the
  shrunk group number did not beat the group's raw average or zero by the bar, and the plain side average beat both.
  Compare groups on market-adjusted R; a group label is not a forecast. A group average needs about a fifth of the
  sessions a single setup needs (median 893 vs 3,252 for +0.05 R at the study bar; 165-365 for the four broadest
  groups): still not reps for any setup. KQ-10 PROMISING by the letter on one clause (negative groups stayed
  negative: 9 of 14), unreviewed, 61 configurations. (kestrel/runs/2026-12-31-KQ-partial-pooling/NOTES.md §1-§5)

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
- 2026-12-27: Bar packs: the "2-year history" 1-minute packs hold only 1-8 currently-inactive names per session (of
  4,300-5,200) — treat that tier as survivor-biased; the Live session tier is the true daily universe. Not full
  days: half-days 2025-07-03, 11-28, 12-24, 2026-11-27, 12-24 and short packs 2026-12-02 (to 12:02 ET), 12-15 (to
  10:43 ET); a SPY bar count alone misses a half-day (post-close prints) — also require names with a bar after
  15:00. Each `1day` pack includes the session's own bar (exclude it) and ~80 calendar days (packs before 2025-05-20
  reach into the locked block: do not open). (kestrel/runs/2026-12-27-KQ-vol-forecast/BUILD.md, SKEPTIC_1.md)
- 2026-12-28: Cached Alpaca bars are split-adjusted as of the pull date; journal fills are the prices traded that
  day. Lots before a later split are off basis by the split ratio (195 Live lots, 17 symbols, 2026-10-09..11-30;
  literal moves up to ±295 ATR). Check fill vs the entry bar on every lot; v0's `dist_vwap_atr` is wrong on those
  rows. (kestrel/runs/2026-12-28-KM-move-target/BUILD_CHECKS.md; research/kestrel/model/v1_build_dataset.py)
- 2026-12-28: Alpaca news `created_at` is NOT when the market learned the story: 99.2% of items are stamped in
  minutes :00-:05 / :30-:35 (batch sweeps; 60% of mid-session events at 14:00, 23% at 11:00), at least 44% of
  press-release-linked items are provably >= 30 min old at the stamp (29% >= 4 h), and trading in headline names is
  elevated from the open (+18% first 20 min) with nothing at the stamp. All items are one vendor (fiscal.ai),
  single-symbol, `updated_at` = `created_at`; the Benzinga items are gone. (kestrel/runs/2026-12-28-KH-midsession-news/SKEPTIC_LEAK.md §2)
- 2026-12-28: Every Alpaca news item stamped before 2026-10-18 21:00 ET was inserted in one id block on 2026-11-13
  (ids 122,197,089..122,438,048): those stamps were never observable live. News studies need live-ingested sessions
  (from 2026-10-19) or a first-seen log; check the id sequence of any vendor history. Live items are visible 19-73 s
  after the stamp (9 items, pre-market); the stored steady_1201 news log fetches once a day ~16:35 ET and cannot
  bound mid-session lag. (kestrel/runs/2026-12-28-KH-midsession-news/SKEPTIC_LEAK.md §3)
- 2026-12-28: The feed changed make-up in the weeks of 2026-05-11 (items per session ~1,200-1,660 -> ~520), 05-25
  and 07-06 (marketscreener 2.5% -> 25% -> 34-39% of items); stable June-December. The 1,021-name lab stock list
  covers ~45% of liquid names by count (71-75% by dollar volume). In 1-minute packs a liquid high-priced name can
  lack a bar in 16-41% of minutes (GRMN): a bar gap alone is not a halt. `earnings_cal_1222` picked the reaction
  day by that day's own volume on 13% of rows (small look-ahead). (kestrel/runs/2026-12-28-KH-midsession-news/SKEPTIC_COSTS.md §3-4, §6; SKEPTIC_LEAK.md §4)
- 2026-12-31: The day's 25 up + 25 down catalogue lists share names: 39-50 DISTINCT names a session on 43 Live
  session-bar sessions 2026-10-20..12-23 (2026-10-30: 11 names on both lists). Write data floors on list rows per
  side, never on distinct names. (kestrel/runs/2026-12-31-KH-news-before-0950/BUILD.md)
- 2026-12-31: Alpaca news feed facts (live-ingested, 2026-10-20..12-23; 40,696 items, one symbol each, one source,
  never edited). (1) Items are tagged by ticker across exchanges: up to 14% of pre-09:50 headline name-sessions have
  no item naming the company (980 of 6,906; upper bound), and about 28 of 154 'results' rows were another company
  (Roche under ROP, VINCI under DG, TELUS under T): noise toward zero (KH-35). (2) Every item stamped 09:30-09:49
  sits in the 09:30-09:35 sweep; 2,222 of 12,406 headline rows rest only on it; its ids precede every later item and
  675 of 675 were in the same-day log, but visibility by 09:50 is inferred, not measured (KH-13). (3) Items stamped
  over a holiday / half-day attach to no scored session (140 names on 2026-11-30). (4) A re-pull on 2027-01-01
  matched the stored December log (2,080 of 2,080); October-November cannot be checked. (5) Results items are 13.6%
  of headline rows 10-20..11-10 vs 2.2% 11-16..12-23. (6) The 11:21 half-spread table understates 09:51 (7.9 bp
  median measured vs 5.9-6.4). (kestrel/runs/2026-12-31-KH-news-before-0950/SKEPTIC_LEAK.md §3-5; SKEPTIC_USE.md §1)
- 2026-12-28: Alpaca's own crypto venue (BTC/USD, ETH/USD 1-min bars) is too thin for a trigger: sparse
  2025-03-14..2025-09-15 (a bar in 67-88% of minutes), 60%+ of bars built from quotes with no trade, off-market
  prints (2025-09-10 12:02 ET: −113 bp then +104 bp). IBIT / ETHA 1-min bars are a clean clock: BTC/USD vs IBIT
  correlate 0.951 at lag 0 and < 0.04 at ±1 min (lag 0 best on 99.7% of 383 sessions, both clock regimes); spot
  confirms 99-100% of IBIT 3-sigma shocks. Crypto stamps are bar starts in UTC. (kestrel/runs/2026-12-28-KH-crypto-equity-lead/DISPATCH.md part 2c;
  SKEPTIC_LEAK.md §3, F5)
- 2026-12-28: Dollar volume summed from the 1-minute packs (09:30-15:59) is 0.79 of the stored daily figure
  (quartiles 0.74-0.85; auction and off-exchange volume missing), so a daily $ floor applied to minute-built volume
  is ~27% stricter ($95M acts like ~$120M; rebuilt mover catalogue overlaps the stored one at 57.7%). Scale the
  floor or use daily bars. BITO has price-adjustment breaks at 2026-02-02, 10-06 and 11-18 (ATR / R columns wrong
  for 14 sessions after each). (kestrel/runs/2026-12-28-KH-crypto-equity-lead/BUILD.md §7-8)
- 2026-12-30: Journal `mfe_r` / `mae_r` (written by `Runner._excursions`) start at the floor of the entry minute,
  so pre-fill prints count (1.2% of lots wrongly 'worked'; they average −1.196R); they are not floored at the
  realised exit (below the lot's own gross exit on 20.7% of target exits; 0.6% of lots wrongly 'never-worked');
  they are empty on reconcile-closed lots and on nearly every lot before 2026-10-13 (2.7%), and `mcf/report/brief.py`
  counts empty as never-worked. Rebuild from 1-minute bars after the entry minute for any excursion study.
  (kestrel/runs/2026-12-30-KM-never-worked/SKEPTIC_LEAK.md §3-4; BUILD_CHECKS.md)
- 2026-12-30: The Kestrel-M loaders (v0, v1, v2) pass `signals.info` to `cost_r_lr8`, so 114 multi-part exits
  before 2026-11-12 are costed as one part (largest error 0.10R, net +0.04R; no result moves). Pass the parsed
  `trades.meta` instead. (kestrel/runs/2026-12-30-KM-never-worked/SKEPTIC_LEAK.md §7)
- 2026-12-31: The paper fill equals the quote stored at the decision (`signals.info` ask / bid) on 69.3% of Live
  lots and is within 1 cent on 86.4%; the reference price is a bar close about 1.3 minutes old. 'Fill-built'
  geometry is mostly quote-built. `mcf.research.meta.entry_meta` does not exist: for LR8 hand `trades.meta` to
  `cost_r_lr8`, then reset `meta` to `signals.info` before features (research/kestrel/model/v3_build_dataset.py).
  (kestrel/runs/2026-12-31-KM-within-setup/SKEPTIC_LEAK.md claim 12; BUILD_CHECKS.md §10)
- 2026-12-30: The stored bar packs are a trailing volatility screen: a name is in a day's pack when its mean true
  range over the PRIOR 14 sessions is about 1% or more (IVV / VOO / VTI go in and out; known before the open, so no
  look-ahead, but quiet names are absent and ATR14 / ADV20 of in-and-out names span gaps: 1.2% of eligible rows).
  The 2-year packs were pulled on more than one date: BITI, DXD, QID and RWM change price basis on 2026-02-02, 10-06
  and 11-18, SNDK and BITO on 10-06 and 11-18; about 5% of 2025-26 rows sit on a split-adjusted price more than 3%
  from the real quote, so cents-based costs and the $5 floor are off there (ratios are not). A 1.5x overnight-jump
  screen with a 14-session hold handles it. (kestrel/runs/2026-12-30-KH-repeat-movers/SKEPTIC_LEAK.md §1, §3; SKEPTIC_COSTS.md F6)
- 2026-12-30: Survivorship can understate a Move Hunt rate: names later gone from the packs repeat at 9.64% vs a
  5.75% base (ratio 1.68; 1,431 rows, 111 names) against 6.36% / 4.24% (1.50) for survivors, and the survivor-free
  Live session tier shows the larger effect (1.80 vs 1.54). Direction and size for other rates are unmeasured
  (KH-20). (kestrel/runs/2026-12-30-KH-repeat-movers/SKEPTIC_LEAK.md §4)
- 2027-01-01: CORRECTS the line above: KH-04's "gone names repeat more" was not survivorship. Of its 110 gone
  names 97 are still listed and had fallen under the $5 floor (repeat 11.31% vs base 6.09%, ratio 1.86; +3.87 points,
  257 sessions, day t 3.26; a hindsight label); the 10 truly dead repeat at their base rate (5.11% / 5.03%, 1.02).
  The 1.77 (Live session bars) vs 1.52 (2-year history bars) repeat-ratio gap is not survivorship either (it would
  need +6 per 1% of names dropped; measured upper ends +1.2 and +0.75) and sits 1.4 block-sd above the 2-year tier's
  own 52-session blocks (1.32-1.80). (kestrel/runs/2027-01-01-KH-survivorship-bend/SKEPTIC_MEANING.md F3-F4; SKEPTIC_STATS.md F9)
- 2027-01-01: Survivorship above $75-95M a day is too small to measure at 0-3 months (KH-20 FAIL): 4 truly dead
  names / 55 of 64,754 name-sessions (0.09%) in 57 Live-tier sessions. What shows is pool-size arithmetic, the same
  as deleting random names (placebo p 0.16-0.99): per-name rates read HIGH on a survivor universe by about the
  dropped share (base rate −0.09% Live, −0.59% on 2-year visible later-gone names; repeat rate the same), ratios are
  left alone (repeat ratio −0.17%, t −1.07), lifts read LOW by about 1.5x the share (gap lift +0.85%, two thirds
  arithmetic), recall@50 unmoved. The 2-year hole before 2026-10-06 is still unmeasured (MODEL 0.2%-5.6% of liquid
  names). POST-HOC lead, not firm: at a $5M floor dead names are movers 5.80% vs 1.86% matched (t 2.97, 14 names),
  14 of 18 failing the spread gate (KH-40). (kestrel/runs/2027-01-01-KH-survivorship-bend/NOTES.md; SKEPTIC_UNIVERSE.md findings 1, 3-4)
- 2027-01-01: Bar packs, symbol identity: the 2-year packs hold two companies twice (PSKY / SKYD 179 sessions,
  ECHO / SATS 200, SATS a re-used ticker; 758 rows; base rate −0.11%, repeat ratio +0.22%). Match renames by Alpaca
  corporate actions plus identical history, never by "closes within 0.5% on 5 dates" (that matched KVUE, ROKU, VAL
  and VRNS to unrelated funds); a price match misses a rename whose new symbol is already in the packs (INDV -> SUPN,
  PSKY -> SKYD). Alpaca's bulk asset list is an irregular death clock (names dead 5 days already off it, one dead 16
  months still on it); single-symbol lookups return them as inactive. (kestrel/runs/2027-01-01-KH-survivorship-bend/SKEPTIC_UNIVERSE.md findings 2, 3, 6; BUILD.md warning 2)
- 2027-01-01: Comparing two universes that share 99.9% of rows: the per-session difference is mostly exact zeros
  (58-98%), so day t misleads both ways (t −5.9 on an identity, t 1.00 for any single non-zero session) and a
  "within ±3%" band passes by construction. Use the delete-random-names placebo as the null, sign-flip and
  entity-level tests, and state the result as bias per 1% of name-sessions dropped; the dropped entities are the
  sample size. (kestrel/runs/2027-01-01-KH-survivorship-bend/SKEPTIC_STATS.md F1, F5)
- 2026-12-30: ATR-unit mover lists with funds in fill with index clones on market-shock afternoons: 20% of holdout
  afternoon movers (27% DEV) are not common stocks and on 8 of 141 sessions half or more are index funds and their
  leveraged / inverse / volatility twins (2026-06-09: 36 of 42 movers on one 12:55 decision). Day t is safe (one value
  a session); mover counts are not. The `lev` flag from explorer/2026-12-26-B-tradable-shorts classes.csv is false for
  names without a class (10-13% of rows, incl. UVIX, FNGU, NVDX): use 'class-known common stocks' for a fund-free cut.
  Live packs take the universe file dated the session day (build hour not stored; 2026-10-06 uses the next day's file)
  and 23 of 56 were fetched same-day (later splits unadjusted); 2-year packs hold about 5 inactive names of about
  4,300. KH-24. (kestrel/runs/2026-12-30-KH-afternoon-movers/SKEPTIC_LEAK.md §1, §4-5)
- 2026-12-30: Alpaca option open interest: `/v2/options/contracts?status=inactive&expiration_date=D` returns
  expired contracts with their LAST open interest = the count at the close of D−1 (stamp D in early 2024, D−1
  later: a label change; the count does not contain session D's trading, slope on D's move +0.003, t 0.17). Only
  same-day-expiry contracts are look-ahead clean; later expiries show only their final value. 630 sessions gave
  202,822 SPY rows, 72% with a value, median 310 contracts a session, 4 stale-stamp sessions in 2024. But at 23:14 ET
  on 2026-12-30 the contracts expiring that day still showed the 12-28 stamp (1 observation): 'public before the
  open' is not 'in this feed by 09:50' (KQ-25). Data kept: data/oi.csv.gz. (kestrel/runs/2026-12-30-KQ-dealer-gamma/BUILD.md; SKEPTIC_1.md §1)
- 2026-12-30: Two SPY bar conventions that move results: (1) the raw prior close holds the dividend on ex-dividend
  days (9 of 599 sessions; a forecast lift fell from +2.72%, t 2.41 to +2.30%, t 2.20): use a dividend-adjusted
  prior close for returns and raw prices only against strikes (single-stock version: explorer A71); (2) the 15:59
  bar is not the official close (96 bp apart on 2025-04-09; a coefficient moved from −0.0504 to −0.0773): name the
  closing price in the pre-registration (KQ-26). (kestrel/runs/2026-12-30-KQ-dealer-gamma/SKEPTIC_1.md; INTEGRATION.md §4 S1-2, S1-3)
- 2026-12-31: Three lane-H data traps. (1) `research/earnings_cal_1222/build_calendar.py` picks the event day in a
  45-day cluster by the largest FULL-DAY volume (known at 16:00; 1,033 of 7,750 events had a choice): not a
  decision-time feature as built (precision 22.8% vs 20.0-22.4% clean). (2) In the KH-04 / 05 / 06 builders the
  "prior close" after an excluded (half-day / short) pack is two sessions old and `prev_is_lag1` stays true (3 of 141
  holdout sessions, 2.2% of rows). (3) The class file has no row for many leveraged single-stock and volatility
  products (11% of rows, 30% of a %-ranked mover list; median absolute beta 4.0), so `lev_inv` misses them. Also: the
  borrow flag is one snapshot (24 of 1,159 names flipped in 5 days) and the restriction flag a bar proxy.
  (kestrel/runs/2026-12-31-KH-down-moves-up-days/SKEPTIC_LEAK.md §4-6; SKEPTIC_COSTS.md §6-7)
- 2026-12-31: Setup x session Live panel through 12-30 (48,897 lots counted once, 314 setups, 60 sessions; arena
  32,546 lots, Graveyard 16,351 kept separate; idle sessions in their own file, not zero-R rows; rule-change dates
  from the trading-branch ledger): `data/setup_day.csv` + `code/kq07_load.py` (`load_setup_day`, `eligible`,
  hash-checked); exact match to the KQ-02 and decay_1222 panels. LR8 re-costing shows no step in per-lot cost at
  11-12 or 12-02 within setup and exit type (stop-exit 0.061R vs 0.057R; arena 0.035R vs 0.033R per lot).
  (kestrel/runs/2026-12-31-KQ-changepoint-decay/BUILD.md; SKEPTIC_1.md §8)
- 2027-01-01: Restriction flag by minute (`code/build_kh16.py`: 1-minute low at or under 0.90 x the prior DAILY-pack
  close, carried through the next session) is verified: 18 sessions rebuilt from raw packs with 0 differences, 60
  of 60 trips on SIP prints in the trip minute, 0 of 30 near-misses, 16.7x short-exempt share (13 sessions); not
  checked against the exchange list. Traps: the 15:59 bar is up to 32 bp from the close; 3 of 1,606 trips are
  ex-dividend artefacts; the minute-built ATR14 runs 2-14% high after short packs (2026-11-30..12-23: December R
  5-14% small); the borrow flag is one broker's morning reading and flips (SOXS shortable 33% of mornings, SDS
  17%; 5.4% of names a day), though it equals the Live gate (2,351 of 2,351). Live fact for Explorer B28: the paper
  broker filled 200 of 1,779 short trades (11.2%, one account, 2026-10-06..12-23, ARENA from 12-02 inside) in
  proxy-restricted names, 157 at or under the bid; all MCF entries are market orders, no central restriction check.
  (kestrel/runs/2027-01-01-KH-short-restriction-ceiling/SKEPTIC_LEAK.md findings 1, 4-9; SKEPTIC_COSTS.md findings 8, 12-13)

## Open questions Kestrel is chasing
1. **Size is predictable, direction is not** — can a move-size forecast (who moves, how far) be turned into a setup
   whose direction comes from a mechanism rather than a guess? (lanes H, M: KM-08, KH-01; KH-05 done 12-30: at 12:00 who = yes on names
   already moving, side = none; KH-22..KH-28)
2. Is there any entry-time information in MCF's own lots once the stop/target geometry is removed (move label instead
   of R)? (KM-01 done 12-28: no, size only; KM-02 done 12-30: geometry only, no R; KM-05, KM-12, KM-14, KM-15)
3. Can a within-setup ranker help any setup without becoming a short-sample filter (report only)? (KM-03 done 12-31: no;
   only entry friction ranks inside setups, no R, no winners; the yardstick itself needs a shared-tape fix: KM-19..KM-22)
4. Do catalysts that arrive DURING the session (news, filings, crypto shocks) give direction that pre-open
   catalysts did not? (KH-02, KH-03, KH-07)
5. Can we forecast how many big moves a day will have (move-rich days) without a day-type switch? (KH-08 done 01-02: yes to a rank
   correlation of 0.50 / 0.64 from the first-20-minute busy-name count alone; extra facts add nothing by the bar)
6. Are our t-stats honest given shared days across setups, and how many leaderboard records survive a haircut?
   (KQ-02, KQ-03, KQ-06)
7. Up-day shorts (owner 12-22): what do the catalogue's big down-moves on up days have in common at 09:50/10:30? (KH-06 done 12-31: the same marks as
   the up-movers, no side, short −0.25R at the quote; no decision-time handle on an up day yet: KH-30; KH-29, KH-31)
