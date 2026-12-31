Educational only — not financial advice

# KQ-05 Dealer gamma and afternoon momentum — NOTES (run 2026-12-30-KQ, lane Q)

**Verdict: FAIL** (Block A FAIL, Block B FAIL, Block C FAIL by the bars fixed in PREREG.md before any score; not an
infrastructure failure).

**In plain words (5 lines).**
1. A dealer-gamma estimate built from real, public SPY option open interest (OI) does **not** tell afternoon
   momentum from reversal: on the 247 holdout sessions of 2026 the main test has t −0.83 (needed 2.39) and the
   second one t −0.39 with the opposite sign to the development block.
2. Every trade form lost after LR8 costs (2-year backtest): the designated ones −0.168R (114 trades, day t −2.33)
   and −0.082R (64 trades, day t −1.64).
3. The one thing with a pulse is day SIZE, not direction: call-heavy mornings had a somewhat smaller rest-of-day
   range in both blocks (forecast lift +2.42%, t 1.89 on the holdout). It missed the bar, about half of it is
   yesterday's move, and 40% of it is one session.
4. The number we tested was public before the open, but on the one evening we checked, the data feed had not shown
   it yet. So even a pass would not have been usable as built.
5. 60 configurations tried (31 registered + 29 post hoc). Nothing is proposed for trading. This closes the "real OI
   instead of a price proxy" question for this data source.

All numbers below come from INTEGRATION.md (the single agreed source). **This study uses SPY 1-minute bars and SPY
option OI only. There are no Live trades in it**, so no MCF rule or config change (ARENA 2026-12-02, sizing, stops,
filters) touches any number here. Source labels: trade rows = "2-year backtest" (this run's 1-minute bar script,
LR8 costs in); everything else = "measurement".

## 1. The question

Does an estimate of SPY dealer gamma, known at 09:50 ET and built from public option OI, tell afternoon momentum
from reversal? MCF had already tested the idea with a PRICE proxy and it failed (research/outsider_1222
r03_rod_momentum_gated, 2-year backtest, check block: 1,352 trades, −8.1 bp per trade, day t −4.82; first half
hour -> last half hour, −6.8 bp, day t −4.1). The new part here is the OI-based estimate itself.

## 2. The outside method and its source

- **Baltussen, Da, Lammers, Martens, "Hedging demand and market intraday momentum"**, Journal of Financial
  Economics 142(1), 2021 (PDF on www3.nd.edu; **not opened**, host blocked; known from search summaries only).
  Claim: the return from the prior close to 15:30 predicts the last half hour, and only when option dealers are
  net short gamma (they must trade with the move). Dealers long gamma trade against the move: smaller range, price
  pulled toward heavy strikes.
- Supporting and opposing sources (13 recorded in SOURCES.md; 1 page opened: Quantpedia's summary of Adams et al.,
  "Do S&P500 Options Increase Market Volatility? Evidence from 0DTEs"; 12 from search summaries): Gao, Han, Li,
  Zhou "Market intraday momentum"; SqueezeMetrics GEX white paper (the calls +, puts − convention); Cboe 0DTE
  notes (dealers near flat on expiry days). The exact published coefficients were not verified.

## 3. What we built

- **Data (BUILD.md):** 630 sessions, 2024-03-01..2024-10-31 and 2025-03-03..2026-12-29. Locked block
  2024-11-01..2025-02-28 never fetched or read. 202,822 SPY contracts expiring on their own session (72% with OI),
  245,250 one-minute SIP bars. 692 GET requests, outside market hours.
- **Only same-day-expiry contracts** are used: their last OI is the position count at the prior close, which is
  the only look-ahead-clean OI in this source.
- **Signal (PREREG.md section 4):** NGR = (call gamma − put gamma) / (call gamma + put gamma) at the 09:50 price,
  Black-Scholes gamma with trailing 20-session realised volatility (no VIX, no implied volatility), range −1..+1.
  Two alternates and one unsigned size measure were also registered.
- **Blocks:** DEV = 352 valid sessions (2024-03..2024-10 and 2025-04..2025-12). HOLDOUT = 247 valid sessions
  (2026-01-02..2026-12-29). 31 sessions excluded by rules written beforehand (restart after the locked block, 6
  half days, 5 with missing or stale OI).
- **Caution found while building:** NGR moves with the morning (rank correlation +0.73 with the prior close ->
  09:50 move). Every primary test therefore controls for the morning move; without that it would be the failed
  price proxy under a new name.
