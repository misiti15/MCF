Educational only — not financial advice.

# upshort_1222r2 — up-day shorts, round 2 (BDI, Tue 2026-12-22)

Research only: no config, setup, exit, ledger or account change. The owner said "both!" to round 1's two leads: build a
sector map (Part B), then rework the prior-day-drop short (Part A). Goal unchanged: short setups that stay profitable
on SPY-up days by catching stock-specific weakness, with no rule that needs SPY down (no day-type gates, rule 26).
Pre-registration: PREREG.md, committed and pushed (f90cf70d8c) before any Part A config was scored.

**Short version: nothing passed. 0 of 20 configs; none is even a near-miss.** The sector map works well, but "weaker
than its own sector" picks the day's losers no better than "weaker than SPY" did. The prior-day-drop idea still beats a
random short by about +0.04..+0.05R, but no entry or exit tried turns that into a positive average. No DECISION.

## Part B — sector map (sector_map.csv, sector_map_check.txt)
- Built from prices only: each name gets the ETF (XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC SMH XBI KRE XHB XRT
  IGV) whose daily returns it moves with most, over **2023-10-02..2024-09-30** (Alpaca daily bars). That window ends
  before the first scored month, and the locked block was never read.
- 1,156 names: **1,072 mapped, 84 unmapped** (74 with best correlation < 0.30, 10 without a year of history). Median
  correlation 0.57 (quartiles 0.46 / 0.71).
- Biggest groups: XLI 180, XRT 104, XLB 95, SMH 76, XLF 65, XLE 61, XHB 59, IGV / XLY / XLRE 58, XLV 52, XBI 50,
  XLP 42, XLK 40, KRE 34, XLU 33, XLC 7.
- Sanity check: **40 of 42** well-known names land in a sensible sector. Examples: NVDA / AMD / MU / AVGO → SMH,
  JPM / GS / BAC → XLF, ZION → KRE, XOM / CVX / OXY → XLE, DHI / LEN / HD → XHB, CRM / NOW / ADBE → IGV,
  MRNA → XBI, NEE / DUK → XLU. Two misses: COST → XLK and NFLX → XLK.
- Picking by correlation after removing SPY's effect gives the same ETF for 78% of names. That check is for
  information only; the raw correlation is the assignment.
- The map is reusable for any future "vs its sector" work. It is a research file and is not wired into anything live.

## Engine (round 1's, unchanged; **2-year screen**)
- Bars: lab 5-minute frames. Universe: adv20 ≥ $95M, price ≥ $5, easy-to-borrow common stocks. One trade per name per
  day, entered at the first qualifying bar's close.
- Costs: `prod_r` plus 1.2 bp borrow.
- Periods: FIT = 2024-10 + 2025-03..09; CHECK = 2025-10..2026-12. Locked block 2024-11-01..2025-02-28 never read.
- Sessions: 466 in all (135 SPY-up, 221 flat, 110 down; SPY 09:50 → close).
- Not modelled: caps, latch and slot book. The bench10 1-minute engine is not in this container, so the top-10
  benchmark (Tier A) cannot be scored.
- New pieces:
  - Sector-relative strength: the stock's move since the open minus its sector ETF's move.
  - Opening-range low (09:30–09:50).
  - A "hold to 15:55 with a 1R stop" exit (CLOSE). The frames stop at 15:00, so the 15:00–15:55 bars were fetched
    from Alpaca.
- Engine check (engine_check.txt): the fetched 15:55 close matches the frames' own timed exits in 99.92% of 8.0M
  rows, and the frames' stop-outs are also seen by the CLOSE engine in 99.98%.
- Round 1's H3 re-run inside the new script gives exactly the same result: n 2,134, −0.0385R.
- One engine bug was found and fixed before any result was read. A column-name clash had silently emptied the
  opening-range-break configs. No rule changed.

Random short, same universe, every bar 10:00–15:00 (the hole an up-day short starts in):

