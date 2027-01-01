Educational only — not financial advice

# KH-16 How much of the day's big down-moves can a short seller take? — FROZEN spec for the single HOLDOUT run

Written 2027-01-01 about 16:05 ET (market holiday) by the freeze + holdout stage, BEFORE any holdout row was read
by this stage. Source of every DEV number quoted here: **bar study on 2-year history bars**, DEV
2025-04-07..2026-05-21 (280 sessions, survivor-biased). Trade rows (lane C only): engine "bar study" (KH-04
bar-return event study with costs; short at the first bar open 09:51..09:55, 1R = 0.25 x atr14, 1R stop, exit at
+89 minutes; LR8 via `mcf.costs`, LR8-strict and "at the quote" beside). Not Live trades, not a 2-year backtest,
not a 2-year screen. Alpaca requests by this stage: 0. MarcoFlow: 0. Locked block 2024-11-01..2025-02-28 not read.

**In plain words (weak points first).**
1. All three analysts left a FROZEN spec and an importable scorer. No lane has to be rebuilt from the PREREG.
2. Lane A's and lane C's primary cells live on the 53 Live-tier holdout sessions and have **no DEV leg on their
   own tier**. Their DEV readings (2-year history bars) are: A1 5.05 points (on the 5-point null, under the
   10-point bar), C1 restriction-only 9.26 points (over the null, just under the bar). The holdout decides alone.
3. Lane B's DEV reading is a clean zero (B1 +0.0003 atr14, t 0.03, MDE 0.032 against the 0.05 bar) and **DEV
   supports neither sign**: S1's "same sign on DEV" clause can only be met nominally (+) and is failed by a
   negative holdout B1.
4. The proxy is not yet validated: row A15 (short-exempt volume ratio) is scored for the first time in the
   holdout run. Under 1.5 the best verdict in every lane is PROMISING.
5. Two rows have no DEV dry run because their tables exist only as holdout files: A8a-c (stored Live catalogue)
   and A15. Their code is written here from the analyst-A spec (section 6 items 11-12) and was exercised only on
   synthetic frames with the same columns.
6. **Two departures from PREREG section 9, both ordered by this stage's task, neither touching a definition:**
   the script is `code/freeze_holdout.py` (PREREG names `code/holdout_kh16.py`), and FROZEN.md plus the script
   are NOT committed or pushed by this stage before the run (the orchestrator commits). The hashes in section 2
   and the exclusive run marker `holdout/RUN_ONCE.json` stand in for the commit.
7. Everything is fixed below: rows, calls, statistics, verdict arithmetic, hashes. One run, no second try. A
   crash is fixed only if it is a plain bug, stated in HOLDOUT.md with before / after.

## 1. Check of the analysts (no holdout-derived choice)

- File reads: `analyst_a_ceiling.py main` opens `lists_dev.parquet`, `names_dev.parquet`, `sessions.csv` (asserts
  the date range); `analyst_b_stall.py main` opens `events_dev.parquet`, `pairs_dev.parquet`, `names_dev.parquet`
  (`--block` accepts only `dev`; asserts the date range); `analyst_c_capture.py load` refuses any file name that
  contains "holdout" and asserts the date range. The word "holdout" appears in the three scripts only in
  comments and in that refusal. **No breach found.** No `holdout/` folder existed before this stage.
- Panel files equal BUILD.md's hashes (section 2). The DEV and HOLDOUT copies of `names`, `lists`, `events`,
  `pairs` have identical column names and types (parquet footers compared, no row read).
- Nothing was fitted in this study. The rankers of lane C are KH-06's / KH-04's frozen weights, applied by the
  builder (columns `rdn950_rk`, `rdn1030_rk`, `kh04f_rk`).
- Configurations so far (DEV): A 56 (28 registered + 28 post hoc), B 42 (27 + 15), C 30 (14 PREREG rows in 18
  forms + M4 + 11 post hoc) = **128 scorings**. Not yet scored anywhere: A8a-c, A12's holdout leg, A14a-f, A15,
  the dated-flag forms of C1, C2c-d, C3, C4, C-T2, C-T3.

## 2. Hashes (sha256; re-verified by `freeze_holdout.py holdout` before any holdout row is read)