- **Three blocks, 31 registered configurations:** A = Baltussen replication (day's move x gamma -> last half
  hour); B = MCF-anchored afternoon (does 09:50-12:00 continue into 12:00-15:55); C = range forecast and pinning.
  Pass bar: Bonferroni over 3 primaries (|t| >= 2.39 on the HOLDOUT) plus a profitable designated trade for A and B.
- **Trades:** decision at 15:30 (A) or 12:00 (B), nothing before 09:50, one trade a session, 1R = the one-sigma
  move over the hold, stop live from entry, LR8 costs via `mcf.costs` (2.3-2.9 bp per trade on average; 11% of 1R
  in Block A, 3.6% in Block B).

## 4. What we found

### Failures first: the three primary tests (measurement)

"w/o best day" and "w/o top 2 days" = the estimate after dropping the one or two sessions that carry it most.
Day-clustered t = the registered t (one row per session, Newey-West lag 5).

| test | block | n | estimate | day-clustered t | honest companion | w/o best day | best-day share | w/o top 2 days | bar met |
|---|---|---|---|---|---|---|---|---|---|
| A1 day's move x gamma -> last half hour | DEV | 352 | −0.0504 | −3.08 | leverage-robust t −1.86; without April 2025: −0.0117, t −0.53 | −0.0326 | 35% | +0.0074 | (not the bar) |
| A1 | HOLDOUT | 247 | −0.0117 | −0.83 | leverage-robust t −0.60 | +0.0009 | 107% | +0.0084 | no |
| B1 continue-or-reverse rate on gamma | DEV | 352 | +0.0090 | +0.23 | leverage-robust t +0.20 | −0.0018 | 120% | −0.0110 | (not the bar) |
| B1 | HOLDOUT | 247 | −0.0174 (−1.7 points per sd) | −0.39 | leverage-robust t −0.34; sign opposite to DEV | −0.0052 | 70% | +0.0076 | no |
| C1 range-forecast lift from gamma | DEV | 232 | +2.72% | 2.41 | dividend-corrected +2.30%, t 2.20; without April 2025 +1.54%, t 1.80 | +2.30% | 15% | +1.89% | (not the bar) |
| C1 | HOLDOUT | 247 | +2.42% | 1.89 | t 1.45-2.16 over error lags 0-20; 1.50 without 2026-11-20 | +1.45% | 40% | +1.01% | no |

- **A (last half hour):** the DEV result looked strong (t −3.08) and was one week: without April 2025 it is
  −0.0117 with t −0.53, and without its top 2 sessions the sign flips. The holdout gave the same −0.0117, t −0.83.
- **B (afternoon continue or reverse):** nothing on either block, signs disagree.
- **C (day size):** positive lift on both blocks with the same coefficient sign (call-heavy -> smaller range:
  −0.107 DEV, −0.144 HOLDOUT per 1 sd), but below both the PASS line (2.39) and the PROMISING line (1.96). With
  the prior day's return added to the baseline (post hoc) the holdout lift falls from +2.14% (t 1.87) to +0.99%
  (t 1.21). Without the top 5 days the lift is −0.18%; 2026 first half +5.75%, second half −0.50%.

### Trades (2-year backtest, this run's 1-minute bar script, LR8 costs in, R after costs)

Best-day share is n/a everywhere: every total is negative.

| id | rule | block | n | avg R | w/o best day | day-clustered t | w/o top 2 days |
|---|---|---|---|---|---|---|---|
| A9 | momentum 15:30 -> 15:59, all days (reference) | DEV / HOLDOUT | 352 / 247 | −0.186 / −0.183 | −0.195 / −0.202 | −4.24 / −4.14 | −0.203 / −0.210 |
| A10 | momentum, low gamma (designated for A) | DEV / HOLDOUT | 118 / 114 | −0.268 / −0.168 | −0.284 / −0.209 | −3.44 / −2.33 | −0.301 / −0.225 |
| A11 | momentum, high gamma | DEV / HOLDOUT | 117 / 64 | −0.111 / −0.273 | −0.137 / −0.291 | −1.32 / −4.27 | −0.160 / −0.308 |
| A12 | fade, high gamma | DEV / HOLDOUT | 117 / 64 | −0.098 / −0.017 | −0.136 / −0.036 | −1.18 / −0.25 | −0.157 / −0.054 |
| B7 | momentum 12:00 -> 15:55, all days (reference) | DEV / HOLDOUT | 352 / 247 | −0.026 / −0.067 | −0.035 / −0.076 | −0.73 / −1.65 | −0.043 / −0.084 |
| B8 | momentum, low gamma | DEV / HOLDOUT | 118 / 114 | −0.011 / −0.061 | −0.024 / −0.081 | −0.18 / −0.86 | −0.037 / −0.098 |
| B9 | momentum, high gamma (designated for B) | DEV / HOLDOUT | 117 / 64 | −0.006 / −0.082 | −0.032 / −0.097 | −0.08 / −1.64 | −0.055 / −0.112 |
| B10 | fade, high gamma | DEV / HOLDOUT | 117 / 64 | −0.056 / −0.022 | −0.091 / −0.039 | −0.82 / −0.44 | −0.103 / −0.049 |
| #32 | post hoc: fade 15:30 -> 15:59, all days | DEV / HOLDOUT | 352 / 247 | −0.044 / −0.063 | −0.058 / −0.074 | −0.86 / −1.39 | −0.072 / −0.083 |

