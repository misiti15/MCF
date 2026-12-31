Educational only — not financial advice

# B23 design scout — IPO lock-up expiry (Explorer-B, 2026-12-31)

Nothing was scored, no Alpaca request was made, nothing was committed. Paths are relative to the repo root.
"bp" = one hundredth of a percent. Source label for B23 numbers: **"10-year bars event study"** (returns from bars, not a simulator, not Live).

## 1. Earlier MCF work that bears on B23, and rule 26

**No earlier MCF test of lock-up expiry or of recent IPOs exists.** Every hit in research/ is an idea or a mention, with no number:

| Where | What it is | Result |
|---|---|---|
| `research/explorer/TOPICS.md` row B23; `research/kestrel/REGISTRY.md` row E-B23 | This topic (claimed 2026-12-31) | not run |
| `research/bdi/scout_1130/NOTES.md` line 44; `research/backlog.jsonl` id `scout-1130-ipo1-new-listing-orb-long` | IPO1: opening-range breakout long in sessions 3-20 after an IPO | idea, 0 configs tried. Blocked for the reason B23 must solve: "needs an IPO calendar plus bars for every listing, delisted ones included" |
| `research/bdi/cwt/CATALOG.md` CWT38 "IPO and Halt Events" (line 726) and ep257 "Post-lockup midday parabolic spike short" (line 604) | Podcast claims | never tested ("mostly no": no IPO calendar, most IPOs outside the lab universe; `TESTPLAN.md` line 332) |
| `research/bdi/scout_1215/NOTES.md` line 16 | An Elite Trader "Lockup" thread | no rule spec |
| `research/kestrel/REGISTRY.md` KH-07 (intraday SEC filings) | Blocked 2026-12-31: EDGAR unreachable (HTTP 403) | **matters for B23: real lock-up terms from filings cannot be fetched here** |
| `research/outsider_1222/REPORT.md` line 108 | Bug found: new listings' 20-day volume averages counted pre-listing days as zero (RIVN 2021-11) | fix: 20 real prior sessions required |
| `research/pyramid_1124`, `research/outsider_1222/setups.csv`, `research/scout*` | searched | no IPO or lock-up item |

Nearest tested relatives ("scheduled, known-to-everybody supply or demand"), all from `research/explorer/2026-12-28-B-forced-traders/NOTES.md` (10-year bars event study, 2021-2026, bp a day):
- January losers long: +3.2 before an 11.0 cost = **−7.7 after cost** (25 days, t 0.30). December losers short: −14.7 after cost. Index rebalance fade: −12.3 after cost. Expiry pull to strikes: under 1 bp against 5-6 of cost.
- 9 tests, 1 qualified on 2016-2020, 0 held. Its lesson (topic B75): dates the whole market knows left nothing after 09:50. B23 is another announced date, so the honest prior is a FAIL; the hope is that supply from insiders is real selling, not a hedging flow.
- Up-halt short: +338 bp after cost but +10 bp on today's easy-to-borrow names and −16 bp outside the uptick rule. The same split will decide whether any B23 short is tradable.

**Rule 26 guardrail: NO.** B23 is a new event measurement; at most it yields a NEW setup candidate with a mechanism tag (rule 28). It is none of the listed items (no book by green %, day-type switch, hedge promotion, sizing tilt, trade cap, CWT12/14 variant, execution tune, -FD copy, gate on a proven setup, replay "meets parent", early-kill verdict, Guild / Reddit / Top-5 B work, GEN output, what-if sum, latency / limit-entry project, STOP2 item). It would cross the line only if the result were turned into a filter on live setups ("skip names near lock-up"), an on/off switch or a limit-entry project. Write that sentence into PREREG as B19 did (PREREG line 9).
Also binding: rule 31 (no new one-off simulator: returns from bars are fine; any PASS / PROMISING goes once through the existing Backtester, as B19 PREREG step 6), rule 28 (screens for shorts use easy-to-borrow names).

## 2. The cost line earlier Explorer-B event studies used

Source of truth: `mcf/costs.py` `lot_costs` (LR8: entry 1 bp; market exit max($0.01, 1 bp); stop max($0.02, 4 bp); SEC, TAF, CAT fees).

