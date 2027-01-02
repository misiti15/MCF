Educational only — not financial advice

# KQ-20 Error bar for avg R per lot — BUILD (shared inputs; nothing scored)

Run 2027-01-01-22 KQ, lane Q, area KQ-20. Built 2027-01-02 from the pre-registration committed at `61e69d1c`.
**Build only.** What was computed: lot counts, session counts, per-session sums (lots, sum of R, sum of R²), match
rates against earlier builds, and file hashes. **No interval, standard error, t, false-alarm rate, window average,
variance share or rule 38 column was computed, printed or looked at. Configurations scored: 0.** The one R figure
printed is the 11-25 session total (−1,202.41R), a published anchor already re-read in `DATA.md`. Research only: no
setup, exit, rule, config, account, ledger or backlog entry is touched.

Source of every row: **Live** (journal run 1, kind `paper`, closed lots), **R after LR8 costs** (`mcf.costs.cost_r_lr8`;
journals never rewritten). Pool: **arena** = `graveyard == 0` (Testing A-H + Setup Generator, one pool). No Shadow,
Session replay or 2-year source. No Alpaca / MarcoFlow call, no bars. Locked block 2024-11-01..2025-02-28: not
touched (every input starts 2026-10-06; checked).

**Rule-change note (carried on every table of this run):** ARENA rulebook from session 12-02 (−2R per-setup stop on
closed R in every arena account, 400 slots, SHOCK-V, 26 setups moved) is inside W-ALL and W-KQ02; LR8 cost basis
applied to the whole window (booked from 11-12, re-costed before); stacking / full-day windows 10-12..10-14; −2R
per-setup stop on / off by account 10-20 / 10-23 / 10-29; burst brake 11-23 (11-25 happened with it on); HALT-SCALE
12-03; Friday Graveyard moves 12-07 / 12-14 / 12-21. Half days 11-27 and 12-24. Sessions 10-06..10-08 have
44 / 16 / 48 lots from one account.

## In plain words
1. Every method in the PREREG works from three numbers per session: how many lots, their total R, and the total of
   R squared. Those are now in one small file, `data/sessions.csv`, for the four windows.
2. The lot rows behind them are copied in slim form (`data/arena_lots.csv.gz`, 32,905 arena lots) so the run stands
   alone.
3. The panel matches every earlier build: the same lots as KQ-16's and KQ-02's files and as a fresh rebuild from the
   journals with the cost model; the same lots per session as KQ-02's and KQ-10's session tables.
4. All 50 build checks pass. Nothing was scored.

## 1. Files

`RUN = research/kestrel/runs/2027-01-01-KQ-lot-avg-error-bar` (all in git, 0.33 MB together).

| File | Rows | sha256 | What |
|---|---|---|---|
| `RUN/data/sessions.csv` | 179 = 61 + 40 + 21 + 57 | `768795d37cbecc22177759a19172d157f634b80d4c151782218b10c8f0746fba` | per window and session: lots, sum R, sum R² (the only input the methods need) |
| `RUN/data/arena_lots.csv.gz` | 32,905 | `b2729cb54665381837b8e08976c3b4645a051068cf8e303de04bc8ff851e0262` | slim arena lot rows, 61 sessions (gzip written with mtime 0: the hash is reproducible) |
| `RUN/data/hashes.txt` | | | input and output hashes |
| `RUN/data/build_log.txt` | | | every check of section 3, as printed |
| `RUN/code/build_sessions.py` | | | the build (about 3 s) |
| `RUN/code/load.py` | | | loader with hash and count asserts |
| `RUN/code/robust_copy.py` | | | copy of `mcf/analytics/robust.py` (rule 38 columns: `day_t`, `wo_top_days`), taken from KQ-16's copy; not run here |

Inputs (committed by earlier runs, frozen by the PREREG, hashes checked by the build):
- `research/kestrel/runs/2027-01-01-KQ-setup-mix/data/study_lots.csv.gz`, sha256 `31a34cc3…854da` → W-ALL, W-PRE, W-POST.
- `research/kestrel/runs/2026-12-28-KQ-shared-day-t/data/lots.csv.gz`, sha256 `9e6fa7b6…f1546`, filter `dup == 0`
  → W-KQ02 only (reproduction anchors T1-T3).

### Schema of `data/sessions.csv`