| file | sha256 |
|---|---|
| `PREREG.md` | `479060b715d68e3127a9e2e7a20a6e826852cf2b054fc8679666a9676f2ff816` |
| `BUILD.md` | `e94e5503355bfd370b06712192f88575b5d4fc1b891b02d042a9b2d064e86fc6` |
| `ANALYST_A.md` | `c6db5d69218dfdcf0020cb7c2d5b7f3f29253a01a78167626208448060009fa7` |
| `ANALYST_B.md` | `3bfbbaf73b9dec90388ab90f8a10cb0b49a495df84dcefc0c43807e2b1374a7d` |
| `ANALYST_C.md` | `2754ad0e9342519d7e909107d7f15e92312e72ccc241b073b0893b824d95bdd9` |
| `code/analyst_a_ceiling.py` | `fa7fd10a1ffc0d9a763ef0b72586280871889f67a94d50334564192c33a5257b` |
| `code/analyst_b_stall.py` | `1089416ac86f1a9981fc4ec5a1b3d79888d515b9566a1fe7cd0f6aa595f1f28f` |
| `code/analyst_c_capture.py` | `6ccc573d7ee21228f617c0418c30cdd3c64471f99d30449b8117fb51522c44be` |
| `code/build_kh16.py` | `a8de88db98ff3b6cd0f3989a84ca0545e3dd4825c3f3181b950f17630e1be3b6` |
| `analyst_a/dev_rows.csv` | `27d03da1fa239935abfb88a9e32597479132c02557be5faac5a66a25439eeee0` |
| `analyst_b/dev_rows.csv` | `dbbe622a69fe95806ef2f2ad9773dfd54d50563048f431c5398b27889bc3f583` |
| `analyst_c/dev_rows.csv` | `3120a6c1a4e43415da5cbe3f2395634f9eb987317e17184a10d1cb32658a1b49` |
| `analyst_c/dev_trade_rows.csv` | `961a4d6ccc51dc8dfb5be00a5a5af716ae4dfb76d989b025d44d5631ca30d517` |

Panel files (`/home/user/kh16-scratch/panel/`, bytes hashed, first 12 characters as in BUILD.md section 1):
`sessions.csv` `ac2989210df8`, `holdout_outcomes_names.parquet` `6e842b93bb0c`, `holdout_outcomes_lists.parquet`
`3ad64f294069`, `holdout_outcomes_events.parquet` `8dde41e093fa`, `holdout_outcomes_pairs.parquet`
`4024eb34634f`, `holdout_outcomes_plive.parquet` `cceb372a412c`, `holdout_outcomes_a15_shortvol.parquet`
`7964524ee6b7`. (`lowrec`, `paths` are not opened by the holdout script.)

`code/freeze_holdout.py`: its sha256 is appended as section 9, after the script was written and dry-run on DEV
files only and before the holdout run.

## 3. The one run: what `code/freeze_holdout.py holdout` does

```
PY=/home/user/kh16-scratch/venv/bin/python
$PY code/freeze_holdout.py dry       # DEV files only (+ synthetic frames for A8 / A15); writes to a scratch folder;
                                     # must reproduce the analysts' DEV rows; proves the code path runs
$PY code/freeze_holdout.py holdout   # ONCE: verifies section 2, takes holdout/RUN_ONCE.json (exclusive create),
                                     # reads the holdout files, writes holdout/*
```

**Sessions.** `sessions.csv` rows with `block == "holdout"` and `scored == True`: 141 expected (asserted), split
by `tier`: `2y` 88 (2-year history bars, to 2026-10-05), `live` 53 (Live session bars, from 2026-10-06). Every
frame is asserted inside 2026-06-01..2026-12-23. Live-tier sessions with a dated borrow snapshot
(`borrow_snap_date` not empty): 52 expected (2026-10-06 out).

**Lane A** (`import analyst_a_ceiling as A`):
- `A.score(li_live, nm_live, ses, label_tier="HOLDOUT, Live session bars", posthoc=False, borrow_col="borrow_ok")`
  → A1, A2, A3 (gated, primary tier), A4-A7, A9-A11, A13, A16, A14a-f.
- `A.score(li_2y, nm_2y, ses, label_tier="HOLDOUT, 2-year history bars", posthoc=False, borrow_col=None)`
  → **A12** = its A1 row; all its other rows printed beside, labelled survivor-biased, never pooled.
- Split of a counted row (analyst-A spec item 10): the first call repeated on the Live-tier lists without the
  sessions whose snapshot was built at or after 09:50 (`borrow_built_after_0950`; 4 expected); only its
  A14a-f rows are kept, named `A14a_ex0950` .. `A14f_ex0950`.
