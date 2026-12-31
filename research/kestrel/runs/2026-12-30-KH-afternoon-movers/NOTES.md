Educational only — not financial advice

# KH-05 Afternoon movers from the 12:00 state — NOTES (final write-up)

1. **What was asked:** at 12:00 ET, rank every liquid stock and keep 50. How many of the afternoon's 50 biggest movers (25 up + 25 down, best 90-minute move decided from 12:00 on) are in that list, compared with a list made from what was known at 09:50, and do the listed names continue or reverse their morning move into the close?
2. **The answer:** the noon list is clearly better than the 09:50 list, but almost all of the gain is "this morning's wide rangers keep ranging". It finds few NEW afternoon movers, and it says nothing about which way.
3. **The key number:** on the locked holdout the 12:00 list holds 27.6% of the afternoon's movers (12.3 of 45.3 a session) against 20.9% for the 09:50 facts: +6.67 points (141 sessions, day t 11.2, about 9.2-9.8 allowing for runs of similar days). On fresh names (77% of the afternoon list) the gain is +1.31 points and misses its bar (t 2.02 / 1.95 against 2.04). Direction: −0.0027 ATR (7,040 events, day t −0.42).
4. **What it means for finding moves beforehand:** by noon we can name about 12 of the afternoon's 45 movers in 50 names, but only 8-9 of those sit in names we could really trade, the list is "the 09:50 facts plus today's range" (volume and price-position facts add under 1 point), and traded either way it loses 0.18-0.19R a trade at the real quote. A side call on this list has to be right 59.5% of the time to pay the quote; the list's own side information is 47-49%.
5. **What next:** no setup, no gate, no ranker to hand on. Proposed: one frozen forward re-score on new sessions (required by the PROMISING verdict, with a tougher baseline), and six measurement follow-ups (registry rows KH-22..KH-28), mainly "who moves in today's units", "stock-specific movers only", "how late do we see a fresh mover" and "what is tradable".

**Verdict: PROMISING (WHO, worded "carried names only") — as a measurement only. WHICH WAY = FAIL. TRADE = FAIL ("no direction to trade").** Not INFRA: every floor passes. The run headline is the WHO verdict (PREREG section 8); lanes are never averaged. The three skeptics uphold all three lane verdicts and lower four wordings (section 1).

Run 2026-12-30 KH, lane H (Move Hunt), area KH-05. RESEARCH ONLY: nothing in the trading system was changed.

**Source of every number:** a **bar study**. DEV = **2-year history bars**, 2025-04-07..2026-05-21, 280 sessions (rankers fitted on the first 100, scored on the last 175 = "DEV-score", 190,012 name-sessions). HOLDOUT = 2026-06-01..2026-12-23, 141 sessions, 158,076 name-sessions, 6,389 afternoon movers: 88 sessions on **2-year history bars** (to 2026-10-05) + 53 on **Live session bars** (from 2026-10-06). These are NOT Live trades and NOT a 2-year backtest. Every R comes from one engine, **"KH-04 bar-return event study with costs", 12:01 entry** (entry at the 12:01 open, 1R = 0.25 × ATR14, stop 1R on 1-minute bars, no target, out at the 15:54 close; not the MCF backtest engine; no other simulator was written). Costs: **LR8** (`mcf.costs`), **LR8-strict** = 2 × (1 cent + 1 bp) + 1.4 bp, **"at the quote"** = buy at the offer and sell at the bid from an **Alpaca SIP quotes sample** at 12:01:00 and 15:55:00 (4,344 name-sessions: all 141 holdout sessions + 40 DEV-score sessions) plus LR8, and **shadow fills B** (the owner's conservative Shadow fill rule).

**Rule-change context:** no Live rule affects a bar study. Inside the window: the bar tier changes at 2026-10-06 (results shown by tier); the tariff-shock sessions 2025-04-07..04-11 sit in DEV-fit only (refit without them: A1 +6.54 on DEV); the SEC fee inside LR8 applies from 2026-04-04; ARENA (from session 2026-12-02) covers the last 14 holdout sessions and has no effect here. Half-days and short packs are excluded (2025-07-03, 11-28, 12-24; 2026-11-27, 12-02, 12-15).

Where the reports disagree, the three skeptic passes win (`SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`). All three rebuilt the gated numbers with their own code (the leak skeptic from all 457 raw packs) and got the same figures to 4 decimals.

Words used below: *afternoon list* = a session's 25 biggest up-moves + 25 biggest down-moves among eligible names (price $5+, ATR 1%+, $75M+ a day minute-built, covered to 11:59), best 90-minute move from a 5-minute decision grid 12:00..15:30, capped at 15:55, in ATR14 units; rebuilt from bars. *Morning list* = the same from 09:50..11:30, capped at 11:59. *Carried mover* = on both lists; *fresh mover* = on the afternoon list only. *12:00 ranker* = a logistic score on 21 facts known at the 11:59 close (the nine 09:50 facts of KH-04 + twelve noon facts: ranges, volume against the name's own clock-time norm, price position). *09:50 ranker* = the same form on the nine 09:50 facts, refitted on the afternoon target. *recall@50* = the share of the afternoon's movers found in a ranker's top 50 names. *Day t* = t of the per-session values; *carry t* = the same with a Newey-West variance, 5 session lags.

