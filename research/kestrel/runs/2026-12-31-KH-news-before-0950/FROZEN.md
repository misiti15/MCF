Educational only — not financial advice

# KH-10 News before 09:50 as a "who is in play" tag — FROZEN (written before any file under `locked/` is opened)

Run 2026-12-31-20 KH, lane H, area KH-10. Source of every number here: **bar study on Live session bars with
live-ingested news stamps, DEV block only (16 sessions 2026-10-20..2026-11-10)**. No trade, no R, no cost line.
Target = `y` (KH-04's label, decision points to 15:00; PREREG Amendment 1). RESEARCH ONLY.

**In plain words.**
1. The 69 registered configurations are unchanged. Nothing the analysts found on DEV changed a cell, a bin, a
   floor or a t bar.
2. DEV chose only what PREREG said DEV chooses: the logistic weights (one headline weight for A1, and the
   weights of the descriptive forms DA1, DA2, DA3, the 8 DA5 forms, DA8). They are in `frozen/coefs.json`.
3. **HOLDOUT configurations scored so far = 0.** No file under `locked/` has been parsed (bytes hashed only).
4. The holdout is scored ONCE by `code/freeze_holdout.py holdout` -> `code/holdout.py`, after this file is pushed.

## 1. Configurations counted so far

| where | registered | scored | post-hoc (exploratory, counted, never finalists) |
|---|---|---|---|
| DEV, lane A | 23 | 23 | 1 (mover rate by s9 rank band) |
| DEV, lane B | 22 | 22 (DB8 as its DEV part) | 7 (X1-X7) |
| DEV, lane C | 24 | 23 (U6 "not done": no stored 09:51 quote sample) | 5 (X1-X5) |
| **DEV total** | **69** | **68** | **13** |
| HOLDOUT | 69 | **0** | 0 |

Total configurations tried so far: **81** (68 registered on DEV + 13 post-hoc on DEV). Controls, not
configurations: within-session shuffles (20 seeds each lane), the `y1530` side check, rebuilds of one analyst's
cell by another, the matcher's control-against-control for DB2. The holdout run scores the 68 registered
configurations that can be scored (U6 stays "not done") and no post-hoc row.

## 2. Gated cells (exactly as PREREG section 6 names them)

| cell | frozen form | fitted number | DEV value (16 sessions) | bar on the HOLDOUT |
|---|---|---|---|---|
| **A1 = P0-WHO** | recall@50(S1) − recall@50(s9), per session; S1 = b x s9 + c x `hl_any`; ties A-Z | b = 1.0600857, c = 0.4966919, **c / b = 0.468539** (intercept −0.1709898, not used for ranking); full-DEV fit, `LogisticRegression(C=1.0)`, no search | leave-one-session-out: **+0.45 points** (32.80 vs 32.35); w/o best day +0.08; w/o top 2 −0.28; best day 2026-10-23 = 84% of the total; day t 0.59; carry t 0.79 | >= +1.0 point; day t AND carry t >= 2.40 (W1-W6) |
| A2 | top 100 by s9; `hl_any` names first, each group in s9 order; keep 50; recall − recall@50(s9) | none | **−0.29 points**; w/o best −0.60; w/o top 2 −0.93; day t −0.34; carry t −0.47 | same wording as W1-W2; cannot change the WHO verdict |
| **B1 = P0-MATCH** | units `hl_any` = 1; pool `hl_any` = 0, same session x `or20_q5` x `gap_t3` x `rvol_t3`; 5 nearest by \|s9\| (ties A-Z); per session P(y \| units) − mean P(y \| their controls) | none | **+3.03 points** (6.93% vs 3.90%, ratio 1.78), n 5,500; w/o best +2.70; w/o top 2 +2.46; best-day share 16%; day t 5.93; carry t 7.77. Net of PB1 **+2.46** | net of PB1 >= +1.0 point; ratio >= 1.20; day t AND carry t of B1 >= 2.40 (Y1-Y5) |
| **C1 = P0-KIND** | the B1 form with units = `hl_other`; pool `hl_any` = 0 | none | **+0.59 points** (3.49% vs 2.91%, ratio 1.20), n 4,751; w/o best +0.37; w/o top 2 +0.27; best-day share 40%; day t 2.01; carry t 2.70. Net of PB1 **+0.02** | net of PB1 >= +0.5 point; day t AND carry t of C1 >= 2.40 (Z1-Z3) |

Placebos (DEV): PB1 (each unit's first control against its other controls, units with >= 2 controls) **+0.57**,
w/o best +0.07, w/o top 2 −0.28, best-day share 89%, day t 0.79. PB2 (units = `hl_any` 5 good sessions earlier,
11 sessions) **−0.11**, day t −0.24. DA8 (A1 form with the shifted flag, 11 sessions) **−0.42**, day t −1.48.

All 4 gated cells are scored whatever DEV says. DEV expectation written down now: A1 most likely FAIL ("no lift
over the price facts"), B1 most likely clears its bar, C1 most likely fails on the net-of-placebo size.

## 3. Descriptive cells (65; all scored on the HOLDOUT except U6)

DEV value = the analysts' number (lane A leave-one-session-out), points; t = day t.

**Lane A (21).** Frozen weights in `frozen/coefs.json` (`fits`).

| cell | form | frozen weight(s) | DEV |
|---|---|---|---|
| DA1 | both arms refitted on DEV: nine facts + `hl_any` vs nine facts, @50 | 9 / 10 coefficients (`DA1_nine`, `DA1_nine_plus_hl`; `hl_any` 0.5658) | +0.55 (t 0.50) |
| DA2 | tree baseline: t9 + `hl_any` vs t9 | t9 0.9203, `hl_any` 0.2823 | +0.19 (t 0.37) |
| DA3 | S1 + `hl_any` x s9 vs s9 | s9 0.8196, `hl_any` 1.7751, product 0.5011 | −0.43 (t −0.48) |
| DA4 (4) | A1 @25 / @100; A2 from top 50 keep 25 / top 200 keep 100 | S1 weights | +0.63 / +0.91 / +0.36 / −0.44 |
| DA5 (8) | s9 + fact vs s9, @50 | c / b: `hl_strict` 0.508, `hl_on` 0.263, `hl_pm` 0.538, `hl_open` 0.023, `hl_n` 0.205, `hl_res` 1.435, `hl_other` −0.151, `hl_fresh` 0.577 (11 sessions) | +0.42 / −0.02 / +0.84 / −0.15 / −0.28 / **+2.10 (t 2.04)** / +0.15 / +0.82 (t 2.38) |
| DA6 | A1 lists against `y_pct` | S1 | +0.49 (t 0.66) |
| DA7 | A1 lists, recall over `common` movers | S1 | +1.19 (t 1.53) |
| DA8 | placebo: s9 + `hl_any` of 5 good sessions earlier | s9 1.2206, shifted flag −0.1562 | −0.42 (t −1.48) |
| DA9 | today's S1 top 50 on the NEXT session's movers minus s9's (`next_in_block` sessions) | S1 | −0.80 (t −1.01) |
| DA10 | levels: recall@50 and precision@50 of s9, S1, random; swaps a session (not fresh) | S1 | s9 32.35 vs random 4.30; 10.6 swaps |
| DA11 | all headline names first in s9 order, keep 50 | none | −1.15 (t −0.97) |

**Lane B (21).** No fitted number. PB1, PB2 as above. DB1 (11): B1 reported inside each `or20_q5` (5), `gap_t3`
(3), `rvol_t3` (3) bin (DEV: top `or20` quintile +8.72, lowest −1.21). DB2: `ladv_t3` added to the match (+3.75).
DB3: unmatched (+4.32; not fresh). DB4 (2): units inside / outside s9's top 50 (+20.86 / +0.85). DB5: units
`hl_strict` = 1, pool `hl_strict` = 0 (+2.69). DB6: `y_pct` (−0.30). DB7: `common` units and controls (+3.14).
DB8 (not fresh, two-sided reproduction): units = KH-06 down-movers (`y1530_dn`), pool = names on neither KH-06
list, bins `or20_q5` x `atr_t3` x `ladv_t3`, 5 nearest by `or20`, outcome `f3_kh06`; on DEV + HOLDOUT +
2026-10-19 (41 sessions; the 3 purge sessions of KH-06's 44 are not opened). DEV part +16.95; KH-06 printed
+11.1 (41.6% vs 30.5%).

**Lane C (23 + U6).** No fitted number; B1 form with the pool `hl_any` = 0. DC1 (3) `hl_on` +3.03, `hl_pm`
+4.41, `hl_open` +1.99. DC2 (3) exactly 1 / 2 / 3+ items: +2.77 / +4.09 / +3.07. DC3 `hl_res` +19.32. DC4 (2)
`hl_fresh` +8.09, not fresh +2.71 (sessions with `fresh_defined`). DC5 (8) kind of the first item: EARN +11.17,
MNA +1.23, OFFER +1.53, FDA +0.75, LEGAL +6.73, ANALYST +0.58, DEAL +1.70, OTHER +0.93; a kind with fewer than
200 HOLDOUT units is printed "thin", no t. U1 width (DEV 258-414 names a session, 29.5% of E(s), 13.6% with a
results headline). U2 overlap with the results mark (DEV 55% of flagged movers; no short list, KH-29 fence).
U3 rank bands (DEV 67% of `hl_other` movers beyond s9 rank 100). U4 swap table of the frozen S1 (DEV, LOSO:
10.6 swaps a session, 24 movers in, 21 out). U5 cost profile of swapped-in against swapped-out names (`hs_x`,
11:21 table, understates 09:51). **U6 not done** (needs the costs skeptic's quote sample).

## 4. Readings fixed now (where PREREG left a choice; all chosen before any holdout number)

1. "t" in W1, Y1, Z1 and in the PROMISING band = the smaller of day t and carry t (both must clear the bar).
2. **Y2 / Z2 are read on the cell's own per-session series AND on the per-session net-of-PB1 series; both must
   hold** (the stricter reading). HOLDOUT.md prints both.
3. Lane C's PB1 is lane B's PB1 (units `hl_any`), as PREREG section 8 (Z1) writes it.
4. W5 compares DA8 with A1 on DA8's own sessions; Y4 compares PB2 with B1 on PB2's sessions. If A1 <= 0 the
   verdict is FAIL whatever W4-W6 read.
5. DB5's pool is `hl_strict` = 0; every lane C row's pool is `hl_any` = 0.
6. Side check `y1530`: A1, A2, B1, C1 once more, labelled, not counted, cannot change a verdict.
7. A descriptive holdout row is named a "surprise" only with |day t| and |carry t| >= 3.2; it is a lead for a
   new pre-registration, never a result. Rows already seen by KH-06 / KH-04 (DA10, DB3, DB8) are not fresh.
8. Nothing is re-windowed, re-thresholded or re-run. A crash before any cell is printed may be fixed and is
   disclosed; `holdout.py` computes every cell in memory and prints / writes only at the end.

## 5. Bars (PREREG section 8, unchanged)

HOLDOUT gated bar t 2.40 (Student t, 23 df, one-sided 5% over 4 cells); lead bar 1.71 (PROMISING only, lane A).
Floors: A1 and A2 +1.0 point; B1 +1.0 point net of PB1 and ratio >= 1.20; C1 +0.5 point net of PB1.
Lanes B and C cannot exceed PROMISING. MDE at 24 sessions from the DEV sd: A1 sd 3.0 -> about +2.0 (t 2.40) /
+1.6 (t 1.71); B1 sd 2.04 -> 1.36; C1 -> 0.77. The +1.0 floor of A1 is below its MDE: a true +1.0 lift would
most likely read FAIL or PROMISING, as PREREG stated.

## 6. Mechanical dry run (disclosed)

`code/holdout.py --block dev` was run on the DEV file only (it cannot open `locked/` in that mode). The 48 rows
that carry no fitted number (A2, DA4-A2 x2, DA10, DA11, all of lanes B and C) reproduce the analysts' DEV values
exactly (largest gap under 1e-9). The lane A rows with a fitted weight are in-sample in that mode (full-DEV
weights on DEV); they are a crash test, not quoted, not counted. The freeze script's own full-DEV fit equals
analyst A's candidate weights (largest gap 0.0) and analyst C's independent S1 fit (gap 0.0).

## 7. Hashes (sha256, first 16; full values in `frozen/manifest.json`)

| file | sha256 |
|---|---|
| `frozen/coefs.json` | `1161aa7c08461f1d` |
| `code/holdout.py` | `07047d5228efa985` |
| `code/freeze_holdout.py` | `885ab5007e496ca3` |
| `code/analyst_a_recall.py` / `analyst_b_match.py` / `analyst_c_anatomy.py` | `63cc0c724e232c54` / `5d50a21212d6ef24` / `8b9daa3e36384350` |
| `PREREG.md` (with Amendment 1) | `175f00cad548087a` |
| KH-04 `frozen/ranker_coefs.json` (baseline s9) | `96fc00cb3c4a2aae` |
| scratch `universe10_dev.parquet` | `4d201b942c7bf9a0` |
| scratch `locked/universe10_holdout.parquet` (bytes only) | `587b47fa84a1d010` |
| scratch `locked/movers10_holdout.parquet` / `news10_holdout.parquet` / `universe10_repro1019.parquet` (bytes only) | `cf209cfa5b394d15` / `9ea25fc41a206e1f` / `ef227e511711134f` |

`holdout.py` opens `locked/universe10_holdout.parquet` and, for DB8 only, `locked/universe10_repro1019.parquet`.
It does not open the movers or news files (every fact it needs is a column of the universe file). The locked
block 2024-11-01..2025-02-28 and sessions after 2026-12-23 are not read. Alpaca requests by this stage: 0.
MarcoFlow: 0.
