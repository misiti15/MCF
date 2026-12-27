Educational only — not financial advice

# Fable review of MCF, part 2 (2026-12-26): what works, and what to build on

Second pass, asked for by the owner after the first review (REVIEW.md, same folder) read as almost all critique. This
one looks only for strengths, with the same honest numbers: costs in, every figure labelled, nothing inflated. Research
and reporting only: no setup, exit, rule, config or ledger change, no orders, no owner message. The locked block
2024-11-01..2025-02-28 was never read; Alpaca and MarcoFlow were not called.

## In plain words
1. MCF has cut its losing rate by about 84%: from −0.173R per trade before 12-02 to −0.027R since. Before costs it is now level.
2. The big blow-ups are gone. The worst day went from −1,202R to −125R, and Testing H has had no day worse than −13R since 12-02.
3. The safety rules earn their keep: the −2R per-setup stop has saved 32.5R since 12-03, and the spread rules block losers.
4. The books are kept honestly. Costs are charged a little too high on purpose, stops fill where they should, nothing is left open.
5. The research machine catches its own mistakes (3 look-ahead traps this month) and has never touched the locked test data.
6. MCF can already tell WHO will move (2 to 17 times better than chance). WHICH WAY is the open question, and the right one.
7. One setup is worth watching: GEN-261019-10 (afternoon short) is positive before and after 12-02, with and without the market's help.
8. No setup has a proven edge yet. That is still true. What is strong is the machine that will find one and keep it safe.
9. Two new tools from this run make verdicts faster: a market-adjusted score (side-level answers in ~~about 15-20 sessions, not about 120~~ **~31-40 sessions, not ~230**, at 80% power; corrected 12-27, §8).
10. A planted-winner test shows the promotion gate works: a real +0.20R setup is almost never thrown out (1-2%).

**Source and basis for every number marked [S]:** Live (paper), closed lots of run 1 from the `mcf-data*` journals (tips of
2026-12-25/26), R after costs on the LR8 basis (`mcf.costs.cost_r_lr8`), identical signals counted once: 47,822 lots,
2026-10-06..12-24, 57 sessions, 306 setups, 2,380 symbols. "Arena" = Testing A–H + Setup Generator (no Graveyard).
"Before ARENA" = 10-06..12-01 (40 sessions, 24,865 arena lots); "since ARENA" = 12-02..12-24 (17 sessions, 6,966 lots).
Scripts and raw output: `analysis/s1_strengths.py`, `tools/`, `out/`. About 20 tables were looked at; no setting was tuned.
**Rule changes inside the windows:** ARENA 12-02 (one rulebook, 1R = 0.125% of equity, −2R per-setup stop), HALT-SCALE
12-03, lineup moves 12-03 / 12-09 / 12-15 / 12-21. Before / after 12-02 are different rule sets: the comparison below is
exactly "what the new rulebook and the clean-out did", not a like-for-like test of setups.