| Study | Line, bp per round trip | Pointer |
|---|---|---|
| **B19** (closest to B23: hedged, 09:50 entry) | `(1 + c) x 1.4 if entry before 10:30 else (1 + c)` + `max(c, 1)` + `0.4` fees + `2 x beta` for the SPY hedge, with `c = 100 / price` (one cent in bp) | `research/explorer/2026-12-28-B-forced-traders/code/trades.py` line 22 `cost(p, beta, early)`; PREREG "Cost, round trip" |
| B19 halts (measured spreads) | entry = max(line, measured half-spread at entry); exit = max(line, measured half-spread at exit); + 0.4 + 2 x beta | `.../forced-traders/code/score.py` line 8 (in `trades`) |
| **B22** | `max(1, half_in) + max(max(100/px, 1), half_out) + fees`, fees = `1e4 x (SEC + (TAF + 2 CAT) / px)` with SEC 20.60e-6, TAF 0.000195, CAT 0.00005; hedge leg `2.0 x beta` | `research/explorer/2026-12-31-B-sameday-options/code/lib.py` lines 97-105 `leg_cost_bp`; `build_panel.py` line 110; self-test against `mcf.costs.lot_costs` in `build_panel.py` lines 12-18 and `a3_trades.py` lines 139-147 |
| B6 (1-minute event backtest) | entry = half the measured spread + 1 bp (the FULL spread for a short under the uptick rule); time exit = half spread + max(1 cent, 1 bp); stop = half the wider spread + max(2 cents, 4 bp); dated fees; **shorts + 5 bp borrow** | `research/explorer/2026-12-24-B-earnings-gap/code/score.py` lines 45-49 `costs` |

Half-spread facts to carry over:
- B19 measured (137 quotes, stocks with $50M+ dollar volume): median half-spread **7.8 bp at 09:50**, 10.6 at 10:00, 5.9 at 13:00, against 3.1 / 2.5 / 1.7 assumed by the line (B19 NOTES section 4; PROPOSALS method note 1; topic B72). Recent IPOs are likely wider still.
- So for B23: use the B22 `leg_cost_bp` form with the **measured** half-spread at 09:50 and 15:55 where it is larger (sample as B22 `fetch.quote`: first 10 seconds of SIP quotes, fixed random days, seeded), plus `2 x beta` hedge. B22's skeptic noted the full hedge line with fees is 3.59 bp against 3.25 charged; charge the full line.
- Missing quotes: B6 used the 75th-percentile spread of the same price / volume group (14% of trades).
- Borrow: no fee is in the B19 / B22 lines. B6 charged a flat 5 bp. No study had point-in-time borrow data. Uptick rule proxy: `ssr = low of the first 30 minutes <= 0.90 x prior close` (B6 `s3_quotes.py` line 18).
- R unit in event studies: 1R = 0.25 x 20-day ATR (B22 `build_panel.py` line 110).

## 3. Periods, the locked block, statistics

**Periods.** B19: FIT = 2016-01..2020-12; CHECK = 2021-01..2024-10 and 2025-03..2026-12-24 (`lib.period`: date < "2021" is FIT). B6: 2016-2020 / 2021 to Oct 2024 / Apr 2025 to Dec 2026. B22 trade grid: FIT picks, CONFIRM scored once.

**"Locked holdout scored once" (rules 2, 3, 18, 19) requires:**
1. PREREG written and pushed before any outcome is computed; every definition, the sign rule and the pass bars fixed in it.
2. FIT fixes the sign and which tests move on (B19: |t| >= 1.5 on the unit, |move| > cost, still > cost without the best day); the pick is frozen in `results/frozen.json` and pushed.
3. The smallest visible effect (80% power) is computed from FIT noise and CHECK counts and pushed BEFORE CHECK is opened; above 3x cost = UNDERPOWERED (B19 `score.power`).
4. CHECK is opened once, only for what moved on; nothing is chosen on it; all tests are then printed for both periods as description.
5. Every finalist and failure is reported with the count of configurations (B22 `results/configs_tried.md`).
6. Honest label: 2021-2026 contains the program's older holdouts and was read by B4, B6, B19, B22 and KQ-05, so say "scored once in this study", not "untouched". The clean holdout (2024-11-01..2025-02-28) is never read at all.

