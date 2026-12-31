Educational only — not financial advice

# KH-06 Big down-moves on SPY-up days — SKEPTIC (costs and tradability)

**In plain words (what broke first).**
1. **The capture number is far too generous for trading use.** The report says the 09:50 list holds 6.3 of the
   day's 25 down-movers, 5.0 of them shortable. Real quotes at 09:51 show **64% of those flagged shortable
   down-movers sit in names MCF's own live spread gate would refuse** (spread over 30 bp, or over a quarter of
   the stop). About **1.8 a session pass the gate, 1.6 with at least 1R of fall left: 6-7% of the 25**, not 20%.
2. **The list's hits are the wide names.** Among list names that are shortable AND pass the gate, 9.3% make the
   down list; among those that fail the gate, 15.5% (difference −4.5 points, day t −3.07; DEV sample −8.9,
   t −2.91). Precision for a tradable name is about 9-10%, not 12.6%, and it is still as often an up-mover (9.3%).
3. **CAPTURE = FAIL is confirmed and gets worse.** With the short sold at the real 09:51 bid and covered at the
   real 11:21 offer: **−0.252R a trade** (2,248 sampled trades, 141 sessions, day t −5.79); −0.376R with MCF
   shadow fills B. The gate-passing half alone: −0.181R (t −3.51). Before any cost the trade is +0.011R: nothing.
4. **At the quote the list is clearly worse than other shortable names** (−0.113R, t −2.58), because it pays
   0.04R more spread on top of a slightly worse gross result.
5. **What held.** LR8 equals `mcf.costs` to 0.001R. The builder's stops and fills recompute exactly. The 09:51
   open print is a fair mid. Entering a minute later changes nothing. The report's "at the quote" level
   (−0.240R) was nearly right, for an offsetting reason. Borrow and restriction flags do not hide a prize.

My view: **WHO = FAIL stands, WHICH WAY = FAIL untouched by this lens, CAPTURE = FAIL stands by a wider margin.**
Nothing I found points toward a false FAIL. Two descriptive lines of HOLDOUT.md need restating (K2 funnel, K3
precision): section 9.

## 0. What I did, sources, rules kept

- **Sources.** (a) A **bar study**: DEV-score 175 sessions 2025-09-09..2026-05-21 (2-year history bars) and
  HOLDOUT 141 sessions 2026-06-01..2026-12-23 (88 on 2-year history bars + 53 on Live session bars). Engine of
  every R: **"KH-04 bar-return event study with costs"** (short at the 09:51 open, 1R = 0.25 x ATR14, 1R stop on
  1-minute highs, 90-minute time exit). (b) **Alpaca SIP quotes sample**: best bid and offer in force at
  09:51:00 and 11:21:00 ET. Neither is Live trades, neither is a 2-year backtest.
- **Quote sample.** Seeded (20261231), drawn from feature columns only (frozen rank, shortable flag, entry
  minute) before any quote was seen. All 141 HOLDOUT sessions + 40 random DEV-score sessions; per session 16 C1
  events, up to 6 list names that are not shortable, 8 other shortable names. 5,374 name-sessions planned,
  5,373 returned at both instants; median quote age 0.01 s; 46 rows (0.9%) rescaled to the bar price basis.
- **Alpaca use.** 554 GET requests to the historical quotes endpoint (4 in a one-session probe) + 1 GET of the
  asset list; about 03:40-04:00 ET, market closed; at most 30 a minute. No bars pulled, no order endpoint. Keys
  read from the environment and in no file (checked). MarcoFlow 0. Two requests to an exchange short-sale list
  were refused by the network policy (nothing downloaded).
- **Locked block.** Not read (asserted in the loader; nothing before 2025-09-09 is opened by my code).
- **The holdout was not re-scored.** Registered cells were reproduced only (C1 −0.109 / −0.051 / −0.240 /
  −0.366 holdout and −0.182 DEV: exact). Every other row here is **POST-HOC**, counted in section 10, and cannot
  pass anything.
- **Rule-change note.** No MCF rule change enters these numbers. 1R is 0.25 x ATR14 of the name, not an account
  R. The live spread gate (30 bp / 25% of the stop) and the ARENA 0.15R cost filter (in force from session
  2026-12-02) are applied as measurements only. No gate, switch or filter is proposed (rule 26).
