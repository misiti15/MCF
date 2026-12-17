Educational only — not financial advice.

# TOD-RIDE — forward shadow of the 2 "let it ride" leads (frozen 2026-12-17)

**Owner decision:** MCF Board TOD-1216 = **A** (confirmed 2026-12-17): adopt the 6-point bar for per-setup time-of-day /
let-it-ride rules, plus a 20-session journal-only shadow of the 2 clean ride leads. Owner note, followed exactly:
*"But this is purely for shadow only. Obviously the compass is no where near complete and must be exceptional before we
would ever consider toggling setups on/off."*

**This never changes trading.** It reads journals and market data after the close and writes CSVs. No order, no config,
no exit change, no setup toggle, no runner input. A PASS is evidence for one point of the bar, not a rule; any later
rule would need its own owner decision (and the protected-list / ledger / outside-market-hours steps).

Frozen today, **before any forward data** was read. Nothing below changes after this commit; a failed shadow is closed,
never re-tuned on the same forward data.

## 1. What is shadowed

- **Setups (the 2 leads of research/tod_1216 part 3):**
  - `MF3-open-flowsell-rsi5hi`
  - `NM-MF3-qqqdn-gapdn-FD`
  - plus their Workbench copies (`<lead>-WB<n>…`), should any be made. `MF3-open-flowsell-rsi5hi-FD` is a separate
    full-day setup with its own record and is **not** included.
- **Accounts:** every account where they or their copies trade (all 10 data branches, `fwdlib.BRANCHES`), counted
  together. Live runs only (run kind paper / live; what-if, shadow and BASE1 rows excluded).
- **Lots:** every closed live lot. The study's de-duplication is kept: one lot per setup | symbol | date | entry minute
  (first account in branch order; a repeat is logged with `dup = 1` and not counted).
- **Method = the study's part 3, exactly** (research/tod_1216/scripts/part3.py): the live entry is re-run in the
  existing Backtester exit engine (`mcf.backtest.engine.simulate`, backtest costs `Costs.from_cfg(cfg["costs"])`,
  market entry at the open of the live entry minute, `bar_index` = that minute − 1), on Alpaca 1-minute SIP bars
  (split-adjusted, read-only GET), twice:
  - **base** = the actual exits: the live target; a live time / SPY exit (`timestop`, `spy_exit`) or a latch / halt
    flatten (a `flatten` more than 5 minutes before the flatten time) kept as a fixed exit time;
  - **ride** = held to the 15:55 flatten with the **stop kept**: no target, no setup time exit; a latch / halt flatten
    stays a fixed exit (the −2R latch and −20R halt are protected rules).
  - **ΔR = ride − base**, per lot, in R. Paired deltas only: the engine's level is not compared with live R
    (it is ~0.057R optimistic in the study).
  - Lots whose bars were split-adjusted after the trade (entry vs the entry-minute bar open > 2%), lots whose entry
    minute has no bar, and lots the engine cannot re-run are logged with a `skipped: …` status and not counted
    (the study's filter). Scale-outs are not modelled (as in the study).
  - Flatten time = min(15:55, exchange close − 5 min) (12:55 on a 13:00 half day such as 12-24), as live does.
- **Engine label:** "Session replay (Backtester exit engine), paired deltas only".

## 2. Window and scoring date

- **Start session: 2026-12-17.** Nothing before it is ever written (12-15 / 12-16 were run as a dry run on 12-17 to
  check the script; their rows were printed, not stored).
- **Scored once, at 20 sessions** (sessions 2026-12-17 .. the 20th regular session ≈ **2027-01-15**). Sessions are
  counted from `days.csv` whether or not the 2 setups traded that day. `--score` before session 20 prints the running
  tally only ("not scored (n/20 sessions)"); no verdict before then.
- Checks on the way (tally only, no action): one-week check 12-23, three-week check 01-07.

## 3. Pass bar (decided now)

On the 20-session window, pooling both setups (non-dup, `done` lots), PASS needs **all** of:

1. paired **ΔR (ride − actual) ≥ +0.02R per lot**;
2. **day-clustered t ≥ 1.5** (`mcf.analytics.robust.day_t` of the per-session mean ΔR, as in the study);
3. **best day < 50%** of the total ΔR;
4. **≥ 30 lots** across the 2 setups.

Each setup is also reported separately (lots, days, ΔR per lot, day t, ΔR w/o best day and w/o top 2 days, best-day
share, shrunk n/(n+150)·ΔR, better / worse / unchanged lots), plus lots by account and the rule / config changes inside
the window (`fwdlib.rule_changes`, research/ledger.jsonl).

**Harm stop: none.** It is log-only; it cannot cost anything.

### Link to the TOD-1216 6-point bar

The adopted bar (research/tod_1216/NOTES.md part 4) needs, for a ride rule: (1) ≥ 15 active days and ≥ 30 trades,
(2) paired Δ day t ≥ +1.5, Δ w/o best day > 0, best day < 50%, (3) shrunk Δ ≥ +0.02, (4) same sign out of time,
(5) 2-year backtest same sign — or, where the engines cannot produce per-trade 2-year lists, **a 20-session
journal-only forward shadow**, (6) remedies rule + owner approval. Both leads passed points 1–4 on 12-16; point 5 was
missing. **This shadow is point 5.** Its pass bar above restates points 2–3 on forward data (ΔR ≥ +0.02 per lot, day
t ≥ 1.5, best day < 50%) with a minimum of 30 lots. Even a PASS only completes the evidence; per the owner's note,
toggling or changing a setup's exits stays off the table until the owner decides otherwise.

## 4. Commands

    python research/forward/tod_ride/shadow.py --date YYYY-MM-DD          # nightly, after 16:15 ET; idempotent per date
    python research/forward/tod_ride/shadow.py --date YYYY-MM-DD --dry-run  # print only, never writes
    python research/forward/tod_ride/shadow.py --score                    # tally / the one score at session 20

Outputs: `forward.csv` (one row per lot: live exit, base and ride exits and R, ΔR, status) and `days.csv` (one row per
session). Never reads research/history2y/data/locked or the locked block 2024-11-01..2025-02-28.

Configurations: 1 (the ride variant of the study, unchanged); lineage: TOD-1216 part 3 scored 3 exit variants.

Educational only — not financial advice.
