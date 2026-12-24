# build/ — A5 per-lot table (educational only, not financial advice)
`python3 build_table.py <datadir> <out.parquet> [--hand 10]` reads live.pkl, ev/, bars/, bars_extra/ and writes one row per Live lot
(27,908; Graveyard has `testing` = False). `pull_extra.py` adds 1-min bars for the symbol-days `pull_bars.py` skips (GET only).
Source: Live (Alpaca paper) vs SIP tape; target run-ons and missed stops = Live + 1-min counterfactual.
**Use `df[df.usable & df.testing]` for headline cells.** Add-ons: positive = paper flattered. `_ps` = $/share, `_r` = R (journal risk), `_usd` = $ per lot.
Suffixes: `l025` = headline; `l0` / `l1` / `l2` = latency 0 / 1 / 2 s (entry and stop move together; market exits 0 s in l0 and l025).

| column | meaning |
|---|---|
| acct, account, testing, id, setup, symbol, side, date | identity; account = A-H / Gen / Graveyard |
| signal_time, entry_time, exit_time | ET timestamps; `minutes` = held; `exit_min` = exit clock, minutes after midnight |
| entry, stop, target, exit, shares, pnl, pnl_adj, meta, exit_reason | journal values |
| risk_ps, risk_usd, notional | abs(entry - stop); x shares; entry x shares |
| exit_kind | stop / target / flatten / timestop / spy_exit / scaled (all scaled excluded) |
| period, size_cell, time_cell, price_cell | cells (11-27 exits from 12:45 are in `after1545`; next-morning exits by clock) |
| next_day_exit, after_close, multi_part, stop_tight, wide_stale, trunc_any, prints_cut | flags (wide_stale = a used headline quote > 5% wide or > 30 s old) |
| lr8_{entry,stop,target,market}_{ps,r}, lr8_fees_{usd,r}, lr8_exfee_{usd,r} | LR8 legs from `mcf.costs.lot_costs`; parity_diff_usd = its total - (pnl - pnl_adj) |
| ent_bid, ent_ask, ent_age_s, ent_disp_size | NBBO at submit + 0.25 s; displayed shares on the side the order takes |
| spread_ps, spread_bps, spread_stop | that spread in $, bp, and as a fraction of the stop distance |
| ex_bid, ex_ask, ex_age_s, ex_disp_size | same for the quote used on the exit (empty for targets) |
| ent_agg_shares, ex_agg_shares | testing-account shares, same symbol, order direction and clock minute, added up |
| tape_entry_{px,ps,r}_*, tape_exit_{px,ps,r}_* | TAPE price and add-on per latency; target legs use `_ps`, not `_px` |
| stop_case | a = round-lot print before the paper exit; b = print only after it; c = quote at the paper exit (stop moved / no round-lot touch / stop_tight) |
| stop_case_odd | same with odd lots allowed (TRIG-ODD) |
| stop_lead_s, stop_touch_before_window, stop_early_touch | paper exit minus trigger print; touched before the 90 s window; [added] >= 1c bar touch > 2 full minutes before the paper stop fill |
| tgt_limit, target_filled, target_how, target_missing | limit to the cent toward entry; filled per 1c-beyond rule; print / bar / none; reason left out |
| cf_kind, cf_px, cf_exit_min, cf_result_r | run-on of an unfilled target: stop / timestop / close, price (bar close; stop = worse of stop and open), minute, R BEFORE costs. `_same_min` = no full minute left, close of the paper-exit minute |
| runon_unmodelled, runon_has_timestop | setup has breakeven / trail / SPY exit (not modelled); own time stop applied |
| tape_exit_ps_{atlimit,odd,paper,msstop} | variants: target always filled; TRIG-ODD; TRIG-PAPER; missed stop applied |
| ms_checked, ms_minutes, ms_px, ms_first_min, ms_dr | missed stop: full minutes strictly between entry and exit minute >= 1c beyond the journal stop; fill price; change in LR8 R if stopped there |
| excl, usable | reason left out ('' = usable) |
| M, M_l0, M_l1, M_l2, M_atlimit, M_odd, M_paper, M_msstop | margin in R = LR8 ex-fee - TAPE; M_entry + M_exit = M |
| r_raw, r_lr8, r_tape | broker R; journal R after LR8 and fees; r_lr8 + M |

Known limits: time stops come from TODAY's config (own account block first, else any account's); setups with no block now have none assumed.
Before 11-20 the broker stop could sit up to 1c tighter than the journal stop. Case c cannot show paper's lag. TAPE has no queue or impact.
Unfilled-target add-ons already include LR8's stop / market charge for the new exit, so for them M_exit = target give-back - (move + charge).
`best_print` counts tape prints from 1 s before the paper exit to the end of that minute, so a print just before the paper fill can mark a target as filled.
12 of the 20 missed-stop touches in the testing accounts are at 15:55-15:57, inside the flatten window (the stop leg may already have been cancelled).
Checks: LR8 parity 0 misses > $0.01 on 27,908 lots; independent recompute of M on 1,684 random lots (all exit kinds except unfilled targets; 3 of the 21 of those were checked against bars by hand): 0 mismatches.