---

## 1. Failures, corrections and caveats first

1. **Direction fails on both blocks (B1).** The 50 ranked names move −0.0069 ATR against their morning move on DEV (8,742 events, 175 sessions, day t −0.89; bar 2.79) and −0.0027 ATR (−0.011R) on the holdout (7,040 events, 141 sessions, day t −0.42, carry t −0.51). A lean of 0.05 ATR is ruled out (bootstrap interval −0.014..+0.007 ATR). Not a broken sign chain: signing the same events by the realised afternoon side gives +0.279 ATR, t 37.
2. **Fresh names fail (A5, condition W6), and it is not a near-pass.** +1.31 points on the holdout (t 2.02 / 1.95; bar 2.04). Without 2026-06-09 it is +0.84 (t 1.86); without June 2026 +0.74 (t 1.47); without its 10 best days +0.19; with the label started at 12:05 +1.11 (t 1.72); common stocks only +0.60 (t 1.07). DEV +0.52 (t 0.94), negative without its 5 best days. HOLDOUT.md's "misses by a hair" is true of the t only.
3. **"It is more than this morning's movers" is withdrawn** (statistics skeptic). The registered "already moving" baseline (A2) was one unfitted fact. Against the nine 09:50 facts + four range facts fitted the same way, the 12:00 ranker adds **−0.20 points on DEV (t −0.6) and +0.78 on the holdout** (w/o best day +0.69, w/o top 2 +0.61, best-day share 13%, t 2.5 / 2.6; below the 3.2 a post-hoc surprise needs). Range facts alone are all of A1 on DEV (+7.21) and 88% of it on the holdout (+5.88). The eight volume and price-position facts add under 1 point. Mechanism M1 ("volume marks information still being worked") is not supported; M2 ("volatility clusters inside the day") carries the result. Condition W4 is met as written and stays met; the wording is not earned.
4. **About half of the headline gain is not about this afternoon.** Today's 12:00 top 50 also beats the 09:50 list on the NEXT session's afternoon movers: +3.10 points on the holdout (11.9% vs 8.8%; w/o best day +2.92, w/o top 2 +2.75, best-day share 7%, t 6.3 / 7.8; 140 sessions) and +1.95 on DEV (t 4.1). The noon facts partly mark names in a multi-day move whose 14-day ATR has not caught up (the stale-ATR trap). Same-day recall is still far higher (27.6% vs 11.9%).
5. **The % label condition (A4, W5) is met on sign only.** +1.13 on the holdout: median session 0.00, 67 sessions up / 49 down (sign test p 0.11), bootstrap interval −0.00..+1.93, five days = 50% of it, +0.60 (t 0.9) on the 2-year tier. In % terms the practical gain is thin.
6. **Capture is overstated for trading use** (costs skeptic). 18.6% of the top 50 fail MCF's own live spread gate at 12:01 (other names 8.8%), and the hits are worse: 26.0% of flagged movers fail. Flagged movers a session: **12.3 on bars -> 9.1 gate-passing (20.1% of 45.3) -> 8.3 (18.3%)** once down-movers that cannot be sold short at the market are removed. A1 on tradable names is unknown (no quotes for the 09:50 list).
7. **The quoted costs were no-stop levels.** HOLDOUT.md's 0.043R / 0.091R / 0.210R become, with the registered 1R stop (49-54% of trades stop): **0.064R LR8, 0.125R LR8-strict, 0.188R at the measured quote, 0.310R with shadow fills B**. The real round trip is 4.3 times LR8 and 2.0 times LR8-strict on a no-stop basis. The 12:01 open print is the mid (+0.23 bp), not a fill: a market order is 6.6-7.1 bp worse.
8. **"2.5R left, 14 times the cost" (K4) is hindsight.** Even with the mover AND the side known, a 12:01 entry with a 1R stop is stopped 40% of the time (ceiling +1.23R before costs), because 56% of flagged moves start at 13:00 or later.
9. **One-bet days.** 20% of holdout movers are not common stocks, and on 8 of 141 sessions half or more of the list is index funds and their leveraged / inverse / volatility twins (2026-06-09: 90%; 36 of 42 movers share one 12:55 decision; that session is 36% of A5). "45 movers a session" overstates separate moves on those days. Day t treats a session as one unit, so t values are not inflated; the count is.
10. **The fund check behind W5 was weaker than it reads.** The `lev` flag is false for names missing from the class file (10.4% of holdout rows, incl. UVIX, FNGU, NVDX). "Without leveraged / inverse funds +6.18" should be read beside the stricter post-hoc line: class-known common stocks only **+5.45** (t 9.4 / 10.3).
11. **Leads withdrawn by the skeptics:**
    - "The other noon facts add something" (+0.78, t 2.5 on the holdout): zero or negative on DEV; below every post-hoc bar.
    - A5 on Live session bars alone (t 2.2, 53 sessions) and A5 pooled over both blocks (+0.87, t 2.06 / 2.14): cannot rescue W6.
    - "Holdout shorts are positive before costs" (+0.106R, day t 2.43; +0.086R): the same sign in BOTH directions = the ranked names drifted down as a group (top 50 minus others, SPY-hedged, −0.017 ATR, t −2.14 on the holdout; −0.004, t −0.45 on DEV); negative after the quote; found among about 150 rows.
    - FOMC "direction" (+0.078 ATR, 249 events): 62% from one day.
