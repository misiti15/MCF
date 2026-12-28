Educational only — not financial advice

# KH-02 ANALYST B — Move Hunt capture (DEVELOPMENT block only)

**In plain words.**
1. Mid-session headlines do NOT flag the day's big movers in advance: of the 50 biggest moves a session, a first headline came before the bulk of the move for 0.34 of them (0.7%), which is what random no-news names at the same minutes give (0.31; lift 1.10, day t 0.50).
2. The reason is timing, not the feed: 31 of the 50 daily moves start before 10:30 and 73% of headlines are stamped in the 14:01 batch; 76% of headline-plus-mover pairs have the headline AFTER the move's extreme.
3. WHO-moves, small yes: a headline name is a little more likely than an equal-move no-news name to be among the 50 biggest movers of its own minute over the next 90 minutes (4.7% vs 3.5%, day t 3.0, exploratory). The average remaining move is not bigger (+0.0035 ATR, day t 1.5).
4. WHICH-WAY, no: the direction of the first reaction says nothing about what follows (P0 excess −0.0003 ATR, day t −0.08; the extra tail moves are split evenly with and against the reaction).
5. As a trade it loses: T1 on the 1,842 P0 events is −0.076R after costs (+0.017R before; LR8-strict 5.2 bp = 0.069R), day t −4.6. Verdict for this lens: **no capture lift, no direction; one small "who" lead worth a watch-list idea only.**

Source of every number: bar study on **2-year history bars** (DEV, 93 scored sessions 2026-05-14..09-30) with Alpaca
news API stamps. Not Live trades. Costed numbers: engine "KH-02 bar-return event study with costs" (builder columns;
no simulator written here). Files opened: `events_dev`, `controls_dev`, `catalogue_dev`, `pool_dev` only. No holdout
file, no combined file, no other analyst's file was opened. Nothing committed.
Code `code/analyst_b.py` (sha256 `5f83ded95f26…`), tables `analyst_b/*.csv`, full print `analyst_b/main_output.txt`.

## 0. Failures and limits first

- **C1 recall fails as a capture tool:** 32 flagged moves in 93 sessions (26 sessions with any; best day 2), 0.69% of
  the catalogue; expected from no-news names at the same windows 29.1 (lift 1.10, day t of the per-session
  difference 0.50). Direction-matched (|X| >= 0.10, same side): 12 flagged vs 13.4 expected (lift 0.90, t −0.39).
  Against the matched controls: 23 vs 24.3 (0.95, t −0.20); direction-matched 8 vs 12.1 (0.66, t −0.98).
- **C2 precision at the catalogue threshold is too thin to read:** only 16 of 5,154 events (0.31%) were followed by
  a catalogue-size 90-minute move; base 0.18%. Lift 1.7 but day t 1.76, and for |X| >= 0.10 against matched
  controls it is 3 events vs 2.7 expected (t 0.16). Class cells with 0 hits show t of −7: an artefact of zero
  counts, not a finding.
- **WHICH-WAY fails** on P0 and on every cut (largest |t| 1.6; the 15-minute horizon is negative, t −1.60).
- **T1 loses after costs on every cut**; the short side is only less bad (−0.030R).
- **Everything beyond C1, C2, P0, D1-D9, D13 and T1 is exploratory** (post-hoc labels and cuts; cannot be a
  finalist, not counted toward a pass). The one positive (same-time movers) is from that exploratory set.
- 73% of events are the 14:01 batch: results are in effect "after the 14:01 batch"; the 10:00 hour has 221 events.
- Events are U names (1,021 lab stocks); 14 of the 50 daily catalogue moves are on names outside U and can never
  be flagged. 257 of 5,411 events are outside the catalogue universe and are left out of capture rates.
- 126 of 1,968 P0-size events have no control; they hold 4 of the 7 catalogue-size outcomes at that size, so
  matched-control rows understate the event rate a little (shown both ways).
