# accel / truth: the shared ground truth (2026-12-22)

Educational only — not financial advice. Every number here is **Live** (paper, run 1) unless the file says
What-if or Shadow. R = LR8 R after costs. Window: 54 sessions, 2026-10-06 .. 2026-12-21. Definitions: PREREG.md.

Rule changes inside the window (say so next to any number that spans them): 2026-11-12 LR8 live cost model (here
every row is on LR8, so no cost break); 2026-12-02 ARENA rulebook (1R = 0.125% equity, -2R per-setup daily stop
on closed R in every account, 400 slots, -20R halt everywhere). Plus many setup moves (research/ledger.jsonl).

## Use it
```python
import sys; sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth
ss, tr = truth.load()                      # setup_sessions, trades   (extra=True adds whatif, shadow, shadow_sessions)
v = truth.verdicts()                       # eventual verdicts on the full record
sp = truth.split()                         # by-setup fit/test lists + OOT cutoff
truth.by_setup(tr, "test"); truth.out_of_time(tr, "fit")
rec = truth.record(tr[tr.date < "2026-11-20"]); rec["v"] = truth.verdict_of(rec)   # same firm rule on any slice
```
Everyone uses split.json as is. For out-of-time work, score predictions made from fit-period data against what the
setup did in the test period (`truth.record` on the test slice); verdicts.csv uses BOTH periods, so using it as the
label of an OOT test leaks the test period. With only 14 sessions after 12-02, no setup can reach the 15-active reps
gate inside the OOT test window.

## Files
| file | one row per | columns |
|---|---|---|
| trades.csv (46,526) | Live closed trade, deduped | account, setup, family, side, date, symbol, entry_time / exit_time (ET), exit_reason, r (LR8 after costs), r_gross (journal r_multiple, before costs), mae_r, mfe_r, pnl_adj, risk_usd |
| setup_sessions.csv (9,554) | setup x session x account | seated (enabled in that account's setups/<date>.json; seat_inferred=1 when it traded with no roster file, 44 rows), active, trades, r, r_gross, best_day / top2_day (on the setup's all-account daily total), arena (date >= 12-02), signals = submitted + rejected + skipped, sig_skipped and sig_<reason> (bucketed skip reasons: spread, cost_filter, not_shortable, halted, burst_brake, setup_daily_loss, already_in_symbol, max_positions_setup, lot_cap, opposite_side, liquidity_cap, twin, passed, quote, other) |
| verdicts.csv (326) | setup | family, side, accounts, seat_sessions (all), seat_sessions_testing / _gy, first_seat, last_seat, trades, active, total_r, avg_r, avg_r_wo_best, avg_r_wo_top2, best_day_share, day_t, shrunk (C3-BAR2), verdict, verdict_lenient, group (parent group), part (fit/test), reps_met_active / _date / _seat_sessions, stable_active / _date / _seat_sessions (first active session from which the gated running verdict equals the final one), stable_nogate_active (same with no reps gate; hindsight, NOT a usable rule) |
| split.json | - | by_setup.fit / test (setup lists), counts, out_of_time.cutoff, warnings |
| whatif_trades.csv (84,663) | What-if row (run 2: signals not taken) | account, setup, family, date, symbol, side, entry_time, exit_reason, skip_bucket, r_whatif_gross (journal r_multiple, NO costs: subtract costs before comparing to Live), mae_r, mfe_r |
| shadow_trades.csv (28,477) | Shadow row (run 3, fill model B, from 11-17) | ..., mode (of_live = shadow of a live setup, 27,684; only = shadow-only lane, 793), r_shadow (pnl_adj / risk: LR8 + fill-B costs in) |
| shadow_sessions.csv | setup x session x account x mode | shadow_session (evaluated), shadow_entered, shadow_skipped, shadow_trades, shadow_r |
| seats.csv | enabled setup x account x session | from setups/<date>.json on the mcf-data* branches (footrace / rotation benched lists were empty in every snapshot, so benching shows only as not-enabled) |
| gen_latency.csv | GEN setup | gen_date (from the name), first_seat, first_active, reps_met_date, sessions between them |
| baseline.json | - | waste, time to verdict, naive early-call table, weekly throughput, arena-period capacity, Graveyard moves |
| pipeline_timing.json, pipeline_runs.tsv | workflow | Actions run durations since 11-23 + generator runtime_s |
| build_seats.py, build.py, make_verdicts.py, baseline.py | - | rebuild: `git -C /home/user/MCF archive origin/claude/intraday-trading-system-witis4 mcf config \| tar -x -C _code`, then `python3 -I build_seats.py seats.csv; PYTHONPATH=_code python3 build.py; python3 make_verdicts.py .; python3 baseline.py .` |

