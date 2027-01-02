Educational only — not financial advice

# GW16 quiettape — setups that pay on ordinary (quiet) tapes — PRE-REGISTRATION

BDI green-week wave, 2027-01-02. Research only: nothing here changes config, setups, exits, seats or rules.
Written and committed BEFORE any number below is computed. Part 2 is appended (and committed) before any 2-year
backtest number is computed.

## Part 1 — Live quiet-tape payers (descriptive screen)

Source: **Live**, journal run 1 (kind 'paper'), closed lots, the 9 non-Graveyard journals (Testing A–H + Gen), entry
sessions 2026-10-06..2026-12-31, pooled per setup id across accounts. R after costs on the LR8 basis
(`mcf.costs.cost_r_lr8`). Journals read from the data-branch heads of 2027-01-01 21:22 UTC.

Quiet session (primary, Q): SPY (high − low) over the 09:50→15:55 one-minute bars ÷ the 09:49 bar close ≤ 0.89%
(the GW10 definition behind "0.89% / 57.5% of the 2-year record"; half days: 09:50→12:55).
Secondary (Q30, the task's literal wording): SPY 09:30→15:55 (high − low) ÷ the 09:30 open ≤ 0.89%. Reported beside Q,
not used for the verdict. SPY = Alpaca 1-minute SIP bars (GET).

Eligible: ≥ 30 lots in the full record. A setup is a **quiet-tape payer** iff on Q sessions: avg R > 0 AND avg R without
its best Q session > 0 (both pre-registered by the task). Also reported and flagged (not part of the definition):
number of Q lots (flag "thin" if < 30), Q day t, Q best-day share, Q avg R w/o top 2 days, non-Q avg R; the full record
stats (n, sessions, avg R, w/o best day, best-day share, day t, w/o top 2 days — `mcf.analytics.robust` conventions).
"Robust quiet payer" = payer AND ≥ 30 Q lots AND Q day t ≥ 1.0 AND Q w/o top 2 days > 0.

Chance control: permute which sessions are labelled Q (same count, 500 permutations, seed 20270102) and report the
mean / p95 number of payers and robust payers under the permutation, against the observed count.

Rule-change context to be printed with the result: ARENA from 12-02 (1R = 0.125% equity everywhere, −2R per-setup stop
everywhere), plus seat moves from `research/ledger.jsonl` inside the window.

Configurations: 1 screen (no thresholds tuned).

## Part 2 — new mechanism setups for range-bound tapes (written after Part 1 ran, before any 2-year number)

### Prior work checked (not repeated; cited)
- VWAP stretch fade, ATR-gated (CWT13 / B2, 64 configs, FAILED; `research/bdi/cwt/test_b/RESULTS.md`): stretch
  >= 0.5-0.75 x daily ATR, all symbols or index ETFs; long side loses on flat days too (e.g. B2-z0.5-Uall-long
  t1s05 up +0.004 / flat −0.070 / down −0.134).
- Failed breakout / stop-run reversal of the opening range and prior-day levels (CWT14 / B3, 96 configs, 0 with
  exp > 0, flat-day exp −0.06..−0.10; same file). The task's "failed breakout back inside the 09:30–09:50 range" IS
  this test: not repeated.
- VWAP-glued stretch long for quiet tapes (MC3, `research/bdi/ex30/micro/NOTES.md`): −0.26R, too rare; the ex30
  "range / quiet-day designs" were all direction bets.
- VWAP trend pullback (CWT11 / B7, 48 configs, FAILED); same-half-hour continuation (wi-same-halfhour, closed
  11-17); EOD reversal (wi-eod-reversal); noise-band (t7-noise-band retired); stock-vs-sector residual reversion
  (pairs_1127 / residmap_1127, fail); continue-vs-reverse of the 09:50–12:00 move (Kestrel KNOWLEDGE, fail);
  compression → expansion (MC1 NR7 fail; CWT12 = GUARDRAIL, not touched).
- GW3 longcover M3 OR-RECLAIM (tonight, afternoon reclaim of a failed OR breakdown, LONG) is a breakout-direction
  long, not a range fade; not duplicated here.

What is new here: (Q1) the stretch is measured against the stock's OWN range so far (not daily ATR) and only on
no-news names (small gap) whose own session range is still compressed — the B2 entries were large (>= 0.5 ATR)
moves in any name, i.e. often informed flow; (Q2) a fade of the opening-range EDGE while the stock has NEVER left
its opening range (no breakout, the opposite condition of B3); (Q3) a late-day ETF dip buy DERIVED from the
promising parent NM-ETF-late-dip-di-long (top-10 list, research/ultimate_1119/top10/PLAN.md), moved to a quiet-tape
form: the parent needs a sharp 15-min drop in high-ATR (mostly 3x) ETFs; Q3 buys a modest dip below VWAP in ETFs
whose own range is compressed.

### Engine (the GW3 longcover bar engine, `lc_work/code/pass1.py` rules, extended to shorts; label "GW16 bar engine")
Data: the 1,226-symbol 1-minute cache 2024-09-16..2026-12-03; locked block 2024-11-01..2025-02-28 dropped at load
(assert); half days out. Daily table (prior-day ATR14, prior-20-session median dollar volume dv20, common-stock flag,
top300 by dv20 among common stocks >= $10 and dv20 >= $25M) = the GW3 `daily.parquet`, copied.
Decision at a 5-minute bar close (bars from 09:30); entry = OPEN of the next 1-minute bar. Stop first; stop fill =
stop (or the bar open if gapped through); a target limit fills only when the bar trades through it by
max($0.02, 3 bp); else flat at the 15:55 bar close. Costs: LR8 `mcf.costs.lot_costs` (entry 1 bp, stop
max($0.02, 4 bp), market exit max($0.01, 1 bp), target at limit, SEC/TAF/CAT by date), shorts + 1.2 bp borrow
(bench10 convention); 100-share lot; R = (pnl − costs) / risk. Risk 0.25%–3% of price; cost filter: skip when the
estimated stop-exit cost > 0.15R. One trade per symbol-day per config (first trigger). Per day at most K = 10 trades
per config (earliest decision first, ties by dv20). STRICT sensitivity: + 2 bp on entry and on exit.

### The 6 configurations (fixed now)
All windows refer to the decision bar's END time. ATR = prior-day ATR14. "Range so far" = session high − low 09:30..t.
VWAP = session VWAP of 1-min typical price 09:30..t. 5-min bar "upper half" = close >= (high + low) / 2.

**Q1 NN-VWAP — no-news VWAP snap-back in liquid stocks (balanced).** Universe top300. Day filter: |today's open −
prior close| <= 0.30 ATR. Window 10:30–14:30. Own compression: 0.30 ATR <= range so far <= 0.80 ATR. LONG when
VWAP − close >= k x range so far AND the 5-min bar closes in its upper half; SHORT mirror (close − VWAP >= k x range,
bar closes in its lower half). Stop: long = session low so far − 0.05 ATR; short = session high + 0.05 ATR.
Target = VWAP at decision (limit). **Q1a k = 0.30; Q1b k = 0.45.**

**Q2 OR-BOX — opening-range edge fade while the stock has never left its opening range (balanced).** Universe
top300. |gap| <= 0.50 ATR. OR = 09:30–09:49 high/low, w = ORH − ORL, 0.15 <= w / ATR <= 0.60. Every 1-min bar from
09:50 to t inside [ORL − 0.10w, ORH + 0.10w]. Window 10:15–14:30. SHORT when the 5-min bar's high >= ORH − 0.10w and
its close <= ORH − 0.25w; LONG mirror at ORL. Stop: short ORH + 0.20w; long ORL − 0.20w.
**Q2a target = OR midpoint; Q2b target = the opposite edge ∓ 0.10w (short: ORL + 0.10w; long: ORH − 0.10w).**

**Q3 ETF-QUIET-DIP — late-day ETF dip buy on a compressed ETF (LONG; derived from NM-ETF-late-dip-di-long).**
Universe: the parent's ETF list that is in the cache (100 of 124 symbols), dv20 >= $95M (parent's min_adv).
Window 13:00–15:00. Own compression: range so far <= 0.80 ATR. LONG when VWAP − close >= k x range so far AND the
5-min bar closes in its upper half. Stop = session low so far − 0.05 ATR. Target = VWAP at decision (limit).
**Q3a k = 0.25; Q3b k = 0.40.**