All 18 rows are negative after costs, with and without the best day. No gamma regime beats the same trade on the
other days (regime-vs-rest p 0.15 to 0.996 on the holdout).

### Secondaries and multiple testing (measurement)

- Bonferroni over the 3 primaries: **0 of 3**. None reaches the PROMISING line either.
- Benjamini-Hochberg (q 0.10) over the 18 gamma secondaries: **0 survivors**, under either p-value convention.
- The closest secondary, B3 (holdout n 247, coefficient −0.2197, registered t −2.19), is 92% one session
  (w/o best day −0.0166, w/o top 2 days +0.0363) and its leverage-robust t is −0.98.
- Pinning: the close was nearer the heaviest-OI strike than its mirror level on 50.4% of 228 holdout sessions
  (51.7% DEV; z +0.13). No pin. On high-gamma days vs low (C7): +13.3 points on the holdout (z +1.70), −2.9 on DEV.
- The full table of all 31 rows is in INTEGRATION.md section 2.

### The one repeatable fact (no gamma in it; measurement, before costs)

SPY's last half hour leaned against the day's move in both blocks:

| block | price used | n | avg bp | w/o best day | best-day share | day-clustered t | w/o top 2 days |
|---|---|---|---|---|---|---|---|
| DEV | 15:59 bar (registered) | 352 | −3.26 | −3.55 | n/a | −2.57 | −3.73 |
| HOLDOUT | 15:59 bar (registered) | 247 | −2.69 | −3.01 | n/a | −2.30 | −3.25 |
| DEV | official close (post hoc) | 352 | −2.60 | −3.03 | n/a | −1.95 | −3.33 |
| HOLDOUT | official close (post hoc) | 247 | −2.46 | −2.79 | n/a | −2.08 | −3.02 |

2.5 to 3.3 bp against the day's move, day t −1.95 to −2.57. It is the opposite of the paper's momentum, it matches
the earlier price-proxy failure, and it is smaller than the LR8 cost: fading it loses −0.044R / −0.063R (row #32).
Not a trade.

## 5. What the skeptics changed

17 findings (9 + 8): 15 accepted, 2 accepted in part, 0 rejected. **None changes a verdict**; 11 change a number
or a sentence. The ones that matter:

1. **The Newey-West t was too kind** on the interaction regressions (one session holds up to 52% of the weight):
   A1 DEV t −3.08 -> −1.86 leverage-robust; B3 HOLDOUT −2.19 -> −0.98.
2. **C1 "missed by 0.07" was soft:** its t runs 1.45-2.16 depending on the error lag, 1.50 without one session;
   block-bootstrap chance that the true lift is <= 0: 19%.
3. **About half of the day-size lift is the prior day's move** (+2.14% -> +0.99%).
4. **Ex-dividend days** (9 sessions) sat in the raw prior close: C1 DEV +2.72% (t 2.41) -> +2.30% (t 2.20).
5. **The 15:59 bar is not the close:** the closing auction was 96 bp away on 2025-04-09. To the official close
   A1 DEV is −0.0773 (t −3.35), HOLDOUT −0.0162 (t −1.03). Still a fail.
6. **Feed timing:** at 23:14 ET on 2026-12-30 the contracts expiring that day still carried the OI stamped 12-28
   (two days old), not the 12-29 count the study used. One observation; restated as "published before the open,
   not shown to be available by 09:50 from this endpoint".
7. **Clean checks:** the OI count does not contain the session's own trading (slope on the session's move +0.003,
   t 0.17); 0 rows or look-backs in the locked block; costs re-derived by hand; the pre-registration was committed
   and pushed (commit 8203fb8b) before any score.
