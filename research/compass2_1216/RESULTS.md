# COMPASS2-1216 (Compass 2.0): results

**Educational only — not financial advice.** Research only. Nothing was switched on: no config, setup, exit, assignment
or trading change, and no orders (Alpaca market-data GETs only). Pre-registration: `PREREG.md` (commit 1ea6c8f0d6, pushed
before any variant score; sha256 in `PREREG.sha256`). **Configurations: 16 counted for this study** (3 variants + the W60
baseline + 9 diagnosis cuts + 4 W60 summary measures). Prior lineage: COMPASS-LEARN 205, REGSW 99.

## In plain words
- **No Compass variant beats today's W60 out of sample under the pre-registered rule.** All three did *worse* than W60 on
  the earlier 60% of history, so none was chosen. Reported anyway: on the later 40% they are a little better, but none
  clears the bar (best V3 t 1.95; V1 t 1.45).
- **The W60 is good at "where the day stands" but its direction for the rest of the day is a coin flip.** Its first reading
  (usually at 10:00) had the right sign for SPY from that moment to the close on 52.6% of 485 days, and only 43% of the
  51 live-era days. Always-long would have scored 52.1%.
- **It fails on dip-then-rally and pop-then-fade days.** These are a quarter of all days (124 of 495). On them the first
  reading is right only 38% of the time and the confirmed 10:00 reading 24%. 12-16 was one of these days.
- **It flips very late.** It flipped on only 39% of real intraday turns, a median 149 minutes after the turn, with about
  8% of the move left. On 12-16 it flipped at 13:47.
- **One idea works where it was aimed:** anchoring the Compass to the 09:50 price (V1). On early-reversal days its first
  reading was right 67% / 65% / 72% of the time (earlier history / later history / live era), against W60's
  42% / 34% / 39%. It did that in both halves. **But on the other days it cost more than it gained in the earlier half**,
  so as a whole-day reading it is not better yet. On 12-16, V1 would have turned the gate's −81R cost into a +34R saving.
- **The two big-sample arena longs earn on DOWN readings (they buy dips).** A "longs on only when the Compass is UP"
  switch would have removed most of their R: GEN-261023-07 −102R, GEN-261020-09 −62R. Both records are also carried by one
  day (best-day share 107% and 100%).
- **Across the whole live book, long-market entries lost more than short-market entries under every reading**
  (UP −0.185 vs −0.129 R per trade; DOWN −0.169 vs −0.093; no side −0.201 vs −0.172). The long-side drag is not a Compass
  problem; a better Compass would not by itself fix it.
- **Fair next step:** a frozen, journal-only forward shadow of V1-ANCHOR950 beside the frozen gate, computed nightly from
  stored bars (no trading). It gets a testing-arena field test only after a passing forward score and the owner's yes.

## 1. Diagnosis (W60 only)
Engine: **2-year history bars** (Alpaca SIP GET, raw), with the live W60 recomputed. Parity (`parity.csv`): **600 / 600
recorded live marks match** (24 sessions 11-06..12-16); 299 / 300 marks match `compass_live.compute()` on 12 seeded
random days. The recomputed W60 gate reproduces the frozen gate's blocked flags on **100%** of the forward rows.
Truth = sign of SPY's return from the decision mark T (last 1-min close before T) to the 15:59 close. CHOOSE =
2024-09-03..2026-03-05 (297 sessions), SCORE = 2026-03-06..2026-12-16 (198), LIVE era = 2026-10-06..12-16 (51, part of
SCORE). Locked block 2024-11-01..2025-02-28 never fetched.

| W60 measure (2-year history bars) | CHOOSE | SCORE | LIVE era | all |
|---|---|---|---|---|
| first confirmed reading right (rest of day) | 54.9% | 49.0% | 43.1% | 52.6% (485 days) |
| 10:00 confirmed reading right | 57.9% | 49.5% | 46.2% | 54.7% (274 days) |
| always-long from 10:00 right | 54.2% | 49.0% | 41.2% | 52.1% |
| confirmed marks right (10:00..15:30) / coverage | 49.2% / 64% | 49.2% / 60% | 45.5% / 66% | 49.2% / 62% |
| signed SPY bp captured per mark (always-long) | +1.16 (+2.03) | +1.47 (−4.46) | +3.84 (−11.08) | +1.28 (−0.57) |
| early-reversal days / first reading right | 66 / 42.2% | 58 / 33.9% | 18 / 38.9% | 124 / 38.3% |
| ... 10:00 confirmed reading right | 34.4% | 8.7% | 0% | 23.6% |
| real turns / flipped / median lag / move left at flip | 81 / 28 / 162 min / 9% | 50 / 23 / 147 min / 2% | 15 / 8 / 163 min / 12% | 131 / 51 / 149 min / 8% |
| flips per day | 0.35 | 0.27 | 0.37 | 0.32 |