12. **Statistics caveats.** The 2.04 holdout bar is loose (family error about 15% over 8 tests; Bonferroni 2.50): A1, A2, A3 clear 2.50, 3.11 (all 126 configurations to that point) and 3.46 (all rows); A4 clears only 2.04; A5 none. A3's day t of 20.8 is about 1.8 times too big (read 11-14). The frozen logistic is 0.7-2.2 points behind one fixed tree setting: the frozen weights are not "the" 12:00 ranker.
13. **Data caveats.** 88 of 141 holdout sessions are 2-year history bars (survivor-biased: about 5 inactive names a pack; the packs are a trailing-volatility screen). The Live tier has no survivor filter but its universe file is dated the session day (build hour unverified; 2026-10-06 uses the next day's file) and 23 of 56 Live packs were fetched the same day, so later splits are unadjusted there (cut shows no effect: +6.71). Borrow flag and fund class are a December 2026 snapshot; the short-sale-restriction flag is a price-rule proxy. Displayed quote size is unusable (the feed's size unit changes from round lots to shares inside the window): depth was not answered, and KH-04's "offer smaller than position 43% of the time" row should be re-checked.
14. **The holdout is "unread for this target", not virgin:** its sessions were scored once each by KH-02, KH-03 and KH-04 for other targets.
15. **Alpaca use.** Builder, analysts, freeze / holdout stage and two skeptics: 0 requests. The costs skeptic made about 512 GET requests to the historical quotes endpoint only (508 + at most 4 in a probe), 21:35-21:55 ET with the market closed, at most 30 a minute; no bars, no order endpoint, keys in no file.
16. Deviations from PREREG are in section 9. `HOLDOUT.md` is left as scored: read it with this section.

---

## 2. WHO: which names make the afternoon list (points of recall@50; rebuilt list)

### Gated cells, DEV-score against HOLDOUT

| cell | block | n (name-sessions) | sessions | avg | levels | w/o best day | w/o top 2 days | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|
| **A1 = P0-WHO**: 12:00 ranker − 09:50 ranker | DEV-score | 190,012 | 175 | +7.01 | 30.65% vs 23.64% | +6.75 | +6.51 | 4% | 11.47 | 11.89 |
| | HOLDOUT | 158,076 | 141 | **+6.67** | 27.56% vs 20.89% | +6.36 | +6.19 | 5% | **11.23** | 9.78 (9.2 at 20 lags; 7.7 two-way session + name) |
| | HOLDOUT, 2-year history bars | 98,363 | 88 | +6.06 | 26.2% vs 20.1% | +5.56 | +5.39 | 9% | 7.98 | 7.11 |
| | HOLDOUT, Live session bars | 59,713 | 53 | +7.67 | 29.9% vs 22.2% | +7.25 | +6.86 | 7% | 8.13 | 7.40 |
| A2: − morning range alone (unfitted) | DEV-score | 190,012 | 175 | +2.01 | 30.65% vs 28.65% | +1.80 | +1.60 | 11% | 3.45 | 3.23 |
| | HOLDOUT | 158,076 | 141 | +3.78 | 27.56% vs 23.78% | +3.66 | +3.55 | 4% | 6.64 | 7.59 |
| A3: − clock-and-ATR (ATR%, 5-session range, liquidity) | DEV-score | 190,012 | 175 | +22.14 | 30.65% vs 8.5% | — | — | — | 23.1 | 13.7 |
| | HOLDOUT | 158,076 | 141 | +19.99 | 27.56% vs 7.57% | +19.71 | +19.49 | 2% | 20.78 (read 11-14) | 13.80 |
| A4: A1 on the % label | DEV-score | 190,012 | 175 | +1.30 | 58.09% vs 56.78% | +1.22 | +1.14 | 7% | 3.02 | 2.70 |
| | HOLDOUT | 158,076 | 141 | +1.13 | 52.95% vs 51.82% | +0.98 | +0.87 | 14% (top 5 days 50%) | 2.22 | 2.26 |
| A5: A1 over FRESH movers only | DEV-score | 5,827 movers | 175 | +0.52 | 15.88% vs 15.36% | +0.23 | +0.03 | 57% | 0.94 | 1.06 |
| | HOLDOUT | 4,962 movers | 141 | **+1.31** | 15.56% vs 14.25% | +0.84 | +0.76 | 36% (top 5 days 62%) | **2.02** | **1.95** |