Configurations: **6** (family totals cited above: B2 64, B3 96, B7 48, ex30 micro 15 — cumulative 229 + 6 = 235 on
this mechanism family; the 6 are scored against the 6-config bar below and the cumulative count is reported).

### Splits, controls, reports
- Walk-forward by date, nothing tuned: DEV = 2024-09-16..2024-10-31 + 2025-03-03..2025-12-31; HOLDOUT =
  2026-01-02..2026-12-03 (scored once).
- Per config and split: n, trades / session, win %, avg R, avg R w/o best day, best-day share, day t (t of per-session
  mean R), avg R w/o top 2 days; longs / shorts separately; STRICT avg R.
- Random control: each trade gets 20 random draws of a symbol from the same universe on the same day, entered at the
  same minute, same side, same % stop distance, target at the same R multiple, same flatten; report HOLDOUT draw
  mean and p95 of the draw means.
- SPY range terciles: terciles of the SPY 09:50→15:55 range over the 2-year open record (`spy_days.csv`); avg R per
  tercile per split; also the Q bucket (<= 0.89%).
- Correlation with the current short book: daily R vs Live non-Graveyard SHORT-lot daily R (Part 1 lots, LR8) on
  common sessions 2026-10-06..2026-12-03 (cache end); 2-year proxy: daily R vs SPY 09:50→close return.

### Bars (fixed now)
- **PASS** (all): DEV avg R > 0; HOLDOUT avg R > 0, w/o best day > 0, w/o top 2 > 0; best-day share < 50%;
  HOLDOUT day t >= 2.64 (one-sided 0.05 / 6); HOLDOUT mean > random p95; low-tercile avg R > 0 in DEV AND HOLDOUT;
  HOLDOUT n >= 100; Live-window daily corr with the short book <= +0.20.
- **PROMISING**: HOLDOUT avg R > 0, w/o best day > 0, HOLDOUT low-tercile avg R > 0, HOLDOUT day t >= 1.5.
- **Testing admission** (CLAUDE.md "Testing admission"): the top-10 benchmark (Tier A) runs in the bench10 engine
  with live modules and is NOT scorable here; so Q1/Q2 (no promising parent) can only be proposed on PASS.
  Q3 (derived from NM-ETF-late-dip) may be proposed as "debatable / derived from NM-ETF-late-dip-di-long" if it is not
  "really bad" (pooled DEV+HOLDOUT avg R <= −0.05 with day t <= −2, or avg R < −0.03 in both DEV and HOLDOUT) AND its
  HOLDOUT low-tercile avg R > 0. Proposals only; nothing is admitted here.
- Otherwise **FAIL**.