What the misses share (first-reading hit rate, all days, `diag.json` "misses"):
- **Days with a big prior-day move:** 48.4% in the top third vs 56.2% in the bottom third.
- **High-volatility regimes (20-day realised vol):** 50.6% in the top two thirds vs 57.6% in the bottom third.
- **Mid-sized gaps:** 46.0% vs 57.8% (small) and 53.4% (large). This is not monotone.
- **Late confirmations:** 11:15-12:00 confirms were right only 40.9%.
- **Gap direction:** a confirm against the gap was right 50.4%, with the gap 55.1%.
- **09:30-09:50 range:** a wide range 50.0% vs 53.7%.
- **Breadth vs SPY divergence at the confirm:** only 3 days, because the 4-vote bar excludes it.

None of these cuts is strong enough to be a filter. The one structural miss is the early reversal: the from-open votes
carry the 09:30-09:50 swing.

## 2. Variant scores (R-free; 2-year history bars)
Δ = variant − W60, signed SPY bp captured per mark (10:00..15:30), per day; day-clustered t.

| variant | CHOOSE Δ bp (t) | SCORE Δ bp (t) | LIVE Δ bp (t) | SCORE mark hit (W60 49.2%) | SCORE coverage | SCORE early-rev first hit (W60 33.9%) | SCORE turn lag (W60 147) | flips/day SCORE (W60 0.27) | SCORE Δ best-day share / w/o top 2 |
|---|---|---|---|---|---|---|---|---|---|
| V1-ANCHOR950 | **−1.13 (−1.29)** | +1.03 (1.45) | +3.70 (2.06) | 49.8% | 54% | **64.9%** | 116 min | 0.31 | 34% / +0.51 |
| V2-ERFLIP | −0.19 (−1.14) | +0.03 (0.30) | +0.21 (1.04) | 49.1% | 61% | 33.9% | 102 min | **0.50** | 125% / −0.04 |
| V3-BREADTHLED | −0.54 (−1.65) | +0.62 (1.95) | +1.42 (1.84) | 49.5% | 64% | 38.6% | 115 min | 0.36 | 21% / +0.38 |

- **Choice (CHOOSE): none eligible.** All Δ < 0 → "no variant chosen"; the out-of-sample pass is not met by any variant.
  This is a failure of the pre-registered test, reported as such.
- The sign change between halves is the honest warning. V1's whole-day gain shows up only in the later, falling-and-choppy
  stretch (SCORE / LIVE). In 2025 it lost. Its early-reversal gain is the stable part (CHOOSE 67.2% vs 42.2%, SCORE 64.9% vs
  33.9%, LIVE 72.2% vs 38.9% first-reading hit). On other days it reads later (median first reading 10:15 vs 10:00) and
  gives up coverage.
- V2 (fast flip on a 09:30-09:50 range break) halves the turn lag but nearly doubles the whipsaw (0.50 flips/day) and adds
  nothing net. V3 (breadth-led confirm) is the steadiest small improvement in SCORE but is negative in CHOOSE.
- "Heading" stays near a coin flip for every reading (mark hit 48-50%), as COMPASS-LEARN found (51-52%, 205 configs).

## 3. Gate effect on the live forward record (SEEN data, not a pass)
Engine: **Live** (forward.csv, every account, 2026-11-20..12-16, 17 sessions, half day 11-27 out, 15,595 closed trades).
The logic is RULE.md section 3, with each reading as the gate. Blocked R < 0 means the gate saved R.