Random is 4.5% (4.7% on DEV). A1 is positive on 83% of holdout sessions, in 16 of 16 months across both blocks, both halves, every weekday; +6.34 with the 100 most-listed names removed; +5.44 without its 10 best days; +6.50 against KH-04's own frozen 09:50 weights (t 10.9 / 8.9).

**PREREG conditions on the holdout:** W1 (A1 >= +2.0, t >= 2.04; DEV t >= 2.79) met. W2 (w/o best day, w/o top 2, share < 50%) met. W3 (both tiers) met. W4 (A2 >= +1.0, A3 >= +2.0) met as written, fails in substance (section 1 item 3). W5 (A4 > 0 both blocks; A1 without leveraged funds +6.18) met as written, weak (items 5, 10). W6 (A5 t >= 2.04) **not met**. W1-W3 hold and W6 fails = **PROMISING, "carried names only"**.

### What the gain is made of (statistics skeptic; post-hoc)

| the 12:00 ranker (21 facts) minus ... | DEV-score (175 sessions) | HOLDOUT (141) | w/o best day | w/o top 2 | best-day share | day t / carry t (HOLDOUT) |
|---|---|---|---|---|---|---|
| KH-04's own frozen 09:50 weights | +6.04 (t 9.5) | +6.50 | +6.19 | +6.03 | 5% | 10.9 / 8.9 |
| nine 09:50 facts + morning range, fitted | +3.13 (t 7.9) | +3.69 | +3.56 | +3.47 | 4% | 8.5 / 8.3 |
| three range facts only (morning, last 60 min, last 30 min), fitted | +0.10 (t 0.2) | +2.14 | +2.06 | +1.97 | 5% | 4.4 / 3.5 |
| **nine 09:50 facts + four range facts, fitted** | **−0.20 (t −0.6)** | **+0.78** | +0.69 | +0.61 | 13% | 2.5 / 2.6 |
| the twelve noon facts alone | +0.37 (t 1.3) | +0.93 | +0.88 | +0.83 | 6% | 3.0 / 3.4 |
| one fixed tree setting on all 21 facts | −2.20 (t −6.8) | −0.87 | −0.96 | −1.03 | n/m | −2.0 / −2.4 |

- **Where the extra movers sit:** A1 finds 2.68 more carried + 0.33 more fresh movers a session on the holdout (89% carried; DEV 95%). A2's edge over the plain morning range is entirely in fresh names and comes from the nine 09:50 facts inside the ranker, not from noon information.
- **Levels on carried movers:** 12:00 ranker 70.2%, plain morning range 70.0%, 09:50 ranker 42.6% (holdout). On fresh movers: 15.6% / 10.6% / 14.2%.
- **By when the move is decided (holdout; DEV in brackets):** 12:00-12:25 +8.55 [+8.91], 12:30-13:55 +5.83 [+6.20], 14:00 or later +5.47 [+3.55]. The gain fades with the clock and does not vanish.
- **It scales with carry:** +4.3 on sessions with few carried movers, +10.1 with many (DEV +6.1 / +8.9).
- **Next-session placebo:** +3.10 (holdout) / +1.95 (DEV), section 1 item 4.

### Named splits (description; none can change a verdict)