| exit | up days | flat | down |
|---|---|---|---|
| t1s1 | −0.263R | −0.078 | +0.130 |
| t05s1 | −0.193R | −0.070 | +0.049 |
| hold to 15:55 | −0.322R | −0.086 | +0.249 |

## Part A — results (every config in results.csv; finalist = best FIT avg R per idea)

| idea → finalist | configs | n | avg R | w/o best day | w/o top 2 days | day t | best-day share | excess vs random (t) | FIT / CHECK | SPY-up n / avg R / w/o best up day / w/o top 2 | up-day excess (t) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 H3 rework → ORB prior ≤ −7% t05s1 | 8 | 962 | −0.029 | −0.060 | −0.068 | −0.66 | n/a (total < 0) | +0.034 (1.13) | **+0.043** / −0.068 | 199 / −0.193 / −0.210 / −0.221 | +0.027 (0.50) | FAIL |
| A2 sector laggard → rs_sec ≤ −1.5 t1s1 | 4 | 9,985 | −0.068 | −0.073 | −0.078 | −3.22 | n/a | +0.004 (0.26) | −0.062 / −0.069 | 3,325 / −0.253 / −0.264 / −0.270 | +0.032 (1.48) | REALLY BAD |
| A2P sector laggard after a news drop → rs_sec ≤ −1.5 t1s1 | 4 | 651 | −0.071 | −0.085 | −0.099 | −1.38 | n/a | +0.011 (0.26) | −0.040 / −0.088 | 237 / −0.336 / −0.353 / −0.364 | −0.021 (−0.38) | REALLY BAD |
| A3 sector-relative news drop → drop ≥ 5 pts worse than sector, t05s1 | 4 | 1,231 | **−0.029** | −0.034 | −0.040 | −1.17 | n/a | **+0.052 (2.52)** | −0.037 / −0.025 | 301 / −0.151 / −0.178 / −0.195 | +0.039 (0.98) | FAIL |
| (reference: round-1 H3 prior ≤ −4% t05s1) | — | 2,134 | −0.039 | −0.047 | −0.057 | −1.63 | n/a | +0.039 (2.42) | −0.051 / −0.031 | 609 / −0.126 / −0.175 / −0.192 | +0.032 (1.25) | REALLY BAD |

All 20 at a glance (avg R overall / SPY-up days / up-day excess):

**A1 H3 rework** — trigger FB = failed VWAP bounce, ORB = opening-range-low break. 1 FAIL, 7 REALLY BAD.

| config | overall | SPY-up days | up-day excess |
|---|---|---|---|
| FB −4% t05s1 | −0.110 | −0.274 | −0.022 |
| FB −4% close | −0.143 | −0.546 | +0.068 |
| FB −7% t05s1 | −0.107 | −0.279 | −0.035 |
| FB −7% close | −0.160 | −0.484 | +0.113 |
| ORB −4% t05s1 | −0.062 | −0.249 | +0.002 |
| ORB −4% close | −0.107 | −0.458 | +0.092 |
| ORB −7% t05s1 | −0.029 | −0.193 | +0.027 |
| ORB −7% close | −0.122 | −0.346 | +0.178 |

**A2 sector laggard** (10:30–11:30, failed VWAP reclaim, not a gap-down name). 4 REALLY BAD.

| config | overall | SPY-up days |
|---|---|---|
| ≤ −1.5 t1s1 | −0.068 | −0.253 |
| ≤ −1.5 t05s1 | −0.084 | −0.194 |
| ≤ −3.0 t1s1 | −0.076 | −0.259 |
| ≤ −3.0 t05s1 | −0.102 | −0.213 |

Up-day excess −0.024..+0.032.

**A2P sector laggard after a news drop.** 4 REALLY BAD.

