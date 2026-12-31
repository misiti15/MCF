Educational only — not financial advice

# KH-09 DISPATCH — realised vs option-implied move on names a 09:50 who-moves list flags

Dispatcher, run KH-09 (lane H, Move Hunt), 2026-12-31 about 14:41-14:55 ET. Nothing was scored. This is a bar study
(2-year history bars + Live session bars + Alpaca option bars): not Live trades, not a 2-year backtest.
**Verdict: GO** (not a duplicate, not a guardrail topic, option history can be fetched).
Alpaca requests: **18, all GET** (limit 25), paced 2.5 s apart during market hours, 0 rate-limit answers. MarcoFlow: 0.
The locked block 2024-11-01..2025-02-28 was not requested (asserted in the probe script).

**In plain words (problems first).**
1. **Thin coverage is the main risk.** Only names with weekly options trade both legs of an at-the-money straddle
   between 09:40 and 09:50 often enough. In the probe: 17 of 18 name-sessions for the liquid lists (A / B / C of
   `research/options_1206/out/liquidity_by_name.csv`), 8 of 16 for the wide-spread list D, 0 of 11 for
   monthly-only names (AAL apart, which now has weeklies). Small hand-picked sample: 48 name-sessions, 4 dates.
2. **No historical option quotes** (the quotes endpoint answers 404). Spreads cannot be seen on the day: the cost
   has to come from the 2026-12-04 snapshot table, which looks backward up to 20 months. State it with every cost line.
3. **Open interest in the contracts endpoint is the LAST value** (stamp = day before expiry), so for a contract
   that expires later than the session it is look-ahead. Never use it as a filter. (Same finding as KQ-05.)
4. Option bars exist only for minutes with a trade, and the two legs print at different minutes while the stock
   moves: the 10-minute VWAP of a leg can sit 8-30% from its last print. The straddle price needs a staleness rule.
5. Everything else works: expired single-name contracts list with strikes, 1-minute bars and trades come back for
   2025-06-13 (DEV), 2026-09-08 and 2026-09-11 (HOLDOUT, 2-year tier) and 2026-12-18 (HOLDOUT, Live tier).
   Option bars start 2024-01-18, so all 175 DEV-score and all 141 HOLDOUT sessions are inside the covered range.

## 1. Dedup — is more than half of KH-09 already answered? No.

Searched: `research/kestrel/REGISTRY.md`, `research/kestrel/KNOWLEDGE.md`, `research/explorer/TOPICS.md` (6 hits,
none on implied move), `research/explorer/INDICATORS.md` (0 hits), `research/backlog.jsonl` (21 lines match
"option", all through the word "options" in ordinary titles except `sw-w5-options-flow`, status idea, and
`regime1029-preopen-vol-regime`, status idea), folder names and NOTES / REPORT text under `research/` for: implied
move, straddle, implied volatility, options, variance risk premium, earnings implied move.

