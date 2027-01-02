Educational only — not financial advice

# GW11 whatworks — what actually works, and more of it (BDI green-week wave, 2027-01-02) — verdict: **FAIL**

**Short answer.** Over the whole Live record (10-06..12-31, 61 sessions, every account but the Graveyard), **1 of 81**
setups with enough reps clears the pre-registered bars: **ST3-rsi5up-short-pm-t1s1-FD**. That is fewer than the ~5 you
would expect by luck alone (81 × ~7%). It already plays in Testing H every session and is #25 on arena_priority. It
trades rarely because of the borrow, spread and cost gates, not because of seats. It is another "weak afternoon
tape" short, not something that spreads the risk. None of the 3 pre-registered derived ideas passes the 2-year
backtest, and the parent itself is slightly negative there. A book of only the survivor adds +7.4R over 61 sessions
(SIMULATED). So no green-day lift is shown.

Source: **Live**, journal run 1 (paper), accounts primary, testing, testing2, gen, livelab, explore1, testingd,
testinge, testingf (no Graveyard), entry dates 2026-10-06..2026-12-31. There are 32,905 closed lots and 316 setups.
Identical signals booked in two accounts count once (21 dropped). R is after LR8 (`cost_r_lr8`). Pooled: −4,682R.
The locked block was not read. Scripts: load.py, census.py, profile.py, bt.py, score_bt.py. Pre-registration: PREREG.md (+ AMEND-1,
written before any backtest).

**Rule changes inside the window** (read all Live numbers against these): 10-09 FD windows · 10-13 per-lot stacking ·
10-14 refire · 10-20 twin cap · 10-23 ST-A · 10-28 Primary slots / cap 30 · 10-29 Primary −2R latch · 10-30 CF in
Testing · 11-11 TEAM-6 · 11-12 LR1-LR8 · 11-17 TSZ1 half-size testing lots · 11-19 Epoch 1 / C3-BAR2 · 11-20
stop-rounding fix, footrace · 11-23 burst brake + watchdog act · **12-02 ARENA (one rulebook, 1R = 0.125%, −2R stop
everywhere, seat map)** · 12-03 halt scale · moves / GEN seats 12-03..12-30 (research/ledger.jsonl).

## 1. Census (pre-registered: ≥ 15 active days, ≥ 30 lots, avg R w/o top 2 days > 0, day t ≥ 1.5)
- 316 setups. **81 eligible** (days/lots). 4 have w/o top 2 days > 0, 2 have day t ≥ 1.5, and **1 has both**.
  Chance level is about 5.4, so the survivor count sits *below* luck. The arena's negative drift makes this
  comparison generous to the null.
