Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — PRE-REGISTRATION

Run 2026-12-28 KH, lane H (Move Hunt), area KH-03. Written 2026-12-28, committed and pushed BEFORE any outcome is
scored. RESEARCH ONLY: no setup, exit, config, rule or account is changed. Prior work and data scout: `DISPATCH.md`
in this folder.

**In plain words.**
1. Bitcoin jumps or drops hard inside one minute in the middle of the US session. Two minutes later, do Coinbase,
   Strategy, Robinhood, the miners and the leveraged funds still have part of "their" move left to make over the
   next 5 / 15 / 30 minutes, beyond what bitcoin and the stock market themselves do in those minutes?
2. The bitcoin clock is the IBIT fund's 1-minute bars (same tape as the stocks, every minute filled). Alpaca's own
   BTC/USD bars are thin and print bad trades; they are used only as a cross-check.
3. 24 cells are fixed below and ONE is the primary test. They are scored on 2025-03-31..2026-05-21; at most 3 cells
   are then scored ONCE on 2026-06-01..2026-12-23.
4. "No lead: the stocks are repriced within the minute, the rest is just bitcoin continuing" is a valid result. It
   is what the closest earlier test (guild SC2, 15-minute shocks) found.

Looked at before this file: bar-pack inventory, ticker liquidity on 23 sample days, crypto-bar completeness,
same-time IBIT vs BTC/USD correlations, and how often the trigger series itself moves (DISPATCH.md). No return of
any follower after any shock was computed or read; no lagged correlation. Configurations scored so far: 0.
Family count before this run: 28 (12 guild SC2 + 16 mh-1121).

## 1. Question, mechanism, prior

**Question.** After a sharp move in bitcoin (IBIT) or ether (ETHA) with the shock minute at 09:50 ET or later, is
the return of crypto-linked equities over the next 5 / 15 / 30 minutes, in the shock direction and NET of their
beta to the trigger and to SPY over those same minutes, greater than zero, greater than at ordinary minutes, and
greater than for the 1x bitcoin funds (which cannot lag)?

**Mechanism (each part can fail).**
- *Fast leg.* Bitcoin trades around the clock on other venues; ETF arbitrage reprices IBIT and the big proxies
  (COIN, MSTR) within seconds. Prediction: by the entry minute the liquid names have made about 100% of their
  beta-implied move (section 6, outcome 2).
- *Slow leg.* The lower-priced miners, later listings and leveraged funds have fewer market makers watching
  bitcoin tick by tick, so part of their move arrives minutes later. Prediction: hedged drift > 0 after entry,
  larger for miners than for COIN / MSTR / HOOD, larger for the bigger shock, largest at 5-15 minutes and flat
  after, and larger for names that had under-reacted at the decision.