| split | HOLDOUT | DEV |
|---|---|---|
| FOMC sessions (5 holdout / 6 DEV-score) | A1 +2.16 (14.4% vs 12.2%; one day 63%; −0.75 w/o top 2); on 4 of 5 the list found 8-10% of movers against 27.6% normal | A1 +6.64, recall normal (30%) |
| without leveraged / inverse funds (flag) | A1 +6.18 (w/o best +5.92, t 10.97 / 9.99); A2 +3.43 | — |
| class-known common stocks only (post-hoc) | A1 +5.45 (w/o best +5.30, w/o top 2 +5.15, share 4%, t 9.4 / 10.3); A2 +3.07; A5 +0.60 (t 1.07) | A1 +6.55 |
| April-2025 shock stretch | not in the holdout | rankers refitted without it: A1 +6.54 |
| 2-year history bars vs Live session bars | A1 +6.06 / +7.67; A2 +3.02 / +5.04; A5 +1.09 (share 69%) / +1.67 (t 2.21) | all 2-year |
| earnings window (calendar from 2026-04-29) | outside +7.07 (t 10.89 / 9.50); inside both rankers already find 70-78% | n/a |
| seam checks (post-hoc) | label from 12:05: A1 +6.45; 12:00 point from the 12:00 open: +6.56; without stale 11:59 references +6.76; without 20%+ overnight jumps +6.71; without `hist_gap` +6.65 | +6.79 / +7.03 / +7.04 / +7.24 / +7.11 |

FOMC: 11 sessions in all, no reading, never a switch. It is the only place the list visibly stops working.

### Fresh against carried, and the afternoon list inside the whole day

- **77.4% of the afternoon 50 are fresh names** (35.2 fresh + 10.1 carried a session; DEV 73.9%). A morning-list name makes the afternoon list 21.3% of the time against 3.3% for the rest. 39.5% of the ranker's top 50 are morning-list names.
- **34.0%** of the afternoon 50 are also on the whole-day top 25 of that side (DEV 37.3%). Median afternoon-list move 0.76 ATR (2.5%) against 1.08 ATR (3.7%) for the whole-day list. 64.9% of afternoon-list moves are decided 12:00-13:55; 18.2% of whole-day list moves are decided at or after 12:00.
- **Stored Live Move Hunt catalogue** (33 sessions, 172 stored rows decided at or after 12:00): in the top 50 of the 12:00 ranker 29.7% a session against 22.3% for the 09:50 ranker: +7.37 points (w/o best +6.43, w/o top 2 +5.56, best-day share 15%, day t 2.61, carry t 3.17). The rebuilt list holds 85.4% of the stored rows of that side (bar 55%: pass).

---

## 3. WHICH WAY: continue or reverse the 09:50-12:00 move, 12:01 to the close (excess over 5 matched controls, SPY-hedged, ATR; + = continuation)

| cell | block | n (events) | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|
| **B1 = P0-WAY** | DEV-score | 8,742 | 175 | −0.0069 (−0.03R) | −0.0103 | −0.0120 | n/m | −0.89 | −0.92 |
| | HOLDOUT | 7,040 | 141 | **−0.0027 (−0.011R)** | −0.0045 | −0.0061 | n/m | **−0.42** | −0.51 |
| | HOLDOUT, 2-year history bars | 4,395 | 88 | −0.0039 | — | — | n/m | −0.46 | −0.58 |
| | HOLDOUT, Live session bars | 2,645 | 53 | −0.0007 | — | — | n/m | −0.07 | −0.08 |
| without leveraged / inverse funds | HOLDOUT | — | 141 | −0.0028 | — | — | n/m | −0.42 | — |

"w/o best day" drops the highest session (the sign-aware reading flips to +0.0003 without the 2 most helpful days). Best-day share is not meaningful at totals this close to zero.

- **PREREG conditions:** Y1 NO (DEV |t| 0.89 against 2.79; holdout |t| 0.42), Y2 NO, Y3 NO, Y4 NO (0.0027 against 0.05 ATR). **FAIL.**
- **Power:** minimum detectable lean 0.0105 ATR (0.04R) on DEV, far below the 0.05 floor: a clean "no", not an underpowered "maybe".
- **Description:** continuation share 48.8% (t −1.43 against 50%). Morning-up events −0.014 ATR (t −1.36), morning-down +0.010 (t 0.98). Flagged movers moved on their morning side 47.1% of the time (unflagged 49.5%).
- Same answer as pmdir_1127, B5, BDI1028-LLS, PMDRIFT, ASYMREV1, RANGEX1 and KH-04: who, not which way.

---

## 4. Move Hunt capture and R after costs

**How many of the afternoon's big movers were flagged at 12:00?** (HOLDOUT, 141 sessions, 45.3 movers a session; DEV-score in brackets, 44.9)

| 50-name list made from | share of the afternoon's movers on it | movers a session | precision |
|---|---|---|---|
| random | 4.5% | 2.0 | 4.0% |
| clock-and-ATR (known before the open) | 7.6% [8.5%] | 3.4 | — |
| the nine 09:50 facts | 20.9% [23.6%] | 9.4 [10.5] | 18.6% |
| the morning range alone | 23.8% [28.6%] | 10.8 | 21.2% |
| **the 12:00 ranker** | **27.6% [30.7%]** | **12.3 [13.6]** | 24.7% |
| ... in 100 / 200 names | 38.0% / 51.7% | 17 / 23 | — |
| ... flagged, not already running at noon and at least 1R left at 12:01 | 25.6% | 11.5 | — |
| ... flagged, passes the live spread gate (26.0% of hits fail) | **20.1%** | **9.1** [9.8] | — |
| ... and a down-mover can be sold short at the market | **18.3%** | **8.3** [8.7] | — |