**Locked block and windows that straddle it** (B19 `lib._shift` returns None when a shift would cross the block; B22 `lib.guard`, `guard_dates`, `split_range`; `net.pages` asserts on the range):
- An event is dropped, and counted, if ANY of its days falls in the block or on the far side of it: the lock-up day, days +1..+3, the comparison day 10 sessions earlier, and the same for each matched control.
- "10 sessions earlier" must be counted inside one side of the block (`_shift`), never across it.
- Stocks listed about 2024-05-05..2024-09-01 have day 180 inside the block: dropped. **A stock that listed inside the block cannot be dated** (its first visible bar is 2025-03-03): any name whose first bar is the first session after the block is not an IPO date and is dropped.
- Rolling inputs restart after the gap: beta (60 daily returns; B22 allowed at least 20 after the gap), ATR20, 20-day dollar volume. No prior close or gap on 2025-03-03 (outsider_1222 bug: a 4-month "gap" made 61 fake trades). B22 started its windows at 2025-05-01 for this reason.
- Every loader raises on a block date (`guard_dates`); the panel builder too. Both B22 skeptics re-checked: 0 rows.

**Statistics those studies reported** (rules 4, 5, 38; `mcf/analytics/robust.py`: `day_t`, `by_day`, `wo_top_days(days, k=2)`, `day_t_daily`):
- One value per day (or per event), equal weight; day-clustered t (`score.tt`); per-trade mean with t clustered by day (`score.ct`), because the two can disagree (B55 lesson: opposite signs cap the verdict at PROMISING).
- Net without the best day, without the top 2 days, best-day share (shown as n/a when the total is not positive), entry one bar later, short leg on easy-to-borrow names only.
- Event minus control, paired by event (`score.paired`); one-sided sign-flip p (`score.flip`: exact up to 20 units, else 100,000 draws); Holm across the primary family; 90% bootstrap interval, "ruled out" only if it lies inside ±cost.
- Luck line for a grid: largest t must beat sqrt(2 ln N) (2.40 for 18 cells). B22 also used a random-label p for few-name groups and a planted-effect check before reading the real score.
- A named candidate also needs the shrunk estimate n/(n+150) x avg + 150/(n+150) x (−0.10R) (rule 23).
- B23 note: one event gives 4 linked days (day 0..+3) and lock-up dates bunch after IPO waves (2020-21), so the unit should be the event with clustering by calendar day, plus a month check as in B19 T1.

## 4. Reusable code (copy into our code/, never import across folders)

Prefix A = `research/explorer/2026-12-28-B-forced-traders/code/`, B = `research/explorer/2026-12-31-B-sameday-options/code/`, C = `research/explorer/2026-12-24-B-earnings-gap/code/`.