- *What falsifies it:* (a) hedged drift <= 0 or inside noise; (b) hedged drift equal to the placebo minutes or to
  the 1x-fund control (then it is bar timing, not a lead); (c) it exists only unhedged (then it is bitcoin's own
  continuation, SC2's finding); (d) the same drift follows SPY / QQQ shocks (a market shock, not crypto);
  (e) smaller than costs, or carried by 1-2 days; (f) gone when the entry is one bar later (a latency edge the
  system cannot take; latency projects are rule-26 ask-first and none is proposed here).
- *Condition known at decision time (C3-MECH):* the trigger's last 1 / 5 minutes, its trailing volatility, each
  follower's trailing beta, prior-day ATR and dollar volume, the clock. No day-type switch.

**Prior (must not be contradicted silently).**
- Guild SC2 crypto group (`research/guild/1109/sc2/`, 2024-09-16..2026-11-09, its own bar simulator): IBIT
  15-minute z >= 1.5 / 2.0 / 2.5 → laggards among nine of these stocks, 30 / 60-minute holds: 0 of 12 pass, −0.033
  to −0.079R after costs (cost 0.081-0.090R), laggard minus non-laggard about 0, driver-hedged −0.08 to −0.17R.
- mh-1121 (`research/bdi/mh4_1122/REPORT.md`, 2-year screen): IBIT 09:50 daily state, 16 configs, long pick
  +0.148R FIT → −0.157R CHECK. FAIL.
- crypto_found: BTC → alts "+38 bp lead" was +59 bp on stale prints and +6 bp (t 0.8) on real trades.
- **New here:** a 1-minute shock, 5 / 15-minute horizons, the hedged response of every follower (not a stop /
  target trade on laggards), leveraged funds, an ether leg, a spot cross-check, placebo and 1x-fund floors.
- **Not new:** the 5-minute-shock × 30-minute cells are close to SC2; a pass there alone is a replication question.
  SC2 saw the holdout dates up to 2026-11-09 for its 15-minute form; they are untouched for a 1-minute trigger.

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| 1-min bars to 2026-10-05 | **2-year history bars** (`bars2y-YYYY-MM` release assets) | survivor-biased tier |
| 1-min bars from 2026-10-06 | **Live session bars** (`bars-YYYY-MM`) | the last 53 holdout sessions; shown apart from the first 88 |
| Daily bars | built from the 1-min packs (09:30-16:00) | no `1day` pack is opened |
| BTC/USD 1-min | Alpaca crypto bars (thin venue, quote-built bars) | cross-check only (row D7), sessions 2025-09-16 on, minus 2026-03-12 |
| Easy-to-borrow flag | `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` | a December 2026 flag, not dated: caveat |

Every number is a **bar study** on those tiers, not Live trades. Footer check before loading any file:
min(ts) >= 2025-03-01. The locked block 2024-11-01..2025-02-28 is never read. Packs have no quotes: no spread.

## 3. Sessions and split (by date only)

| block | dates | sessions | use |
|---|---|---|---|
| warm-up | 2025-03-03..2025-03-28 | 20 | sigma, beta, ATR, volume medians; never scored |
| **DEV** | 2025-03-31..2026-05-21 | 285 | all configurations |
| purge | 2026-05-22..2026-05-29 | 5 | never scored (may feed trailing estimates) |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 141 (88 + 53 by tier) | scored ONCE |

Counts are the dispatcher's, after exclusions; the builder recounts and states any difference. Excluded
everywhere: half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24; short packs 2026-12-02,
2026-12-15; any session failing the FULL test (SPY >= 385 one-minute bars and >= 2,000 symbols with a bar after
15:00). Excluded sessions are skipped in trailing windows too. DEV contains April 2025 (tariff shock): row D14
shows the primary without that month. Holdout outcome columns are written to a separate file nobody opens before
the freeze.

## 4. Equity list (fixed now, by listing and liquidity facts only)

**Point-in-time rule, per name and session:** in that session's pack; in the pack on each of the prior 20
sessions; prior close >= $5; median dollar volume (sum of close × volume, 09:30-16:00) of the prior 20 sessions
>= $50M; a beta is available (section 5). A name enters and leaves by this rule only.

| group | names | role |
|---|---|---|
| EX exchanges / brokers / crypto finance | COIN, HOOD, CRCL, GLXY, FIGR, BLSH | follower |
| MIN miners | MARA, RIOT, CLSK, HUT, CIFR, IREN, WULF, CORZ, BTDR | follower |
| TRE treasury companies | MSTR, BMNR, SBET | follower |
| LEV leveraged funds | BITX, MSTU, MSTX, CONL (ETHU in the ether set only) | follower, always reported apart |
| ETF 1x bitcoin funds | FBTC, GBTC, BITO | **control, not followers**: copies of the trigger; their number is the bar-timing floor |

Follower sets used in the grid: **STK** = EX + MIN + TRE (18 stocks); **MIN**; **LEV**; **ETH** = BMNR, SBET,
ETHU, COIN, HOOD (trigger ETHA). Low-cost tier (LR8-strict about 4-9 bp) vs high-cost tier (about 12-27 bp) is set
per name-session by its own cost at the entry price: <= 10 bp / > 10 bp.
Out: inverse funds (patchy; no report line), BITF, BTBT, CAN, SMLR, ETQ, HIVE, BTCS, GEMI, ETOR and the thin funds.
Caveats: the list was written in December 2026 (membership hindsight); IREN, CORZ, WULF, CIFR became partly
AI-data-centre stocks (hence a trailing beta); bitcoin fell from about $122 thousand to about $48 thousand into
the holdout (long and short are always shown apart).

## 5. Shock event (exact)

Bar stamps are bar STARTS, ET. C(t) = close of the bar starting at minute t. All returns are log returns.
- **Trigger series.** IBIT (bitcoin, primary) and ETHA (ether). Not Alpaca BTC/USD (DISPATCH part 2c).
- **Sigma.** sigma = median, over the prior 20 sessions, of each session's standard deviation of the trigger's
  1-minute returns ln(C(t) / C(t−1)) for t = 09:50..15:54. Known before the open.
- **1-minute shock at t:** z1 = ln(C(t) / C(t−1)) / sigma, |z1| >= K. **5-minute shock at t:**
  z5 = ln(C(t) / C(t−5)) / (sigma × sqrt 5), |z5| >= K. Both bars must exist. side = sign of the return.
- **Clock.** 1-minute form: 09:50 <= t <= 15:25. 5-minute form: 09:54 <= t <= 15:25 (the whole window is 09:50 or
  later). Shock window start t0 = t (1-minute) or t − 4 (5-minute).
- **Refractory.** Within one cell's event definition, after an event at t no new event until t + 31 (first shock
  wins; 30-minute windows never overlap). Each (trigger, form, K) builds its own event list.