- Deviation: the flag uses the entry minute `m_ent < t_x` (PREREG: `m_d < t_x`); stricter on 418 events.
- Base rates use "no item that day" (uses later news by design, as in PREREG section 5).

## 1. Power (filled before any event mean was printed)

Placebo = control rank 1 against the mean of its other controls, P0-size non-earnings events (1,672 pairs, 93
sessions). MDE = 2.49 × sd / sqrt(93).

| statistic | placebo mean | placebo day t | sd of session mean | MDE |
|---|---|---|---|---|
| adj 60-minute excess (ATR) | +0.0008 | 0.20 | 0.0401 | **0.0104 ATR = 3.2 bp = 0.041R** |
| 90-minute max move, either side (ATR) | −0.0036 | −1.02 | 0.0337 | 0.0087 ATR |
| catalogue-size label (thr25) | −0.0003 | −0.29 | 0.0105 | 0.27 pts |
| label at the 100th-ranked move | −0.0043 | −1.56 | 0.0267 | 0.69 pts |
| path skew (follow − against, ATR) | +0.0024 | 0.39 | 0.0601 | 0.0155 ATR |

Costs (median over P0 events): **LR8-strict 5.16 bp = 0.069R = 0.0174 ATR**; LR8 2.23 bp = 0.034R. MDE / cost =
0.60, so an excess the size of the round-trip cost would be visible. Not underpowered for carry; the
catalogue-size label IS underpowered (base rate 0.18%, MDE 0.27 pts).

## 2. C1 recall — the 50 daily catalogue moves (PREREG section 8)

| row | events / session | flagged / session | flagged total | recall of 50 | expected (no-news, catalogue universe) | lift | day t of difference |
|---|---|---|---|---|---|---|---|
| any size, any class | 55.4 | 0.344 | 32 | 0.69% | 0.313 | 1.10 | 0.50 |
| same, base = no-news U names | 55.4 | 0.344 | 32 | 0.69% | 0.301 | 1.14 | 0.69 |
| direction-matched, \|X\| >= 0.10 | 20.3 | 0.129 | 12 | 0.26% | 0.144 | 0.90 | −0.39 |
| any size, events with a control vs matched controls | 49.6 | 0.247 | 23 | 0.49% | 0.261 | 0.95 | −0.20 |
| direction-matched vs matched controls | 19.0 | 0.086 | 8 | 0.17% | 0.131 | 0.66 | −0.98 |

Sessions 93 in every row. Flagged moves: 26 sessions, 30 symbols, largest session share 6%.

**Where the 50 moves sit (per session):** best decision time before 10:30: 30.9; extreme at 14:03 or later: 7.2;
symbol in U: 36.0; earnings symbol-session: 5.3; any item tagged from the prior 16:00 to 16:00: 21.9; item tagged
before the session's first event window (overnight / pre-market / first hour): 19.0; a non-earnings first-headline
event 09:50-15:00: 2.4; flagged: 0.34.

**How early (224 event × move pairs on mover symbols):**

| headline lands | pairs | share | flagged | median share of the move still ahead | median minutes to the extreme |
|---|---|---|---|---|---|
| after the move's extreme | 170 | 76% | 0 | 0.24 (move over) | −164 |
| between the best decision time and the extreme | 35 | 16% | 14 | 0.42 | 26 |
| before the best decision time | 19 | 8% | 18 | 0.94 | 95 |
| flagged pairs | 32 | 14% | 32 | 0.89 (quartiles 0.74 / 0.96) | 80 (quartiles 58 / 96) |

When a headline does come first it is early (median 80 minutes, 89% of the move ahead), but that happens 0.34
times a session and no more often than chance. Flagged by batch: 14:00 15, 11:00 9, 10:00 hour 5, 11:30-13:59 3;
by class: OTHER 16, ANALYST 6, EARN 5, MNA 2, FDA / DEAL / LEGAL 1 each; by size: >= 0.20 12 (expected 5.6, lift
2.1), 0.10-0.20 7, below 0.10 13. Of the 19 flagged pairs with |X| >= 0.10, 63% had the reaction on the move's side.