- **A8a-c** (`holdout_outcomes_plive.parquet`): rows with `good_session`, `in_pack` and a finite `pc`; sets `all`
  (A8a), `tradable` (A8b), `lite-1m` (A8c). Value = per-session share of rows with `blocked`, mean over sessions
  with >= 1 row (`A.ratio_row`, null 0), pooled beside. Beside each, as splits: rows with `before_0950` true
  (`_pre0950`) and false (`_from0950`). Rows dropped (no good session / not in the pack / no reference) counted.
  Label: Live list, Live session bars.
- **A15** (`holdout_outcomes_a15_shortvol.parquet`): rows with `good_session`, `in_pack`, finite `pc`,
  `short_volume` > 0. Per session E(group) = sum `short_exempt_volume` / sum `short_volume`; ratio =
  E(`proxy_restricted`) / E(others); sessions with >= 5 restricted names and E(others) > 0. A15 = mean of the
  per-session ratios (`A.stat_row`, scale 1, t taken against 1.0), pooled ratio (sums over the same sessions) and
  median beside. **Under 1.5 = "proxy unvalidated"**; fewer than 10 sessions = "proxy unvalidated" too.

**Lane B** (`import analyst_b_stall as S`): the frozen call of analyst-B spec section 7, once, on all 141
sessions: `rows, diag = S.score_block(ev, pr, nm, tiers=True)` → 27 rows with B20 as B20a (tier `2y`) and B20b
(tier `live`). Beside it, as tier splits of counted rows (PREREG section 6: "Tier on every holdout row"), the
same function with `tiers=False` on each tier's rows alone; those rows are named `<row>@2y` / `<row>@live`,
counted as extra rows, and decide nothing (S3 reads B20a / B20b of the main call).

**Lane C** (`import analyst_c_capture as C`; frames = `holdout_outcomes_names.parquet`, columns `C.COLS`, rows
`in_uliq`; `ses` indexed by session):

| call | sessions | `borrow_col` | tag | rows kept |
|---|---|---|---|---|
| **L** (primary) | Live tier with a dated snapshot, 52 | `"borrow_ok"` | `Live dated flag` | **C1**, C2a-d, C3, C4, C-T1, C-T2, C-T3, M4, C5 (`kinds={"C6": "skip"}`) |
| L-r (beside) | the same 52 | `None` | `Live restriction only` | C1, funnel, trade rows (no verdict) |
| **R** (K3) | 2-year tier, 88 | `None` | `2y restriction only` | C1 (K3), funnel; C6a, C6b, C7 for the 2-year tier |
| R-etb (beside) | 2-year tier, 88 | `"etb"` | `2y undated etb` | C1 stand-in, funnel, trade rows (undated flag, no verdict) |
| **P** | all 141 | `None` | `all restriction only` | C6a, C6b, C7 |
| P-live | Live tier, 53 | `None` | `Live-53 restriction only` | C6a, C6b, C7 |

**Outputs** (`holdout/`): `RUN_ONCE.json`, `manifest.json`, `run.log`, `rows_lane_a.csv`, `rows_lane_b.csv`,
`rows_lane_c.csv`, `trade_rows_lane_c.csv`, `per_session_d950_live.csv`, `per_session_d950_2y.csv`,
`counts.json` (every count and diag), `side_by_side.csv` and `side_by_side.md` (every registered row, DEV beside
HOLDOUT by tier), `verdicts.json`.

## 4. Verdict arithmetic as the script evaluates it (PREREG sections 7-8; nothing chosen after the run)

HOLDOUT bar for the 8 gated tests: **day-clustered t >= 2.50 AND carry t (Newey-West, 5 lags) >= 2.50**
(absolute values for B1 / B2). Any other holdout row is description; a "surprise" needs |day t| >= 3.2 and is
only a lead. The surprise list is printed for rows whose t is a test against a meaningful null (lane-B rows
except B23, A13, A14f, A15 against 1, M4, C7, trade rows); shares and counts have no such t.

- **Lane A.** P1 = Live A1 >= 10 and day t >= 2.50 and carry t >= 2.50 (null 5). P2 = Live A1 w/o best day > 5
  and w/o top 2 > 5 and best-day share (largest excess over the null / summed excess) < 50%. P3 = Live A10a >=
  7.5. P4 = A12 (2-year tier A1) > 5. P5 = A15 >= 1.5 on >= 10 sessions. PASS = P1-P5; PROMISING = P1 and any of
  P2-P5 fails; FAIL = P1 fails, worded "FAIL — small on this sample, a material cut not excluded" when the 95%
  interval's upper end reaches 10. A2 (secondary): same rules at its bar 15. A3 "holds" = Live >= +3, both t >=
  2.50, > 0 w/o best day and w/o top 2; else "not shown". INFRA: Live tier < 50 sessions; dated flag found for
  < 90% of Live D950 rows (Q2 rows only); A3 < 35 sessions.