- **Decision** = the close of bar t (clock t + 1:00). **Entry delay one minute:** entry price P_e = the OPEN of the
  follower's bar starting at t + 2 (if absent, t + 3; else the follower-row is dropped and counted). Never the shock
  bar's close. Earliest possible entry 09:52. Trigger and SPY "entry" prices = the opens of their bars at the
  follower's entry minute.
- **Stale guard.** A follower-row needs an actual follower bar in minute t, one in t0 − 3..t0 − 1 (reference
  price F_ref = its last close there), and an exit bar within the last 3 minutes of the horizon window.
- **Beta (pre-estimated).** Per follower and session: OLS with intercept of the follower's 5-minute returns on the
  trigger's and SPY's (non-overlapping grid 09:50..15:55, last close at or before each grid point) over the prior
  20 sessions; needs >= 15 of them with >= 60 returns each, else no beta. b_T clipped to [0, 6], b_S to [−2, 6].
- **Daily ATR.** atr14 = `mcf/features.py atr(daily, 14)` on prior daily bars built from the packs.
- **Event unit.** One shock = one event = one bet. A cell's event value = the equal-weight mean over its valid
  follower-rows; an event needs >= 3 valid followers (>= 2 for LEV and ETH). n = events; sessions = sessions with
  an event; follower-rows are shown as a side count only.

## 6. Outcomes

For horizon h in {5, 15, 30} minutes: P_h = close of the follower's last actual bar starting <= entry minute
+ h − 1; trigger and SPY at the same minute. F, T, S = follower, trigger, SPY.

1. **Hedged drift — THE PRIMARY outcome (bp).**
   `H_h = side × [ln(F_h / F_e) − b_T × ln(T_h / T_e) − b_S × ln(S_h / S_e)]`: what the follower does after entry
   beyond its beta to what bitcoin and the market do in the same minutes. Shown beside it in every row:
   raw carry `side × ln(F_h / F_e)` and the trigger's own continuation `side × ln(T_h / T_e)`.
   **Catch-up form (secondary, row D13).** Under-reaction at the decision, from closes of bar t:
   `G = side × [b_T × ln(T(t) / T_ref) + b_S × ln(S(t) / S_ref) − ln(F(t) / F_ref)]` (bp; > 0 = the follower has
   made less than its beta-implied move). Reported: mean H_h for G > 0 rows, for G <= 0 rows, their difference,
   and the fill slope sum(H_h × G) / sum(G²). G uses the bar-t close and the entry uses the t + 2 open, so one
   bad print cannot sit on both sides. Why it is not primary: it conditions on a noisy gap (SC2 and crypto_found).
2. **Speed of repricing (row D15).** Share of the beta-implied move already made = pooled
   sum(side × follower move from F_ref) / sum(side × [b_T × trigger move + b_S × SPY move]), per group, at: close
   of bar t, the entry, entry + 5, + 15, + 30 minutes; plus the median per-event share. The first two use no
   forward data.