## Counts
326 setups seated (298 traded). Verdicts: **BAD 109, UNDECIDED 18, GOOD 2**, NO_REPS 169, NO_TRADES 28 -> 129 setups
have a verdict. GOOD = GEN-261029-06-...-LATE-QQQltm0p3-t1s1-short (test part) and ST3-rsi5up-short-pm-t1s1-FD (fit
part). Lenient: POS 8, MIXED 12. Split: fit 223 setups (BAD 74 / UND 11 / GOOD 1), test 103 (BAD 35 / UND 7 / GOOD 1).
**GOOD is too small to train or test a "find winners" classifier on; tracks should frame the target as BAD vs
not-BAD (109 vs 20) or as a continuous forward-R prediction, and must quote the uncertainty on 20 / 2 setups.**

## Baseline (what an accelerator has to beat)
- Time to verdict: the reps gate (15 active, 30 trades) is the binding constraint: median **21 calendar
  seat-sessions** from first seat (q25 16, q75 31; BAD 19, UNDECIDED 24.5, GOOD 37). The 169 NO_REPS setups have sat a
  median 24 seat-sessions with 6 active (0.29 active per seat-session) -> projected ~52 seat-sessions to reach 15 active.
  GEN setups: placed 0 sessions after generation (median), first trade after 4, reps after 34 (only 31 of 154 got there).
- Real exits: 143 setups moved testing -> Graveyard after a median 20 testing seat-sessions (9 active); 89 of them
  are eventual BAD, 49 had no verdict yet.
- Waste (testing accounts, Graveyard excluded): 7,985 seat-sessions; 35.6% held by eventual-BAD setups, 8.1% by BAD
  setups AFTER their reps were met; 58% of all seat-sessions were silent (no trade). Eventual-BAD setups took 57.8% of
  testing-account trades (-3,850R), -915R of it after the reps were met. Arena period (12-02..12-21): 20.3% BAD, 61.7% silent.
- Throughput (arena period, 14 sessions): 176 seated testing setups / session, 67 active; 54 setups reached the reps
  gate (19.3 / week: 43 BAD, 9 UNDECIDED, 2 GOOD); 57 new setups seated. Before 12-02: 75 reached the reps (66 BAD, 9 UND).
- Compute: generator ~14 min per run (0.27 s per screened spec, ~1.4 min per pick; GEN-FILL-1221 4.6 min per placed
  setup); Setup lab scan ~29 min; primary-candidates 2.4 min; eod < 1.5 min; the live session is ~10 jobs x ~7.4 h
  (~22 runner-min per seat-session). Compute is not the bottleneck: the market calendar is. bench10 / 2-year backtest
  timings are not logged anywhere.
- Naive early read (in-sample on the 129 verdicted setups, NOT an accelerator, no hold-out): "BAD if avg R <= 0 and
  w/o best day <= 0 after k active sessions" catches 81/109 BAD at k=3 but wrongly flags 8/20 non-BAD (1/2 GOOD);
  k=8: 89/109, 9/20; k=12: 98/109, 3/20. This is the bar a firm early-kill rule must beat on the held-out split.

## Known limits
- Survivorship: verdicts exist only for setups that reached 15 active sessions; 169 are still unlabelled.
- Seat roster: setups/<date>.json missing for primary 10-06 (44 inferred rows); benched lists were always empty.
- Footrace's own active-day count differs slightly (RW7: 50 vs 48 here; trades and R match exactly).
- What-if R has no costs; shadow R has fill-B costs. Never add either to Live.