**News does mark movers, but it is the EARLY news** (timing vs the move ignored; descriptive, non-earnings names):
30.9% of daily movers had an item before the first event window vs 24.9% of other names (day t 5.8); top-25 rate
4.2% with such an item vs 3.2% with none (lift 1.33, t 5.7). A first item later in the day: 6.4% vs 5.5% (t 1.7);
top-25 rate 4.0% vs 3.2% (t 2.5), and three quarters of those come after the move.

## 3. C2 precision — is an event followed by a catalogue-size 90-minute move? (PREREG section 8)

Label: forward 90-minute move from P_dec, either side, >= the session's 25th-ranked catalogue move on that side.
"diff" = event label minus the base at the event's own window, in probability points / 100.

| events | base | n | sessions | precision | base rate | lift | diff | diff w/o best day | diff w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | catalogue-universe no-news | 5,154 | 93 | 0.31% | 0.18% | 1.73 | +0.0013 | +0.0011 | +0.0009 | 15% | 1.76 |
| all | U no-news, same dv / ATR tercile (expl.) | 5,154 | 93 | 0.31% | 0.14% | 2.17 | +0.0017 | +0.0015 | +0.0013 | 12% | 2.16 |
| all | matched controls P | 4,610 | 93 | 0.22% | 0.09% | 2.39 | +0.0013 | +0.0011 | +0.0008 | 17% | 1.73 |
| headline only \|X\| < 0.10 | catalogue-universe no-news | 3,270 | 93 | 0.28% | 0.17% | 1.63 | +0.0011 | +0.0008 | +0.0005 | 29% | 1.24 |
| headline only | matched controls P | 2,847 | 93 | 0.25% | 0.05% | 4.57 | +0.0019 | +0.0016 | +0.0012 | 18% | 1.74 |
| \|X\| >= 0.10 | catalogue-universe no-news | 1,884 | 93 | 0.37% | 0.20% | 1.86 | +0.0017 | +0.0012 | +0.0007 | 30% | 1.22 |
| \|X\| >= 0.10 | matched controls P | 1,763 | 93 | 0.17% | 0.15% | 1.13 | +0.0002 | −0.0004 | −0.0010 | >100% | 0.16 |
| \|X\| >= 0.10, 100th-ranked label (expl.) | catalogue-universe no-news | 1,884 | 93 | 1.49% | 0.80% | 1.86 | +0.0069 | +0.0059 | +0.0050 | 15% | 2.10 |
| \|X\| >= 0.10, 100th-ranked label (expl.) | matched controls P | 1,763 | 93 | 1.13% | 0.98% | 1.16 | +0.0016 | +0.0010 | +0.0004 | 37% | 0.09 |

Read: lifts of 1.6-2.4 on 7 to 16 hits. Against an equal-move no-news name the |X| >= 0.10 lift is 1.1 (nothing).