| Need | file:function | What it does |
|---|---|---|
| Alpaca GET + paging | B `lib.py:get`, `lib.py:pages` (newer); A `net.py:get`, `net.py:pages` | Thread-local session, 8 retries, waits on 429, raises on 400/403/404/422; multi-symbol bars / quotes, `feed=sip`, follows page tokens, returns {symbol: rows}; refuses the locked block. Keys from env, never printed. Counts requests in `N[0]` |
| Locked-block guard | B `lib.py:guard`, `guard_dates`, `split_range` | Raise on a range or a date set that touches 2024-11-01..2025-02-28; cut a range into the legal parts |
| Market-hours stop | B `lib.py:market_hours`, `fetch.py:no_market`; A `s3_bars.py:main` (assert) | Bulk pulls refuse to start 09:25-16:05 ET |
| Calendar | A `lib.py:cal` (sessions from SPY daily bars, `b` = side of the block), `lib.py:_shift` (k sessions away, None across the block), `_on_or_before`, `HALF` (21 half days 2016-2026); B `lists.py:cal`, `build_panel.py:calendar` | Sessions, half days, safe session shifts |
| Asset list + easy-to-borrow flag | A `s1_daily.py:assets` | Active + inactive US equities with `name`, `exchange`, `status`, `easy_to_borrow` (TODAY's flag). 2 requests. B's `fetch.assets` drops the flag, so copy A's |
| Other borrow sources | `data/universe.csv` (snapshot 2026-10-05, used by `research/explorer/2026-12-26-B-tradable-shorts/code/classes.py`); `research/movehunt_1209/pack/etb_rate.csv` (share of ~50 recorded snapshots since November) | Still recent only; no history for 2016-2025 |
| Dead-ticker scan | A `s0_dead.py:job` / `__main__`; B `fetch.py:dead_job`, `rank` | Tests every 1-4 letter ticker missing from the asset list with yearly / monthly volume bars; keeps those with >= $300M traded in a year (or $30M / $300M in a month). Found 3,175 (TWTR, SIVB, ATVI...). About 475 requests x 3 windows |
| Daily bars, raw + adjusted | A `s1_daily.py:job`; B `fetch.py:daily_job`, `daily` | `1Day` bars with `adjustment=all` and `raw` merged (`rc`, `rv` = raw close and volume). **First bar date per symbol = our only listing-date source** |
| Name filter (funds, notes, warrants, units, rights, preferreds) | A `s2_elig.py` `FUND` regex + `KEEP` / `DROP` lists + `CLS` share-class map (same in B `lib.py` lines 92-95); wider regex in C `s2_intraday.py:RX` | Removes non-common-stock by name; one share class per company |
| Eligibility from prior-day facts | A `s2_elig.py:main`, `one` | Raw close >= $5, 20-day dollar volume >= $30M, `BAD` (unadjusted corporate action: raw vs adjusted return differ > 5%), shrunk beta (60 daily returns, 2/3 beta + 1/3, clipped 0.2-3), `atrp`, `etb`, `dead`; zero-volume filler rows removed (`d.rv > 0`); duplicate listings dropped |
| Corporate-action labels | C `s4_labels.py` (lines 12-15) | Alpaca `v1/corporate-actions` (spin_off, splits, stock_dividend) by date range; useful to separate spin-offs from IPOs |
| Minute-bar grid pulls | B `fetch.py:grid`, `batch`, `bars` (5-minute, 78 bins, 60 symbols a request, restartable .npz per batch); A `s3_bars.py:grid` (10-minute 40 bins or 1-minute 390 bins) | One request set per session for many symbols, regular hours only, raw prices, float32 [fields, bars] |
| Price at a clock time | B `build_panel.py:px_at` (open of the bar, else last close within 15 minutes, else dropped and counted); A `trades.py:fopen`, `leg` (first later bar, else official close) | 09:50 and 15:55 prices without look-ahead |
| Hedged return | A `trades.py:leg` (stock and SPY return over the SAME minutes, bp) and `emit` (`r − beta x SPY`, plus the one-bar-later entry); B `build_panel.py:main` (`m_h = m − beta x m_SPY`, log returns) | Hedged 09:50-15:55 return |
| Spread sample | B `fetch.py:quote`, `quotes` | First 10 seconds of SIP quotes at a given minute, median ask − bid, seeded random days |
| Cost | B `lib.py:leg_cost_bp`; A `trades.py:cost` | Section 2 |
| Scoring | A `score.py:days`, `tt`, `ct`, `flip`, `paired`, `row`, `fit`, `power`, `check`, `selftest`; B `power.py`, `a3_trades.py:stats`, `selftest` | Day table, t-values, sign-flip p, event minus control, freeze, power, verdicts, planted effect |
| Uptick-rule flag | C `s3_quotes.py` line 18 | `ssr` proxy from the first 30 minutes' low |

Timing measured by B22 (`results/scout_tools.md` section 4): about 0.45 s a request, about 2,000 rows a page; one session x 100 symbols of 5-minute bars = 3-4 requests. B23 needs few symbol-days (per event: 4 event days + 1 comparison day, plus controls), so bars are cheap; the daily-bar pull for every symbol (first-bar dates) and the dead-ticker scan are the heavy part. Packages pyarrow and scipy may need installing.

## 5. Pitfalls earlier skeptics caught that apply to B23

**Finding the events (new to B23, no earlier study did it)**
1. **No lock-up calendar is reachable.** SEC / Nasdaq are blocked (KH-07). The date can only be "first bar + 180 calendar days", which is an assumption: real lock-ups are 90 or 180 days, many since 2020 release early in steps (after an earnings report or a price trigger), direct listings (SPOT, COIN) have none, PLTR-style partial ones exist. Wrong dates water the effect down. Say so, and pre-register placebo dates (for example day 150 and day 210) and the exact rule for a weekend / holiday day 180.
2. **A first bar is not an IPO.** It can be a spin-off (CARR, GEHC), a ticker change (FB to META), a merged SPAC taking a new ticker (DKNG), an uplisting, a second share class or a reused ticker. Use the corporate-actions list for spin-offs, the name filter for units / warrants / SPAC shells, a first-day check on raw daily bars, and a label step that sees dates and names only. B6 lesson: label agents saw later prices for about 15 names; keep labels outcome-blind. First verify on known cases how Alpaca serves bars for renamed symbols.
3. **The sample starts in 2016**, so a first bar in early January 2016 is the start of the data, not a listing.
4. **Dead tickers:** the scan covers 1-4 letters and needs $300M traded in some year; 5-letter and small dead IPOs are missed. Dead names have no name on file, so the name filter cannot see them (B22: 43 of 600 unnamed). Failed IPOs are exactly the names most likely to be dead, so state the gap.

**Prices and bars**
5. **Stale prices on reused tickers:** zero-volume filler rows carry an old company's price (B19 amendment); drop `rv == 0` rows and require real volume on the first bars.
6. **Unadjusted corporate actions** (B19: BTI, CCEP, ALV, PNR, ETP, BAM, VYX; B6: spin-offs posing as gaps): use raw intraday prices and the `BAD` test.
7. **Halts and missing bars:** never forward-fill into an entry (outsider: AMC halt decided a config); a missing bar must not drop a trade silently, use the next real bar and count it. No entry on a no-volume bar.
8. **After-hours prints:** half days dropped (after-hours prints looked like regular bars on 9 days); the 15:59 bar is not the official close (96 bp apart on 2025-04-09, KQ-05); B19 had an after-hours SPY price in the hedge. Stock and SPY must use the same minutes.
9. **Pre-listing days counted as zero** in rolling averages (outsider, RIVN): require real sessions. At day 180 a stock has about 124 sessions, enough for a 60-day beta, but not right after the locked gap.
10. **First session after the block:** no prior close, no gap, no "10 sessions earlier" across it.
11. **Shared print:** when two windows share one price, bid-ask bounce adds false reversal (B22: about 2 bp of 15; topic B80). Relevant if B23 conditions on the move before 09:50.
12. **Never the 09:30 open**; entry = open of the first bar after the decision bar has closed; show entry one bar later.

**Shorts**
13. **Today's easy-to-borrow list is unfair both ways.** To dead names (no flag; B19: counting every dead ticker as borrowable moved +10 to only +89 bp), and in B23 it is also too kind: a young IPO before its lock-up has a small float and is often hard or costly to borrow, even if it is on today's list. Borrow fees are in no number. Print three lines for any short (B19 method note 2): all names, easy-to-borrow today, not under the uptick rule.
14. **No stop = extreme tails** on volatile names (B19: worst short lost about 150%).

**Design and statistics**
15. **Earnings overlap:** day 180 often sits next to the second earnings report, and early releases are tied to it. Apply one news rule to events and controls alike (B22: drop a symbol-day whose hedged move from the prior close to 09:50 is 1 ATR or more).
16. **Weak controls mislead** (B19: the halt control matched the 5-minute move, not the day; its "+242 bp edge" was not a halt effect; B22: controls were not twins). Matched recent IPOs should match on age band away from their own day 180, dollar volume, volatility and month; print both groups' plain levels next to every difference (B22 method note 2: a common shift reads as zero).
17. **Bunched events:** lock-ups cluster after IPO waves (2021), so days are not independent; one hot month can carry the result. Cluster by day, check by month, show without the best day and top 2.
18. **Small or lucky samples:** B6's lead (+154 bp on 39 trades) vanished on new names (+0.8 bp). Print the event count and the smallest visible effect before scoring.
19. **Order of work:** B19's control rule was edited in the same commit as first results, and B6's pre-scoring commit reached GitHub late. Push PREREG and the frozen pick before anything is scored.
20. **Count everything:** every cut, control and skeptic look is a configuration (B22: 113; B19: 9 + about 413 later looks).