| Column | Type | Meaning |
|---|---|---|
| window | str | `W-ALL` (61 sessions, 2026-10-06..12-31), `W-PRE` (40, ..12-01), `W-POST` (21, 12-02..), `W-KQ02` (57, ..12-24) |
| date | str | session = ET date of the entry fill, `YYYY-MM-DD` |
| n | int | n_d: arena lots entered in the session (counted once) |
| T | float, 10 decimals | T_d: sum of `r` over those lots (Live, R after LR8) |
| Q | float, 10 decimals | Q_d: sum of `r²` (not needed by any registered formula; kept as the PREREG lists it) |
| arena_era | 0 / 1 | 1 = session on or after 2026-12-02 (ARENA rulebook) |
| half_day | 0 / 1 | 1 on 11-27 and 12-24 (13:00 close) |
| weekday | str | Mon..Fri |
| n_accts | int | arena accounts with a lot that session (description only) |
| n_setups | int | arena setups with a lot that session (description only) |
| largest | 0 / 1 | 1 on the window's largest session by lots (11-25 in W-ALL, W-PRE, W-KQ02; 12-17 in W-POST) = the session the registered k-split counts |
| src | str | `study_lots` (r at 5 decimals) or `kq02_lots` (W-KQ02: KQ-02's own file, r at 4 decimals) |

Rows are in window then date order. W-PRE and W-POST rows are the same sessions (same n, T, Q) as in W-ALL; the
window column only saves the analysts a filter.

### Schema of `data/arena_lots.csv.gz`

`date, acct, id, strategy, side_lbl, arena_era, r` — one row per arena lot; `acct + id` unique; `acct` = internal
account key (primary = Testing H, testing = Testing G, testing2, explore1, livelab, testingd, testinge, testingf,
gen); `strategy` = setup id; `r` = trade R after LR8 costs, 5 decimals. Sorted by date, acct, id. Not needed by any
registered method (they run on `sessions.csv`); it is there for the rule 38 line of PREREG section 6 item 5 and so a
reader can re-derive `sessions.csv`. No setup, account or side figure belongs in this run's results (PREREG 11.4).

## 2. How to load

```python
import sys
sys.path.insert(0, "research/kestrel/runs/2027-01-01-KQ-lot-avg-error-bar/code")   # or the absolute path
from load import window, regular_sizes, lots
n, T, Q, dates = window("W-ALL")      # numpy int64 / float64 arrays in date order; "W-PRE", "W-POST", "W-KQ02"
reg = regular_sizes()                 # the 60 W-ALL lot counts other than 11-25, date order (made-up cells 5-8)
L = lots()                            # pandas frame of the slim lot rows
```

or directly: `s = pd.read_csv(RUN + "/data/sessions.csv"); s[s.window == "W-ALL"]`.

`load.py` asserts the two file hashes and the registered counts on every call.

## 3. Checks (all in `data/build_log.txt`; 50 of 50 pass)

| Check | Result |
|---|---|
| Input hashes equal the PREREG's | both equal |
| Row counts | study_lots 49,368; KQ-02 lots 47,843 raw / 47,822 with `dup == 0` (as in `DATA.md` and KQ-16's `BUILD.md`) |
| Locked block 2024-11-01..2025-02-28 | 0 rows in either input (dates 2026-10-06..2026-12-31 and ..2026-12-24) |
| Nulls | no null / inf `r` |
| Duplicates | `acct + id` unique (study_lots); `lot_id` unique (KQ-02); 0 rows share the duplicate key setup \| symbol \| date \| HH:MM (the 21 Testing H / Testing G duplicates were dropped upstream) |
| Cost basis | `r < r_gross` on all 32,905 arena lots (a cost is taken off every lot); lots to 12-24 match KQ-02's panel one to one (31,831), max abs R difference 0.00005 (5 vs 4 decimals) |
| Fresh rebuild from the 10 journals with `mcf.costs.cost_r_lr8` (scratch `$S/out/lots.csv.gz`, sha256 4a862592…, built in the DATA stage) | 49,368 of 49,368 lots in both; date and Graveyard flag equal on all; max abs R difference 0.00005 |
| Window counts (PREREG T1, counts part) | W-ALL 61 / 32,905; W-PRE 40 / 24,865; W-POST 21 / 8,040; W-KQ02 57 / 31,831 |
| Sessions per regime | W-ALL 40 pre-ARENA + 21 ARENA-era (24,865 + 8,040 lots); W-KQ02 40 + 17 (24,865 + 6,966); W-PRE 40 + 0; W-POST 0 + 21 |
| Half days | 11-27 (W-ALL, W-PRE, W-KQ02) and 12-24 (W-ALL, W-POST, W-KQ02); flags equal KQ-02's `sessions.csv` |
| Missing sessions | weekdays 10-06..12-31 with no session: 11-26 and 12-25 only (holidays) |
| 11-25 anchor | 2,278 lots, −1,202.41R (bar ±0.05 of −1,202.4); the largest session of W-ALL, W-PRE, W-KQ02 |
| vs KQ-02 `sessions.csv` (57 sessions) | lots equal on all; session sum R within 0.0025 |
| vs KQ-10 `setup_session.csv` (61 sessions) | lots equal on all; session sum R within 0.0005 |
| W-ALL vs W-KQ02 on the 57 shared sessions | lots equal; T within 0.0019 (4- vs 5-decimal r) |
| Regular sizes for cells 5-8 | 60 sessions, mean 510.45, mean square 329,063.8 (PREREG section 5: 510.45 and 329,064) |
| Round trips | `sessions.csv` re-read equals the frame to 1e-9; `arena_lots.csv.gz` re-summed equals `sessions.csv` W-ALL to 1e-8 |
| Same output under numpy 2.5.3 and 2.6.0 | both file hashes identical |

One tolerance was set wrongly at first and corrected, stated here: the comparison of session sums with KQ-02's
`sessions.csv` was written with 0.001 and read 0.0025 on the largest sessions (KQ-02's table summed unrounded R; its
lots file stores 4 decimals, up to 2,278 lots a session). It is now 0.01. It is a build cross-check, not a PREREG
check, and no registered tolerance moved.

Descriptive counts (arena, W-ALL): sides short 16,903 / long 16,002; 316 setups; 9 arena accounts; lots per session
min 16, median 469, max 2,278; sessions with ≥ 1,000 lots: 10-13 (1,036), 11-17 (1,178), 11-20 (1,089), 11-25
(2,278). W-PRE median 581; W-POST min 143, median 414, max 607 (12-17); W-KQ02 median 472.

**Not done here, left to the analysts as registered:** the R parts of T1 (W-KQ02 θ̂ −0.141, W-PRE θ̂ −0.173) and
T2-T8. They are statistics of the scored estimand, so the build did not compute them.

## 4. Rebuild

From the worktree root (3 s; numpy + pandas only):

```
python3 research/kestrel/runs/2027-01-01-KQ-lot-avg-error-bar/code/build_sessions.py [path to a fresh lots.csv.gz]
```

It rewrites the four `data/` files and exits 1 if any check fails. The optional argument adds the cross-check against
a fresh journal rebuild; to make that file from nothing (about 30 s, no bars, no Alpaca calls) follow `DATA.md`
section 3 (journals fetched read-only into scratch, code branch cloned into scratch, `build_panel.py`).

## 5. Python environment

```
S=/tmp/claude-0/-home-user-MCF/1eff6e13-5dc6-5c9d-a32f-a4255dd6a3e1/scratchpad/kq-scratch
pip install -q --target $S/pylib scipy        # already there: scipy 1.18.1 (brings numpy 2.6.0)
PYTHONPATH=$S/pylib python3 script.py         # Python 3.13.18, numpy 2.6.0, pandas 3.0.5, scipy 1.18.1; 4 cores, 15 GB
```

- Without `PYTHONPATH` the session Python has numpy 2.5.3 and pandas 3.0.5 and no scipy. **Use the `PYTHONPATH` line
  for every scored script and for the T8 rebuild**, so both builds draw with the same numpy (T8 compares real-data
  ends at 1e-6 with the same seeds). One probe draw (`default_rng(SeedSequence([2027010122, 1, 0, 0])).multinomial`)
  was identical under 2.5.3 and 2.6.0; that is one probe, not a guarantee.
- Checked: `scipy.stats.t.ppf(0.975, df)` gives 2.0003 / 2.0227 / 2.0860 / 2.0032 at 60 / 39 / 20 / 56 df, as the
  PREREG section 3 lists.
- No pyarrow, statsmodels, numba or matplotlib. `mcf` is not needed by any scoring script.

## 6. Caveats for the analysts

1. `W-KQ02` rows come from KQ-02's own file (r at 4 decimals); the other windows from KQ-16's file (5 decimals). On
   the 57 shared sessions T differs by at most 0.0019R. Use `W-KQ02` for T1's −0.141 and for T2 / T3 (cells 9, 10).
   For the W-PRE anchors (θ̂ −0.173, t −4.33) either source is inside the tolerance; the `W-PRE` rows are the ones
   the calibration cells and bands use.
2. T and Q are stored at 10 decimals. Use the stored values (do not re-sum lots) so both builds start from
   bit-equal inputs.
3. Regular sizes for cells 5-8 are the 60 W-ALL counts other than 11-25 in date order (`regular_sizes()`); the PREREG
   does not fix the order, but a seeded draw "with replacement from the 60 counts" depends on it: date order is the
   order to use in both builds.
4. Three sessions (10-06..10-08) have 44 / 16 / 48 lots from one account; they stay in (PREREG section 2).
5. Half days and tiny sessions are flagged, never dropped or re-weighted.
6. The arena pool is one pool: no account, setup, side or family figure is to be printed from `arena_lots.csv.gz`.
7. Sessions are not exchangeable across 12-02 by design; W-ALL is a labelled pool of two rulebooks (KQ-21 owns the
   stratified read). W-POST carries no calibration claim.
8. Scratch (`$S`, 1.2 GB of 4 GB) is not needed for scoring except `$S/pylib`.

Educational only — not financial advice.