## 1. The trend: MCF loses far less than it did, and the tail is gone
| Live, arena [S] | Before ARENA (10-06..12-01) | Since ARENA (12-02..12-24) |
|---|---|---|
| Avg R per lot, after costs | −0.173 | **−0.027** |
| Avg R per lot, before costs | −0.124 | **+0.005** |
| Cost charged per lot (LR8) | 0.049R | 0.032R |
| Worst arena day | −1,202R (week of 11-22) | −125.5R |
| Median arena day | −83.4R | −9.1R |
| Day-to-day swing (sd of the arena's daily R) | 198R | 48R |
| Account-days at −20R or worse | 27.9% (61 of 219) | 5.9% (9 of 153) |
| Lots that lost 1.5R or more | 0.61% | 0.22% |
| Winning lots | 47.3% | 49.9% |

- **By week (arena total R):** −819, −132, −495, −609, −261, −481, **−1,352** (11-22 week), −180, −115, **+54.3**, −48.8.
  The week of 12-14..12-18 was the arena's first green week (2,482 lots, avg +0.022; without its best day −0.017).
- **Share of setups green in the week:** 26-48% in every week to 12-18, **54.8% in the week of 12-21** (104 setups), the
  best of the 12 weeks. (A count of setups, not R: that week's arena R was −48.8. Shown as a trend only.)
- **Testing H (the scoreboard):** 6 of 40 sessions were worse than −20R before ARENA (worst −42.3R); **0 of 17 since**
  (worst −13.0R). Its median day is still negative (−5.1R), so this is a risk result, not a profit result.
- The worst account-day since ARENA is the Setup Generator on 12-11 (−82.1R); A–H's worst is −29.3R.
- Rule 41 "Stage 1" asks for exactly this first: no blow-up days, then the per-lot number rising. The first half is met.

**Why it matters:** a system that loses 0.17R a trade cannot be studied, it can only be stopped. A system that sits at
about zero before costs with a bounded worst day can run for months while better setups are looked for. That is where
MCF is now.

## 2. Safety rules that measurably pay
- **−2R per-setup daily stop (ARENA, open R counted from 12-03):** net **32.5R saved** 12-03..12-24, 17.9R of it in
  the week of 12-21 (corrected what-if, `mcf.report.c3score`; research/bdi/sat_1226/NOTES.md §3). Keep as is.
- **Spread rules:** the 25%-of-stop gate blocked signals that averaged −0.41R against −0.12R for the ones taken
  (t −4.16; PROT-01, docs/PROTECTED.md). The 12-25 signal funnel found the two spread rules block losers (−0.17R and
  −0.30R per blocked signal, offline estimate) and **no entry rule was shown to block money-making signals**
  (research/explorer/2026-12-25-A-signal-funnel).
- **The 11-23 pattern has not come back:** that week lost −1,352R, most of it copies of one family. Since ARENA the
  worst week is −115R. The twin cap has had nothing to block since 12-05.
- **Burst brake / lot cap:** small and neutral (11 blocks, +0.7R; 5 blocks, −1.8R in the week of 12-21). Insurance
  that costs nothing is still a strength.

## 3. Execution and book-keeping you can trust
- **Stops fill where they are set.** Stop exits since ARENA average −0.94R after costs (median −1.09R; 1 in 100 worse
  than −1.45R; worst −2.68R). Before ARENA the worst was −12.4R [S]. Broker-held stop legs (PROT-11) work.
- **Nothing is left open:** 0 lots closed after 16:00 since ARENA (56 in October-November) [S]. **No entry before
  09:50** in 16,262 arena lots checked 11-17..12-24 [S] (owner rule 11-14, PROT-05).
- **Costs are charged on the careful side.** LR8 charges about 0.029R per trade more than the market tape shows, in
  all 18 account / size / time groups (research/explorer/2026-12-24-A-cost-audit). Since ARENA the arena's −0.027R per
  lot is inside that margin. Paper still copies the quote, so real-money cost is unknown; but the reported numbers lean
  the owner's way ("underestimate potential, not overestimate").
- **The record is complete and large:** 57 sessions, 10 accounts, 47,822 lots, about 410 arena lots a session since
  ARENA, every lot with its decision-time quote (bid, ask, spread: present on 100% of lots for every exit reason,
  `out/meta_audit_out.txt`). Few small paper systems have a journal this clean to learn from.

## 4. A research process that tells the truth
- **It catches its own errors.** Three look-ahead faults were found in December by MCF's own audits (the same-symbol
  random baseline, half-day bar files, the `trades.meta` parse). This run traced the third to its root and it is
  smaller than feared: the journal does not rewrite entry fields; one parse pattern failed on target fills. Of 35
  scripts that read entry fields from `meta`, **1 old one has the trap** (research/bdi/eu1103/open/latency.py, a
  descriptive spread table from 11-03; low impact) and 1 was already fixed (Kestrel-M v0). `out/meta_static_out.txt`.
- **Nulls are reported as nulls.** About 1.3M + 80,700 + 66,000 configurations, 22 Explorer runs since 12-23, the
  Saturday re-tests: every one published with costs in and the count of things tried. No result was dressed up.
- **The locked block has never been read**, and off-live sources carry zero weight in rankings (PROT-16).
- **Change control:** 305 ledger entries, each re-checkable; 1,264 automated tests; a protected list with an evidence
  gate; adversarial review before any Primary change. Slower than "just try it", and the reason the numbers above can be
  believed.
- **The pruning direction is right:** the Graveyard since ARENA runs at −0.101R per lot (−0.046 before costs, 3,956
  lots) against the arena's −0.027 (+0.005 before costs) [S]. Different rulebooks, so not a clean test, but what was
  moved out is doing worse than what was kept.

## 5. A real, usable finding: MCF knows WHO will move
- At 09:50 the day's top movers can be picked 2-17 times better than chance (earnings day ~12x, wide first-20-minute
  range ~4x); a simple score finds 23% of the day's biggest movers in 50 names against 4-5% by chance
  (research/movehunt_1209/REPORT.md, research/movehunt_1127; **2-year backtest** sources, not Live).
- Direction is about 1.2 : 1 at best. So half of the owner's north star ("identify the moves beforehand, in high
  numbers") is already in hand; the other half (which way) is where new information is needed. This is the base the
  Kestrel Move-Hunt lane should stand on (KM-08, KH-02, KH-07).

## 6. When the tide is right, the books do catch it
Live, arena, since ARENA [S]; day type = SPY from 09:50 to the close (owner anchor), up / down beyond ±0.25%:

| Day type | Days | Shorts: lots, avg R | Longs: lots, avg R |
|---|---|---|---|
| Down | 5 | 1,409, **+0.238** | 673, −0.420 |
| Flat | 7 | 1,289, −0.047 | 1,140, −0.189 |
| Up | 5 | 717, −0.278 | 1,738, **+0.134** |

- The with-the-tide cells made +568R; the against-the-tide cells lost −482R. The setups do lean the right way a
  little (more shorts fire on down days, more longs on up days: 1,409 vs 717 and 1,738 vs 673).
- **Honest limit:** with the market's own move taken out (section 8) every cell is negative (−0.02 to −0.14R per lot).
  The profit in the bold cells is the tide, not stock picking. A direction signal that was right even modestly more
  often than not would be worth more to MCF than any single setup; that is what Market Compass is for, and day-type
  switches are on the rule-26 ask-first list (owner decision D4 in TASKS.md).

## 7. Setups worth watching (not promoting)
Since ARENA, 35 arena setups have ≥ 25 lots and ≥ 8 active days; 13 are positive after costs; **2 stay positive
without their two best days** [S]. Neither meets any promotion bar; with 35 setups, two or three such records are
expected by luck. They are listed because they are the best MCF has, and should keep their seats undisturbed.

| Setup (account) | Window | Lots / days | Avg R | W/o best day | W/o top 2 days | Day t | Market-adjusted avg |
|---|---|---|---|---|---|---|---|
| GEN-261019-10 FlowShift PM short (F) | since ARENA | 119 / 10 | +0.132 | +0.041 | +0.008 | 0.63 | ~~+0.082~~ +0.081 (w/o top 2 +0.041) |
| same | whole record 10-19..12-22 | 282 / 27 | +0.077 | +0.038 | −0.002 | 0.26 | 11-17 on: +0.069 (193 lots) |
| RW6-ns2-up3-short-FD (C, F) | since ARENA | 107 / 12 | +0.185 | +0.094 | +0.059 | −0.15 | ~~+0.032~~ +0.033 (w/o top 2 −0.013) |
| same | whole record | 341 / 44 | +0.085 | −0.035 | −0.087 | 0.41 | — |
| GEN-261029-06 EMAdChg LATE short (D, then G) | whole record 10-29..12-22 | 445 / 19 | +0.081 | +0.035 | +0.014 | 1.17 | 11-17 on: −0.033 (310 lots) |
| GEN-261020-09 EMAdChg MID long (Gen, then D) | since ARENA | 119 / 9 | +0.015 | −0.153 | −0.203 | 1.03 | ~~+0.143 (w/o top 2 +0.120, day t 2.16)~~ **+0.138** (w/o top 2 +0.108, day t 2.10; 12-27) |

- **GEN-261019-10** is the cleanest: positive before and after 12-02, positive with the market's help removed, and not
  carried by one day (best day 75% since ARENA, 54% on the whole record: still a `1 day` tag by the 50% rule).
- **GEN-261020-09** is the mirror case: flat on the raw number, but it traded long into falling tapes; with the market
  taken out it is the only setup of 31 with a day t above 2. One of 31 at that level is what chance gives, so: watch.
- The former core (L3 / RW3 / RW5) has a positive whole record (+0.019 / +0.053 / +0.042 on 637 / 386 / 374 lots)
  that does not survive leaving out its best day (−0.035 / −0.009 / −0.009) and is negative since ARENA.
- Primary candidates (group of 10, picked the night before): +47.9R on 468 lots since ARENA, avg +0.102, w/o best day
  +0.034, best day 73% (sat_1226; 13 of the sessions recorded live, the rest rebuilt).

## 8. New this run: two measurement tools that speed up every verdict
**Market-adjusted R (Kestrel KQ-09, `tools/build_madj.py`, `tools/madj_stats.py`, `out/madj_out.txt`).** Each lot's R
minus its side × beta × SPY's move over the lot's own holding minutes (beta from prior sessions only). Live, arena,
since ARENA, 6,966 lots [S]:

