Educational only — not financial advice

# DATA_MAP — A23 (where things are, how to load them). Read-only sources; GET only. Written 2027-01-01.

Scratch (never commit): `/tmp/claude-0/-home-user-MCF/aa5f5081-0e80-5bc5-b653-072296092ddc/scratchpad/a23/`. Repo root: `/home/user/MCF-research`.

## 1. Accounts, branches, order-id prefixes
| Display | key | data branch | client-order-id prefix |
|---|---|---|---|
| Testing H (was Primary) | primary | mcf-data | `mcf-` |
| Testing G (was On Deck) | testing | mcf-data-testing | `mct-` |
| Testing A | testing2 | mcf-data-testing2 | `mt2-` |
| Testing B | explore1 | mcf-data-explore1 | `mx1-` |
| Testing C | livelab | mcf-data-livelab | `mll-` |
| Testing D / E / F | testingd / e / f | mcf-data-testingd / e / f | `mtd-` / `mte-` / `mtf-` |
| Setup Generator | gen | mcf-data-gen | `mcg-` |
| Graveyard (separate) | graveyard | mcf-data-graveyard | `mgy-` |
Map in code: `mcf.research.shadow_calib.BRANCHES`. Prefix source: `.github/workflows/trade.yml` (`MCF_COID_PREFIX`).
Fetch: `git fetch --depth 1 origin <branch>` then `git show FETCH_HEAD:journal.db > <scratch>/<key>/journal.db` (12 MB for Testing C; no checkout).

## 2. Files on a data branch (Testing C listing, 2026-12-31)
- `journal.db` (SQLite). `runs`: 1 = paper Live ("MCF Update (live paper)"), 2 = whatif, 3 = shadow. **Use `run_id = 1` only.**
  - `trades` (one row per closed lot): `symbol, strategy, side (+1/-1), date, signal_time, entry_time, entry, stop, target,
    exit_time, exit, exit_reason, r_multiple, mae_r, mfe_r, shares, pnl, meta, broker_order_id, slip_bps, pnl_adj`.
    Times are UTC strings. `stop` = the **signal's** stop (R basis), not necessarily the broker leg price. `broker_order_id` =
    the **parent** (entry) order id; leg ids are NOT stored. `exit_time` = time of the last exit part. `exit_reason` values
    seen: `stop, target, flatten, timestop, spy_exit`, plus `scaled+<x>` (`scaled+breakeven` = stop after a scale-out).
    `meta` = entry JSON (`bid, ask, spread_bps, quote_age_s, bar_age_min, stop_cost_r, coid`, ...) + `;touch_fill`, `;costs=lr8`,
    `;exit_parts=target:10@12.0,flatten:8@10.5` (multi-part), SPY-exit tag, `restored_from_broker`, `stop_may_be_burst_tight`.
  - `orders` (one row per entry bracket): `created_at, symbol, strategy, side, qty, entry_ref, stop, target, broker_order_id (unique),
    status (closed / expired / submitted), meta` (same JSON; `coid` = parent client order id `<prefix><setup>-<symbol>-<YYYYMMDD>-<HHMM>`).
    No leg rows, no cancel / replace history, no per-order broker status log.
  - `signals`: `day, ts, symbol, strategy, side, ref_price, stop, target, status (submitted / skipped / rejected), reason, qty,
    broker_order_id, info` (JSON with `bar_time`, quote fields). Halt / latch skips appear here by `reason`.
- `polls/<date>/<HHMMSS>.jsonl.gz`: one line per ~60 s poll: `t` (ET), data-health fields, `mtm` = `{rr, rs, pos, ur, nl, ns, net, gross, idx}`;
  `pos` = open lots `[symbol, setup, side, entry, last, uR, frac]` as the runner saw them (uR on the initial stop, no costs). Shows
  whether the runner still held a lot at each poll and its last bar close. From 2026-11-05.
- `quotes/<date>/*.jsonl.gz`: the entry-decision quote per signal (from 11-18). `intraday/<date>.jsonl`: per-minute R by setup.
- `status.json` (last session: `health` incl. `flatten_at`, `flatten_failed`, `flatten_retry`, `outage_actions`), `reports/pl_reconcile/`, `setups/<date>.json`, `reviews/`.
- **Not recorded anywhere on the branch:** leg order ids, leg status, cancel / replace times, the runner's console lines.

## 3. Loading trades (reuse, do not rewrite)
- `research/explorer/2027-01-01-A-cost-refresh/load_live.py` (A22; from primshorts_1126): loops `BRANCHES`, `git show origin/<br>:journal.db`,
  reads `trades` (run 1, closed) + submitted `signals`, adds LR8 R (`cost_r_lr8(t, cfg)`), `multi_part`, dedup key
  `strategy|symbol|date|entry minute|account`. Keep `meta` and `broker_order_id` (it drops meta) and add `exit_reason`-based classes.
- A5 table: `research/explorer/2026-12-24-A-cost-audit/build/build_table.py` + `build/README.md` (column list). Missed-stop logic is
  lines ~172-181: bars `m > entry minute & m < exit minute`, `low <= stop - 0.01` (long) / `high >= stop + 0.01` (short); fill
  `ms_px = min(stop, open)` (long); `ms_dr` = LR8 R change. A5's parquet was scratch and is deleted: rebuild.
- LR8: `mcf.costs.with_cost_r(df, cfg)`, `cost_r_lr8`, `lot_costs`, `parts_from_row`, `live_model(cfg)`; cfg from `mcf.config.load_config()`.
- Robust columns: `mcf/analytics/robust.py` (`by_day`, `day_t`, `day_t_daily`, `wo_top_days`).