8. **Process deviation, stated:** the holdout was scored once per script by four scripts (three analysts and the
   replication), not "one script run". Hashes, cuts and rules did not change between them.

Replication: all 3 primaries equal to the printed digit on both blocks; 16 of 16 trade rows equal in a second
trade loop; 4 small differences explained, no bug; every script re-run gave identical results.

## 6. Configurations tried

**60 in total** = 31 registered (3 primary, 18 secondary, 10 reference) + 29 post hoc (1 analyst A, 5 skeptic 1,
23 skeptic 2). Plus 21 alternative-statistic looks at registered rows (other lags, robust t's, bootstraps), and,
before the freeze with no outcome available, 5 signal definitions built (4 tested). Nothing is claimed from any
post-hoc cut.

## 7. Limitations

1. **Start-of-day OI only.** Same-day positions opened after 09:30 are most of the volume and are invisible.
2. **The dealer sign is assumed** (calls +, puts −). Public OI does not say who holds what.
3. **One slice of one product:** SPY, same-day expiry only. No SPX, no futures options, no later expiries.
4. **No implied volatility, no VIX:** gamma uses trailing realised volatility, which lags on shock days.
5. **Power:** an effect of the published size would be found here about 1 time in 3. The null means "this slice
   of public OI carries no usable direction signal on 247 sessions", not "the paper is wrong". The trades were
   better powered (standard error 0.06-0.09R) and still lost.
6. **The paper itself was not opened** (hosts blocked); its numbers are search summaries.
7. **Feed timing rests on one evening's probe.**
8. LR8 on bar prints leaves out the quoted spread (about 0.15-0.2 bp on SPY).
9. 2026 is now spent as a holdout for this signal.

## 8. Verdict

**Verdict: FAIL**

| block | found on the HOLDOUT | verdict |
|---|---|---|
| A — last half hour | A1 t −0.83; A10 −0.168R, w/o best day −0.209R; 0 secondary survivors | FAIL |
| B — afternoon continue or reverse | B1 t −0.39, opposite sign; B9 −0.082R, w/o best day −0.097R; 0 survivors | FAIL |
| C — range and pinning | Clark-West t 1.89 (needs 2.39 pass, 1.96 promising); 0 survivors | FAIL |

## 9. What is salvageable / next step

1. **A question closed cheaply.** Real OI does no better than the price proxy for direction. Nobody needs to buy
   or build a gamma feed for the afternoon-direction question on this evidence.
2. **Day size is the lead worth keeping, as a forecast input only.** Call-heavy mornings -> smaller rest-of-day
   range, same sign on both blocks and in all 28 of skeptic 2's re-fits. To become a result it needs: a new
   pre-registration with the prior day's return and range in the baseline, sessions after 2026-12-29, and proof
   that the OI count is in hand before 09:50 (registry rows KQ-25 and KQ-27). This is a range forecast, not a
   switch.
3. **Yesterday's move as a day-size input** turned up by accident (it took half of C1's lift). It is cheap to test
   on its own against the KQ-01 range forecasts (registry row KQ-24).
4. **A reusable data set:** `data/oi.csv.gz` (202,822 contract rows, look-ahead-clean) and `data/signal.csv` stay
   in the folder for any later study.
5. **Method lessons, now in KNOWLEDGE.md:** read the leverage-robust t and the leave-two-out column before a
   Newey-West t when a crash week is in the sample; use a dividend-adjusted prior close for returns; the 15:59 bar
   is not the official close; a near-miss is reported with its range across error lags.
6. **The last-half-hour lean (2.5-3.3 bp against the day's move)** is real in both blocks and too small to trade
   in SPY. Worth knowing when reading any late-day result.

## 10. Files

- `NOTES.md` (this note), `PROPOSALS.md`
- `PREREG.md` + `PREREG.sha256`, `SOURCES.md`, `BUILD.md`
- `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `REPLICATION.md`, `SKEPTIC_1.md`, `SKEPTIC_2.md`, `INTEGRATION.md`
- `code/` — fetch, build, signal, three analysts, replication, two skeptics
- `data/` — `oi.csv.gz`, `spy_1min.csv.gz`, `facts.csv`, `signal.csv`, cut and build statistics (5.1 MB in all;
  raw API dumps deleted)
- `results/` — DEV and HOLDOUT results per block, replication and skeptic JSON