- **Lane B.** Analyst-B spec section 7 item 8, copied in section 6 below (S1-S7, B2, INFRA). DEV sign of B1 =
  + (nominal: +0.00032, t 0.03).
- **Lane C.** K1 = Live C1 (call L) >= 10 and day t >= 2.50 and carry t >= 2.50 (null 5). K2 = w/o best day > 5
  and w/o top 2 > 5 and best-day share < 50%. K3 = call R's C1 mean > 5. PASS = K1-K3; PROMISING = K1 and one of
  K2, K3 fails; FAIL = K1 fails (same "not excluded" wording when the interval reaches 10). M4 = "holds" only if
  the per-session C-T2 − C-T1 (LR8, call L) is < 0 with |day t| >= 2.50; else "not shown". INFRA: < 35 sessions
  with a name in the C1 denominator; > 10% of top-50 events without a valid trade.
- **Cap.** A15 under 1.5 (or under 10 sessions): "proxy unvalidated", the best verdict in every lane is
  PROMISING.
- Run verdict = the three lane verdicts side by side, lane A first; never averaged.

**The 80 registered rows.** Lane A 39: A1, A2, A3, A4a-d, A5, A6a-c, A7a-h, A8a-c, A9a-b, A10a-b, A11, A12, A13,
A14a-f, A15, A16a-c. Lane B 27: B1-B27. Lane C 14: C1, C2a-d, C3, C4, C-T1, C-T2, C-T3, C5, C6a, C6b, C7. Every
other statistic row the script writes (second tier beside, tier splits, 09:50-state and cost-level splits,
restriction-only / undated forms, the ex-09:50 snapshot split, M4) is counted in `counts.json`
(`statistic_rows_written`) and is description. No DEV post hoc row is re-scored.

The three analysts' FROZEN sections follow, copied verbatim from `ANALYST_A.md` section 6, `ANALYST_B.md` section
7 and `ANALYST_C.md` section 8 (file hashes in section 2).

## 5. Lane A — copied from ANALYST_A.md section 6


Use `code/analyst_a_ceiling.py` unchanged: `rows, counts, ps = A.score(li, nm, ses, label_tier=..., posthoc=False,
borrow_col=...)` once per tier. `li` = the holdout lists file filtered to one tier; `nm` = the holdout names
file, same tier, columns `NAME_COLS`; `ses` = `sessions.csv`.

1. **Sessions**: the scored HOLDOUT sessions, split by `tier`: `live` (53) = the primary tier for A1, A2, A3 and
   the tier of A4-A7, A9-A11, A13, A16; `2y` (88) = row A12 (A1) with every other row printed beside, labelled
   survivor-biased. Never pooled across tiers.
2. **Rows kept**: list rows with `ref_ok` true; the others are dropped from numerator and denominator and
   counted. No fallback to `pc_min`.
3. **Per-session value** = sum of the numerator over the session's rows / sum of the denominator; the cell =
   the mean over sessions; pooled = total numerator / total denominator, printed beside. Points = x 100.
4. **A1** = sum of `S` over rows with `blocked` / sum of `S`, list `D950`. Null 5, bar 10.
   **A2** = sum of `S_after` / sum of `S`, list `D950`, `S_after` empty -> `S_after_any` (else 0). Null 5, bar 15.
   **A3** = among names with `in_uliq` and `ref_ok`: share with `dn950_rank` in 1..25 among `carry` names minus
   the share among the other names, per session; only sessions with >= 3 carried names. Null 0, bar +3.
5. **A4a-d** = share of D950 rows with `blocked`; and `blocked` with `state` = CARRY / OPEN-UNDER / INTRADAY.
   **A5** = share of ALL D950 rows with not `blocked` and `trip_in_move`; beside it the sum of their `S` and of
   their `S_after` over the list's sum of `S`.
6. **A6** on list `CAT`: early = `t0` < 20. A6a = sum of `S` of early rows / sum of `S`. REM = for early rows
   max(0, (`c950` − `f_lo950w`) / `atr14`) (empty = 0, not capped at S), for the other rows `S`. A6b = sum of REM /
   sum of `S` (beside: early rows only). A6c = sum of REM over rows with `r950` / sum of REM.