> **Corrected 12-27** (skeptic review of `mcf/analytics/madj.py`, PR #344; fix PR #345): (1) beta is now per symbol, point in time (prior sessions only), shrunk to a signed prior = the leverage of known leveraged / inverse ETFs (TQQQ +3, SQQQ −3, ...; 415 arena lots since ARENA are in such ETFs, 355 lots now carry a negative beta that the first run set to 0), else 1.0; (2) "sessions needed" is now sized for 80% power at a two-sided 5% test (1.96 + 0.84 = 2.80) instead of t = 2 (~50% power), so every count roughly doubles; (3) units checked: `edge` and the sd are both R per lot averaged within a session (per-day mean), so no conversion was needed (finding refuted; now stated in the code). Old numbers are struck, not deleted. Source: Live (paper), arena, 12-02..12-24, 17 sessions, 6,966 lots, LR8 after costs, same journals (tips 12-25/26) and packs; `out/madj_out_1227.txt`; old run `out/madj_out.txt` (unchanged).

| | Raw avg R (day t) | Market-adjusted avg R (day t) | Sessions to see +0.05R per lot: raw → adjusted |
|---|---|---|---|
| Arena | −0.027 (−1.10) | ~~−0.072 (−4.05)~~ −0.069 (−3.95) | ~~25 → 9~~ **50 → 18** |
| Shorts | +0.022 (−0.57) | ~~−0.062 (−2.43)~~ −0.061 (−2.38) | ~~118 → 15~~ **232 → 31** |
| Longs | −0.074 (−1.72) | ~~−0.082 (−2.58)~~ −0.077 (−2.56) | ~~122 → 20~~ **239 → 40** |
| Testing H | −0.059 (−1.72) | −0.055 (−1.74) | 63 → 35 |

- The daily long-versus-short see-saw drops from −0.87 to −0.37, and a typical setup needs about a third fewer
  sessions for a verdict (median ~~361 → 237~~ **708 → 465** for +0.05R at 80% power).
- It also gives a straight answer the raw number hid: since ARENA the market's own move added about ~~+0.045R~~ +0.042R per lot
  (shorts ~~+0.084~~ +0.083: they were open while SPY fell on 12-09, 12-10, 12-14, 12-15). With that removed, stock picking is
  ~~−0.072R~~ −0.069R after costs, about −0.04R before. The market part has no day-level consistency (day t 0.2-0.3), so it is
  luck of the tape so far, not timing skill. Not pleasant, but now it can be seen in ~~9 sessions instead of 25~~ 18 sessions instead of 50 (80% power), and a
  new mechanism that really picks stocks will show up that much sooner.
- MCF already has "Avg R ex-market" (BETA1, 11-03) per setup on the dashboard; this adds the per-lot version that can
  be pooled by day, side, family and account.

**Positive-control test (Kestrel KQ-11, `tools/positive_control.py`, `out/positive_control_out.txt`).** 2,000 made-up
setups per row, with a known edge, hidden in the arena's real since-ARENA noise, run through the path-to-live step 1
checks and FOOTRACE-EXIT at Friday reviews:

| True edge per lot | Passes step 1 within 60 sessions (long / short) | Within 120 | Sent to the Graveyard first |
|---|---|---|---|
| 0 (no edge) | 2.5% / 1.7% | 4.8% / 3.0% | 48% / 54% (over 250 sessions) |
| +0.05R | 8.6% / 3.8% | 16% / 7.7% | 20% / 29% |
| +0.10R | 16% / 9.8% | 32% / 21% | 7% / 13% |
| +0.20R | 39% / 30% | 66% / 51% | **1.4% / 2.2%** |
| +0.30R | 47% / 43% | 75% / 65% | 0% / 0.2% |

- **The gate is sound:** it rarely passes a no-edge setup (2-3% in 60 sessions) and almost never throws away a real
  +0.20R one. Steps 2-4 then guard against the few false passes.
- **It is slow for small edges, by nature:** a +0.05R setup has a 1-in-4 chance of being retired before it passes.
  This is the number behind the first review's "aim at bigger edges" and behind decision D2 (longer stays).
- Simplifications are listed in the script (lots inside a setup-day drawn independently; 17 real days resampled).

## What this adds up to
MCF does not have a proven edge yet; nothing above changes that. What it does have is rarer than it looks: a loss rate
cut to about zero before costs, a bounded worst day, rules that demonstrably save R, clean books, a research process
that reports honestly, a real "who moves" signal, and now the tools to tell a true +0.20R setup from luck in a few
months instead of years. The focus that follows (TASKS.md): protect the rulebook and the safety rules as they are, give
the watch-list setups undisturbed time, point new-idea work at direction and new information, and judge everything on
the market-adjusted score in groups.

## What I could not check
- Dollar results by account since ARENA: `docs/live/equity_history.json` on the research branch stops at 11-05.
- Journal-versus-broker reconciliation: taken from PROT-02 and the nightly checks, not re-run (Alpaca not called).
- The −2R stop's 32.5R and the spread-gate figures are quoted from their own studies, not recomputed here.
- Market-adjusted R uses 1-minute SPY closes and a simple beta (5-minute returns, prior ≤ 10 sessions, half-weight to
  1.0; 84% of lots covered, the rest use 1.0). Packs exist from 11-17, so nothing earlier is adjusted.
- The "who moves" numbers come from the 2-year backtest studies, not from Live.