| prior work | what it did | what it did NOT do |
|---|---|---|
| `research/options_1206/REPORT.md` (P35, 0 of 206 cells) | 3,092 Live trades repriced as 12 option structures on 64 liquid names (all lose after costs); SPY / QQQ same-day long straddle and short condor / butterfly from 09:50, 633 sessions (straddle −5.9% after costs, −3.0% before); SPY's realised move was a median 0.73 x the straddle-implied move and beat it on 35% of days; condor-vs-straddle by MCF reading 5 of 48 cells, none t >= 2 | No single-name implied-vs-realised number. Its single-name rows are MCF trade entries (direction bets at trade time), not a 09:50 cross-section. No who-moves list, no matched unflagged control, no recall question |
| `research/options_1201/intraday/REPORT.md` (0 of 8) | 11 megacap names / index funds: day size is predictable from RVOL, gap and prior range, "but option prices already charge for it" (10:00 straddles lost 4-18% on those days, FIT block only) | Nearest neighbour. 11 names chosen for liquidity, conditioned on each name's own day (time series), in-sample block only; not the cross-section of 3,000+ names, not a ranked 50-name list, no control names, no holdout |
| `research/options_hold_1206/REPORT.md` | Expiry chooser: "if I expect a move of X within H days, which expiry?" 33 names, descriptive | Assumes the move; does not ask whether flagged names move more than priced |
| `research/swarm_1207/REPORT.md` and `C_earnings/PREREG.md` | "Rough straddle" figures on busy / quiet stacks from a model; PREREG line 69: "Implied volatility / option prices are not available"; REPORT asks for "real option quotes ... before anyone believes them" | No real option prices at all: an open request this run can answer |
| `research/kestrel/runs/2026-12-30-KQ-dealer-gamma` (KQ-05, FAIL) | SPY only: a gamma estimate from start-of-day open interest of same-day-expiry SPY options vs afternoon momentum / reversal and day range, 247 holdout sessions. Left the endpoint notes reused here | Used open interest, not option prices; one index fund; no implied move; no single names |
| `research/explorer` B19 / B22 (FAIL), B77 / B81 (open, Explorer-B's) | Option expiry as a forced-trade event; weekday expiries and intraday reversal | Expiry calendar effects on stock returns, not implied vs realised |
| KH-04 / KH-05 / KH-06, KQ-01 | The 09:50 who-moves rankers, the rebuilt mover catalogue, the DEV / HOLDOUT split; HAR range forecasts from bars | No option data anywhere |

Share already answered: the index-fund part (SPY / QQQ: realised below implied) and "size is priced" for 11 megacaps
in-sample. The population (names a 50-name 09:50 list flags), the control, the holdout and the recall question are
all new: well under half. Source of the row: `research/kestrel/fable_review_1226/REVIEW.md` line 182.

## 2. Guardrail check (rule 26 list in KESTREL.md)

Not on the list: no books by green %, day-type switch, hedge promotion, sizing tilt, trade cap, CWT12 / CWT14
variant, top-5 execution tune, -FD copy, stacked copy, gate on a proven setup, replay "meets parent", early kill,
Guild / Reddit / Top-5 B work, GEN output, raw what-if sum, latency / streaming / limit-entry project, or STOP2 item.
Boundaries to keep in the pre-registration:
- The output is a measurement and, at most, a proposal. An implied-move reading must not be proposed as a gate or
  live filter on existing setups (that would be "gates on proven setups" / "live per-setup filters from short samples").
- No limit-entry or fill-improvement work on the option legs (options_1201's limit-and-chase practice is not re-opened).
- Prior result to carry in every report: options as an MCF overlay, 0 of 206 cells (`research/options_1206/REPORT.md`).
  A positive option-leg line here would be the first and needs the full skeptic treatment.

## 3. Data availability (probe: `/home/user/kh09-scratch/dispatch/probe.py`, raw answers beside it, not in git)

| what | endpoint | result |
|---|---|---|
| Expired contracts and strike grid | `GET paper-api.alpaca.markets/v2/options/contracts?status=inactive&underlying_symbols=<comma list>&expiration_date_gte=&expiration_date_lte=&limit=10000` | Works with 8-16 underlyings in one call (974-2,278 rows, 0.5-1.1 MB, one page). Fields: id, symbol, name, status, tradable, expiration_date, root_symbol, underlying_symbol, underlying_asset_id, type, style, strike_price, multiplier, size, open_interest, open_interest_date, close_price, close_price_date, ppind |
| Option 1-minute bars | `GET data.alpaca.markets/v1beta1/options/bars?symbols=<up to 32 tried>&timeframe=1Min` | Works for expired contracts. Fields: t, o, h, l, c, v, vw, n. Only minutes with a trade |
| Option trades | `GET data.alpaca.markets/v1beta1/options/trades` | Works. Fields: t, p (price), s (size), x (exchange), c (condition) |
| Historical option quotes | `GET data.alpaca.markets/v1beta1/options/quotes` | **404: not available.** Spreads only from live snapshots (the 12-04 table) |
| How far back | daily bars asked from 2023-11-01 | First bar 2024-01-18; a December 2023 contract returns nothing. Usable range 2024-01-18..today, less the locked block |

Sessions (from `../2026-12-31-KH-down-moves-up-days/build/sessions.csv`): DEV 2025-04-07..2026-05-21 (100 fit /
5 purge / 175 score), purge 2026-05-22..05-29, HOLDOUT 2026-06-01..2026-12-23 (141; 88 on 2-year history bars, 53 on
Live session bars). **All inside the option-bar range.**

Probe counts, both legs of the nearest-expiry at-the-money straddle traded inside 09:40-09:50 ET:

| session | names | both legs traded |
|---|---|---|
| 2026-09-11 Fri, same-day expiry, 8 A / B / C names | ARM SMCI HIMS GLW TGT BA IREN CRWD | 7 of 8 (TGT call silent) |
| 2026-09-08 Tue, expiry 09-11, 7 list-D names | AVAV GLXY BSX NVO ETHU WRBY LOW | 5 of 7 (often 1-2 trades a leg) |
| 2026-09-08 Tue, 9 "no weekly" names | AAL SPEM ARE KYMR ONTO AMP CRL SNX KDP | 1 of 9 (AAL, which had a weekly) |
| 2025-06-13 Fri (DEV), 10 mixed | ARM SMCI HIMS BA AVAV GLXY AAL LOW TGT NVO | 7 of 10 |
| 2026-12-18 Fri (Live tier), 14 mixed | the 10 above + ARE KDP ONTO WRBY | 8 of 14 |

By list: A / B / C 17 of 18; D 8 of 16; "no weekly" 3 of 14 (all three are AAL; 0 of 11 without it). The table's
`has_weekly` flag is a 12-04 snapshot and can be wrong for other dates (AAL): take the expiry grid from the
contracts endpoint per session, not from the table.

**Coverage estimate for a 50-name 09:50 list (rough; the builder must count it before anything is scored).**
`liquidity_by_name.csv` has 1,536 live-traded names: 12 A, 21 B, 31 C (64 names with an at-the-money weekly spread
<= 10% of premium), 478 D, 994 "no weekly"; 1,365 have a monthly quote. Weighting the probe rates by those shares
gives about 20-25% of names with a usable 09:40-09:50 straddle print: **about 8-15 of 50 names a session** with an
implied move (about 1,400-2,600 DEV-score and 1,100-2,100 HOLDOUT name-sessions), and **about 2-5 of 50** inside the
tradable lists A / B / C. A who-moves list leans to volatile names (more option activity) and to small caps and
leveraged funds (less): direction of the bias unknown. If the real count is under about 5 a session, the
measurement still stands on the 09:50-10:30 window fallback below, but the trade line does not.

**How to build the 09:50 straddle per (name, session).**
1. Spot S = close of the stock's 09:49 bar (stored bar packs, no request).
2. Contracts call for the session's names (batches of about 25 underlyings; expiries [session, session + 8 days];
   second pass [session + 9, session + 45] for names with nothing). Nearest expiry >= session; strike nearest S
   (tie: lower). Keep `days_to_expiry` and whether expiry = session ("same-day" subset, mostly Fridays for single
   names; daily only for a few index funds).
3. Bars call for the chosen call and put, 09:40-09:50 ET (bar stamps are UTC: 13:40 EDT, 14:40 EST). Leg price =
   close of the leg's LAST bar in the window, registered staleness rule: both legs must print at or after 09:45 and
   the stock must not have moved more than a registered amount (for example 0.25 x the straddle) between the two
   prints; otherwise the name is "no implied move" for that session (counted, reported, never filled in). Report the
   10-minute VWAP version beside it as a sensitivity line. Trades endpoint only if condition codes are needed to drop
   multi-leg prints (doubles the requests for that window).
4. Implied move to the close: same-day expiry: straddle / S directly (minus the small strike offset |S − K|, or use
   2 x the out-of-the-money leg + |S − K|). Later expiry: back out one volatility from the straddle (Black-Scholes,
   options_1201 `optdata.implied_vol`) and scale by sqrt(trading time 09:50-16:00 / trading time to expiry), with a
   registered intraday time-of-day weight (KQ-01 hour profile) as the second line. Flag earnings before
   expiry (F1 mark from KH-06): those straddles price the event, not today.
5. Exit prices for any trade line: same-day expiry settles at intrinsic from the stock's 15:59 close (no request);
   later expiries need the 15:50-15:59 option bars (same staleness rule, missing = dropped and counted).

**Request budget.** Per session with 50 flagged + 50 control names: contracts 4-8 calls, entry bars 2-3 (100
symbols a call), exit bars 2-3, about 12 in all. 316 sessions (175 DEV-score + 141 HOLDOUT) x 12 = about 3,800 GETs;
with paging and retries plan **about 5,000**, plus about 300 if the 100 DEV-fit sessions are wanted. At 120 a minute
that is 45-60 minutes, **after 16:05 ET only** (it is a bulk pull; today is a full session). Before 16:05 only a
few-session smoke test under 60 a minute. Disk: a contracts answer is about 70 KB per name: parse and keep only the
chosen rows (316 sessions of raw answers would be about 2 GB); batching names by price and adding
`strike_price_gte / lte` should cut it about 10-fold (documented parameter, not tried here).
The HOLDOUT option pull may be done by the builder as a blind fetch (no outcome joined), like KH-06's news pull.

**Costs.** Stock legs: LR8 via `mcf.costs` (as KH-04..06 import it). Option legs: options_1206 model = measured
spread x 1.5 + $0.05 a contract a side, spreads from `research/options_1206/out/spread_table.csv` (by name, expiry
bucket, delta bucket; 12-04 snapshot); "tight" = half spread, comparison only. Names outside the table: no trade
line (measurement only), or a registered fallback by price and option-volume bucket, labelled.

## 4. Design hints for the pre-registration

1. **Primary = a measurement, not a trade.** Ratio R = realised |move| 09:50 -> 15:59 divided by the implied move
   to the close, per name-session; primary statistic = per-session mean of log R (or the share with R > 1) on
   flagged names MINUS the same on matched unflagged optionable names (matched on price, option-volume / list
   bucket, days to expiry, and ATR), day-clustered t. Known anchor: SPY median 0.73, R > 1 on 35% of days
   (options_1206). The control is what separates "who-moves names are under-priced" from "all straddles lose".
2. **Clean subset = same-day expiry** (no scaling model): report it first and alone. Later expiries are the bulk
   and depend on the scaling rule: register one rule, show one alternative, count both.
3. **Realised move definition must match the instrument.** A straddle pays on |close − strike|, the catalogue
   labels a mover by its best 90-minute move. Register both: close-to-close |S_1559 / S_0950 − 1| for the pricing
   question, and catalogue membership / max excursion for the Move Hunt question (a touch-and-return move pays a
   held straddle nothing, so add one exit-at-fixed-clock line, e.g. 11:30, only if counted as a configuration).
4. **Move Hunt angle: does the implied move add recall?** Add the 09:50 implied move (in ATR units, and as a ratio
   to the name's bar-based forecast) as a tenth fact to the frozen KH-04 logistic, refit on DEV-fit only, and score
   recall@50 of the day's 50 catalogue movers against the nine-fact ranker ON THE SAME optionable sub-universe
   (both rankers restricted to names with an implied move, otherwise coverage is confounded with skill). Bar in the
   KH-04 style (+1.0 recall point, day t >= 1.67 or the run's own). Also the reverse: among flagged names, does a
   high implied move mark the ones that do move (precision split at the DEV median).
5. **Trade line, costs in, secondary:** long straddle 09:51 -> 15:55 on flagged names in lists A / B / C only, and
   the mirror short straddle as a description (undefined risk: report worst day and worst name, never propose it
   bare). Per line: n, sessions, mean, mean w/o best day, w/o top 2 days, best-day share, day-clustered t, cost
   model and tight line. Expect few names a session: fix a minimum (for example >= 30 sessions with >= 1 trade) or
   call the line "not measurable".
6. **Selection and look-ahead traps to register.** (a) Having a 09:40-09:50 print is itself a "busy name" signal:
   the control must also have a print. (b) Never filter on `open_interest` or `close_price` from the contracts
   endpoint. (c) A second, wider window (09:50-10:30 first print, entry moved to match) is a salvage line, counted
   as a configuration. (d) Earnings-day names (F1) and leveraged funds shown apart. (e) 2-year tier vs Live tier
   shown apart (53 HOLDOUT sessions on Live session bars); survivorship in the 2-year packs as in KH-04..06.
   (f) Spreads are from 12-04: a cost line for 2025 sessions is an assumption, say so.