**Exploratory, post-hoc label — "same-time movers"** (the lens's "big moves measured from each decision time
onward"): at each event window, the 25 biggest forward-90-minute up-moves and 25 biggest down-moves among all
catalogue-universe names at that same minute. Base rate about 3.6%, so there is power.

| events | base | n | sessions | precision | base rate | lift | diff | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | catalogue-universe no-news | 5,154 | 93 | 4.71% | 3.68% | 1.28 | +0.0104 | +0.0095 | +0.0087 | 9% | 3.08 |
| all | matched controls P | 4,610 | 93 | 4.66% | 3.50% | 1.33 | +0.0117 | +0.0107 | +0.0097 | 10% | 2.98 |
| headline only \|X\| < 0.10 | catalogue-universe no-news | 3,270 | 93 | 3.70% | 3.71% | 1.00 | −0.0001 | −0.0011 | −0.0021 | n/a | 0.24 |
| headline only | matched controls P | 2,847 | 93 | 3.86% | 2.91% | 1.33 | +0.0095 | +0.0082 | +0.0072 | 16% | 2.09 |
| \|X\| >= 0.10 | catalogue-universe no-news | 1,884 | 93 | 6.48% | 3.61% | 1.79 | +0.0286 | +0.0264 | +0.0246 | 8% | 3.93 |
| \|X\| >= 0.10 | matched controls P | 1,763 | 93 | 5.96% | 4.44% | 1.34 | +0.0151 | +0.0130 | +0.0114 | 14% | 1.77 |
| \|X\| >= 0.20 | catalogue-universe no-news | 561 | 91 | 9.27% | 3.56% | 2.60 | +0.0570 | +0.0531 | +0.0490 | 9% | 3.61 |
| \|X\| >= 0.20 | matched controls P | 477 | 90 | 8.18% | 6.04% | 1.35 | +0.0213 | +0.0171 | +0.0127 | 21% | 1.58 |
| \|X\| >= 0.10, mover WITH the reaction | matched controls P | 1,763 | 93 | 3.35% | 2.54% | 1.32 | +0.0080 | +0.0057 | +0.0039 | 30% | 1.36 |
| \|X\| >= 0.10, mover AGAINST the reaction | matched controls P | 1,763 | 93 | 2.67% | 1.99% | 1.34 | +0.0068 | +0.0051 | +0.0034 | 25% | 1.24 |

Read: most of the raw lift (1.8x at |X| >= 0.10, 2.6x at >= 0.20) is the move already made, which any scanner sees
without a headline. What the headline adds over an equal move is a steady ~1.33x (about +1.2 points), the same for
small and large reactions and the same with and against the reaction: a fatter tail, no direction. Recall is tiny:
headline names are 0.47% of the names at a window and 0.55% of its same-time movers (14:00 batch 0.96% and 1.20%).

## 4. WHO-moves — remaining absolute move (exploratory; ATR units, before costs)

`who90` = larger of the forward 90-minute up-move and down-move from P_dec. Value = event minus reference.

| events | reference | event level | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|---|
| all | matched controls P (equal move, volatility, time) | 0.225 | 4,839 | 93 | +0.0035 | +0.0025 | +0.0020 | 29% | 1.47 |
| all | volume-matched controls D14 | 0.224 | 3,780 | 93 | +0.0017 | +0.0006 | +0.0000 | 64% | 0.81 |
| all | \|adj 60-minute move\| vs controls P | 0.107 | 4,839 | 93 | +0.0016 | +0.0011 | +0.0006 | 33% | 1.26 |
| all | no-news names, move NOT matched | 0.228 | 5,411 | 93 | +0.0081 | +0.0073 | +0.0066 | 10% | 3.21 |
| headline only \|X\| < 0.10 | matched controls P | 0.207 | 2,997 | 93 | +0.0037 | +0.0023 | +0.0015 | 38% | 1.42 |
| headline only | no-news names, move NOT matched | 0.208 | 3,443 | 93 | −0.0030 | −0.0041 | −0.0047 | n/a | −0.95 |
| \|X\| >= 0.10 | matched controls P | 0.255 | 1,842 | 93 | +0.0032 | +0.0022 | +0.0014 | 30% | 0.41 |
| \|X\| >= 0.10 | volume-matched controls D14 | 0.251 | 1,479 | 93 | −0.0027 | −0.0041 | −0.0054 | n/a | −1.26 |
| \|X\| >= 0.10 | no-news names, move NOT matched | 0.262 | 1,968 | 93 | +0.0275 | +0.0255 | +0.0236 | 8% | 4.94 |
| \|X\| >= 0.20 | matched controls P | 0.307 | 498 | 90 | +0.0016 | −0.0004 | −0.0023 | >100% | 0.70 |
| \|X\| >= 0.20 | no-news names, move NOT matched | 0.324 | 586 | 91 | +0.0669 | +0.0602 | +0.0542 | 11% | 5.14 |

Read: a name that has just moved keeps a wider range (+0.03 to +0.07 ATR, t about 5), with or without a headline.
The headline itself adds +0.0035 ATR (1.5% of the level) and nothing once volume is matched. A headline without a
move predicts no extra range. Mean range: no. Tail (section 3): a little.

## 5. WHICH-WAY — does the reaction's sign predict the remaining move's sign?

Excess = event's market-adjusted carry in the direction of X minus the mean of its matched controls (ATR units).

| row | n | sessions | avg | session avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| **P0: ALL, \|X\| >= 0.10, 60 min excess** | 1,842 | 93 | +0.0003 | −0.0003 | −0.0011 | −0.0023 | >100% | **−0.08** |
| P0 events' own adj carry | 1,842 | 93 | +0.0049 | +0.0048 | +0.0036 | +0.0023 | 27% | 1.12 |
| P0 controls' adj carry | 1,842 | 93 | +0.0046 | +0.0051 | +0.0038 | +0.0031 | 18% | 1.74 |
| P0 size, 5 min (D9) | 1,842 | 93 | −0.0004 | −0.0006 | −0.0008 | −0.0011 | n/a | −0.40 |
| P0 size, 15 min | 1,842 | 93 | −0.0029 | −0.0037 | −0.0037 | −0.0042 | n/a | −1.60 |
| P0 size, 30 min | 1,842 | 93 | −0.0021 | −0.0038 | −0.0030 | −0.0038 | n/a | −1.37 |
| P0 size, to the close | 1,842 | 93 | −0.0077 | −0.0066 | −0.0094 | −0.0112 | n/a | −0.86 |
| ALL, \|X\| >= 0.20, 60 min | 498 | 90 | +0.0109 | +0.0077 | +0.0068 | +0.0050 | 39% | 0.68 |
| D13 headline only, 60 min | 2,997 | 93 | +0.0002 | −0.0006 | −0.0006 | −0.0013 | >100% | −0.19 |
| P0 hit-rate excess (expl.) | 1,842 | 93 | −0.0036 | −0.0057 | −0.0070 | −0.0100 | n/a | −0.48 |
| P0 path skew excess, follow − against 90 min (expl.) | 1,842 | 93 | −0.0030 | −0.0036 | −0.0046 | −0.0061 | n/a | −0.62 |

Hit rate 50.4% for events, 50.7% for controls. Both events and controls carry about +0.005 ATR in the direction of
the move; the headline adds zero. Exploratory, no control: signing by the post-stamp reaction R (|R| >= 0.05 ATR,
631 events) gives +0.0011 ATR (t −0.35 on session means); +0.0153 when R agrees with the pre-stamp drift (329,
t 1.37) and −0.0144 when it opposes it (302, t −1.75). A split of noise until shown otherwise.

## 6. Cuts (exploratory except the class column of WHICH-WAY = PREREG D1-D8)

Same-time-mover precision vs the catalogue-universe no-news base (all sizes) | WHO = who90 minus matched controls
(all sizes) | WHICH-WAY = 60-minute excess vs matched controls (class and batch rows at |X| >= 0.10).

| cut | n | sessions | precision | base | lift | day t | vs controls diff (t) | WHO avg (t) | WHICH-WAY n | avg | w/o best | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ANALYST | 1,233 | 93 | 5.2% | 3.7% | 1.42 | 1.71 | +0.014 (1.21) | +0.006 (0.70) | 456 | −0.0081 | −0.0098 | −0.0116 | n/a | −0.73 |
| DEAL | 878 | 92 | 3.5% | 3.7% | 0.95 | −1.18 | +0.003 (−0.45) | −0.001 (−0.48) | 316 | +0.0037 | +0.0007 | −0.0017 | 83% | 0.16 |
| EARN words | 295 | 86 | 8.8% | 3.8% | 2.35 | 2.58 | +0.059 (2.71) | +0.009 (0.12) | 94 | +0.0208 | +0.0171 | +0.0130 | 20% | 0.86 |
| FDA | 112 | 64 | 6.3% | 3.7% | 1.69 | 1.07 | +0.035 (1.57) | +0.019 (1.46) | 55 | −0.0083 | −0.0177 | −0.0252 | n/a | −0.28 |
| LEGAL | 144 | 71 | 4.2% | 3.6% | 1.16 | 0.60 | +0.021 (1.41) | −0.004 (0.12) | 45 | +0.0377 | +0.0267 | +0.0175 | 31% | 1.56 |
| MNA | 203 | 82 | 3.4% | 3.6% | 0.96 | 0.11 | +0.006 (0.71) | +0.002 (0.00) | 78 | −0.0165 | −0.0231 | −0.0295 | n/a | −1.04 |
| OFFER | 88 | 56 | 2.3% | 3.6% | 0.63 | −1.45 | −0.024 (−1.37) | +0.003 (−0.05) | 30 | +0.0155 | −0.0009 | −0.0080 | >100% | 0.84 |
| OTHER | 2,201 | 93 | 4.5% | 3.7% | 1.23 | 1.72 | +0.008 (1.69) | +0.003 (0.53) | 768 | +0.0009 | −0.0005 | −0.0018 | >100% | −0.12 |
| HARD | 1,720 | 92 | 4.6% | 3.7% | 1.24 | 1.41 | +0.015 (2.08) | +0.002 (0.48) | 618 | +0.0058 | +0.0043 | +0.0028 | 27% | 0.53 |
| 10:00-10:59 | 221 | 84 | 3.2% | 3.7% | 0.85 | −1.15 | −0.018 (−1.51) | −0.017 (−1.07) | 146 | +0.0108 | +0.0063 | +0.0019 | 42% | 0.64 |
| 11:00-11:29 | 843 | 92 | 4.2% | 3.5% | 1.19 | 1.42 | +0.010 (1.42) | +0.007 (1.07) | 449 | −0.0049 | −0.0081 | −0.0100 | n/a | −0.28 |
| 11:30-13:59 | 393 | 91 | 3.6% | 3.7% | 0.97 | −0.24 | +0.002 (0.22) | −0.009 (−0.60) | 151 | −0.0104 | −0.0134 | −0.0159 | n/a | −1.14 |
| 14:00+ | 3,697 | 92 | 5.1% | 3.7% | 1.36 | 2.93 | +0.015 (3.00) | +0.005 (1.85) | 1,096 | +0.0026 | +0.0015 | +0.0004 | 43% | 0.26 |
| \|X\| < 0.05 | 1,894 | 93 | 3.5% | 3.7% | 0.95 | −0.18 | +0.010 (1.77) | +0.004 (1.34) | 1,580 | +0.0037 | +0.0028 | +0.0020 | 26% | 0.42 |
| 0.05-0.10 | 1,376 | 93 | 3.9% | 3.7% | 1.06 | 0.36 | +0.009 (1.30) | +0.003 (0.79) | 1,417 | −0.0037 | −0.0049 | −0.0058 | n/a | −1.13 |
| 0.10-0.20 | 1,323 | 93 | 5.3% | 3.6% | 1.46 | 2.29 | +0.013 (1.50) | +0.004 (0.68) | 1,344 | −0.0036 | −0.0046 | −0.0056 | n/a | −1.07 |
| >= 0.20 | 561 | 91 | 9.3% | 3.6% | 2.60 | 3.61 | +0.021 (1.58) | +0.002 (0.70) | 498 | +0.0109 | +0.0068 | +0.0050 | 39% | 0.68 |

Read: the "who" effect lives in the 14:01 batch (lift 1.36, t 2.9) and in headlines with earnings-type words on
non-calendar days (8.8% vs 3.8%, +5.9 points over equal-move controls, t 2.7, 295 events on 86 sessions). No class,
time or size gives a direction edge. HARD news is not better than ANALYST news for direction (+0.006 vs −0.008,
both inside noise). Day-catalogue precision by cut is in `analyst_b/cuts_precision.csv` (too few hits to read).

## 7. R if traded — T1 (PREREG trade form; 60-minute time exit, 1R = 0.25 × ATR14, stop 1R)

Costs: LR8-strict, median 5.16 bp = 0.069R a round trip (0.064R on headline-only), plus max($0.02, 4 bp) on stops.

| events | number | n | sessions | avg R | w/o best day | w/o top 2 | best-day share | day t | stopped |
|---|---|---|---|---|---|---|---|---|---|
| P0 (\|X\| >= 0.10, follow) | net | 1,842 | 93 | **−0.076** | −0.086 | −0.090 | n/a | −4.60 | 13% |
| P0 | gross | 1,842 | 93 | +0.017 | +0.007 | +0.003 | 60% | 0.82 | 13% |
| P0 matched controls | net | 1,842 | 93 | −0.082 | −0.087 | −0.090 | n/a | −6.18 | |
| \|X\| >= 0.20 (expl.) | net | 498 | 90 | −0.044 | −0.071 | −0.081 | n/a | −1.42 | 20% |
| \|X\| >= 0.20 (expl.) | gross | 498 | 90 | +0.055 | +0.029 | +0.018 | 49% | 0.64 | 20% |
| headline only (expl.) | net | 2,997 | 93 | −0.069 | −0.072 | −0.075 | n/a | −5.49 | 7% |
| P0 long (expl.) | net | 882 | 93 | −0.126 | −0.133 | −0.140 | n/a | −5.27 | 14% |
| P0 short, ETB names (expl.) | net | 956 | 93 | −0.030 | −0.053 | −0.062 | n/a | −1.55 | 12% |
| P0 short, ETB names (expl.) | gross | 956 | 93 | +0.064 | +0.041 | +0.031 | 37% | 1.59 | 12% |

The trade earns about a quarter of its cost before costs. The short side's +0.064R gross is raw (not
market-adjusted) and its controls show the same tilt (−0.052R net vs −0.113R for long controls): a period effect,
not a headline effect. Hindsight only: the 3 matched P0 events that became catalogue-size moves made +0.81R.