7. **A7a-f** = BLK and RSIZE as in 4 on `CAT`, `D950pct`, `W950pct`, size in atr14 units (`S`). **A7g-h** =
   RSIZE on `DAYDN`, `DAYDNpct` (`S_after`, fallback `S_after_any`; never `S_after_fwd`).
8. **A9a-b** = A1, A2 on rows with `common` true (sessions without such a row are left out, counted).
   **A10a / A10b** = A1 with `blocked_b995` / `blocked_b1005`. **A11** = A1 with `blocked_old`, plus the counts
   of `a11_trigger_changes`. **A16a / A16b** = A1 with `blocked_0800` / `blocked_1200`. **A16c** = A1's formula on
   list `U950` with its `blocked` column (the builder's full mirror state, carried-up names included).
9. **A13** = per session, the share of D950 rows with `blocked` minus the share of names (`in_uliq`, `ref_ok`)
   with `r950`.
10. **A14a-f** (Live tier, `borrow_col="borrow_ok"`; sessions with a snapshot = 52; OK = `borrow_ok` and
    `borrow_known`, unknown counts as not OK): a = share of D950 rows not OK; b = the same by `S`; c = share of
    rows `blocked` and not OK; **d = TAKE = sum of `S` over rows not `blocked` and OK / sum of `S`**; e = share of
    rows with `borrow_known` false; f = per session (>= 1 blocked row) the not-OK share among blocked rows minus
    among the others. Printed beside: the 4 sessions whose snapshot was built at or after 09:50 left out
    (a split of a counted row, counted in NOTES).
11. **A8a-c** (`holdout_outcomes_plive.parquet`; label "Live list, Live session bars"): rows with `good_session`,
    `in_pack` and `pc` present, sets `all`, `tradable`, `lite-1m` (one row each; `lite-5m` not scored). Value =
    share of rows with `blocked`, per session then mean, pooled beside; inside each set the rows with
    `before_0950` true and false are shown apart. Rows without a reference counted.
12. **A15** (`holdout_outcomes_a15_shortvol.parquet`): rows with `good_session`, `in_pack`, `pc` present and
    `short_volume` > 0. Per session: E(group) = sum of `short_exempt_volume` / sum of `short_volume`; ratio =
    E(`proxy_restricted`) / E(others); sessions with >= 5 restricted names. A15 = the mean of the per-session
    ratios, with the pooled ratio and the median beside. Under 1.5 = "proxy unvalidated" (best lane verdict
    PROMISING).
13. **Statistics** = `stat_row` in the script: n rows, sessions, mean, pooled, w/o best day (the largest session
    value removed), w/o top 2, best-day share (largest excess over the null / summed excess; for A1-A3 also the
    share of the plain sum), day-clustered t against the null (`day_t` formula of `mcf/analytics/robust.py`),
    carry t (Newey-West, Bartlett, 5 session lags, date order), 95% interval = mean +/- 1.96 x sd / sqrt(sessions),
    median, p10-p90, max.
14. **Verdict inputs** (PREREG section 8): P1 = Live A1 >= 10 and day t >= 2.50 and carry t >= 2.50; P2 = Live A1
    w/o best day and w/o top 2 > 5 and best-day share (excess) < 50%; P3 = Live A10a >= 7.5; P4 = A12 (2y tier
    A1) > 5; P5 = A15 >= 1.5. A3 "holds" = Live >= +3, t >= 2.50, > 0 w/o best day and w/o top 2.
15. No POST HOC row of section 4 is re-scored on the holdout (`posthoc=False`).

## 6. Lane B — copied from ANALYST_B.md section 7


**Code.** `code/analyst_b_stall.py`, sha256 `1089416ac86f1a9981fc4ec5a1b3d79888d515b9566a1fe7cd0f6aa595f1f28f`.
The holdout script imports it and calls, once:

```python
import analyst_b_stall as S
ev = pd.read_parquet(P + "holdout_outcomes_events.parquet")
pr = pd.read_parquet(P + "holdout_outcomes_pairs.parquet")
nm = pd.read_parquet(P + "holdout_outcomes_names.parquet", columns=["session", "symbol", "in_uliq", "ref_ok",
     "carry", "carry_up", "common", "atr14", "pc", "lo20", "rfrom", "o950x", "c1019", "c950", "c1554",
     "pd_low_ratio", "pd_high_ratio", "tier"])
rows, diag = S.score_block(ev, pr, nm, tiers=True)      # 27 rows; B20 printed as B20a (tier "2y") and B20b ("live")
```

No argument, constant or filter is changed. The pairs are the builder's (`build_kh16.match_pairs`, BUILD section
7 item 4); they are not re-matched. Definitions the function applies:

1. **Outcome.** `c_h` = (`o_next` − close column) / `atr14` on the down side, the negative of it on the up side
   (positive = the move continues). Close columns: 5 → `c5`, 15 → `c15`, 30 → `c30`, 60 → `c60`, close → `ccl`
   (15:54 bar). bp = the same difference / `o_next` x 10,000. `o_next` = open of the bar starting at the event
   minute + 1; an event with no bar there has no outcome (`o_next_any` is NOT used).
2. **Pair value.** Per X: `c_h`(X) − mean `c_h` of its controls (`ctl_rank` 1-3) that have an outcome. X is
   dropped (counted in `x_dropped_no_control_or_price`) when it has no control, no own outcome or no control
   outcome. Session value = mean over its X. Row value = mean of session values over sessions with >= 1 X.
   Pooled = mean over all X.
3. **Statistics** (`stat_row`): day t = `mcf/analytics/robust.py day_t` formula on the session values; carry t =
   Newey-West on the date-ordered session values, Bartlett weights, 5 lags; 95% interval = mean ± 1.96 x
   sd / sqrt(sessions); MDE = 2.49 x sd / sqrt(sessions). "Best day" of a two-sided row = the session adding most
   in the direction of the row mean's sign; w/o best day / top 2 drop those sessions; best-day share = that
   session's value / the sum of sign-adjusted session values (printed "n/m" when over 1 or the sum is <= 0).
4. **Rows.** B1 = `kind == "main"`, h 30. B3-B6 = h 5, 15, 60, close. B15 / B16 = X `common` True / False.
   B17 / B18 = `x_m` < 60 / >= 60 (09:50..10:29 / 10:30..15:00). B20 = by X `tier`. B21 = pairs where neither
   the X event nor the control event has `possible_halt`. B22 = `kind == "wide"`. B24 = `kind == "placebo"`.
   B25 = `kind == "mirror"` (up side). B26 = B1 session value − B25 session value on sessions that have both.
   B23 = among control rows entering B1, the share with `ctl_m` < control `t10` <= `ctl_m` + 30 (per-session
   mean; pooled beside). B27 = per X with >= 2 control outcomes: `c_30` of `ctl_rank` 1 − mean `c_30` of its
   other controls; session mean.
5. **Ladder B7-B12.** Events `side == "dn"`, `in_uliq`, `ref_ok`, not `carry`, `m` >= 20, `c_30` present, lines
   `0700`, `0800`, `0900`, `1000`, `1100`, `1200`; session mean of `c_30`; no matching, no upper minute bound
   other than the 30-minute close existing. **B13** = per session with all three lines present:
   c30(`1000`) − [2 x c30(`0900`) − c30(`0800`)].
6. **B2.** U-liq, `ref_ok`, `c950` and `c1554` present, `atr14` > 0. y = (`c1554` − `c950`) / `atr14`
   (bp over `c950`). Group A = `carry`; group B = 0.90 < `pd_low_ratio` <= 0.93. Sessions with >= 2 names in
   each. Session value = mean y(A) − mean y(B). Positive = bounce / stall, negative = continuation.
   **B14** = the same with A = `carry_up`, B = 1.07 <= `pd_high_ratio` < 1.10 (positive = the rise continues).
