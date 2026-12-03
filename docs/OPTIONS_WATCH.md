# Options watch alerts

**Unvalidated research watch alert — not a trade signal. Educational only — not financial advice.**

The owner asked on 2026-12-02 for an email when "a good option move is getting ready to occur". The goal is to look at
each alert and later judge whether the move made sense. The alerts cover intraday options, with entries between the
open and about 12:00 ET.

This is a **watch alert only**:
- No orders are placed and no trading keys are used.
- The only network calls are market-data GETs on `data.alpaca.markets`. `mcf/options/data.py` allow-lists the paths,
  and anything else raises before a request is made.
- The rule is **not** validated, and every email says so.

## Pieces

| What | Where |
|---|---|
| Scan, rule, contract pick, email, dedupe | `mcf/options/watch.py` |
| End-of-day outcome filler | `mcf/options/outcomes.py` |
| Read-only market data (stock bars and snapshots, option chain snapshot, option bars) | `mcf/options/data.py` (ported from `research/options_1201/data/optdata.py`) |
| The rule (interim) | `config/options_watch.json` |
| Schedule | `.github/workflows/options_watch.yml` |
| State | branch `mcf-data-options-watch`: `alerts/<day>.jsonl`, `emails/<day>.jsonl`, `scans/<day>.jsonl`, `outcomes/<day>.jsonl`, `outcomes.csv` |
| Tests | `tests/test_options_watch.py` |

## Schedule

- **watch:** every 15 minutes, 09:45–12:00 ET, on market days. Duplicate UTC cron lines cover EDT and EST. The ET clock
  inside `python -m mcf.options watch` decides whether to run: outside 09:44–12:05 ET, or on a listed NYSE holiday, it
  exits at once.
- **eod:** at 16:20 ET it fills in what happened after each of the day's alerts.
- **Manual runs:** `workflow_dispatch` with `command` (watch or eod) and `dry_run` (default true: prints the email,
  sends nothing, writes no state). `ignore_window` runs the job outside the window, for testing.

## Interim rule (config/options_watch.json, `rule_version: interim-2026-12-02`)

1. **Candidates.** The core names (SPY, QQQ, IWM, NVDA, TSLA, AAPL, AMZN, META, MSFT, GOOGL, AMD) plus the top 6
   in-play names. In-play names come from the liquid part of `data/universe.csv` (price ≥ $20, ADV ≥ $100M): those with
   |gap| ≥ 2 % or RVOL ≥ 1.5, ranked on |gap| plus RVOL. RVOL here is today's volume against the previous session's
   pace. In-play names must also pass the option liquidity gate below.
2. **Direction.** It uses the SR-R10F in-play momentum inputs from `mcf.strategies.steady_research.features`, computed
   on 1-minute bars that have closed:
   - `z_strength`: return since open against the best-correlated SPDR sector ETF. ETFs are measured against SPY, and
     SPY uses its own return.
   - `z_ret`: return since open.
   - `vwap`: distance from VWAP, in sigma30 units.
   - `orb`: break of the 09:30–09:44 high or low.

   The score is `S = mean(clip(z_strength)/3, clip(z_ret)/3, clip(vwap)/3, orb)`. An alert fires when all of these
   hold:
   - |S| ≥ θ = 0.5;
   - all four inputs agree with sign(S);
   - |z_strength| ≥ 0.5, |z_ret| ≥ 1.0 and |vwap| ≥ 0.5.

   One difference from R10F: R10F ranks the four inputs across the top-10 gappers. This rule uses absolute,
   clipped values, because the candidate list is fixed and mixed.
3. **Contract.** Calls for a long signal, puts for a short one.
   - |delta| between 0.60 and 0.70, closest to 0.65;
   - DTE 3–14 (no 0 DTE unless `allow_0dte`);
   - strikes within ±8 % of spot.

   It must pass the **liquidity gate** on today's live snapshot:
   - spread ≤ 5 % of mid (≤ 3 % for ETFs);
   - bid ≥ $0.10;
   - contract volume today ≥ 50 or in the previous session ≥ 200.

   The market-data snapshot carries no open interest, so contract volume stands in for it.