| reading | blocked trades | blocked R | gated / ungated R (all) | Testing H (Primary key) gated / ungated | sessions saved / cost | last 6 sessions saved R (12-09..12-16) | 12-16 saved R | best-day share of saved | per-session saved w/o top 2 | setups better / worse | families better / worse (R) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| W60 (frozen gate) | 5,455 | −830.2 | −1,196.3 / −2,026.5 | −12.9 / −56.0 | 11 / 6 | −167.5 (cost on 4) | −81.1 | 48% (11-20) | +16.1 | 160 / 98 | 30 / 15 (+881 / −51) |
| V1-ANCHOR950 | 4,876 | −1,568.5 | −458.0 / −2,026.5 | −33.8 / −56.0 | 11 / 5 | **+41.0 (cost on 2)** | **+33.7** | **71% (11-25)** | +3.4 | 151 / 92 | 26 / 19 (+1,631 / −63) |
| V2-ERFLIP | 5,825 | −1,340.5 | −686.0 / −2,026.5 | −19.5 / −56.0 | 11 / 6 | −151.8 | −57.6 | 56% (11-25) | +12.7 | 161 / 96 | 33 / 13 (+1,381 / −41) |
| V3-BREADTHLED | 6,472 | −1,502.5 | −524.0 / −2,026.5 | −11.4 / −56.0 | 12 / 5 | −118.8 | −81.1 | 58% (11-25) | +14.8 | 171 / 104 | 31 / 15 (+1,553 / −50) |

Session t of the saved R: W60 1.69, V1 1.33, V2 1.57, V3 1.56. Every variant's extra saving comes mostly from one
session (11-25). For Testing H (Primary key), V1 would have been worse than W60 (−33.8 vs −12.9R). The arena's ungated
total is −2,026.5R; gating mostly means trading less of a losing list, the REGSW random-switch warning
(research/regime_switch/NOTES.md). Files: `gate_effect.csv` (per session), `gate_setups.csv` (per setup).

## 4. Per-setup direction tags (research only, no switch)
Engine: **Live**, non-Graveyard accounts, 10-06..12-16, LR8 basis. The side is the W60 gate side at entry (decision-time
only). 136 setups traded in the last 10 sessions with >= 15 active days (`tags.csv`).

What the tags mean (pre-registered names):
- **long-market:** earns more on UP-read entries.
- **short-market:** earns more on DOWN-read entries.

The tag is about which reading the setup earns on, not the setup's own side. Dip-buying longs come out "short-market".

| tag | all | usable for a live switch (both halves >= 15 active days and >= 60 trades, STOP2(2)) |
|---|---|---|
| long-market (UP avg − DOWN avg >= +0.05R) | 38 | 2 (L3-gap-slope-fromopen-FD, L3-gap-slope-rsi5hi-FD) |
| short-market (<= −0.05R) | 26 | 3 (RW3-...-short-FD, RW5-heat30-...-FD, RW1-gapdn-bounce-flowsell-short-FD) |
| neutral | 11 | 1 (RW7-gapdn-bounce-early-short-FD) |
| too few (< 5 trades on a side) | 61 | 0 |
| **total** | **136** | **6. The other 130 are NOT usable for a live switch (short sample)** |

The usable six, in detail:
- **L3-gap-slope-fromopen-FD:** UP +0.156 vs DOWN −0.174 R per trade. It earns on UP reads although 96% of its lots are
  short-market (fading gap-ups). This matches REGSW's "shorts off when UP" costing L3 −35R.
- **RW3:** DOWN +0.189 vs UP −0.063.
- **RW5:** DOWN +0.151 vs UP −0.018.
- **RW1:** both sides negative.
- **L3-rsi5hi:** both sides negative.
- **RW7:** neutral.

The W60 gate per day on these six was close to even, 9-12 better vs 8-13 worse days each. The ≤ 10:30 / 10:30-12 / 12-14 /
≥ 14:00 R split is in `tags.csv`. The detailed time-of-day question belongs to tonight's "Time-of-day + let-it-ride
study"; this study does not duplicate it.

**Named on/off cases** (coordinator / consultant 12-16; Compass read at decision time only):

| setup | record (Live) | best-day share / avg w/o top 2 days (per day) | R on UP-read / DOWN-read entries | "off when the read opposes its exposure" (W60): effect on its R, days better / worse | V1-ANCHOR950: effect on its R, better / worse |
|---|---|---|---|---|---|
| GEN-261023-07 (Testing G) | 261 tr / 16 days / +84.9R | 107% (11-25) / −2.66R | −20.1 (105 tr) / **+106.4 (155 tr, 6 days)** | −102.0R, 3 / 3 | +26.4R, 4 / 0 (best-day share 76%) |
| GEN-261020-09 (Testing D) | 354 tr / 19 days / +72.7R | 100% (11-13) / −1.49R | +21.7 (37 tr) / **+63.2 (292 tr)** | −61.7R, 9 / 8 | −34.1R, 9 / 6 |

Both are long-market bets that make their R while the Compass reads DOWN (buying the dip in a falling tape). An UP-only
switch would have cut most of their R. Both records are one-day records. Neither is a switch candidate on this evidence.