- A1 on bars: +6.67 points, w/o best day +6.36, w/o top 2 +6.19, best-day share 5%, day t 11.23. On clean flags only: +6.01 (w/o best +5.69, w/o top 2 +5.53, share 6%, t 10.08 / 8.93).
- **The flags are not late:** only 2.5% of flagged moves were already running at noon; 56% start at 13:00 or later; 15.6% have under 1R left at the 12:01 open (unflagged 8.6%).
- **Hits are harder to trade than misses:** gate failure of flagged movers minus other top-50 names +7.9 points (w/o best day +7.3, w/o top 2 +6.6, best-day share 9%, day t 3.31, carry t 3.52). A list scored in ATR units favours names whose ATR is small next to their spread.
- The clean cut and the tradable cut were not combined; together they would be lower still.

**R if the list is traded** (engine "KH-04 bar-return event study with costs", 12:01 entry; long + shorts that are easy to borrow and not restricted; avg of per-session means). DEV as registered; HOLDOUT is POST-HOC by the costs skeptic (the registered rule computed none; it cannot pass, it only tests for a false FAIL).

| form | block | n / sessions | before costs | LR8 | LR8-strict | **at the quote** (w/o best day / w/o top 2; day t) | shadow fills B |
|---|---|---|---|---|---|---|---|
| T-REV (fade the morning move) | DEV-score | 7,635 / 175 | +0.007 | — | −0.122 (t −4.21) | **−0.185** (−0.193 / −0.200; −6.49) | — |
| T-REV | HOLDOUT | 6,340 / 141 | +0.010 | −0.054 | −0.115 (t −3.78) | **−0.178** (−0.187 / −0.195; −5.98) | −0.299 |
| T-CONT (follow it) | DEV-score | 7,392 / 175 | +0.026 | — | −0.101 (t −3.05) | **−0.164** (−0.176 / −0.188; −5.06) | — |
| T-CONT | HOLDOUT | 6,235 / 141 | +0.001 | −0.063 | −0.124 (t −3.73) | **−0.187** (−0.198 / −0.207; −5.75) | −0.309 |

Best-day share is not defined on any costed row (totals negative). Negative on both bar tiers; only gate-passing entries −0.207R / −0.104R (sampled). That is −7.9R (T-REV) and −8.6R (T-CONT) a session at the quote on the holdout. DEV before-cost and LR8-strict figures are analyst C's and the freeze stage's; the at-the-quote column is the costs skeptic's measured quote on both blocks.

**Break-even side accuracy** (top 50, 1R stop: right side +0.95R, wrong side −0.93R): 52.9% at LR8, 56.2% at LR8-strict, **59.5% at the quote**, 66.0% with shadow fills B. The list has 47-49%.

---

## 5. Tradability of the noon list (costs skeptic; Alpaca SIP quotes sample at 12:01:00 and 15:55:00)