4. **Email.** Each alert gives:
   - the underlying price and the reasons the signal fired;
   - the contract: OCC symbol, bid/ask/mid, spread, delta, IV and volume;
   - the break-even at expiry, paying the ask, and how much the spread costs in underlying terms;
   - the *suggested plan, unvalidated*: underlying stop 0.5 × ATR14 against, target 1 × ATR14 in favour, time exit
     15:30 ET (12:30 on a 13:00 half day), plus a delta-gamma estimate of the option at the stop and the target.

   The disclaimer is hard-coded at the top and bottom of every email.
5. **Earnings window (owner 2026-12-03).**
   - No alert on a stock with an earnings report in the next 5 trading days.
   - No alert on the report day or the day after; allowed again from 2 trading days after the report.
   - ETFs are exempt. Calendar: the public Nasdaq earnings calendar (`mcf/data/earnings.py`). If it can't be read,
     no stock alerts that run (fail closed). Config key `earnings` (`next_days`, `after_days`).
6. **Dedupe.**
   - One alert per name per day.
   - At most 3 alert emails per day.
   - Names that fire in the same run share one email (up to 6 names, strongest |S| first).
   - Names past the cap are still logged (`emailed: false`), so they can be judged too.
7. **Email switch (owner 2026-12-02: "Turn on the options alert emails only").**
   - `"email_enabled": true` in `config/options_watch.json` turns on the options-watch alert emails and the eod recap
     (effective session 2026-12-03).
   - It works even while the global pause `report.email_enabled: false` in `config/default.yaml` (owner 2026-10-27)
     is on. That pause stays in force for every other MCF email: the EOD report, the brief, the long-hold daily email
     and the runner alerts are still held.
   - Only the options watch can pass the pause (`watch.email_gate`, then `brief.send_email(..., pause_exempt=True)`).
     `tests/test_email_pause.py` fails if any other sender does.
   - With `email_enabled: false` (or the key missing), the global pause applies again. Alerts and outcomes are then
     still logged with `email_status: paused`, and nothing is sent.
   - The 3-emails-per-day cap, the one-alert-per-name dedupe, the one recap per day and the disclaimer are unchanged.
   - Every run logs one line: `options-watch email gate: open for the options watch only ...; SMTP secrets present`.
     A dry run (`--dry-run`, the workflow_dispatch default) also prints `WOULD SEND` or `would NOT send` above the
     email text.
   - Keep the `email_enabled` key when swapping in the research spec.

## Outcomes (eod)

For every alert of the day, the eod job records:
- **Underlying:**
  - the maximum favourable and maximum adverse move after the alert, measured to the time exit and to the close
    (in % and in ATR);
  - whether the stop or the target hit first, from 1-minute highs and lows. When both hit in the same minute, it counts
    as the stop;
  - the plan result in R (R = the stop distance) and the price at the time exit.
- **Contract:** results from option 1-minute bars (real trades only):
  - the first trade after the alert, the high and the low, and a 15-minute price path;
  - the last trade at or before 15:30, and the result against the alert's ask;
  - the same result after half the alert's spread on the way out;
  - the option price when the plan's stop or target hit.

The rows go to `outcomes/<day>.jsonl` and to the cumulative `outcomes.csv`. On days with alerts, one recap email is
sent (`alerts.recap_email`), under the same options-watch email switch (item 6).

## Swapping in the research spec

Replace `config/options_watch.json`, keeping the same keys: `signal` thresholds, `contract` delta, DTE and liquidity
limits, `plan` ATR multiples and time exit, `alerts` caps, `core` / `etfs` / `inplay`. Bump `rule_version`, which is
stamped on every alert and outcome. That is enough when the new rule fits the same shape. A rule that needs new inputs
needs a code change in `score()` and `select_contract()`, with tests.

## Rules check

- **Setup-freeze.** This adds no setup and changes no stock-trading setup, exit, sizing or risk rule. It touches
  nothing under `mcf/strategies/` and no frozen `config/default.yaml` block or account file, so the setup-freeze check
  does not apply. It only *reads* `steady_research.features`.
- **Backlog.** The rule is recorded as backlog idea `optwatch1202` (status `idea`, not traded).
- **Ledger.** No ledger entry, because nothing about trading changes.