**Book balance** (Live, all non-Graveyard entries 10-06..12-16, W60 side at entry):

| W60 side at entry | long-market lots, R (avg) | short-market lots, R (avg) |
|---|---|---|
| UP | 4,119, −762.3 (−0.185) | 4,945, −637.6 (−0.129) |
| DOWN | 5,357, −905.1 (−0.169) | 7,734, −720.9 (−0.093) |
| none yet | 4,105, −823.6 (−0.201) | 3,168, −546.1 (−0.172) |

The book leans short under every reading, and its longs lose more than its shorts even under UP readings. This fits the
consultant's finding that the candidates' long side is the drag (since 12-02: shorts +83.7R / 260, longs −23.2R / 187).
It also fits the nightly finding: the top-10 candidates' daily R correlates −0.71 with SPY after 09:50
(backlog nightly-1216-candidate-book-short-tilt). That is a **selection** problem (the rank fills with shorts in a falling
month), not a reading problem. A direction-balanced pick (that backlog item) is the more direct lever than a Compass switch.

**2-year backtest leg: not done.** No per-trade 2-year backtest lists are stored on disk; wb_top30_1204 keeps only
summaries. Tags rest on the Live record only.

## 5. Recommendation
1. **No variant replaces W60.** Out of sample, under the pre-registered rule: 0 of 3 chosen, 0 passes.
2. **Fair next step (backlog `compass2-1216-anchor950-forward-shadow`, status idea):** log V1-ANCHOR950 as a frozen,
   journal-only forward shadow beside the frozen gate. Same recompute, stored bars, nightly after 16:40 ET, no trading
   input. Pass bar, fixed now, scored once at 20 forward sessions:
   - Δ bp vs W60 > 0 with day t >= 1.5;
   - gate saved R above W60's on >= 60% of sessions, with best-day share < 50%;
   - Testing H (Primary key) gated R >= W60's.

   Only then a testing-arena field test, and only with the owner's yes. Rule 26 lists day-type switches as an ask-first
   item.
3. **Switch candidates later:** only the 6 "usable" setups above have the sample for it. Of those, L3-fromopen (UP-read
   lean) and RW3 / RW5 (DOWN-read lean) are the candidates. Bar before any live switch:
   - >= 15 active days AND >= 60 trades in EACH half;
   - the gain holds in a frozen forward shadow, with per-setup better / worse days, best-day share < 50%, day t <= −1.5
     on blocked R, and avg w/o top 2 days in favour;
   - the owner's yes.

   GEN-261023-07 and GEN-261020-09 are not candidates.
4. **Where the "good days" problem really sits:** the long side of the book and the short-heavy candidate pick, not the
   Compass. The balanced-pick measurement (nightly-1216-candidate-book-short-tilt) should run first.

## Rule-change context inside the windows (research/ledger.jsonl)
- **Live record 10-06..12-16:**
  - 11-12: LR8 (pre-11-12 rows re-costed here).
  - 11-17: TSZ1 half-size Testing lots and Workbench copies.
  - 11-19: NS5 Primary → On Deck, C3 epochs.
  - 11-20: testing admissions, FOOTRACE-EXIT, GY foot race, stop rounding.
  - 11-23: BRAKE-BURST, watchdog act, ST7 out of Primary.
  - 11-27: GYH v1-v3, ROT-B3.
  - 11-30: ETF stop50.
  - **12-02: ARENA (U2 rules everywhere: 1R = 0.125% of equity, −2R per-setup stop, −20R halt, SHOCK-V; Primary becomes
    Testing H, On Deck becomes Testing G; TOP30 priority).**
  - No ledger entry is dated after 12-02.

  So setup R before and after 12-02 is not like-for-like in size or stops.
- **Market metrics:** no rule change applies (market data only).

## Files
- Code: `c2_fetch.py`, `c2_panel.py`, `c2_lib.py` (W60 + variants), `c2_parity.py`, `c2_diag.py`, `c2_trades.py`,
  `c2_score.py`.
- Diagnosis: `parity.csv`, `diag.json`, `diag_days.csv`, `diag_turns.csv`, `diag_by_mark.csv`.
- Scores: `results.json`, `score_days.csv`, `gate_effect.csv`, `gate_setups.csv`, `tags.csv`.
- Bars, panel and trade parquet were kept in scratch and deleted; they are rebuilt with
  `c2_fetch.py <dir> 2026-12-16 && c2_panel.py <dir>`.

Educational only — not financial advice.