- **Spread:** top 50 at 12:01: 13.9 bp mean / 9.8 median (0.15R); other eligible names 10.1 / 7.3 bp. Paired difference +3.86 bp (w/o best day +3.74, w/o top 2 +3.64, best-day share 4%, day t 8.19, carry t 6.74). At 15:55: 10.4 bp. Round-trip crossing 12.2 bp (KH-04's 11:21 extrapolation assumed 13.0: sound, slightly high). By clock across KH-04 and KH-05: about 23 bp at 09:51, 12 at 11:21, 14 at 12:01 (wider names), 10 at 15:55.
- **Live spread gate** (at most 30 bp and at most 25% of the stop): 18.6% of the top 50 fail (20.1% on Live session bars, 17.8% on 2-year); 30-34% at $100+. Most failures are the "quarter of the stop" leg, so they depend on this engine's 0.25 × ATR stop.
- **Short side:** 11.4% of morning-down shorts carry the short-sale-restriction proxy (6.4% of morning-up; 3.8% of the universe); only 77-80% of the list's shorts are real market shorts (DEV 69-75%). Any short form on this list must flag restricted names; the 11:59 state knows them (0.0% first trip inside the 12:00 bar).
- **Timing:** features stop at the 11:59 close, entry is the 12:01 open: 60 seconds to rank about 1,100 names. 1.6% of top-50 rows have no print in the 12:01 minute.

---

## 6. What this settles about 12:00 (for the lane-M dispatcher: re-check KM-08 for overlap)

- **Settled, do not repeat in KM-08:** the 12:00 decision time with the afternoon-list target; the logistic form; the 09:50-carried, morning-range and clock-and-ATR baselines; a continue / reverse test from 12:00 to the close on a ranked list (none).
- **What KM-08 should carry in as priors:** at 12:00 a who-moves list is "the 09:50 facts + today's range"; volume-against-norm and price-position facts add under 1 point of recall@50; about half of the gain over the 09:50 list also shows up for the NEXT session (stale ATR14 unit), so a 12:00 leg needs a today's-units or %-label check and a fitted range baseline, not an unfitted one; one fixed tree setting beat the frozen logistic by 0.7-2.2 points (not a learner comparison).
- **Left open for KM-08:** 09:50 and 10:30, the next-60-minute target, learner comparison.

---

## 7. What is salvageable (leads only; all post-hoc; none may be re-scored on the spent holdout)

| lead | n | sessions | size | w/o best day | w/o top 2 days | best-day share | day t | honest weight |
|---|---|---|---|---|---|---|---|---|
| **The noon list as a capture yardstick** ("how many afternoon movers were knowable at noon") | 158,076 | 141 | 27.6% in 50 names, 51.7% in 200; +6.67 over the 09:50 list | +6.36 | +6.19 | 5% | 11.2 (9.2-9.8) | Firm on bars, both blocks, both tiers. Half is a slow name property; 8-9 of the 12 are tradable; no side. A measurement, not a setup |
| **Plain morning range finds the carried movers** (recall on carried movers 70.0% vs 70.2% for the ranker) | about 1,430 carried movers | 141 | equal | — | — | — | — | Firm and cheap: no model is needed for carried names. The open question is the reverse: which morning movers are finished (KH-27) |
| **Today's-units target** (the placebo says the ATR14 unit is stale) | 140 sessions | 140 | next-session placebo +3.10 | +2.92 | +2.75 | 7% | 6.3 / 7.8 | Explains, does not test. Needs a new target and new sessions (KH-23) |
| **Stock-specific movers** (A1 on common stocks only) | 5,102 movers | 141 | +5.45 | +5.30 | +5.15 | 4% | 9.4 / 10.3 | Post-hoc; the who-moves edge on de-cloned moves was never measured (KH-24) |
| **FOMC afternoons break the list** (8-10% recall on 4 of 5 holdout sessions) | 5 + 6 sessions | 11 | 14.4% vs 27.6% recall (holdout) | — | — | — | not computed | No reading on 11 sessions; DEV's 6 were normal. A target of its own on about 40 event afternoons a year (KH-26). Never a switch |
| **Late start of flagged moves** (56% start at 13:00+; stop rate 40% with side known) | 2,103 flagged moves | 141 | hindsight ceiling +1.23R before costs | +1.21 | — | — | 18 (not a trade result) | Says the entry time, not the list, is the weak part. An event-time measurement on new sessions (KH-25) |

Nothing here is a setup or evidence for one. Each needs its own pre-registration and sessions from 2026-12-28 on.

---

## 8. Configurations tried (every stage, summed)

| who | count | note |
|---|---|---|
| pre-registered in PREREG | 48 | 6 gated cells + 35 descriptive + 2 trade forms + 5 capture |
| analysts A / B / C on DEV | 26 / 11 / 7 registered + 4 post-hoc (A 2, C 2) | 44 registered rows scored on DEV; DA11, DA15, DA16, DB9 are holdout-pass rows |
| freeze + holdout stage | 68 rows on DEV, 81 on the HOLDOUT | 6 gated cells; no new configuration. Holdout runs: **1** |
| skeptic, look-ahead and data | 10 post-hoc (50 rows) | + a full raw-pack rebuild and a seam test (checks, not configurations) |
| skeptic, statistics | 74 post-hoc (347 rows) | + 12 plain rebuild rows |
| skeptic, costs | 147 post-hoc rows | re-costing and description of the frozen rows; includes the post-hoc holdout trade R |
| **total this run** | **48 pre-registered + 235 post-hoc = 283** | about 700 rows printed if every re-score is counted; the stages overlap |

- **Gated: 6** (A1-A5, B1; C1 not run by rule). Bars: 2.79 on DEV (48 configurations, B1 two-sided); 2.04 on the holdout as registered (Bonferroni 2.50); about 3.2-3.5 for any other holdout row. What clears every bar on the holdout: A1 (9.8; worst reading 7.7), A2 (7.6), A3 (13.8). What clears only the registered bar: A4 (2.26). What clears none: A5 (1.95), B1 (−0.51).
- **Unfrozen rows read on the holdout after the single run (disclosed):** the statistics and leak skeptics' post-hoc cuts and the costs skeptic's trade forms. None can pass anything; none is a finalist.

## 9. Deviations from PREREG and things not done

1. **Holdout trade R was computed post-hoc** by the costs skeptic although the registered rule computed none (DEV direction failed). It is labelled, counted and only confirms the FAIL.
2. The freeze stage read the parquet column names of the three holdout files before the freeze; the readings of DA15 and DA16 were fixed in FROZEN.md, not PREREG; "t" was read as day t AND carry t at every bar.
3. `build/check_build.json` holds one holdout target count by a flag (`hist_gap` rows on the afternoon list: 116 of 2,281) although BUILD.md says no membership rate by a flag was computed. `hist_gap` is not a ranker fact and no later choice used it.
4. Freeze order: weights written 02:28:59 UTC, freeze commit `fd401e24` 02:30:25, push 02:30:27, holdout tables 02:30:32. That the holdout run started after the push returned cannot be proven (5 seconds apart); the weights are DEV-only either way and equal an independent fit (largest gap 2e-5).
5. The lane B / C drop shares and matched controls were counted by the analysts on the top 50, not by the builder (the list does not exist at build time): 0.09-0.14% dropped, 0 unmatched.
6. `skeptic_stats_2_baseline.py` was patched after its run only to write the disclaimer header on its two per-session CSVs (numbers unchanged, script not re-run).
7. **Not done:** A1 on tradable names (no quotes for the 09:50 list); the clean-flag and tradable cuts combined; depth / displayed size; quotes at each stop time (two fixed instants only); the quote sample covers 16 of 50 ranked names a session and 40 of 175 DEV-score sessions; a tuned tree baseline (one fixed setting, one seed); dead-name backfill of the 2-year tier; the Live universe file's build hour; trade-form R, `ssr12`, DA15 / DA16, `y_net`, the $95M list and the 12:05 entry were not rebuilt from raw packs by the leak skeptic (the costs skeptic rebuilt the trade columns from the stored minute window: gross R identical, 0 stop flags differ).
8. The two-way (session + name) clustered z of 7.7 uses an uncentred variance and understates significance.
9. The close-out commit ends with the session's own attribution lines (co-author line first, then the session line); the three earlier KH-05 commits used the trailer order the task text named.

## 10. Files

- Plan and freeze: `PREREG.md`, `DISPATCH.md`, `FROZEN.md`. Build: `BUILD.md`, `build/`.
- Reports: `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `HOLDOUT.md`, `SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`. Proposals: `PROPOSALS.md`.
- Numbers behind the tables: `holdout/holdout_scores.csv`, `holdout/holdout_per_session.csv`, `holdout/side_by_side.csv`, `holdout/verdict.json`, `frozen/dev_scores.csv`, `frozen/ranker_coefs.json`, `analyst_a/`, `analyst_b/`, `analyst_c/`, `skeptic_leak/` (`02_cells_rebuilt.csv`, `03_posthoc_cells.csv`, `04_data_audit.json`), `skeptic_stats/` (`baseline_rows.csv`, `regime_rows.csv`, `rebuild_rows.csv`, `name_concentration.csv`), `skeptic_costs/` (`03_spreads.csv`, `03_tradeform_at_quote_all_rows.csv`, `01_capture_honesty_holdout.csv`, `03_summary.json`).
- Code (enough to rebuild everything from the bar packs; steps in `BUILD.md` section 1): `code/build_kh05.py`, `check_build05.py`, `analyst_a_who.py`, `analyst_b_way12.py`, `analyst_c_trade_capture.py`, `freeze_holdout.py`, `skeptic_leak_*.py`, `skeptic_stats_*.py`, `skeptic_costs_*.py`; it imports KH-04's `build_kh04.py` and KH-03's `build_kh03.py`.
- Data tables are not in git. The scratch folder `/home/user/kh05-scratch` (about 3.4 GB: reduced packs, universe / list tables, the quote cache, the venv) was deleted at close-out; everything rebuilds from the code above (packs about 17 minutes; the quote sample needs about 510 paced Alpaca GETs outside market hours).

**Verdict: PROMISING (WHO, "carried names only"; measurement only)** — a 50-name list made at 12:00 holds 27.6% of the afternoon's 50 movers against 20.9% for the 09:50 facts (+6.67 points, 158,076 name-sessions, 141 holdout sessions, w/o best day +6.36, w/o top 2 +6.19, best-day share 5%, day t 11.2, 9.2-9.8 with carry), but the gain is today's range on names already moving (fresh names +1.31, t 2.02 / 1.95, bar missed; +0.78 over a fitted range baseline; about half shows up next session), only 8-9 of the 12 flagged movers are tradable, and there is no direction (**WHICH WAY FAIL**: −0.0027 ATR, 7,040 events, day t −0.42; **TRADE FAIL**: −0.18 to −0.19R a trade at the quote).