- **Not done:** no commit, no push; REGISTRY, KNOWLEDGE, backlog, ledger, config untouched. KH-16 (restriction
  ceiling by minute) and KH-10 are left unanswered.

| script (`code/`) | what it does | output (`skeptic_costs/`) |
|---|---|---|
| `skeptic_costs_common.py` | loader, frozen ranks, statistics; LR8 formulas imported from KH-04's skeptic | |
| `skeptic_costs_01_bars.py` | reproduce C1, LR8 check, own trade recomputation, charged costs, late entry, restriction, borrow proxies, WHO on shortable names | `01_out.txt`, `01_summary.json` |
| `skeptic_costs_02_quotes_sample.py` | the paced quote pull (GET only; KH-05 skeptic's puller) | `02_quotes_pull_log.json` |
| `skeptic_costs_03_borrow.py` | borrow snapshot against today's asset list | `03_out.txt` |
| `skeptic_costs_04_quote_fills.py` | spreads, live gate, print against quote, C1 at the quote | `04_out.txt`, `04_spreads.csv`, `04_half_spread_table_*.csv` |
| `skeptic_costs_05_extras.py` | survivorship, stop size, engine against Live | `05_out.txt` |
| `skeptic_costs_06_gate_excess.py` | list against other shortable names at the quote; WHO and capture with the gate | `06_out.txt` |

## 1. Attacks and outcomes

| # | attack | outcome |
|---|---|---|
| 1 | LR8 is not the `mcf.costs` one | **held**: 600 sampled shorts against `mcf.costs.lot_costs`, largest difference $0.004 a share = 0.0009R (the builder prices the exit slip on the entry price) |
| 2 | builder's stops / fills wrong | **held**: own recomputation from the minute window, 5,585 + 6,358 trades: gross R identical, 0 stop flags differ, entry = the bar's open on every row |
| 3 | entry at the 09:51 open is not achievable | **partly broke**: the print is the mid on average (−0.07 bp; inside the quote 96.5%), so it is a price, not a fill. A market sell gets 13.3 bp less (median 8.4) = 0.16R. 98.3% of events enter at 09:51 exactly |
| 4 | result depends on the exact minute | **held**: entry at the 09:52 open instead: +0.020R gross on the holdout (5,467 / 141, w/o best +0.016, w/o top 2 +0.014, share 17%, t 1.60 / 1.37), +0.013R on DEV (t 1.07). No timing edge either way |
| 5 | "at the quote" uses an 11:21 table at 09:51 | **true in method, level nearly right**: section 3 |
| 6 | names too wide for MCF's live gate | **broke**: 51% of C1 events, 64% of the hits (section 4) |
| 7 | WHO signal lives in untradable names | **partly broke**: precision 9.3% in gate-passing names against 15.5% in gate-failing ones (section 5) |
| 8 | list no better than random hides a cost difference | **broke further**: list pays +0.038R more crossing; at the quote it is −0.113R worse than other shortable names (section 3) |
| 9 | restriction flag hides a prize or is mis-built | **held**: section 6 |
| 10 | borrow flag is one late snapshot | **cannot be dated; immaterial to the FAIL**: section 7 |
| 11 | engine kinder than Live | **yes, by about 0.12-0.16R at LR8** on the same 15 up days (section 8) |
| 12 | tight stops / cost filter rescue or sink it | no rescue: section 8 |
| 13 | survivorship | universe is 99%+ names still listed today; cannot be repaired here (section 8) |
| 14 | C2 (10:31 entry) at the quote | **not measured** (no 10:31 quote sample); its registered quote line stays an 11:21 extrapolation |

## 2. Costs: what a C1 short pays (HOLDOUT, 5,585 trades; DEV beside)

1R is 75 bp of price at the median (86 bp mean). Stop rate 53% (DEV 58%).

| cost line | charged per trade | stopped / not stopped | DEV-score |
|---|---|---|---|
| LR8 | 0.064R | 0.085 / 0.041 | 0.067R |
| LR8-strict | 0.122R | 0.154 / 0.087 | 0.132R |
| at the quote, registered (LR8 + 2 x 11:21 half-spread on every trade) | 0.254R | 0.276 / 0.229 | 0.258R |
| **at the quote, measured (Q1: own 09:51 and 11:21 quotes + LR8; a stop pays the entry crossing only)** | **0.263R** | | 0.273R (40 sessions) |
| **MCF shadow fills B (Q2)** | **0.388R** | | 0.407R |

HOLDOUT.md's "0.12R strict, 0.25R at the quote, 0.38R shadow fills B" stands. Break-even: the short needs
+0.26R before costs to pay the quote (+0.39R for shadow fills B); it makes +0.011R.

## 3. Measured spreads and C1 at the quote (Alpaca SIP quotes sample; POST-HOC)

| group (HOLDOUT, 141 sessions) | n | 09:51 spread mean / median | in R | 11:21 spread | round trip crossed | run assumed | fails the live gate |
|---|---|---|---|---|---|---|---|
| C1 events (shortable, top 50) | 2,248 | 26.9 / 19.1 bp | 0.33R | 14.0 bp | 20.5 bp | 13.6 bp | **51.3%** |
| C1 events that are down-movers (hits) | 281 | 33.9 / 26.2 bp | 0.41R | 19.0 bp | 26.5 bp | 14.1 bp | **63.7%** |
| C1 events on the UP list | 263 | 31.5 / 24.0 bp | 0.41R | 16.8 bp | 24.2 bp | 14.1 bp | 61.2% |
| C1 events, not down-movers | 1,967 | 25.9 / 18.5 bp | 0.32R | 13.3 bp | 19.6 bp | 13.5 bp | 49.5% |
| other shortable names | 1,128 | 23.3 / 16.2 bp | 0.24R | 12.7 bp | 18.0 bp | 12.4 bp | 40.2% |
| top 50, restricted | 317 | 32.4 / 21.8 bp | 0.22R | 18.7 bp | 25.6 bp | 12.7 bp | 40.7% |
| C1, 2-year history bars tier | 1,408 | 27.7 / 20.0 bp | 0.33R | 14.3 bp | 21.0 bp | | 52.5% |
| C1, Live session bars tier | 840 | 25.7 / 18.3 bp | 0.31R | 13.6 bp | 19.6 bp | | 49.3% |
| C1, S950 up-state mornings | 752 | 27.5 / 18.8 bp | 0.33R | 14.8 bp | 21.1 bp | | 50.4% |
| C1, price $20-50 | 380 | 13.9 / 9.4 bp | 0.15R | 7.0 bp | 10.4 bp | | 16.1% |
| C1, price $100-250 | 723 | 33.0 / 25.9 bp | 0.41R | 16.8 bp | 24.9 bp | | 67.8% |
| C1, price $250+ | 524 | 35.2 / 28.0 bp | 0.45R | 18.4 bp | 26.8 bp | | 69.5% |
| DEV sample: C1 events (40 sessions) | 640 | 25.8 / 18.0 bp | 0.34R | 14.7 bp | 20.3 bp | 13.3 bp | 48.8% |

- The 09:51 spread is about twice the 11:21 one. The run's table assumed a 13.6 bp round trip; measured 20.5 bp.
- **C1 events minus other shortable names, paired by session:** spread +3.6 bp (w/o best day +3.4, w/o top 2
  +3.2, best-day share 7%, day t 3.98, carry t 3.05); in R +0.083 (t 7.66 / 5.34); gate-fail share +11.1 points
  (w/o best +10.6, w/o top 2 +10.2, share 5%, t 5.11 / 4.11). DEV sample: +4.9 bp (t 2.29), +11.6 points
  (t 3.11).
- Gate failures are mostly the "quarter of the stop" leg (49.6%; 33.1% are over 30 bp), so they are tied to this
  engine's 0.25 x ATR stop at 09:51.

**C1 at the measured quote (short sells at the bid, covers at the offer; per-session mean R).**

| block, rows | cost | n / sessions | avg R | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|
| HOLDOUT, sampled, own quotes | before costs | 2,248 / 141 | +0.011 | −0.001 | −0.010 | 105% | 0.25 | 0.27 |
| | LR8-strict | | −0.109 | −0.120 | −0.130 | n/a | −2.47 | −2.65 |
| | registered quote line | | −0.238 | −0.250 | −0.259 | n/a | −5.44 | −5.71 |
| | **Q1 measured quote** | | **−0.252** | −0.264 | −0.274 | n/a | −5.79 | −5.85 |
| | **Q2 shadow fills B** | | **−0.376** | −0.388 | −0.398 | n/a | −8.55 | −8.55 |
| | Q1, passing the live gate (49%) | 1,095 / 141 | −0.181 | −0.192 | −0.203 | n/a | −3.51 | −4.00 |
| | Q1, failing the gate | 1,153 / 141 | −0.331 | −0.348 | −0.361 | n/a | −6.22 | −6.23 |
| DEV sample, own quotes | Q1 | 640 / 40 | −0.307 | −0.340 | −0.376 | n/a | −3.65 | −3.49 |
| | Q2 | | −0.441 | −0.476 | −0.511 | n/a | −5.13 | −4.87 |
| | Q1, passing the gate (51%) | 328 / 40 | −0.262 | −0.312 | −0.351 | n/a | −2.49 | −2.54 |
| HOLDOUT, all rows, price x volume table | Q1 | 5,585 / 141 | −0.283 | −0.292 | −0.300 | n/a | −7.61 | −7.71 |
| | Q1, S950 up-state | 1,837 / 47 | −0.247 | −0.273 | −0.297 | n/a | −3.39 | −3.58 |
| | Q1, ex-post up days (description) | 1,238 / 32 | −0.559 | −0.590 | −0.606 | n/a | −10.26 | −12.02 |
| DEV-score, all rows, table | Q1 | 6,358 / 175 | −0.343 | −0.354 | −0.363 | n/a | −9.48 | −9.82 |

- Carry forward the **sampled, own-quote** line (−0.252R / −0.376R). The table line is about 0.03R too harsh:
  inside a price bucket the wide names also have the large ATR, which a table of basis points cannot see.
- The registered at-the-quote level (−0.240R) was within 0.012R of the measured one. Two errors offset: it used
  a spread half as wide as the real 09:51 one, and it charged the exit crossing on stopped trades.
- Gate-passing entries have a mean spread of 10.4 bp; MCF's Live journals show 9.3 bp at the signal
  (`research/live_ready/NOTES.md`, quoted by KH-04's skeptic). The sample agrees with Live where Live exists.
- **List against other shortable names of the same session** (a plain random short, not the registered matched
  one; HOLDOUT sample): before costs −0.067R (t −1.52); LR8-strict −0.079R (w/o best −0.089, w/o top 2 −0.100,
  t −1.75 / −1.66); **at the measured quote −0.113R** (w/o best −0.124, w/o top 2 −0.134, t −2.58 / −2.45).
  Crossing charged: list 0.200R, others 0.162R, difference +0.038R (t 5.97 / 4.27). DEV sample: −0.166R at the
  quote (40 sessions, t −1.87). The registered excess (−0.032R, t −1.14) understates how much worse the list is.

## 4. Capture restated (HOLDOUT, a session, of 25 down-movers)

| step | HOLDOUT.md | with the live spread gate |
|---|---|---|
| on the 50-name list | 6.31 | 6.31 |
| shortable with a valid trade | 5.00 | 5.00 |
| and passes MCF's live spread gate at 09:51 | not shown | **1.8** (36.3% of 281 sampled hits pass) |
| and at least 1R of fall left | 4.43 | **1.6** (32.7%) |

- Gate-fail share, flagged down-movers minus other C1 events, paired by session: **+10.8 points** (w/o best day
  +10.1, w/o top 2 +9.5, best-day share 7%, day t 3.11, carry t 3.01; 120 sessions).
- DEV sample (40 sessions, 91 hits): 31.9% pass, 25.3% pass with room: 4.85 → 1.5 → 1.2 a session.
- Why: a list scored in ATR units, at 09:50, on names with fresh news, picks high-priced names whose spread is
  wide next to a quarter-ATR stop. Mechanism, not a proposal.

## 5. Does the WHO signal survive in names that can be shorted?

- **Shortable names only** (rank and target inside common + easy to borrow + not restricted; bar study). The
  50 best shortable names hold 30.0% of the 19.5 shortable down-movers a session = 5.9 (random 6.0%); precision
  11.6% down list, 10.5% up list, base 2.3%. Side-aware minus side-free: **−0.17 points** on the holdout (140
  sessions, w/o best −0.30, w/o top 2 −0.42, t −0.30 / −0.30); DEV-score −1.88 (175 sessions, w/o best −2.00,
  t −2.95 / −3.22). Up-state mornings −0.43 (46 sessions, t −0.42) / DEV −2.93 (52, t −1.98). A1's sign and
  MISS are unchanged. Shorting all 50: −0.102R after LR8-strict (7,050 / 141, w/o best −0.112, w/o top 2
  −0.120, t −2.74 / −3.00); DEV −0.187R (t −5.44).
- **Shortable AND passing the live spread gate** (quote sample): **9.3% on the down list, 9.3% on the up
  list** (1,095 events); gate-failing 15.5% / 14.0% (1,153). Gate-pass minus gate-fail precision, paired by
  session: −4.5 points (w/o best −4.9, w/o top 2 −5.2, t −3.07 / −2.81); DEV sample −8.9 (t −2.91 / −3.31).
  Other shortable names passing the gate: 1.6% down, 1.3% up. So the screen still finds movers among tradable
  names (about 6 times the base), at about three quarters of the reported precision, with no side.
- **Hit-rate needed.** Gate-passing C1 shorts at the quote: a hit pays +0.72R (102 trades), a miss −0.23R
  (993). Break-even needs 24% hits; the list delivers 9.3%. All sampled hits: +0.72R (281 / 120, w/o best
  +0.65, w/o top 2 +0.61, share 10%, t 3.95): hindsight, not tradable.

## 6. Short-sale restriction (bar proxy)

- Proxy = prior session's low, or today's regular-hours low before the entry, at or under 0.90 x the close
  before. Regular-hours bars only, which is the right window. **Not verified against an exchange list** (host
  refused); treat levels as approximate.
- Reproduced: 8.4% of the list is restricted at 09:51 (2.4% carried from yesterday, 6.0% tripped this morning)
  against 3.0% of all names; DEV 11.7% against 2.5%. The side-aware ranker gives `ssr_f` a positive weight, so
  of 50 slots a session **39.6 are tradable shorts, 4.2 restricted, 7.0 not common or class unknown** (DEV 36.3
  / 5.8 / 9.8). 10.3% of flagged down-movers are restricted.
- No prize is hidden there. Restricted list names, if they could be sold at the market (they cannot):
  +0.051R after LR8-strict on the holdout (592 / 129, w/o best +0.016, w/o top 2 −0.013, best-day share 69%,
  t 0.53 / 0.42); DEV −0.183R (1,023 / 162, t −2.89). Their 09:51 spread is 32 bp.
- After the entry: 0.8% of C1 events (2.7% of the flagged down-movers) trip the rule during the 90 minutes. A
  held short is unaffected; a new or re-entry would need a passive sell. 1.5% are already down 7% at the entry.

## 7. Borrow (easy-to-borrow flag)

- The flag is one file of 1,226 symbols dated 2026-12-26. Against today's Alpaca list (2026-12-31): 24 of 1,159
  flagged names are no longer easy to borrow and 12 went the other way, in five days. 1.0% of C1 events are in
  names not easy to borrow today. **It cannot be dated back** to 2025-09..2026-12; names with fresh bad news are
  the likely hard-to-borrow ones on the day, so the true shortable set of the hits is probably smaller.
- "Class unknown" (10.9% of holdout rows, 16.3% DEV) means "not in that file", not "not shortable": 77% (68%)
  of those rows are easy to borrow today. Adding them: C1 −0.112R after LR8-strict (5,998 / 141, w/o best
  −0.123, t −2.85 / −2.97); the added names alone −0.143R (413 / 124, t −1.22). The funnel moves from 5.00 to
  5.38 flagged shortable down-movers a session (before the spread gate). No change of verdict.
- Stricter liquidity proxies for "could be borrowed then" (LR8-strict): price over $20 and ADV over $50M
  −0.095R (5,216 / 141, t −2.42); over $100M −0.096R (4,566 / 141, t −2.34). C1 events are liquid names
  (median price $115, median ADV $196M; 1% under $10), so borrow is the smaller problem; the spread is the big one.

## 8. Engine against Live, stop size, cost filter, survivorship

- **Engine against Live (sanity; different populations).** On the 15 ex-post up sessions of the Live session
  bars tier (description only): this engine's short of every shortable name **−0.315R after LR8** (12,540 / 15,
  w/o best −0.368, w/o top 2 −0.413, t −3.75 / −4.75); C1 −0.350R (573 / 15, w/o best −0.421, t −3.89). MCF
  Live arena shorts on up days: **−0.471R** (4,647 trades, 15 sessions, w/o best −0.543, day t −3.51;
  `research/bdi/upshort_1222`). The engine at LR8 is about 0.12-0.16R kinder than Live; at the measured quote
  it is harsher (−0.56R on ex-post up days). Live sits between the two, as expected for an engine that fills at
  a mid print.
- **Stop size.** 11.9% of C1 events have 1R under 50 bp: −0.299R after LR8-strict (663 / 128, t −4.15). 1R of
  100 bp or more: −0.028R (1,501 / 140, w/o best −0.052, t −0.42; before costs +0.061R); DEV −0.135R (1,771 /
  175, t −2.38). No stop-size group is positive after costs on both blocks.
- **ARENA cost filter (stop-exit cost over 0.15R).** 20.0% of C1 events fail it (DEV 22.3%); 19.1% of flagged
  down-movers. The passing 80%: −0.071R after LR8-strict (4,468 / 141, w/o best −0.082, t −1.79); DEV −0.154R
  (t −3.93). Measured, not proposed.
- **Survivorship.** Only 0.5% of holdout rows on the 2-year tier (0.8% of its down-movers) are in symbols not
  listed today; 0.1% on the Live tier. The universe is today's survivors, so delisted fallers are missing and
  cannot be added from these packs.
- **Both sides.** Short +0.013R and long −0.046R before costs on the holdout; DEV −0.051R / +0.017R. The sign
  flips between blocks; the sum of the two stops is −0.033R / −0.034R (t −1.2). No side to trade.

## 9. Verdict per claim and corrected headline numbers

| claim (HOLDOUT.md) | verdict | corrected / confirmed number |
|---|---|---|
| LR8 equals `mcf.costs` | **stands** | largest difference 0.0009R |
| C1 −0.109R after LR8-strict; CAPTURE = FAIL | **stands** | reproduced exactly |
| C1 at the quote −0.240R | **stands in level, weak in method** | **−0.252R** measured (w/o best −0.264, t −5.79) |
| C1 shadow fills B −0.366R | **stands** | **−0.376R** measured (t −8.55) |
| cost of the trades 0.12R / 0.25R / 0.38R | **stands** | 0.122R / 0.263R / 0.388R |
| excess over random short −0.032R (t −1.14) | **weakened: too kind** | −0.113R against other shortable names at the quote (t −2.58); list pays +0.038R more spread |
| K2 funnel: 5.00 shortable, 4.43 with room | **refuted for trading use** | **1.8 pass the live spread gate, 1.6 with room** (of 25) |
| K3 precision 12.6% (base 2.15%) | **weakened** | **9.3%** among shortable gate-passing names (9.3% on the up list); 15.5% among gate-failing |
| K4 restricted 8.4% against 3.0% | **stands** (proxy unverified) | 39.6 of 50 slots are tradable shorts |
| A1 side-aware adds nothing (−0.79 points) | **stands** | shortable names only: −0.17 points (t −0.30); DEV −1.88 (t −2.95) |
| WHO level: 6.3 of 25 in 50 names | **stands as a screen, not as capture** | 5.9 of 19.5 when list and target are shortable-only |
| entry at the 09:51 open | **weakened** | fair mid, not a fill: a market short gets 13.3 bp (0.16R) less |
| borrow flag caveat | **stands, cannot be dated** | immaterial to the FAIL |
| C2 / C3 / C4 at the quote | **not attacked with quotes** | registered lines only |

**Headline to carry forward (HOLDOUT, bar study + Alpaca SIP quotes sample, POST-HOC):** a short of the
flagged shortable names at 09:51 costs about **0.26R at the real quote (0.39R with shadow fills B)** against
+0.01R before costs: **−0.25R a trade**. The 09:51 spread on these names is 27 bp mean / 19 bp median, a third of
the stop; **half of the list and two thirds of its hits fail MCF's live spread gate**; tradable capture is about
**1.6-1.8 of the day's 25 down-movers**.

## 10. Configurations and counts

- Post-hoc configurations run by this skeptic: **48** (step 1: 30; step 3: 2; step 4: 6; step 5: 4; step 6: 6).
  None is a finalist; none can pass anything. Registered cells re-scored: 0 (reproduction only).
- With the run's 184 distinct configurations this makes 232 if the other skeptics add none.
- Open, for a later run and not answered here: the restriction ceiling by minute (KH-16); a 10:31 quote sample;
  a dated borrow history; delisted names.
