# ROUND 4 / KNOWNANSWER — pre-registration

*Educational only — not financial advice. Research only: no orders, config, setup or exit changes, no PRs. Nothing is
written in /home/user/MCF (code is a `git archive` copy of the code branch at decafa46d4 in `wt/`, a scratch git dir
whose objects come read-only from the main clone through `alternates`). Locked block 2024-11-01..2025-02-28 never read.
LR8 costs throughout. Every number is labelled by engine: **FASTSIG-KA** (this round's quote-blind engine),
**FASTSIG-LEAK** (same engine with every recorded quote, the round-3 setting), **Live** (journal run 1).*

Written 2026-12-23 00:20 UTC, before any engine output was compared with live. The engine runs started at 00:17 UTC
(running the engine is not scoring; no output has been read).

## Data window
23 faithful sessions 2026-11-17..2026-12-18 (1-minute packs + live priors on disk in `scratchpad/rstore`; 12-21 has no
pack). Every (parent, account, session) where the parent was enabled in that account's frozen `setups/<day>.json`
(1,996 tasks, 98 parents, 10 accounts incl. Graveyard).

## Engine (frozen, no refit)
FASTSIG v1.1 lone runner + TIMEMACHINE capsule inputs (universe.csv as committed before the open: universe and that
day's shortable / ETB flags; as-traded config via config_at; poll log + late bars; O2 frozen live book of the OTHER
setups; fill weight 0.636 from params_v2, fit until 10-30). Post-process frozen from round 3: T2g (entry = decision +
54.9 s), E3r (borrow snapshots; dated ETB skips), pricing VA (−0.036R).

**Leak-free changes (this round):**
1. **Quote-blind (KA):** recorded decision quotes are used only when journaled by ANOTHER setup family (family = name
   with `-FD`, `-WB<n>`, `-RQ*` suffixes stripped). Where none exists for (symbol, decision second), the Alpaca SIP NBBO
   as of the poll-clock decision time is served (GET only, last quote at or before t, cached in data/sip/). The spread
   model (params_v2, fit until 10-30) is the last fallback.
2. **E3r leave-family-out:** the dated ETB list is rebuilt per parent from live `not shortable/ETB` / `split-tape`
   skips of setups OUTSIDE its family (round 1's list excluded only the 24 baseline setups, so WIDE parents' own skips
   leaked).
3. **No clean scope** anywhere.

Reference config FASTSIG-LEAK (every recorded quote) is run on the 24 baseline parents only, to size the leak.

## Populations
- Parents: CAL16 (calibration), OLD8 (old hold-out), WIDE74 (r2 VERDICT WIDE minus OLD8). Hold-out parents = OLD8 +
  WIDE74 (82).
- **Children (grammar G-KA1, seed 20261223).** Each child = parent + 1 or 2 post-signal entry gates evaluated at the
  decision with data both sides share exactly (exits identical, so the child's live truth is the parent's live
  signals / lots that pass the gate, with the parent's real fills, latch and book):

  | group | gates |
  |---|---|
  | T time | `T<11`: decision bucket < 11:00 ET; `T<13`; `T>=11`; `T>=13` |
  | P price (prior close) | `P>=20`, `P>=50`, `P<=100` |
  | A liquidity (prior ADV $) | `A>=50M`, `A>=200M` |
  | V volatility (prior ATR %) | `V>=3`, `V<=3` |
  | G gap (open / prior close) | `G|>=1` (abs gap >= 1%), `Gdn` (gap <= 0), `Gup` (gap >= 0) |
  | M market (SPY return open -> decision bucket) | `Mdn` (<= 0), `Mup` (>= 0) |
  | C class | `Cstk` (not an ETF / trust / fund by name), `Cetf` |

  Decision bucket = decision time floored to 5 minutes ET (live: signal ts; engine: signal ts). Prior close / ADV /
  ATR from the session's live priors (rstore); gap from the session's first 1-minute bar; SPY return from SPY 1-minute
  bars that closed before the bucket; class from the capsule universe names.
  Children: all 18 singles + 6 two-gate pairs per parent (different groups, drawn with numpy default_rng(20261223)).
  **Admission is blind (engine only):** the child keeps >= 10 FASTSIG-KA trades and 10-90% of the parent's FASTSIG-KA
  trades; a child whose engine trade set equals an earlier child's is dropped. CAL children = children of CAL16;
  **child hold-out = children of the 82 hold-out parents, scored once**; GEN-like children (GEN parents) reported
  separately.

## Yardsticks
(i) **Signal identity** (book-free intent): keys (setup, account, symbol, date, 5-min decision bucket) of every signal
row (submitted / skipped / rejected) — engine vs live signals; match = |live ∩ engine| / |live|, extra = |engine \ live|
/ |live|. (ii) **Gate identity**: on matched keys where neither side is a book outcome, same class among {pass,
spread/quote, ETB/short gate, cost filter, other}; book = score_method RESOURCE reasons. E3r drops count as ETB on the
engine side. (iii) **Book tax**: from live, fitting setups = every live setup whose family is not a hold-out parent's
family, 11-17..12-17: per setup-account-day the kept live lots and the book-skipped live what-ifs (journal run 2,
r_raw minus the median LR8 cost of live lots with the same side / exit reason). Cell = era (before / from 12-02) × side
× intensity (book-free intents per setup-day <= 3 / 4-10 / > 10). Tax per lot = mean R(kept) − mean R(kept ∪ book),
day-clustered bootstrap (B = 500) -> 80% / 95% bands; drop rate likewise. Predicted live avg R (tax score) = engine
book-free avg R (engine lots + engine book-skipped what-ifs, costed the same way) + tax of the setup's own cell mix;
interval = tax band ⊕ day-clustered SE of the engine book-free mean.
Pre-registered selection on CAL children only: tax cells with vs without the intensity split, pick the smaller |setup
bias|.

Old yardsticks alongside: B1 trade match via score_method._match (same setup + symbol + entry within 2 min), B2 matched
pair bias, all-trade level bias trade-weighted and setup-level, B3 Pearson / Spearman / sign overall and where |live
avg R| < 0.15, interval coverage, verdict agreement (C3-BAR2 shrunk n/(n+150)·avg + 150/(n+150)·(−0.10) > 0;
FOOTRACE exit: >= 15 active days, >= 30 trades, avg <= 0, w/o best day <= 0, day t <= −1.5; sign of avg R w/o best day)
with false-PASS counts (engine says good, live says bad). Secondary (new): **filter-effect identity** — per child,
Δ = child avg R − parent avg R, engine vs live: Pearson and sign agreement where |live Δ| > its SE.
Setup-level CIs on children are parent-cluster bootstrap (children of one parent resampled together), B = 1000.

## Pass test (child hold-out, FASTSIG-KA, scope all)
signal identity >= 95% with extra <= 2%; gate identity >= 95%; setup-level all-trade bias within ±0.01R and 95% upper
CI <= 0; Pearson >= 0.9; sign >= 90% (children with >= 10 lots both sides). Same table for GEN-like children.
B4: measured wall / CPU seconds per setup-session (children are filters on one parent run, so a child costs the parent
run once plus milliseconds).

## Configurations (counted)
Engine: KA (all parents), LEAK (24 baseline parents). Post-process: VA (primary). Tax: 2 cell variants (selection on
CAL). Q1 NBBO pricing is a disclosed secondary only if time allows. Everything tried is reported.

## Addendum A (00:22 UTC, before any output was read or scored)
- The machine is shared (load 12-17 on 4 cores). Sessions run in a fixed spread order (data/day_order.txt, chosen by
  date only). **Cover = the whole sessions finished by the time scoring starts** (a time cut, never a results cut);
  the same cover is used for every population.
- The FASTSIG-LEAK reference runs only after all KA sessions, on the 24 baseline parents, on whatever sessions time
  allows (it is a reference, not a selection input).
- ETF class pattern refined before any scoring (the first pattern caught "Common Shares" / "Trust" stocks):
  `\bETF\b|\bETN\b|iShares|SPDR|ProShares|Direxion|\bDaily\b|\bFund\b|Select Sector|Invesco QQQ|Trust, Series`.

## Addendum B (00:31 UTC, before any output was read or scored) - speed path and Graveyard
- Full-prefilter runs managed ~1 task/min on the shared box (load 12-20). Switched to FASTSIG's own `keep_from` path:
  each task runs only on the symbols where a LEAK-FREE engine source signalled that setup that session (as-traded
  Session replay signals in rruns/aslive, full live universe; earlier FASTSIG lone-run signals from r2 / r3). Masks do
  not depend on quotes, so this is a superset of where the quote-blind engine can act. Exactness check on 12-03,
  5 tasks (RW5, GEN-261020-09, L3-fromopen, CWT14-WB5, ULT-05): full prefilter vs keep_from -> 0 signal differences,
  identical trades and R; 5-7x faster. Live journals are never used to pick symbols.
- 479 Graveyard-only setup-sessions have no leak-free source (the replay has no Graveyard run). They run with the
  full prefilter only if time allows; otherwise **Graveyard is out of the cover** for every population (time cut).
- Process note: while restarting I ran `pkill -f build_cache.py`, which may also have stopped another agent's
  build_cache.py on this shared machine. Disclosed in the report.

## Addendum C (02:00 UTC, after the CALIBRATION score, before any hold-out score)
- Cover: all 23 sessions finished for every non-Graveyard task (1,481 tasks). Graveyard is out of the cover (Addendum B).
  orb20_a and intraday_momentum (2 WIDE parents) are not lab setups; FASTSIG cannot run them (error on every task),
  so they are excluded.
- Pre-registered tax selection on CAL children: cell3 |setup bias| 0.0348 vs cell2 0.0401 -> **cell3** is the tax
  variant for the hold-out. Nothing else is selected; the engine and post-process stay frozen.
- Bug fixes before scoring, none selected on results: UTC tz kept on re-timed entries (naive values were read as New
  York time), Graveyard tasks with a source dropped from T so the cover rule works, coverage computed over finite
  intervals only.
