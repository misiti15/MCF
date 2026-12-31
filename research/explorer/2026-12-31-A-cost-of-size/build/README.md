# build/ — A21 cost of size: population, sample, puller, daily inputs
Educational only — not financial advice. Source: Live (Alpaca paper, run 1) lots vs the SIP tape. Entry and stop legs only.
Nothing here computes a cost number. Rule changes in the window: 12-02 ARENA (1R = 0.125% of equity), 12-03 halt scale; 12-24 was a half day.

## Steps (in order)
1. `python3 build/load_live.py` → `_scratch/live.pkl`. Reads `journal.db` (table `trades`, `run_id = 1`, `shares > 0`, date 2026-12-02..12-30)
   from the 9 testing data branches at the frozen commits in AMENDMENTS 1. It extracts the file with `git show <sha>:journal.db` into
   `_scratch/j/<branch>.db` if it is not there, and checks the file's hash against the commit. Graveyard is not read.
   Result: 7,681 lots, 20 sessions, 208 setups (H 825, G 597, A 834, B 764, C 673, D 926, E 871, F 848, Gen 1,343).
   Against A5 for 12-02..12-23: 6,823 lots here, 6,814 single-part, A5 usable 6,797 (the other 17 are A5's own exclusions, not itemised here).
   Columns: the journal's own (`id, run_id, symbol, strategy, side, date, signal_time, entry_time, entry, stop, target, exit_time, exit,
   exit_reason, r_multiple, mae_r, mfe_r, shares, pnl, meta, slip_bps, pnl_adj`) + `acct` (data branch), `account` (A-H / Gen), `setup`
   (= strategy), `risk_ps`, `multi_part` (meta has `exit_parts=`, 9 lots), `stop_tight` (4 lots). Times are UTC strings (mixed formats:
   parse with `pd.to_datetime(x, utc=True, format="mixed")`).
2. `python3 build/draw_sample.py` → `sample.csv`, `population.csv` (seed 2112, AMENDMENTS 5; written before the first request).
   2,833 entries + 593 stop exits = 3,426 events; 85 setups have >= 20 sampled entries (85.8% of lots); 178 setups have a stop exit.
   Equal-weight-equivalent size: 1,504 entries, 524 stops. md5 `sample.csv` bb23657db5bb963843e27c024abf17e8.
3. `python3 pull_size.py` (the coordinator runs it; see below) → `_scratch/ev.jsonl`.
4. `python3 build/load_daily.py` → `_scratch/daily.csv` (inputs for M; no Alpaca request).

## sample.csv (one row per sampled event, sorted by `order` = the seeded pull order)
| column | meaning |
|---|---|
| order | position in the pull (`rng.permutation` after the draws); the key that joins to `ev.jsonl` |
| acct, account, id | data branch, account letter, journal id. (acct, id, leg) is unique; a lot can be sampled for both legs |
| setup, symbol, side, date | journal values; side +1 long, -1 short |
| leg, o | `entry` or `stop`; o = order direction (entry: side; stop exit: -side) |
| clock, clock_kind | entry: `signal_time`. stop: the paper `exit_time` (the real t0 is set by the trigger rule during the pull and is in `ev.jsonl`) |
| shares, entry, stop, exit, risk_ps, exit_reason | journal values; risk_ps = abs(entry - stop) |
| signal_time, entry_time, exit_time | UTC, ISO with microseconds |
| stop_tight | 1 = meta carries `stop_tight` (stop leg goes to case c) |
| agg_shares | Live shares of ALL lots in the 9 accounts with the same symbol, order direction and clock minute (entry: signal_time; stop: exit_time and exit_reason = stop), this lot included |
| N, n, weight | setup's population and sample count for this leg; weight = N / n. If events turn out unusable, re-weight with N / (usable n) |

## population.csv (one row per setup)
`lots` (entry population), `accounts`, `sessions`, `stop_exits_all`, `stop_exits` (single-part = the stop population; equal to all here),
`n_entry`, `n_stop` (sampled), `w_entry`, `w_stop` (N / n), `carry_list` (1 = >= 20 sampled entries).

## pull_size.py
`python3 research/explorer/2026-12-31-A-cost-of-size/pull_size.py` (from the repo root; needs ALPACA_API_KEY / ALPACA_SECRET_KEY in the environment).
- One process (file lock on `_scratch/ev.jsonl.lock`), one request at a time, hard sleep so request starts are >= 1.35 s apart (44 / minute).
  GET only, `feed=sip`. 429 / 5xx / network error: wait 60 s, up to 3 retries, then the event is written with `err` and skipped.
  Stops by itself at 3 skipped events in a row, at 7,000 requests in all (kept across restarts in `_scratch/ev.jsonl.state.json`), or on 401 / 403.
- Resumable: rerun the same command; events already in `ev.jsonl` are skipped (`--retry-errors` pulls the `err` ones again).
- 2 requests per event: trades first, then quotes. 3,426 events = 6,852 requests, about 155 minutes. 14 events (28 requests) are already
  in `ev.jsonl` from the plumbing test (orders 0-11, 24, 27), so the run needs 3,412 events = 6,824 requests.
- Extra trade pages only when the first page (10,000 prints) ends before the event's window AND before 10% of the prints covers
  max(25 x shares, 10 x agg_shares) (and, with round lots only, 10 x shares); for stops also when it ends before exit_time + 2 s.
  At most 2 per event, 150 in all.
- Options: `--gap` (>= 1.334), `--max-events`, `--max-requests`, `--only-order 3,17`, `--out`, `--sample`.

## _scratch/ev.jsonl (one JSON line per event; join to sample.csv on `order`)
| field | meaning |
|---|---|
| order, acct, id, leg, symbol, date | identity |
| t0 | the event clock (UTC). entry: signal_time + 0.25 s. stop: trigger + 0.25 s (case a / b) or exit_time + 0.25 s (case c) |
| W | seconds from t0 to the close (16:00 ET; 13:00 on 12-24), capped at 300; 0 if t0 is outside the session. W < 30 → no P10 |
| q | NBBO prevailing at t0: `t, bp, bs, ap, as` (sizes in shares), `age` (seconds before t0), `bx, ax`. null = none valid in 10 minutes |
| usable | false when `q` is null |
| pr | eligible prints with time in (t0, t0 + 300 s]: `[seconds after t0, price, size, odd-lot flag (condition I), exchange]`. A5's excluded conditions are already dropped. Use only rows with seconds <= W |
| n_raw, n_dropped | prints returned; prints after t0 dropped as not eligible |
| pages, trunc, covered_s | trade pages read; true if more pages existed; seconds after t0 that the prints cover (300 = whole window). `covered_s` < 60 means the "dollar volume of the minute" is a floor |
| cut | true = prints stop before t0 + W and before the 25x order is done: leave out of P10, count |
| stop legs: case, trig {t, px, lead_s, from_start_s}, exit_beats_stop_r, win_s | a / b / c; first eligible round-lot print at / through the journal stop (lead_s = paper exit minus trigger; from_start_s < 1 with win_s > 89 = touched before the 90 s window); side x (exit - stop) / risk; length of the look-back |
| nreq | requests this event used |
| err | present when the event failed (no `t0`) |

Plumbing test (2026-12-31, market hours, 28 requests, >= 1.6 s apart): 14 events (10 entries, 4 stops, all case a), every one with a
valid quote with both sizes, 160-5,012 eligible prints, one page each, no error. About 31 KB per event, so the full file is about 110 MB.
The paging, cut and case b / c branches were exercised offline with made-up responses only.

## Daily inputs for the model reading M (no Alpaca pull)
`universe.csv` on the `mcf-data` branch at 04933b4061 (built 2026-12-30 13:37 UTC, before the open): columns `price, adv ($), avg_volume
(shares, 20-day mean), atr, atr_pct (ATR as % of price), days`. 5,165 symbols; 20 days to 12-29 for all but 2. Load:
`from load_daily import daily; d = daily()` (reads it with `git show`, no checkout) or `_scratch/daily.csv`.
Coverage: 99.82% of the 7,681 lots; 99.65% of the 3,426 sampled events (99.80% of entries by weight). 7 symbols have no row:
ANDD, ANTD, ARKB, ASH, BITU, INSM, NVD (12 sampled events). The fallback file on `mcf-data-gen` (ded84b7cd1) holds the same symbols and adds none.
The repo's own `data/universe.csv` has 4 of the 7 but dates from October 2026, so it is not used. Those events are counted and left out of M.
The inputs are one snapshot (20 days to 12-29), so they overlap the window; `intraday/` and `quotes/` on the data branches hold no daily bars.
