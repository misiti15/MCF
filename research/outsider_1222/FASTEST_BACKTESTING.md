# FASTEST_BACKTESTING — how to test an intraday setup quickly and honestly

Educational only — not financial advice.

Survey by a research swarm (54 sources, listed in SOURCES.md, section "Fast-backtesting tools, methods and data vendors")
plus our own benchmarks on identical data. Speed figures quoted from sources are the sources' claims; the benchmark
table is ours.

## 1. Our benchmark: one setup, same data, five engines

**Setup:** 30-minute opening-range breakout on SPY, QQQ and IWM, 1-minute bars, Jan 2021 – Dec 2026
(1,649,700 bars after the v2 calendar fixes). First 1-min close beyond the 09:30–10:00 range between 10:00 and 13:59 →
enter at the next bar's open; stop at the range midpoint (an intrabar touch fills at the stop, a gap through fills at the
open); time exit at the 15:55 bar close. Gross returns compared trade by trade against the numba engine.
Machine: 4-vCPU cloud container, 15 GB RAM, single process. Script: `code/bench.py` → `results/bench.csv`.

| Engine | Kind | Wall clock | Bars / second | Trades | Identical to reference | Mean gross / trade |
|---|---|---|---|---|---|---|
| **NumPy signals + Numba simulator** (this study's engine) | hybrid: vectorized signals, compiled per-trade loop | **0.12 s** | ~14 M | 4,118 | reference | 2.98 bp |
| Polars signals + Numba simulator | columnar signals, compiled loop | 0.38 s | ~4.3 M | 4,118 | 4,118 / 4,118 (0 bp diff) | 2.98 bp |
| Plain Python bar loop (event-style, no framework) | event-driven | 1.16 s | ~1.4 M | 4,118 | 4,118 / 4,118 (≤ 0.0006 bp, float32 rounding) | 2.98 bp |
| vectorbt 1.2.2 `Portfolio.from_signals` | vectorized (numba inside) | 5.9 s | ~0.28 M | 4,118 | **1,626 / 4,118** | 3.45 bp |
| backtrader 1.9.78 | event-driven framework | 262.9 s | ~6.3 k | 4,118 | 4,115 / 4,118 | 3.07 bp |

What this shows:
- **A compiled per-trade loop over a dense (symbol × day × minute) array is 10–50× faster than general frameworks and
  gives exactly the same trades** as a hand-written event loop. The whole 84-setup study (159 symbols × 1,410 sessions ×
  390 minutes = 87 M bars per field) runs signal + simulation + stats in a median **0.06 s per config** (max 5 s), after a
  one-off 7.5 s panel load.
- **vectorbt is fast but not identical out of the box:** same entries and exits, but its stop logic does not check the
  stop on the entry bar and handles gap-through fills differently, so 60% of trades differ (mean +0.5 bp more
  optimistic here). Fixable with `from_order_func` / custom callbacks (or vectorbt PRO), at which point you are writing
  the numba loop anyway. Lesson: **always diff a new engine trade-by-trade against a slow reference before trusting it.**
- **backtrader** matched 4,115 of 4,118 trades (the 3 misses come from its multi-feed timestamp alignment on days
  with a missing bar; on a single symbol it matched every trade), but at ~6 k bars/s it is ~2,200× slower than numba; fine for a final single-setup sanity check, useless for sweeps. It is unmaintained
  (last release 2023).
- The plain Python loop was our **reference implementation** — slow enough to be obviously correct, fast enough (1 s)
  for one setup on three ETFs. Keep one.

## 2. Tools: speed vs accuracy vs cost

| Tool | Kind | Speed (sources / ours) | Fill accuracy | Cost | Verdict for 1-min US equities |
|---|---|---|---|---|---|
| **Custom NumPy + Numba** | hybrid | ours: ~14 M bars/s; 0.06 s per config on 87 M bars | exactly what you code (entry-bar rules, gap fills, costs) | free | **Best for research sweeps.** Needs a reference loop and tests. |
| Polars / DuckDB | columnar signal layer | ours: 0.4 s incl. simulator; group-by 10 M rows ~3 s vs pandas 16 s (source) | no execution model | free | Best for features over parquet larger than RAM; pair with a numba simulator. |
| pandas | vectorized | 5–6× slower than Polars on group-bys (source) | none | free | Glue/reporting only. |
| vectorbt (open) 1.2.2 | vectorized + numba | ours: 0.28 M bars/s incl. per-symbol setup; ~40× backtesting.py, ~250× backtrader on sweeps (source) | bar-based; stop semantics differ from ours (see above) | free (Apache + Commons Clause) | Great for quick parameter heatmaps; verify fills. |
| vectorbt PRO | vectorized + numba/Rust | faster, chunked/parallel (benchmarks page blocked) | adds limit orders, intrabar paths | paid subscription | Only if open vectorbt's fill model binds. |
| backtesting.py 0.6.6 | event loop | ~40× slower than vectorbt (source) | single asset, simple SL/TP | free (AGPL) | Single-ticker prototyping only. |
| backtrader 1.9.78 | event-driven | ours: ~6 k bars/s | rich broker sim | free (GPL) | Too slow; unmaintained. |
| zipline-reloaded 3.2 | event-driven | ~3.7× backtrader (source) | minute sim, volume-share slippage | free | Custom minute bundles are work; pandas < 3. |
| NautilusTrader 1.23x / 2.0rc | event-driven, Rust core | fastest full-fidelity open engine (no neutral number) | order books, quotes, queue position, same code live | free (LGPL) | **Best final-fidelity tier** (quotes, latency, live parity). Steep learning curve. |
| QuantConnect LEAN (local / cloud) | event-driven (C#) | ~30–140 k data points/s (forum) | rich fill/fee/borrow models; bundled survivorship-free minute data in cloud | engine free; cloud $0–84+/mo + nodes | Good second opinion with clean data; slow for sweeps. |
| hftbacktest | tick / L2-L3 | compiled | queue + latency models | free | Overkill for 1-min bars. |
| AmiBroker | array (AFL) | very fast, multithreaded (no neutral number) | bar-based portfolio backtester | $299–399 one-off | Fast desktop option; Windows, not Python. |
| TradeStation / NinjaTrader / MultiCharts | event-driven desktop | slow downloads, single-symbol focus | look-inside-bar / tick replay | free with account / $99 mo or $1,499 / ~$97 mo | Fine for discretionary traders; poor for 150-symbol research. |
| TrendSpider / Composer | cloud no-code | fast for one strategy | simplified | ~$24–321/mo | Not programmable enough. |

## 3. Data (the real speed limit is often data)

| Vendor | Coverage | Cost (as reported) | Notes |
|---|---|---|---|
| Alpaca (used here) | SIP 1-min from 2016, stocks/ETFs | free tier (200 calls/min); $99/mo for 10 k calls/min | We pulled 159 symbols × 6 yrs of 1-min in ~17 min (8 threads). Current symbols only → survivorship bias. Half days include after-hours prints in the 13:00–16:00 window (we hit this bug). |
| Massive (ex-Polygon) | full SIP trades/quotes/aggregates, flat files on S3 | ~$29–199/mo (third-party) | Flat files are the fastest bulk route. |
| Databento | prop feeds, ohlcv-1m, **bbo-1m quotes** | usage-based (~$/GB), $125 free credit | Best for real spread modelling. |
| FirstRate Data | 1-min bars, 16 k tickers **incl. delisted**, from 2000 | ~$300–400 one-off | Cheapest survivorship-aware minute history. |
| algoseek | TAQ-derived minute bars with quote fields, delisted incl. | enterprise | Source of QuantConnect's equity data. |
| Norgate | daily only, delisted + historical index membership | ~$630–790/yr | Gold standard for point-in-time universes. |
| IQFeed / Kibot / Tiingo / EODHD | various | $30–140/mo | Tiingo intraday is IEX-only (unrepresentative). |

## 4. Methods: which statistics to run, and what they cost

| Method | What it answers | When | Cost / speed | Our result |
|---|---|---|---|---|
| **Locked fit / check split** (one shot) | does the edge exist on untouched data? | always | free | 84 setups: 0 PASS, 2 PROMISING (v2) |
| Walk-forward (anchored / rolling) | is a re-fitted rule stable through time? | rules with fitted parameters | k × sweep; seconds with numba | not needed (≤ 3 configs per setup) |
| Combinatorial purged CV (CPCV) | distribution of out-of-sample paths, not one path | model / parameter selection | C(N,k) fits, parallel | — |
| **PBO via CSCV** | probability that the in-sample winner is below median out of sample | after any sweep | 12,870 splits in **7 s** on 84 setups × 1,410 days | **PBO = 0.31** (selection weakly informative) |
| **Deflated Sharpe** | is the best Sharpe more than the expected max of N trials? | whenever a winner is picked | closed form, instant | s51: **DSR = 0.07** (needs > 0.95) |
| White's Reality Check / Hansen SPA / Romano-Wolf | does the best (or which) rule beat zero after data snooping? | large rule sets | bootstrap, seconds (`arch`) | — |
| **Benjamini-Hochberg FDR / Harvey-Liu-Zhu t > 3** | how many discoveries are false? | idea pipelines | instant | min q = 1.0 (nothing) |
| Sequential tests (mSPRT, alpha spending) | stop a forward test early without fooling yourself | live/paper tracking | instant per look | recommended for forward tests |
| Day-level block bootstrap | CI on avg return keeping intraday correlation | every finalist | ms–s | s51 v1 CI [44, 246] bp |
| Monte-Carlo trade reshuffle | drawdown / streak distribution | sizing | ms | — (doesn't test edge) |
| Synthetic data (GAN, block bootstrap paths) | robustness off the fitted path | stress tests | GAN = GPU hours | block bootstrap preferred |
| **Day-clustered t** | honest t when trades share a day | always | instant | see warning below |

**Warning we learned the hard way — measure the P&L you would actually have.** The t-statistic of the per-day MEAN
(equal weight per day) can disagree with the t of the per-day SUM (the real P&L when a setup takes several trades a day).
The VWAP-flip setup scored day-mean t = +4.4 on the check period while its day-sum t was −3.6 and its per-trade average
−3.7 bp: many small losing trades on choppy days, one winner on trend days. Use the day-SUM t (or a daily P&L series)
for setups with variable trade counts.

## 5. Recommended "new setup, start to finish" pipelines

All three share the same front end: (1) write the rule in one paragraph with times in ET and every parameter, (2)
pre-register ≤ 3 configs + the selection rule + the pass bar in a dated file and commit it, (3) costs in from the first run.

### Option A — "Fast screen" (≈ 5–15 minutes per setup, after the one-off data build)
1. Data once: dense `(symbol, day, minute)` float32 panel (npz/parquet), half days and holiday gaps handled,
   no forward-filled opens (we had to fix all three).
2. Signal in NumPy (vectorized `argmax` over boolean masks) + the shared numba simulator → trades in **< 1 s**.
3. Report: trades, avg net bp, R, win %, w/o best day, best-day share, day-sum t, up/flat/down split.
4. Gate: fit avg > 0 and fit day-sum t ≥ 1.5 → go to B; else archive with its numbers.
*Use for:* the first look at every idea. *Risk:* a bug in the shared simulator hits everything — keep the slow reference loop and a trade-by-trade diff test.

### Option B — "Honest verdict" (≈ 1–2 hours per setup)
1. Score the locked check period once.
2. Independent re-implementation from the rule text on raw bars (a second person/agent; ours reproduced 94/94 trades)
   — catches look-ahead and data bugs (ours found 4).
3. Robustness: cost ×2/×3, +1 bar entry delay, without best 1/3/5 days and top symbols, per year, long vs short,
   day-level bootstrap CI.
4. Multiple testing across everything tried that month: BH q, deflated Sharpe with the true trial count, PBO (CSCV).
5. Pass bar: check day-sum t ≥ 2 **and** DSR ≥ 0.95 (or BH q ≤ 0.10), best-day share < 50%, positive after 2× costs.
*Use for:* the handful of ideas that clear A.

### Option C — "Production fidelity" (≈ 1–3 days per setup)
1. Rebuild in an event engine with quotes (NautilusTrader or LEAN) using bbo-1m quotes (Databento) for spreads,
   a survivorship-free universe (FirstRate / Norgate membership) and realistic borrow.
2. Paper-trade forward with a sequential test (mSPRT) so the go/no-go can be called early without inflating error.
*Use for:* a setup that passed B and is about to carry money.

**Suggested flow:** every idea through A (minutes) → the top 5–10% through B (hours) → only B-passes through C (days).
With the A-stage engine here, a batch of 50 ideas costs under an hour of compute; the human/agent time is in writing
the rules and in B's independent re-implementation.

### The systematic version of A (round 4 of this study)
`code/screen.py` turns A into a condition screen: 1,535 cells (gap × relative volume × move-since-open × VWAP side ×
SPY trend, at 4 decision times), 3,070 configs, a Bonferroni gate (fit t ≥ 4) — in about a minute. Result: the best fit
cell reached t ≈ 2.2, nothing passed the gate, and the 10 best fit cells did not carry into the check period. That is
the right outcome for noise, found in minutes instead of weeks.