3. **Trade forms** (engine label: "KH-03 bar-return event study with costs" — not the MCF backtest engine, not
   Live). **T1** one trade per valid follower-row in the shock direction at P_e; 1R = 0.25 × atr14 (PROT-27
   standard, as KH-02); stop at 1R on 1-minute highs / lows from the entry bar (stop first; gap through → filled
   at the bar open; stop fill costed max($0.02, 4 bp) more); no target; time exit at P_h. Costs, stated in bp and
   R with every number: LR8 (`mcf.costs` formulas as copied in the KH-02 run's `code/build_events.py
   lr8_cost_per_share`) and **LR8-strict = 2 × (1 cent + 1 bp) + 1.4 bp**; the gate uses LR8-strict. T1-long
   (up shocks) and T1-short (down shocks; counted only on easy-to-borrow names, all names shown beside) are two
   configurations. **T2** hedged pair: the follower leg as T1 without the stop, against b_T × the trigger fund on
   the other side, LR8-strict on both legs, R on the follower's 1R; long and short shown apart, one configuration.
   Always split by cost tier. Averages are per trade with the session as the cluster.
4. **Move Hunt capture (section 8).**
5. **Placebo and market-shock control (section 7, rows D10-D12, D18).**

**Statistics in every row:** n events, sessions, avg, avg w/o best day, best-day share, day-clustered t (t of the
per-session mean, `mcf/analytics/robust.py day_t`), avg w/o top 2 days. Per-session mean of event values first,
then the mean over sessions. One-sided (follow the shock).

## 7. Cells (counted)

**Gated grid: 24 cells.** Outcome in each: hedged drift H_h, bp.

| # | trigger and shock | follower set | horizons | cells |
|---|---|---|---|---|
| 1-3 | IBIT 1-minute, K = 3 | STK | 5, **15**, 30 | 3 |
| 4-6 | IBIT 1-minute, K = 3 | MIN | 5, 15, 30 | 3 |
| 7-9 | IBIT 1-minute, K = 4 | STK | 5, 15, 30 | 3 |
| 10-12 | IBIT 1-minute, K = 4 | MIN | 5, 15, 30 | 3 |
| 13-15 | IBIT 5-minute, K = 3 | STK | 5, 15, 30 | 3 |
| 16-18 | IBIT 5-minute, K = 3 | MIN | 5, 15, 30 | 3 |
| 19-21 | IBIT 1-minute, K = 3 | LEV | 5, 15, 30 | 3 |
| 22-24 | ETHA 1-minute, K = 3 | ETH | 5, 15, 30 | 3 |

**THE PRIMARY TEST (P0) = cell 2:** IBIT 1-minute shock, |z1| >= 3, set STK, hedged drift over 15 minutes from the
t + 2 open, long and short pooled by side, day-clustered t, one-sided. Everything else is secondary.

**Descriptive rows (no gate, cannot become finalists): 18.** All at P0's definition unless said.
- D1 up shocks / D2 down shocks / D3 group EX / D4 group TRE / D5 per-name table (one row).
- D6 1x-fund control (FBTC, GBTC, BITO): the bar-timing floor.
- D7 BTC/USD-confirmed events only (same sign and >= half the size in minute t or t − 1 on Alpaca BTC/USD;
  sessions 2025-09-16 on, minus 2026-03-12), with the count of unconfirmed events.
- D8 entry at the t + 1 open (no delay; an upper bound, not takeable) / D9 entry at the t + 5 open.
- D10 SPY shocks of equal sigma (|z1| >= 3 on SPY's own sigma, same clock, refractory and followers, hedged the
  same way) / D18 the same with QQQ.
- D11 P0 without events where SPY's |z1| >= 2 in minute t or t − 1.
- D12 placebo minutes: for each P0 event, minute t in each of the prior 5 scored sessions, kept when the trigger's
  |z1| < 2 there and no P0 event lies within 30 minutes; side = sign of the trigger's return in that minute;
  placebo excess = event H_15 − mean of its placebos.
- D13 catch-up split (section 6.1) / D14 without April 2025 / D15 speed table (section 6.2).
- D16 raw carry and trigger continuation, unhedged, with LR8-strict cost beside it.
- D17 low-cost tier vs high-cost tier.

Plus trade forms T1-long, T1-short, T2 (3) and capture C1, C2 (2).
**Total configurations this run: 24 gated + 18 descriptive + 3 trade + 2 capture = 47.** Family after the run:
28 + 47 = 75. Anything added later is labelled "exploratory, post-hoc", counted, and cannot be a finalist. A cell
with a large NEGATIVE t is reported as a possible fade, post-hoc, needing its own pre-registration. No cell is
added, re-windowed or re-thresholded to cross a bar.

## 8. Move Hunt capture (descriptive; no verdict hangs on it)

Catalogue rebuilt exactly as in the KH-02 run (`research/bdi/moves/moves.py` v1: 20-day average dollar volume
>= $95M, decision points every 5 minutes from 09:50 to 15:00, move = decision close to the best high / low of the
next 90 minutes capped 15:55, in atr14 units; top 25 long + top 25 short per session), from the packs' full
universe, with the same >= 60% name-overlap check on the stored 38 sessions (below that: capture is INFRA).
- **C1 recall.** A catalogue move in a listed follower (symbol, side, extreme time, size M) is *flagged* when a P0
  event with the same side has its entry before the extreme and at least half of M still to come from P_e. Reported:
  flagged moves per session and as a share of the catalogue moves in listed names; chance = the same count for
  the D12 placebo minutes.
- **C2 precision.** Share of P0 follower-rows whose next-90-minute move in the shock direction (from P_e, capped
  15:55, ATR units) is at least that session's 25th-ranked catalogue move on that side; base rate = the same for
  the D12 placebo rows; lift per session, mean and day-clustered t.

## 9. Pass bars, freeze, verdict

**Bar for N tests:** day-clustered t >= max(1.5, sqrt(2 ln N)).
- **DEV (N = 24): t >= 2.52**, AND avg > 0 without the top 2 days, AND best-day share < 50%, AND >= 150 events on
  >= 60 sessions.
- **Freeze.** Finalists = the up to 2 DEV-passing cells with the highest day t other than P0 (at most one per
  follower set). **P0 is always scored on the holdout.** So at most 3 cells meet the holdout (k <= 3, bar t >= 1.5);
  if nothing passes on DEV, the holdout is scored once on P0 only. Finalists, the holdout script and its hash are
  committed and pushed before the single holdout run; the descriptive rows, trade forms and capture run in that
  same pass for the frozen cells only.
- A cell **PASSES on the holdout** only if ALL hold:
  1. hedged drift > 0 with day t >= the bar;
  2. > 0 without the best day AND without the top 2 days; best-day share < 50%;
  3. same sign on DEV and HOLDOUT; >= 100 holdout events on >= 40 sessions; > 0 on both bar tiers of the holdout;
  4. placebo excess (D12) > 0 with day t >= 1.5, AND the drift is larger than the 1x-fund control's (D6), AND
     larger than after SPY shocks (D10);
  5. tradable: T1 avg R after LR8-strict > 0 and > 0 without the best day on at least one side (short only on
     easy-to-borrow names), OR T2 the same; and still > 0 at the t + 5 entry (D9).
- **PASS:** P0 or a finalist meets 1-5. Output = a backlog PROPOSAL only (mechanism + this evidence).
- **PROMISING:** 1-4 hold but 5 fails (a real lead, too small or too fast for costs), or 1-3 and 5 hold but one
  part of 4 fails, or holdout drift > 0 with 1.5 <= t below the bar. A named next step is required.
- **FAIL:** otherwise ("repriced within the minute; what is left is bitcoin's own move"). Still report what can
  be salvaged (group, side, cost tier, speed table, capture lift).
- **INFRA (no verdict):** fewer than 200 scored DEV or 100 scored HOLDOUT sessions; fewer than 300 DEV or 100
  HOLDOUT events at P0; more than 20% of P0 follower-rows dropped by the stale guard or missing entry bars; a
  beta for fewer than 8 STK names on the median DEV session; any file with min(ts) before 2025-03-01.
- **Minimum detectable effect (filled BEFORE any event mean is printed):** T = scored sessions with an event;
  sd = standard deviation of the per-session mean, first estimated from the D12 placebo rows alone;
  MDE (80% power, one-sided 5%) = 2.49 × sd / sqrt(T), in bp and next to the two cost tiers. If MDE > 2 × the
  low-tier cost the run says "underpowered".

## 10. Who does what on DEV (holdout files stay closed)

- **Builder:** reduced bars (listed symbols + SPY, QQQ), sessions, sigma, betas, event lists per cell, event counts
  (no outcome needed), BUILD.md. Holdout outcomes go to a separate file.
- **Analyst A:** the 24 gated cells exactly as registered, D1-D5, D14, D16, D17, the MDE line first.
- **Analyst B:** T1-long, T1-short, T2 after costs; execution realism: D8, D9, cost tiers, stop fills on 1-minute
  bars, borrow flags, the share of events in the first and last 30 minutes, D15 speed table.
- **Analyst C:** capture C1 / C2, placebo and controls D6, D7, D10-D13, D18, and an independent re-implementation
  of P0 from the raw packs (own code; must match A's P0 mean within 0.5 bp and n within 1%, else both stop and
  reconcile before anything is frozen).
- Any row outside this file is labelled **exploratory**, counted in the report, and cannot be a finalist.
- **Skeptic pass (separate; its numbers win):** look-ahead in sigma / beta / the point-in-time rule; UTC → ET
  across both DST changes; stale bars and the t + 2 open; beta error in shock minutes (re-score P0 with a 60-session
  beta and report; if H only reflects a too-low beta times the trigger's continuation, say so); one-day / one-name
  carry (top 5 names' share); events clustered in April 2025 and October 2025; costs by price bucket; 47
  configurations, family 75; one holdout run.

## 11. What this study will NOT do

No entry or decision before 09:50. No latency, streaming or limit-entry project. No use of Alpaca BTC/USD as the
trigger. No inverse funds. No stop / exit / sizing tune, no day-type switch, no change to any setup, no second
look at the holdout, no bulk equity pull from Alpaca. A PASS only proposes a backlog card.