- Walk-forward check: on 10-06..11-30 alone, 42 eligible and **0 survivors** (ST3's first half was −0.006), so a
  forward-picked survivor book would have been empty. ARENA window alone (12-02..12-31): 10 eligible, 0 survivors.
- Full table: census.csv (also census_wf_fit.csv, census_arena.csv).

| Setup | Lots | Active days | Total R | Avg R | w/o best day | Best-day share | Day t | w/o top 2 | 1st half | 2nd half | ARENA (n) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **ST3-rsi5up-short-pm-t1s1-FD (survivor)** | 52 | 20 | +7.42 | +0.143 | +0.098 | 38% | 1.63 | +0.061 | −0.006 | +0.244 | +0.372 (15) |
| NM-ETF-late-dip-di-long (PROT-29; day t only) | 70 | 29 | −1.40 | −0.020 | −0.069 | n/a | 2.05 | −0.095 | +0.248 | −0.221 | +0.154 (15) |
| GEN-261023-06-RSI7le38…-short (w/o top 2 only) | 41 | 16 | +28.53 | +0.696 | +0.339 | 54% | 0.68 | +0.098 | +0.998 | +0.539 | +0.519 (9) |
| GEN-261019-10-FlowShift…-short (w/o top 2 only) | 286 | 29 | +23.36 | +0.082 | +0.044 | 50% | 0.46 | +0.005 | +0.030 | +0.116 | +0.142 (123) |
| GEN-261026-03-NewLOD…-short (w/o top 2 only) | 64 | 18 | +22.83 | +0.357 | +0.164 | 60% | −0.20 | +0.066 | +0.310 | +0.421 | +0.499 (29) |

Post hoc, 10-14 active days (not eligible): NM-RWR4-ns2-up3-qqqup-slopedn-short (46 lots, 13 days, +0.203, day t
1.78, w/o top 2 +0.040) and GEN-261020-10-BBpct…ORBfailDn…-short (286 lots, 14 days, +0.232, day t 1.73, w/o top 2
+0.013). These are watch items only.

**Cross-check with docs/PROTECTED.md / research/whatworks_1120** (the 11-20 "what works" setups, full record now):
L3-gap-slope-fromopen-FD (PROT-06) 647 lots, +0.018, w/o best day −0.035, day t −1.85, w/o top 2 −0.098, ARENA −0.099
(168). RW3-FD (PROT-07/26) 427 lots, +0.011 / −0.047 / day t −0.64, ARENA −0.105. RW5-FD 417 lots, +0.026 / −0.020 /
day t 0.14, ARENA −0.047. NM-ETF-late-dip (PROT-29) fails w/o top 2. **None of the protected setups passes.** Their
11-20 edge rested on 10-22 and 11-12 and has not come back since. The protected *gates* are a different matter (see §3).

## 2. The survivor: ST3-rsi5up-short-pm-t1s1-FD
- **Mechanism (plain English):** a stock gaps up 1%+ and then fails. It is more than 3% below its open, but a short
  bounce carries it back above VWAP (RSI(5) crosses back up through 20). It shorts that bounce, betting the failed gap
  keeps failing. Side: short. Exit t1s1 (1R = 0.25 × daily ATR), flat by 15:55. Window 09:50-15:00. Entries have a
  median of 13:12 (IQR 11:30-14:31). Exits: 34 flatten, 13 target, 5 stop. The source was a 120,500-configuration
  stack search, with t below its try-count bar (module docstring), so it was mined.
- **Day type (SPY after 09:50):** SPY 09:50→15:55 up days: 10 days, 34 lots, +5.76R. Down days: 10 days, 18 lots,
  +1.66R. **SPY 13:00→15:55** up afternoons: 9 days, 33 lots, **−0.26R**. Down afternoons: 11 days, 19 lots, **+7.68R**.
  Daily R vs SPY 13:00→close corr **−0.505**. It is the same afternoon-tape bet as the short book (week review: corr
  −0.59).
- **Correlation:** with the rest of the Live short book (all other non-Graveyard short lots), 0.13 on the full
  calendar and **0.56 on its active days**. The short book vs SPY 09:50→close is −0.58. So it adds no diversification.
- **Seat:** Testing H (`primary` key) since 12-02 (ARENA-MAP from Testing B), enabled, **arena_priority #25**. It came
  from Testing 1 (10-22), then Live Lab (11-05), then Testing B (11-27).

## 3. Answers
**(1) Full reps?** Yes. Nothing to move. In ARENA it is seated every session and never benched (the footrace covers
the Graveyard only). It made 0.71 lots per session and was active on 7 of 21 sessions. Of 28 ARENA signals, 13 were
skipped: 10 not ETB (MUZ, SNDQ, UVIX, AMDL…), 1 spread 66 bp, 1 CF 0.27R, 1 opposite side held. arena_reps shows
110 signals and 54.5% blocked over its whole life. The limits are the protected gates (PROT-20 ETB, PROT-01/19
spread, PROT-22 CF), not seats. Loosening them needs their guard evidence plus owner approval, and is **not
proposed**. Post hoc, the 2-year backtest agrees the gates help here. On the 31 symbol-days Live traded in
10-06..12-03, the backtest makes +0.052. On the 91 backtest signals Live did not trade, it makes **−0.203**. Small n,
but it suggests ST3's Live edge is at least partly the protected gates, not the raw trigger.
The post-hoc watch items are all seated and active (GEN-261019-10 and GEN-261026-03 in Testing F, GEN-261023-06 and
NM-RWR4 in Testing E, GEN-261020-10 in Testing A, NM-ETF in Testing H). None needs a move.

**(2) Derived copies (pre-registered AMEND-1, 4 configs, 2-year backtest, production costs incl. time-of-day entry
costs; not LR8. History 2024-10, 2025-03..2026-12-03; locked months never loaded).** Each idea widens ST3 for more
reps:

| Config | n | /session | Avg R | w/o best day | Day t | w/o top 2 | Unseen (<03-10) | Later | New symbol-days avg | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| P: parent (re-scored) | 777 | 1.67 | −0.011 | −0.020 | 0.28 | −0.028 | −0.004 (286) | −0.014 | — | — |
| D1 gap > 0.5% | 946 | 2.03 | −0.016 | −0.025 | 0.41 | −0.031 | +0.004 | −0.028 | −0.043 (169) | FAIL |
| D2 down > 2% from open | 1,795 | 3.85 | −0.027 | −0.033 | 0.22 | −0.038 | −0.016 | −0.034 | −0.059 (1,018) | FAIL |
| D3 both | 2,301 | 4.94 | −0.033 | −0.039 | −0.25 | −0.043 | −0.021 | −0.042 | −0.058 (1,524) | FAIL |

Widening adds only losing symbol-days. **Nothing to admit.** The parent is not a losing 100+-trade parent, so C3-WB
does not bar copies, and the WB2 hold does not apply to a new admission. The ideas simply fail. bt_results.json.

**(3) SIMULATED survivor book (hindsight pick, NOT a book choice; guardrail C3-BAR2 — books are never picked by green %):**
survivor = ST3 only, 1 lot per Live lot. Over 61 sessions it was active on 20 and green on 14 (**70% of active days,
23% of all sessions**). Mean +0.371R per active day, median +0.52, worst day −2.13R, best +2.83R, total **+7.42R**. It
averages 0.33 active days a week, so it cannot carry a green week. The walk-forward version is empty (§1).
Post-hoc context only: the 5-setup "met-one-bar" book (survivor + 4 near misses) was green on 44% of sessions (57% in
ARENA), with mean +1.32R, median 0.0, worst −9.48R, total +80.8R (+59.3R w/o best day). It was picked with hindsight
and is not a pick. profile.json.

## 4. Configs and labels
Census 1 (pre-registered) + 2 descriptive windows (walk-forward fit, ARENA). Backtest 4 (P + D1-D3). Post hoc 2 (the
near-miss book; the backtest-vs-Live symbol-day match). All reported. Sources: Live (census, book) and 2-year backtest
(§3(2)), never mixed in one number.

## 5. What this means for green days
None shown. Edge that holds across the whole Live record and in both halves is almost absent: 1 of 81, fewer than
chance. The one survivor is rare, gate-limited and tied to the same afternoon tape as the short book. The only
lead worth carrying is a mechanism note for later studies: **in ST3 (and per PROT-01/19/20/22) the live gates seem to remove
the losers** (−0.203 vs +0.052, post hoc, n 91/31). A gate-aware backtest (spread and ETB on the history) could test
this properly. That is a Kestrel/backlog question, not a change.
