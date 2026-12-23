Educational only — not financial advice

# B1 — is there an up-day short edge? (Explorer-B, 2026-12-23) — verdict: **FAIL**

**Short answer: no. The six pool shorts that looked good on up days got there through a few big market-reversal mornings, not a repeatable edge.
All 12 new shorts built on the idea missed the pass bar. Nothing here is ready for a seat.**

- **0 of the 6 hold up.** After LR8 costs, none stays positive on up days without its best up day AND in both FIT and VALID. Count every up day equally and all six lose (−0.07 to −0.39R).
- **Picking shorts by past up-day profit does not work.** Of 4,412 fresh random shorts that need an up market, 55 made money on FIT up days. On VALID up days they lost **−0.256R per trade** (day t −6.4).
- **New setups: 0 of 12 PASS.** 10 FAIL. 2 meet the PROMISING wording, but they are one idea with two exits, and two days hold 68% of its trades.
- **Live agrees:** arena shorts opened in an up market averaged −0.233R (5,229 trades, 34 sessions, day t −1.66) against −0.096R for the rest.

![six](charts/six_upday_shorts.png)

Source is the **2-year screen** unless labelled Live: 479 sessions, 2024-10-01..2026-12-22; FIT = to 2025-12-31, VALID = 2026. R after LR8 costs.
Up day = SPY up more than 0.3% from 09:50 to the close (138 days), known only afterwards. "Up market at entry" = SPY more than 0.25% above its open.
PREREG.md was pushed (7da6548d) before any scoring. Three skeptics then tried to break the results; their corrections are included here.

## 1. The six
| setup | n | avg R | day t | w/o best day | best-day share | up-day avg | up w/o best up day | up, each day equal |
|---|---|---|---|---|---|---|---|---|
| 006 | 834 | +0.055 | 1.21 | +0.034 | 62% | +0.042 | +0.009 | −0.209 |
| 117 | 718 | +0.097 | 0.37 | −0.258 | 221% | +0.094 | −0.321 | −0.388 |
| 128 | 605 | +0.076 | 0.77 | −0.012 | 114% | +0.075 | −0.037 | −0.078 |
| 144 | 661 | +0.021 | 0.49 | −0.010 | 133% | +0.029 | −0.007 | −0.086 |
| 166 | 4,056 | +0.023 | 0.29 | −0.054 | 317% | −0.002 | −0.147 | −0.073 |
| 188 | 1,469 | +0.503 | 1.19 | −0.029 | 105% | +0.655 | −0.108 | −0.120 |

- **One day, 2025-04-07, is the best day for five of them.** SPY spiked and then fell after their entries, yet the day still counts as "up" from 09:50. For 006 it is 2026-04-02.
- **Why the pool showed 6:** all six need the market already up at entry (28 of the 111 pool shorts do; the other 83 gave 0). Such shorts trade mostly on up days, so
  the pool's "overall avg above 0" filter favours up-day winners. Fresh random shorts that passed it were up-day positive in 14 of 39 cases, so 6 of 28 is not unusually high.

## 2. What separates them
- **Less rise left to fight.** On up days SPY still rose +0.14% after the six's entries, +0.38% for the other 22 up-market shorts and +0.84% for the rest. This is partly built into the label,
  is not significant when days are resampled, and does not separate the six from the 22.
- **The "tired buyers" idea is not supported.** Stretched names were no better to short than unstretched ones, in the screen or Live.
- **No single factor makes an up-day short profitable:** all 116 cuts were negative. Seven of 52 contrasts met the bar, but they only separate losing less from losing more, mostly through costs and ETFs.
- **Stock picking adds little.** The six beat a same-minute random short by +0.076R on up days, but only +0.030R (t 1.1) against stocks of similar volatility. Only 144 keeps a clear picking edge
  (+0.115R, t 4.6, all days; chosen on this same data), and that still does not produce dependable profit.

## 3. New setups (12 configs)
| idea (best-FIT exit; S1 shows both PROMISING exits) | n | avg R | day t | w/o best day | best-day share | FIT / VALID | up-day avg | verdict |
|---|---|---|---|---|---|---|---|---|
| S1 CLIMAX, 0.5R target | 152 | +0.289 | 3.12 | +0.194 | 58% | +0.302 / +0.275 | +0.311 | PROMISING (wording only) |
| S1 CLIMAX, trailing (finalist) | 152 | +0.818 | 1.56 | +0.152 | 87% | +1.486 / +0.077 | +0.820 | PROMISING (wording only) |
| S2 STALL, 0.5R target | 20,925 | −0.124 | −4.85 | −0.129 | n/a | −0.133 / −0.116 | −0.187 | FAIL, really bad |
| S3 SPENT, 1R target | 6,784 | −0.100 | −2.03 | −0.136 | n/a | −0.099 / −0.102 | −0.144 | FAIL, really bad |
| S4 THIN, 0.5R target | 37,056 | −0.130 | −7.13 | −0.133 | n/a | −0.149 / −0.113 | −0.211 | FAIL, really bad |

