Educational only — not financial advice

# DISPATCH — KH-24 Stock-specific movers: the list without index clones

Run id 2027-01-02-02 KH (lane H, Move Hunt). Research only. Dispatcher step: claim + dedup + data plan.
**Nothing was scored and no data was pulled in this step (configurations scored so far = 0).**

## The question (REGISTRY row KH-24, as written 2026-12-30)
Rebuild the catalogue-style mover list after removing beta x SPY (or one row per underlying) and re-ask the
standing who-moves questions (09:50 and 12:00 recall@50, base rates) on it. Measurement, who only: no direction,
no trade, no gate.

Known beforehand (KH-05, research/kestrel/runs/2026-12-30-KH-afternoon-movers/NOTES.md, bar study, 2-year
history bars + Live session bars): 20% of holdout afternoon movers are not class-known common stocks (27% on
DEV); on 8 of 141 holdout sessions half or more of the list are index funds and their leveraged / inverse /
volatility twins (2026-06-09: 90%); the 12:00 list on class-known common stocks only scored A1 +5.45 points
(5,102 movers, 141 sessions, w/o best day +5.30, w/o top 2 +5.15, best-day share 4%, day t 9.4; post-hoc); the
fund flag misses unknown-class funds (UVIX, FNGU, NVDX).

**Why new:** every Move Hunt list so far ranks raw ATR moves with funds in. Nobody has measured who-moves capture
(recall@50 at 09:50 and 12:00, base rates) on a list whose moves have the market taken out and whose index
clones are collapsed.

**Plain-English mechanism to test:** on a strong market day the "biggest movers" list fills with the index and
its leveraged / inverse copies, which all say the same thing (the market moved). A list of stock-specific moves
should be harder or easier to forecast at 09:50 / 12:00 than the raw list, and the standing rates (repeat ratio,
noon gain) may be partly the index talking. Honest prior: the ranker's lift shrinks a little once clones are out.

## Rows skipped before KH-24 (all kept open)
| row | why skipped |
|---|---|
| KH-11, KH-12, KH-14 | already marked: need their forward sessions from 2026-12-28 |
| KH-13 | needs a session-hours logger first (ops / owner decision) |
| KH-17, KH-18, KH-19 | already marked: new sessions from 2026-12-28 (>= 40) |
| KH-21 | frozen on data to 2026-12-23, scored ONCE on >= 40 sessions from 2026-12-28; 4 exist (12-28..12-31). Annotated by this run |
| KH-22 | scored ONCE on >= 40 Live session-bar sessions from 2026-12-28; 4 exist. Annotated by this run |
| KH-23 | row ends "new sessions": KH-05 already read every session to 2026-12-23, so the same sessions would be a re-read; 4 new ones exist. Annotated by this run |

KH-08, KH-09 and KH-15 still read `claimed` (run folders 2026-12-31-KH-move-rich-days,
2026-12-31-KH-implied-vs-realised, 2027-01-01-KH-group-fund-shock exist): theirs, not touched.

## Dedup evidence
Searched for: index clone, de-cloned, stock-specific, idiosyncratic, residual, beta x SPY, market-removed,
market-adjusted, common stocks only, one row per underlying, leveraged twin.
Places: research/kestrel/REGISTRY.md, research/explorer/TOPICS.md, research/explorer/INDICATORS.md,
research/backlog.jsonl titles, research/ folder names and *.md bodies (grep -rliE).

| nearest prior | what it did | why it does not cover KH-24 |
|---|---|---|
| research/kestrel/runs/2026-12-30-KH-afternoon-movers/NOTES.md (KH-05) | one post-hoc row: 12:00 list restricted to class-known common stocks | fund flag only (misses unknown-class funds), no market removal, no 09:50 list, no base rates, post-hoc |
| research/kestrel/runs/2026-12-30-KH-repeat-movers (KH-04), 2026-12-31-KH-down-moves-up-days (KH-06) | raw ATR lists with funds in; beta-adjusted forward moves only as OUTCOMES | the list itself (the target) was never de-cloned |
| REGISTRY KQ-09 (done, kestrel/fable_review_1226), KM-12 (open), explorer TOPICS B26 (research/explorer/2027-01-01-B-market-share) | market taken out of setups' Live per-lot R | Live lots of existing setups, not the universe mover list |
| research/explorer/2027-01-02-B-intraday-beta/PREREG.md (B27, theirs, running) | which beta forecasts the afternoon beta (a hedge tool) | no mover list, no recall; useful input: its beta notes (40-day daily beta SE about 0.40 per stock) |
| research/explorer/INDICATORS.md I19 (open, theirs) | residual / peer readings at setup entries | entry readings inside setups, not list membership |
| research/pairs_1127, research/residmap_1127, research/movehunt_1209/sector-index/RESULTS.md (SX4), 13 backlog rows (lh-resmom-near, mh-1209-sx4, scout-1127-asymrev1..., scout-1127-midrev1..., scout-1230-stresscont1..., mech-1123-igr1...; parked / idea) | residual reversion / momentum / lone-mover TRADES | setups with entries and exits; none measures who-moves capture |
| REGISTRY KH-32, KH-36, KH-41 (open) | two-way names, fund twins reachable from the long side, entity map tool | neighbours with different questions; KH-24 may state what it needs from an entity map but does not build the tool |

Verdict: under half covered (no prior has the same mechanism AND population AND horizon; no settling verdict).
Not a rule-26 guardrail topic (a measurement: no gate, no book choice, no sizing, no day-type switch).
Not an Explorer queue row.

