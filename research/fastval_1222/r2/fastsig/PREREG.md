# FASTSIG (fastval round 2) — pre-registration

*Educational only — not financial advice. Research only: no orders, no config / setup / exit changes, no PRs, nothing
written in /home/user/MCF (a detached sparse worktree of the code branch lives in this folder, `wt/`, removed at the
end). Locked block 2024-11-01..2025-02-28 never read (store.check_dates refuses it). Written 2026-12-22 BEFORE any
score against live was computed.*

## Method (one setup at a time, no batching)
Stage 1 "lone, pruned" — the SAME live code path as Session replay (mcf/replay/harness.run_session, PaperRunner loop,
calibrated with livecal params_v2: live poll log + late bars, recorded quotes, fill weight, that session's
shortable flags), but for ONE setup and only the symbols it can act on:
1. config = the account's frozen as-live config of that session (harness.account_config as_live), every other
   setup switched off (the setup's own block unchanged).
2. symbol pre-filter: the session's live universe (pack universe ∩ live universe.csv, minus PTP denylist and the
   recorded earnings blackout, top_n pool computed on the FULL priors), then the setup's own cheap gates
   (min_adv, allow-list, gap prefilter, universe_ok), then the setup's own LabStrategy.generate on the whole-session
   bars (causal features; any qualifying bar inside its window). Kept = symbols with at least one hit, plus the
   setup's context symbols (SPY / QQQ) and pinned symbols.
3. run_session on those symbols only. Output = the lone ("book-free") trades; R after costs on the LR8 basis
   (same lot builder as r1/livepath/build_raw.py).
Exactness check (not a live score): the lone run's signals vs the full Session replay (rruns/aslive) signals of the
same setup / account / session; report diff counts.

Stage 2 pricing variants (frozen from round 1, nothing refit here):
- P0: the harness's own fills (livecal fill_w).
- P1: P0 minus the pairlearn constant 0.036R per trade (r1/pairlearn A1, fitted on calibration in round 1).
- P2: NBBO touch re-pricing of entries (decision + 30 s, k = 0) and flatten exits (15:55 + 57 s, k = 0.5 bps), the
  round-1 vendors fit (r1/vendors Q2_fit), quotes from r1/vendors/quotes.parquet plus new Alpaca SIP quote GETs
  where missing; lots without a quote keep P1's constant.
Live-tape transplant T (on/off): a stage-1 trade whose symbol + side has a live lot of ANY OTHER setup (all 10
accounts, own setup's lots hidden = leave-one-setup-out; own -FD/-WB twins also hidden) entered within 2 min takes
that real entry fill; the exit is re-marked from the same exit price / reason; R re-costed on LR8.
Coverage share reported per setup.

Stage 3 book overlay (on/off) on the FROZEN live book of the account that session: drop a lone entry when, at its
entry time, (a) the live account was halted (any live signal with reason halted / scaled loss limit / shock-v at or
before that time), (b) another setup of the same account held a live lot in the same symbol (twin / opposite side /
already in symbol), (c) live logged a slots / max-concurrent / lot-cap skip in that account within ±1 min. The -2R
setup latch and burst brake are the setup's own and are already applied inside stage 1 by the runner.

## Configurations (all reported) — 3 pricing × 2 transplant × 2 book = 12, each scored on calibration, scope all
and clean.

## Selection rule (calibration only)
J = match − extra on calibration / all; ties (within 0.5 point) broken by the smaller |all-trade trade-weighted
level bias|, never optimistic preferred. The chosen configuration is scored ONCE on the 8 hold-out setups (scope
all and clean). Comparison to the full Session replay per setup (|Δ avg R| ≤ 0.01R target) shown beside it.

## Coverage
Sessions 2026-11-17..2026-12-17 with a session pack and priors on disk (23), every non-Graveyard account-session
where the setup was enabled in the frozen config (cover = date + account), i.e. the same cover as the baseline
Session replay. The Graveyard is not replayed (no replay of it on disk to compare; its frozen configs are used only
if time allows, labelled).

## Bars
B1 match / extra (absolute; the step-1 ceiling of POLLTAPE is not computed here). B2 pass bar = all-trade level bias
(trade-weighted and setup-level), matched-pair bias shown beside it. B3 Pearson + sign agreement (and sign only on
setups with |live avg R| > 1 SE). B4 measured wall + CPU seconds per setup-session for a lone setup; pass target
< 10 s per setup-session and 60 sessions ≤ 1 h.

## Check across time
The frozen method (no refit) on sessions before 11-17 with packs on disk (10-28..11-16) if priors can be built
(needs daily bars; Alpaca GET only), under that period's frozen configs; labelled; otherwise say why not.

## Addendum 1 (2026-12-22, before any live score; engineering only, found by the exactness check against the full
Session replay — no live data used)
- Speed: the setup's mask runs on a per-session **frame store** (`build_cache.py`: the live code's own lab frame for
  every symbol with ADV >= 20M, float32 on disk, ~33 MB per session, built once per session and shared by every setup
  scored later). Symbols below 20M ADV fall back to the live code's frame build (slow: CWT09, min_adv 1M).
- Masks run stacked over all symbols only when a per-setup test on its first session with hits shows the stacked mask
  equals the per-symbol masks exactly; otherwise per symbol. (A first version decided this on 150 symbols with no
  hits and wrongly stacked NM-AR-AM: fixed; all stage-1 runs redone.)
- Breadth context (`breadth`, `breadth_open`; GEN-261019-10) is computed over the whole live watchlist in the
  replay; a pruned run would compute it over a handful of names. It now comes from a per-session breadth table over
  every symbol with priors (lab_context._breadth itself, setup-independent, cached in data/).

## Addendum 2 (2026-12-22, after the 12 pre-registered configurations were scored on CALIBRATION only; hold-out not
scored yet) — disclosed post-hoc variant
The post-run overlay O1 cannot add the re-entries a blocked entry would have freed (refire setups L3 / ULT / GEN
lose matches vs the full replay). Added variant **O2 = in-run frozen live book**: the lone run's own risk check also
sees the other setups' live lots of that account (opposite side held, lot cap at max_lots) and the account's live
halt time, so the runner's own retries / refires follow (fs_lib.book_hook). Same 3 pricing × 2 transplant = 6 more
configurations (18 in all). The selection rule is unchanged and runs over all 18 on calibration; the hold-out is
still scored once.