The other exits: S1 with a 1R target FAILs (+0.323R, t 1.48, w/o best day +0.042, best-day share 91%, VALID excess below 0); the six other S2-S4 rows are −0.108 to −0.166R, all really bad (results/p3_configs.csv).

**Why S1 is not a lead worth a seat:**
- Without 2025-04-07 and 2026-04-02 it has 49 trades averaging −0.052R (0.5R target; the exclusion is post hoc).
- Its t of 3.12 is misleading: 152 trades behave like about 4 independent days, and a day-shuffle test gives p = 0.30.
- Shorting SPY at the same moments made +0.237R, so it is mostly a bet on a market spike reversing.
- One minute late, the 0.5R version falls to −0.045R (one-off 1-minute simulator, engine E4).

## 4. POOL1222-006, the closest call
- **As pre-registered it fails:** 15 of 27 nearby threshold settings held (20 needed), and filled at the next minute's open it makes +0.002R.
- **A post hoc cut looks better.** On easy-to-borrow common stocks only: n 590, +0.173R, day t 3.93, w/o best day +0.159, best-day share 42%, 20 of 27 settings hold, next-open fill +0.097R.
- **It is still not evidence.** Without its three big dates it is +0.080R (t 0.61); one minute late it is −0.039R; 199 of its trades come from a single 5-minute bar, which no account could fill.
  It is one pick from 111 on data already seen. Only sessions after 2026-12-22 can test it.

## 5. Live cross-check (descriptive; 55 sessions, 10-06..12-22, no Graveyard)
- On up days, shorts lost about the same whether the market was up at entry (−0.484R) or not (−0.451R). Only 12 such sessions, so no verdict.
- One day, 11-25, made 79% of the up-market loss; without it the average is −0.065R (day t −0.86).
- None of the 27 live shorts whose rule needs an up market is positive with 15 or more sessions.
- Rule changes inside the window: LR8 costs 11-12 (applied to all rows), burst brake 11-23, ARENA 12-02 (−2R per-setup stop everywhere), HALT-SCALE 12-03. Before and after are not like for like.

## 6. Problems found that affect other studies
1. **Two bar packs are cut short:** 2026-12-02 stops at 12:02 ET and 2026-12-15 at 10:43 ET in the release files (checked directly). Any study on `bars-2026-12`, including GEN-POOL-1222, has false closes on those days.
2. **Half days hold after-hours bars** to 15:59 (2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27), so trades can run past the 13:00 close. 2025-11-28 is labelled up but was flat at 13:00.
3. **The generator screens shorts on names we may not be able to short.** Its 1,226 symbols include about 211 ETF-type names and 68 that are not easy to borrow (rule 28 asks for the easy-to-borrow universe). For 006, 29% of trades were ETF-type.
4. **Day t misleads when trades bunch.** Show the equal-day average and the effective number of days beside it.
5. **`range_exp` is empty before 10:20,** so any "09:50" setup using it really starts at 10:20.

## Counting, deviations and limits
- **Configs:** 12 new setups; 27 settings around 006; 58 factor contrasts (116 levels); 111 pool shorts re-costed. Null distribution only: 8,914 random shorts, plus 16,368 in a supplement not in the PREREG, used only for the 6-of-28 check.
- **Deviations:** the time-of-day factor could not be scored as pre-registered (its excess is zero by construction) and does not count. The easy-to-borrow cuts, SPY comparison, equal-day averages and volatility matching are post hoc. "At least as strict as LR8" is not exact for trailing exits (at most about 0.025R for 006).
- **Locked block:** never scored. One skeptic's exploratory reads loaded whole cached files that included 2024-11..2025-02 rows; those rows were dropped or not displayed, and no result uses them.
- FIT and VALID were both already seen by the generator, so neither is a clean holdout. The symbol list is today's, so collapsed names are missing and shorts look somewhat worse than they were. Borrow supply, halts and account room are not modelled.
- Related dead ends: upshort_1222 r1-r3 and NNGF (weakness shorts, hedge pair), CWT13 VWAP-stretch fade, CWT01 gapper fade.

Files: PREREG.md, PROPOSALS.md, code/ (p0-p5 analysis, sk_* skeptics; needs the generator panel, B1_PANEL), results/, charts/.

## Handoff to the coordinating session (send_message was not available in this run)
- B1 is done: FAIL. No testing-admission candidates and no DECISION on any setup.
- Three process proposals and two backlog lines are waiting in PROPOSALS.md. Most urgent: the 12-02 and 12-15 bar packs are cut short.
- New topics B11-B14 are in TOPICS.md. Commits: PREREG 7da6548d, results 3b2934bd.