## 4. Alpaca with the env keys (tested 2027-01-01, GET only, 3 calls)
- `ALPACA_API_KEY` / `ALPACA_SECRET_KEY` (paper key), `ALPACA_DATA_FEED=sip`. Never print them.
- **Trading API, read: works, but for ONE account only = Testing H** (every parent order has prefix `mcf-`).
  `GET https://paper-api.alpaca.markets/v2/orders?status=all&nested=true&direction=asc|desc&after=..&until=..&limit<=500&symbols=..`
  returned 200; history reaches back to at least 2026-10-05. `GET /v2/orders/{id}?nested=true` for a Testing C order id returned **404**:
  no other account's orders are readable. Keys for the other accounts (`ALPACA_TRADE_API_KEY*` secrets) are not in this environment.
- Order fields: `id, client_order_id, symbol, side, type, order_class (bracket / oto / oco / simple), status, qty, filled_qty,
  filled_avg_price, stop_price, limit_price, submitted_at, filled_at, canceled_at, expired_at, replaced_at, replaced_by, replaces, legs[]`.
  Legs carry the same fields: a stop leg has `type=stop`, `stop_price`, `status` (held / new / filled / canceled / replaced / expired)
  and `canceled_at`. Sample seen (12-31, structure only): stop leg canceled 20:55:09Z, target leg 20:55:22Z, closes filled about 20:55:50Z.
  Flatten closes have broker-made uuid client ids and `order_class` empty; `-x` / `-s` / `-p` / `-u` children are named `<parent coid>-x` etc.
- For a Testing H candidate: `GET /v2/orders/{trades.broker_order_id}?nested=true` gives the parent and both legs; replacement chains
  via `replaced_by` (one more GET each); same-symbol same-day orders via `symbols=<sym>&after=<day>T00:00Z&until=<day+1>` (siblings, flatten close).
  Not tested: `/v2/account/activities` (fills), not needed.
- **Market data (all symbols):** `https://data.alpaca.markets/v2/stocks/...` with `feed=sip`:
  `bars?symbols=A,B&timeframe=1Min&start&end&adjustment=raw&limit=10000` (+`page_token`), `{sym}/trades`, `{sym}/quotes`.
  Ready helpers: A5 `pull_events.py` (`get()`, retry on 429, `nbbo()`, print-condition filter `BADC`, odd lot `I` kept but flagged) and
  `pull_bars.py` / `build/pull_extra.py` (50 symbols per call, one call per day chunk); A22 `fetch_exitbars.py`.
  A5's pulls assert "not 09:25-16:05 ET on a weekday"; keep that. Budget: < 60 requests / minute for the whole agent. The bar screen needs bars for every non-stop lot, so pull them
  by day in 50-symbol batches (non-stop lots only); prints / quotes for candidates only.

## 5. GitHub job logs (the runner's console; all 10 accounts)
- `gh run list -R <repo> --workflow trade.yml --created YYYY-MM-DD` -> run ids; `gh api repos/<repo>/actions/runs/<id>/jobs` -> jobs
  named `session (<key>)`; `gh api repos/<repo>/actions/jobs/<job id>/logs` -> text with UTC timestamps (tested on 12-31, works).
  Several runs per session (hand-over every ~5.5 h slot, plus a closing-only job from 15:50).
- Lines printed by the runner / broker: `flatten time: closing MCF positions`, `flatten complete...`, `FLATTEN: [...] still open after 3 passes`,
  `TIME STOP <sym>/<setup>: ...`, `SPY EXIT ...`, `time stop <sym>/<setup> not confirmed; retrying next poll`, `close lot <coid> attempt k/5 failed`,
  `close <sym> attempt k/5 failed`, `cancel <id>: <error>`, `STOP <sym> a -> b`, `move stop <sym> failed`, `protect <coid> ... failed`,
  `reconcile: ...`, `restore: ...`, `ADOPTED ...`. These are the only cancel / close evidence for accounts other than Testing H.
- Retention not tested for October (GitHub default is 90 days; runs listed back to at least 10-19). Test one old job before relying on it.

## 6. Code entry points (branch code = origin/claude/intraday-trading-system-witis4 for runner / broker / reconcile; identical in this worktree)
- Entry + legs: `mcf/execution/alpaca_broker.py` `submit_bracket` (market parent, `stop_loss` leg, DAY), `stop_px`, `target_px`.
- Flatten: `runner.py` `run()` (`now.time() >= self.flatten`) -> `flatten_mcf` -> `cancel_orders_with_prefix` (ALL legs, one by one)
  -> `_close_pass` -> `close_mcf_position` per symbol (waits up to 20 s for released shares, 5 tries). Flatten time: `_set_session_close`, `market_calendar.flatten_time`.
- Own exits: `runner.manage` (time stop, SPY exit, breakeven / trail via `move_lot_stop` -> `_replace_stop`), `_lot_time_stop` -> `close_mcf_lot`
  (cancel own legs, wait <= 20 s, `-x` market; returns False = retried next poll with the legs already cancelled).
- Scale-out: `scale_out_lot` (cancel legs -> `-s` -> `_protect_rest` -> `-p`, else `-u`). Outage: `_protect`, `_outage_flatten`. Kill: `_kill_check`.
- Restart / hand-over: `restore`, `_restore_from_broker` (journal stop taken from the leg), `_restore_lots`, `_restore_management`; `handover.py`.
- Booking: `reconcile.py` `reconcile_day`, `_lot_exits` (reason by order: `-x` = timestop, `-s` = scaleout, limit = target, other owned = stop,
  unowned simple close on the symbol = flatten shared out in fill-time order; `spy_exit` relabel by tag; `exit_time = max(part times)`).
- Config: `config/default.yaml` `session.flatten_by: "15:55"`, `flatten_lead_min: 5`, `live.max_lots_per_symbol: 3`, `same_setup_reentry: true`; per-account `config/account_*.yaml`.