## DATA PLAN
**On disk now: nothing reusable.** The scratch folders of earlier runs (/home/user/kh04-scratch,
/home/user/kh05-scratch, /home/user/kh16-scratch, /home/user/kh20-scratch) no longer exist, and
/home/user/MCF/data holds only `marcoflow_export` and `universe.csv`. The bars must be re-fetched and reduced
again with the stored code. Alpaca / MarcoFlow requests needed: 0.

**Source (same as KH-04 / KH-05):** public release assets of the repo's bar packs, fetched by
`research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/code/build_kh03.py` (`list_assets`, `download`, footer
check, grid loader, LR8 helpers).
- **2-year history bars**: tags `bars2y-2025-03` .. `bars2y-2026-10` (sessions to 2026-10-05).
- **Live session bars**: tags `bars-2026-10` .. `bars-2026-12` (from 2026-10-06).
- Never open a `bars2y-2024-*` tag, a `1day` pack or anything dated 2024-11-01..2025-02-28 (locked block; the
  builders assert this on the footer before every read; earliest stamp read before was 2025-03-03).

**Code to reuse (import unchanged, do not write a new simulator):**
- `research/kestrel/runs/2026-12-30-KH-repeat-movers/code/build_kh04.py` (sha256 `1424a119b049...`): session
  table, daily features, universe E(s), `catalogue_raw` (the rebuilt 09:50 catalogue list CAT75, ranks 1-50 per
  side), the nine 09:50 facts, **`spy_betas` (prior-session beta per name, columns `beta`, `beta_n`)**,
  `load_classes`, `rank_desc`, `write_split`.
- `research/kestrel/runs/2026-12-30-KH-afternoon-movers/code/build_kh05.py` (sha256 `f3f346fa95eb...`):
  `cat_raw` (catalogue with the decision window as a parameter), `reduce_noon` (12:00 facts, AFT / AM / DAY
  lists), SPY minute grid in `spy/`.
- Rankers and scoring: `analyst_a_who.py` in both folders (recall@50, the logistic on the nine facts, KH-05's
  frozen 12:00 weights in `frozen/`), day-clustered t and carry t as there.
- Fund class / borrow: `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` (kinds STOCK, PLAIN
  fund, LEVLONG, inverse...; a December 2026 snapshot; about 14-15% of rows are names not in the file:
  `class_known` false). KH-20's entity files (`research/kestrel/runs/2027-01-01-KH-survivorship-bend/build/`)
  list duplicated companies (PSKY / SKYD, ECHO / SATS).

**What is new to build (small):** the market-removed move per name and window = raw move minus beta x SPY's move
over the same minutes (SPY minute grid is already reduced per session in `spy/`), in ATR14 units, then the same
top-25-per-side list on it; and a clone key (one row per underlying) for funds, which needs a rule for
unknown-class funds (e.g. measured beta / correlation to SPY or QQQ over prior sessions, known before the open),
to be fixed in PREREG before any score.

**Fetch and build time before (from the BUILD.md files):**
- KH-04: packs reduced in 6 minutes (4 shards), assemble 1 minute, checks 6 minutes; scratch 2.2 GB + 0.5 GB venv.
- KH-05: reduce 7 minutes (4 shards), second pass 4 minutes, assemble 1 minute, checks 5 minutes; 2.9 GB + 0.5 GB.
- So about 15-25 minutes end to end for a KH-05-style rebuild; 457 pack sessions, 451 good.
- Re-run recipe (scratch must be `/home/user/MCF/.kh_wt/.scratch_kh/`, never committed, under 5 GB):
```
C=research/kestrel/runs/2026-12-30-KH-afternoon-movers/code; S=/home/user/MCF/.kh_wt/.scratch_kh
python3 -m venv $S/venv && $S/venv/bin/pip install numpy pandas pyarrow pyyaml scikit-learn scipy; PY=$S/venv/bin/python
$PY $C/build_kh05.py list --out $S
for i in 0 1 2 3; do $PY $C/build_kh05.py reduce --out $S --shard $i/4 & done; wait
for i in 0 1 2 3; do $PY $C/build_kh05.py win --out $S --shard $i/4 & done; wait
$PY $C/build_kh05.py assemble --out $S
```
  A rebuild should reproduce KH-05's file hashes (BUILD.md section 1: `universe12` `82f9b17d506e`, `sessions.csv`
  `3fa9cb5f0d90`) and row counts (296,363 DEV / 164,756 HOLDOUT eligible rows before the 12:00 rule).

**Sessions (as KH-04 / KH-05):** 25 warm-up, 280 DEV 2025-04-07..2026-05-21 (100 fit / 5 purge / 175 score),
5 purge, 141 HOLDOUT 2026-06-01..2026-12-23 (88 on 2-year history bars + 53 on Live session bars).

**Cautions for the PREREG writer:**
1. The HOLDOUT block 2026-06-01..12-23 was already read by KH-04, KH-05, KH-06, KH-10, KH-16 and KH-20 on the
   RAW list. For KH-24 it is a second look at the same sessions with a new target, not an untouched holdout: say
   so, fix every definition (beta window, clone rule, list size) on DEV only, and score the holdout once.
2. Price basis changes at the tier seam 2026-10-06 (BITO, QID, RWM, SNDK; the registered 15-session price-break
   hold handles it); KH-43 (open) asks whether who-moves levels step there: report by tier.
3. Fund class is a December 2026 snapshot, not point in time; unknown-class names need a rule known before the
   open.
4. Beta is noisy per name (B27 note: SE about 0.40 on 40 daily returns): show results for at least the registered
   beta and a plain "SPY move removed with beta 1" check, both counted as configurations.
5. Who only: no entries, so no LR8 number is needed unless a trade form is added (then costs in, entries not
   before 09:50).