| config | overall | SPY-up days |
|---|---|---|
| ≤ −1.5 t1s1 | −0.071 | −0.336 |
| ≤ −1.5 t05s1 | −0.097 | −0.285 |
| ≤ −3.0 t1s1 | −0.056 | −0.326 |
| ≤ −3.0 t05s1 | −0.088 | −0.222 |

**A3 sector-relative news drop.** 2 FAIL, 2 REALLY BAD. Excess over random is +0.036..+0.052 in all 4.

| config | overall | SPY-up days |
|---|---|---|
| ≥ 3 pts t05s1 | −0.042 | −0.162 |
| ≥ 3 pts t1s1 | −0.051 | −0.225 |
| ≥ 5 pts t05s1 | −0.029 | −0.151 |
| ≥ 5 pts t1s1 | −0.043 | −0.215 |

Pass-bar items met: no config has avg R > 0 overall, and no config is positive on SPY-up days. That makes 0
PROMISING and 0 NEAR-MISS. On up days every config sits below zero with a day t between −2.4 and −8.5. Remedy effects on live setups:
not applicable (no live setup was changed or tested).

## What it means, in plain words
- **The sector map is good; sector laggards are not.** Shorting a stock that is 1.5–3% weaker than its own sector by
  late morning, after it fails to get back over VWAP, does no better than a random short. That holds on up days too
  (excess about 0). In 5-minute bars, intraday relative weakness, whether measured against SPY (round 1) or against
  the sector (round 2), does not tell you who keeps falling.
- **The news-drop edge is real but small, and it did not grow.** Every prior-day-drop version beats a random short by
  +0.03..+0.05R. Requiring the drop to be at least 5 points worse than the sector's (A3) sharpened it slightly
  (+0.052, t 2.52, the highest excess t of the 38 configs over both rounds). An up-day short still starts about 0.2R in the hole,
  so the average stays negative (−0.03R overall, −0.15R on up days).
- **Holding to the close makes up days worse, not better.** The hold-to-15:55 exits beat random by the most on up days
  (+0.07..+0.18R), because a random held short gets crushed by the afternoon drift. In absolute terms they lose
  −0.35..−0.55R on up days. A quick target (t05s1) is the least-bad exit.
- **The opening-range break looked good in FIT and broke in CHECK.** ORB prior ≤ −7% t05s1 made +0.043R in FIT and
  −0.068R in CHECK: a fit-only result, not an edge.

## Where this leaves the goal
- 38 pre-registered configs have now been tried across two rounds (18 + 20). None is profitable on SPY-up days.
- The one repeatable stock-specific signal is post-news drift. It shows up as a positive EXCESS over a random short,
  not as a positive R. That means it is a relative (market-neutral) edge, not an absolute one.
- Two directions are left. Both need the owner first:
  - (a) Turn the excess into R by pairing the short with a long in the stock's sector ETF. This is a hedge, which is on
    the rule 26 guardrail list ("hedge promotions"), so it is flagged here and not built.
  - (b) Stop searching the screen for up-day-proof intraday triggers and let the live short setups that are positive on
    up days keep collecting reps (round 1 section 1).
- Not tested, and would need data this container lacks: an earnings calendar (a cleaner news proxy than "heavy-volume
  drop") and the 1-minute bench10 engine (Tier A).

## Admission, counts, files
- **No DECISION** and nothing added to decisions.json or the owner inbox, because nothing passed. One parked backlog
  line: `bdi-1222r2-upshort-news-drift-rework-and-sector-laggard` (20 configs).
- Configs this round: **20** (A1 8, A2 4, A2P 4, A3 4). Cumulative over both rounds: **38**. Bonferroni-style t for 20
  configs is about 2.8 (information only). Every finalist is named above, and every config is in results.csv.
- Files: PREREG.md, sector_map.py → sector_map.csv / sector_map_check.txt, fetch_post.py (Alpaca GET, bars kept in
  the scratchpad and deleted), score.py → results.csv / results.json / engine_check.txt.