## 8. What is salvageable (optimistic reading, honest size)

1. **News as a "who" tag, not a trigger.** A headline name is ~1.33x as likely as an equal-move no-news name to be
   a top-50 mover of the next 90 minutes (4.7% vs 3.5%; t 3.0; best day 10% of the edge; positive without the top
   2 days). It carries no direction, so it could only widen a watch-list for setups that bring their own
   direction. Exploratory and post-hoc: it needs its own pre-registration and the holdout before any use.
2. **Earnings-type words on non-calendar days** (EARN class, 295 events): 8.8% same-time movers vs 2.9% for equal
   moves. Possibly un-calendared results or guidance; a calendar-coverage check is the cheap next step.
3. **The early news is the useful news for Move Hunt.** 19 of the 50 daily movers have an item before the first
   event window and 31 of 50 moves start before 10:30. A capture study anchored at the 09:50 decision with
   overnight / pre-market items (top-25 rate 4.2% vs 3.2%, t 5.7, timing not yet checked) is where the recall is;
   that is KH-area work outside this pre-registration.
4. **Nothing to salvage for direction**: P0, D13, every class, batch and size cut, hit rate and path skew are flat.

## 9. Configurations tried (this analyst, DEV only)

- PREREG rows run: 18 = C1, C2, T1; primary cells ALL × |X| >= 0.10 × {15, 30, 60 (P0), close} and
  ALL × |X| >= 0.20 × 60; D1-D8 (class cuts at P0), D9, D13.
- Exploratory, not counted toward a pass: 82 = label at the 100th rank (1), tercile-matched base (1), same-time
  mover label with its with / against split (3), WHO variants (5), WHICH-WAY variants incl. the R-sign splits (7),
  cut cells 17 × 4 statistics less the 8 PREREG class cells (60), T1 extras (5).
- **Total 100 numbers looked at**; no finalist proposed from this lens; no cell here meets the DEV bar (t >= 2.52
  on a gated cell). Largest gated t seen: +0.68 (ALL, |X| >= 0.20, 60 min). No holdout number was read.