7. **B19** (`b19_pairs`; a reading of PREREG's one line, fixed here before the holdout). Base: U-liq, `ref_ok`,
   not `carry`, `atr14` > 0. X = 0 <= `rfrom` <= 20 (restricted at the 09:50 bar's open by today's own trip or
   an open under the line). Control = base name not restricted at 09:50 with 0.905 x `pc` <= `lo20` <= 0.93 x
   `pc`, same session, same `common` flag, another symbol. Match on the fall in atr14 units: X = 0.10 x `pc` /
   `atr14`; control = (`pc` − `lo20`) / `atr14`; caliper 25% of X's; the 3 nearest, ties A-Z; with replacement.
   Outcome = (`o950x` − `c1019`) / `atr14`, positive = the fall continues; pair value and session mean as in 2.
8. **Verdict arithmetic (PREREG section 8, lane B), as the script must evaluate it.**
   - S1: |B1 mean| >= 0.05 and |day t| >= 2.50 and |carry t| >= 2.50 (PREREG section 7), and sign(B1) equal to the
     DEV sign. **DEV B1 = +0.00032 atr14 (t 0.03): nominal sign +, stated as "DEV supports neither sign".** A
     negative holdout B1 fails the DEV-sign clause; a positive one meets it only nominally and must say so.
   - S2: `wo_best_day` and `wo_top2_days` have B1's sign; `best_day_share` < 0.50.
   - S3: B20a and B20b means both have B1's sign.
   - S4: (|B25| < 0.5 x |B1| or sign(B25) != sign(B1)) and sign(B26) = sign(B1) and |B26 day t| >= 2.0.
   - S5: sign(B1) x B24 < 0.5 x |B1|. S6: |B27 mean| <= 0.02. S7: sign(B21) = sign(B1).
   - B2: bar |mean| >= 0.10 with |day t| and |carry t| >= 2.50; same wording rules. DEV B2 = −0.0298 (t −2.09).
   - INFRA for B1: fewer than 300 X with a pair value, fewer than 60 sessions, or more than 30% of the main X
     events dropped (`x_dropped_no_control_or_price` / `main_x_events`). B2: fewer than 60 sessions.
9. **DEV legs to print beside the holdout rows:** `analyst_b/dev_rows.csv` (sha256 `dbbe622a69fe…`).
   Post hoc rows (`analyst_b/dev_posthoc.csv`) are NOT re-scored on the holdout.

## 7. Lane C — copied from ANALYST_C.md section 8


Call `analyst_c_capture.score_lane_c(nm, ses, borrow_col, tag)` (file hash above) on frames it loads itself with
`analyst_c_capture.COLS` from `holdout_outcomes_names.parquet`, rows `in_uliq` only, `ses` = `sessions.csv`
indexed by session. (`analyst_c_capture.load` refuses holdout files on purpose.) Three calls:

| call | sessions | `borrow_col` | rows it delivers |
|---|---|---|---|
| **L** (primary) | Live tier, scored, with a dated snapshot = 52 (2026-10-06 out) | `"borrow_ok"` | **C1**, C2a-d, C3, C4, C-T1, C-T2, C-T3, M4, C5 |
| **R** (K3) | the 88 holdout sessions on 2-year history bars | `None` | C1 restriction-only (K3), funnel without the borrow step |
| **P** (bound) | all 141 holdout sessions, printed by tier and together | `None` | C6a, C6b, C7 |

Shown beside, labelled, no verdict: call L with `borrow_col=None` (restriction-only on the Live tier) and the 88
2-year sessions with `borrow_col="etb"` for the trade rows (undated flag).

Definitions (as coded):
- Universe: `in_uliq`. Lists: `top50` = 0 <= `rdn950_rk` < 50; 10:30 leg = `in_e1030` and 0 <= `rdn1030_rk` < 50;
  KH04F = 0 <= `kh04f_rk` < 50. Down list: 1 <= `dn950_rank` <= 25 (10:30 leg: `dn1030_rank`).
- Room left: `dn950_left_atr` >= 0.25 (10:30: `dn1030_left_atr`); missing (no entry bar) = not in the denominator.
- Restricted at the entry = `r_e` (09:51..09:55 entry bar open; 10:30 leg `r_e1030`). `TAKEABLE` = `ref_ok` and
  not restricted and `borrow_col` true (unknown / missing flag = not takeable). No reference = out of the C1
  denominator and the funnel, counted.
- **C1** per session = 100 × (denominator names not `TAKEABLE`) / (denominator names), denominator = `top50` and
  D950 and `ref_ok` and room left; sessions with an empty denominator dropped (floor 35). Value = mean of
  sessions; day t and carry t (Newey-West, 5 lags) against the 5-point null; best-day share = largest session's
  excess over 5 / summed excess; pooled beside. K1: >= 10 points and t >= 2.50. K2: w/o best day and w/o top 2
  over 5; best-day share < 50%. K3: call R mean > 5.
- **C2a-d** = mean names a session (sessions with zero included) of: denominator / and not restricted / and
  borrow / and `common`. **C3**, **C4** = step d for their list (steps a-c printed as parts of the row).
- **C-T1** = `top50` and `shortable950` and `ts_valid`; **C-T2** = C-T1 and `common` and `TAKEABLE`; **C-T3** =
  the rest of C-T1, with its reasons counted (restricted / no reference / borrow). R columns `ts_R_lr8` (headline),
  `ts_R_strict`, `ts_R_quote`; `ts_gross_R` for scale only. Per row: n, sessions, avg R, mean of sessions, avg R
  w/o best day and w/o top 2 (sessions ranked by total R), best-day share (n/a when the total is <= 0), day t,
  carry t, stop rate; split by `S950`. M4 = mean over sessions of (C-T2 session mean − C-T1 session mean),
  "holds" only if < 0 with |day t| >= 2.50, else "not shown".
- **C5** = per session share of C-T2 events with `m_e` <= `t10` <= `m_e` + 89.
- **C6** base = `top50` and `ref_ok` and `m_e` >= 0 and `r_e` (all classes; borrow not used). C6a filled =
  `c6_hi1` >= `c6_thr` (missing bar = not filled); C6b filled = `c6_mfill15` >= 0. Per-session fill rate, pooled beside.
- **C7** = per session mean of (`c_me` − `c6_lo_after_fill15`) / `atr14` over C6b-filled names minus mean of
  (`c_me` − `lo_after_me90`) / `atr14` over unfilled names; signed, not clipped; sessions with both groups only.
- Post hoc rows of section 6 are not re-scored on the holdout.

## 8. DEV readings the holdout is set beside (bar study, 2-year history bars, 280 sessions)

| cell | DEV | n / sessions | w/o best day | w/o top 2 | best-day share | day t / carry t | bar |
|---|---|---|---|---|---|---|---|
| A1 BLK(D950) (DEV leg = A12's) | 5.05 points | 6,916 rows / 280 | 4.82 | 4.71 | 4.9% of sum | 0.13 / 0.10 vs 5 | >= 10 |
| A2 RSIZE(D950) | 6.72 points | 6,916 / 280 | 6.47 | 6.30 | 4.1% of sum | 3.38 / 2.72 vs 5 | >= 15 |
| A3 carry-over | +0.64 points | 5,208 carried names / 261 | +0.37 | +0.16 | 43% | 1.24 / 1.19 | >= +3 |
| B1 trip vs matched falls, 30 min | +0.0003 atr14 | 1,919 trips / 219 | −0.0050 | −0.0081 | n/m | 0.03 / 0.03 | abs >= 0.05 |
| B2 day 2 | −0.0298 atr14 | 5,223 carried / 269 | −0.0245 | −0.0193 | 18% | −2.09 / −2.66 | abs >= 0.10 |
| C1 restriction only (K3's form) | 9.26 points | 1,891 names / 276 | 9.07 | 8.92 | 4.9% | 5.60 / 4.65 vs 5 | >= 10 |
| C-T1 short form, LR8 (no verdict) | −0.080R | 10,581 trades / 280 | −0.087 | −0.093 | n/a | −2.87 / −2.79 | none |

Every DEV row is in `analyst_a/dev_rows.csv`, `analyst_b/dev_rows.csv`, `analyst_c/dev_rows.csv`,
`analyst_c/dev_trade_rows.csv`; the script joins them to the holdout rows by row name.

## 9. The holdout script (appended after it was written and dry-run, before the holdout run)

`code/freeze_holdout.py` sha256 `61ba644e626e106ddfc250385df63478fdcaeefeb2e388a968df9f3e110219d8`.

- Dry run (`freeze_holdout.py dry`, DEV files only, output in a scratch folder outside the repo; the last 53 DEV
  sessions stood in for the Live tier and the backward snapshot for the dated flag; A8 / A15 on synthetic frames):
  exit 0. Lane B's 27 rows on all 280 DEV sessions equal `analyst_b/dev_rows.csv` to 0.0 on every statistic;
  lane A's per-session BLK / RSIZE equal `analyst_a/dev_per_session_d950.csv` to 0.0 on 280 sessions; lane C's
  C6a / C6b / C7 on all DEV sessions equal `analyst_c/dev_rows.csv`. The dry numbers are a code check, not results.
- Two layout edits were made to this script after the first dry run and before the freeze (a "share of sum"
  column for lane A; P-live / A15 rows dated outside the holdout block are dropped and counted instead of
  asserted). No scorer call, row definition or verdict rule changed; the three lane tables were byte-identical
  before and after.
- No holdout row has been read at the time of writing. Holdout files were touched only as bytes (hashes) and
  parquet footers (column names and types).
