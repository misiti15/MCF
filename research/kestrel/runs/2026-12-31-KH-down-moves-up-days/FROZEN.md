Educational only — not financial advice

# KH-06 Big DOWN moves on SPY-up days — FROZEN spec for the single HOLDOUT run

Written 2026-12-31 about 03:45 ET (market closed) by the freeze + holdout stage, BEFORE any holdout row was read
by this stage. Source of every DEV number below: bar study on 2-year history bars, DEV 2025-04-07..2026-05-21
(280 sessions; rankers fitted on the first 100, scored on the last 175). Trade rows: engine "KH-04 bar-return
event study with costs" (short at the 09:51 open, 1R = 0.25 x ATR14, 1R stop, 90-minute exit). Not Live trades,
not a 2-year backtest. Alpaca requests by this stage: 0. MarcoFlow: 0. Locked block 2024-11-01..2025-02-28 not
read (asserted in every script).

**In plain words (weak points first).**
1. WHO is already FAIL on DEV: adding the 12 side-aware facts to the nine side-free facts finds FEWER of the day's
   25 biggest down-movers, not more (A1 −1.37 points of recall@50, day t −2.74). Condition W1 needs DEV A1 > 0
   with t >= 3.14, so no holdout number can change the WHO verdict.
2. CAPTURE is already FAIL on DEV: shorting the shortable top 50 loses 0.18R a session-mean after LR8-strict and
   does 0.055R WORSE than a matched random short. T1 and T4 need DEV > 0.
3. WHICH WAY (B1, bad-earnings mark) has no DEV leg (calendar starts 2026-05-13); its best verdict is PROMISING
   and it is decided by the holdout alone.
4. All gated cells are still scored once on the holdout as registered (PREREG section 8: "always scored, no
   finalist selection"). Everything is fixed here: cells, weights, scripts and their hashes. One run, no second try.

## 1. Check of the analysts (no holdout-derived choice)

- File reads (`read_parquet`, `read_csv`, `open(`, `json.load` in the three scripts): in `dev` mode A opens only
  `universe06_dev.parquet` + `build/sessions.csv` + KH-04's frozen weights; B opens `universe06_dev.parquet` +
  `build/sessions.csv`; C opens `universe06_dev.parquet` + `build/sessions.csv` + `build/build_counts.json`.
  `universe06_holdout.parquet`, `catalyst06_holdout.parquet`, `build/daytype_holdout.csv` and (A, row DA16) the
  stored catalogue `research/bdi/moves/moves.csv` are reached only inside the `holdout` branches. Each script
  asserts the split column and the date range. **No breach found.**
- `build/sessions.csv` carries the decision-time states (S950, S1030, BR950, ORH1030) for all sessions (known at
  the decision time, no outcome) and the ex-post day type for DEV sessions only.
- No `analyst_*/holdout_*` or `holdout/` output existed before this stage; B's holdout path was exercised only by
  a dry run on DEV rows with random catalyst flags; C's by a self-test on DEV rows.
- One read to note (as in KH-05): A takes KH-04's weights under the key `["holdout"]["main"]["B"]`; that is the
  NAME of KH-04's frozen nine-number weight set, not holdout data (gated cell A4).
- Weights: A and C fitted independently; my own refit (`code/freeze_holdout.py freeze`, DEV file only) equals
  both to 0.0 for RDN950, RSF950, RDN1030, RSF1030 (A and C) and the % pair (A): `frozen/ranker_coefs.json`.
  Fit: logistic, L2, C = 1.0, no search, 296,363 rows / 280 sessions (292,399 rows at 10:30), 7,000 positives.
- Lane B has no fitted weights; `analyst_b/frozen_spec.json` fixes facts, matcher, statistics and B1's rule.
- Configurations so far: 138 registered; scored on DEV 113 registered (A 28, B 77, C 8) + 1 rebuild + 45 post-hoc
  (A 10, B 33, C 2) = 159 scorings. Left for the holdout only: DA8, DA16 (A) and 23 lane-B configurations
  (F1-F3 rows, B1, B1m, P1).

## 2. Hashes (sha256; `frozen/manifest.json`, re-verified by `freeze_holdout.py holdout` before the run)

| file | sha256 |
|---|---|
| `PREREG.md` | `982fae5fc82ef29b1ebb703253e6c258884efefaaae2af0a10d07a452b6bfa4b` |
| `code/analyst_a_who.py` | `399eecdc44baf57d7b9ef4abd79f94728d30201ac10cd1ca7ee519ce1217981d` |
| `code/analyst_b_anatomy.py` | `e14d2033d0b1604594bb465df8ca618430bc24a4dd29361580c64264ee581ae8` |
| `code/analyst_c_trade_capture.py` | `696f42bef6b5caf77cea58f48d1a589b0badfdf792d138b7a14ff43708de4707` |
| `code/build_kh06.py` | `cbeab42ae28911720b95a2a51a283247f00f0eb2c872a39227e548896fb320e9` |
| `analyst_a/frozen_coefs.json` | `ad0c971a119d5dc558ce7094ccc6deb97337501b66bcb810d47f4981c9057241` |
| `analyst_b/frozen_spec.json` | `1fd493666f447bcc436c859976b4297e9043c496fb4a2662e378a7d1a5df5b41` |
| `analyst_c/frozen_c.json` | `887d4a020cd916f8ad96912796f1db0942140ad422851926b9b6a74bb6467a53` |
| `frozen/ranker_coefs.json` | `782006bfa6106cc7f79c00f4f329cd5185a26aeea9eaa7f1d25264d88f59ba12` |
| `build/sessions.csv` | `3a823cd2a574ec38ea6cb30ac89017a535da229c4777bbe4a5b021d3b95ff83f` |
| `build/build_counts.json` | `67b4ae42f90574c80538ceb2baf1f5f2ff44e0aca4c224e09b4b4fb221a88b88` |
| `build/daytype_holdout.csv` | `507c3fa2fd6f8910363afb725d6130577f56be9382ee5862c8386f1ca73bde4b` |
| `analyst_b/dev_BA.csv` | `e4a31719bec3d5fe1a27e0c09eeb939f7fd49b8f5551c9b7fcbebf7cf3b60765` |
| `analyst_b/dev_BB.csv` | `8a3c60ce53b7fd0dc7e598c1be4550d86b8eb8b4389dc7fd612d61a252191bb1` |
| `analyst_b/dev_BC.csv` | `84c2912a2eb8e1650bdd288e39dfeca1e17261ae014e3e848015b251fc011f00` |
| `analyst_b/dev_BD.csv` | `bb5f9aae5cedde832436ffd14a8449600d3095f629b3e4893f57a166f5121828` |
| `analyst_b/dev_BT.csv` | `a186736c59da10cf4971bb215526faa4596fbfad5f159ff5a12229e5f1d62e27` |
| `analyst_b/dev_P2.csv` | `0f38aeaead3b3b3b8355f7a6f78f89ca348741652b2006eec259208134b13fd9` |
| `analyst_a/dev_rows.csv` | `26e71ada05f56dd67693e7e65558a62a281b99ae92703cb2ce07463c9216b67e` |
| `analyst_c/configs_dev.json` | `7159e8b732e61c0c4f4fb7215c1624b71dbfb6bca94bfee959f26978ec80100b` |
| `code/freeze_holdout.py` | `caef76163d3624abe3746e5a9021effe0446640684fe10084fd63e125a1eebd3` |
| `../2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json` (KH-04 weights, A4) | `96fc00cb3c4a2aae43f975c2cae4203ce15fcaea8101ee65a6b64beb8d06b964` |
| scratch `universe06_dev.parquet` (bytes hashed, not parsed) | `d07b84f4e027ad5fa079cfee42ff7f181755fda1f2472104788c34c361b781d2` |
| scratch `universe06_holdout.parquet` (bytes hashed, not parsed) | `3b2509b099612c193607939b0a99f8d756dcd31d25fcf5442c889cbc69d68f71` |
| scratch `catalyst06_holdout.parquet` (bytes hashed, not parsed) | `cd7b98177db62aac9ca484ec08f95290afd5e1aa7115227e736b10ece64be484` |
| scratch `dnlist950_holdout.parquet` (bytes hashed, not parsed) | `56b8fc6721859229e81a927997239d4842f93fe3023032bfbc9dc21c81480438` |
| scratch `dnlist1030_holdout.parquet` (bytes hashed, not parsed) | `236e9ae016395735a3da61e707fde8c6f3f3f8876b18e6b44f966f9758def7c4` |
| scratch `uplist950_holdout.parquet` (bytes hashed, not parsed) | `b049703e2ee8e6c33ab80c9d8a3f7d221d64ade9f32328c6d03633f42e7b8dbb` |
| scratch `uplist1030_holdout.parquet` (bytes hashed, not parsed) | `7cb203f95491918a047eadf8d03d73dbc2b6b250785603b7817168e557b88f72` |

Weight hashes inside the artefacts: analyst A coefficients `b7d9a707e572841b5598fcf55e468df35940a4f1c9d2cbaf0aaabba5f8467b54`;
analyst C rankers `866949368c347d72300ca62821cb61013105dfbaef5e53e8b56f2590e30274aa`.

## 3. The one holdout run

`$PY code/freeze_holdout.py holdout` (PY = scratch venv). It verifies the manifest, checks that this freeze is
committed and on the remote branch, takes an exclusive marker `holdout/RUN_ONCE.json` (a second start fails),
then runs, in this order, once each:

1. `$PY code/analyst_a_who.py holdout` (outputs moved, bytes unchanged, to `holdout/analyst_a/`)
2. `$PY code/analyst_b_anatomy.py holdout --data /home/user/kh06-scratch --out holdout/analyst_b`
3. `$PY code/analyst_c_trade_capture.py holdout --data /home/user/kh06-scratch --run . --out holdout/analyst_c --confirm-holdout`

HOLDOUT = 2026-06-01..2026-12-23, 141 sessions: 88 on 2-year history bars (to 2026-10-05) + 53 on Live session
bars. `freeze_holdout.py report` only splits the already-scored per-session values by tier (no ranking, no fit).
If a script stops for a mechanical reason, only that bug is fixed, the fix is stated in HOLDOUT.md, and no
definition changes.

## 4. Cells scored (PREREG sections 6 and 8, unchanged)

HOLDOUT bar: day-clustered t >= 2.54 (Bonferroni over 9 tests) and carry t (Newey-West, 5 lags) >= 2.54.

| # | cell | per-session value | DEV-score (175 sessions) | side / floor |
|---|---|---|---|---|
| 1 | **A1 = P0-WHO** | recall@50 of D25_950: RDN950 − RSF950, points | −1.37 (28.07 vs 29.44); w/o best −1.52; w/o top 2 −1.64; t −2.74 / −2.45 | > 0, +2.0 points |
| 2 | A2 | the same at 10:30 (RDN1030 − RSF1030) | −1.17; t −2.47 / −2.03 | secondary reading |
| 3 | A3 | A1 on S950 up-state sessions | −1.77 (52 sessions); w/o best −2.27; t −1.79 / −1.99 | > 0, also w/o best (W6) |
| 4 | A4 | RDN950 − frozen KH-04 score | −1.74; t −3.23 / −2.86 | +2.0 points (W5) |
| 5 | A5 | A1 over common-stock movers | −2.55; t −4.65 / −4.02 | > 0, t 2.54 (W4) |
| 6 | A6 | A1 on the % label | +1.76 (59.66 vs 57.90); w/o best +1.63; w/o top 2 +1.53; best-day share 8%; t 3.25 / 3.26 | > 0 (W5) |
| 7-8 | **B1 = P0-WAY** (two-sided) | sessions with >= 3 bad-earnings marks: (marked in D25_950 − marked in U25_950) / marked x 100 | no DEV leg | abs >= 5 points, abs t >= 2.54, Y1-Y6 |
| 9 | **C1 = P0-TRADE** | short the shortable top 50 of RDN950 at 09:51, R after LR8-strict; and its excess over a matched random short | −0.182R (6,358 trades); w/o best −0.193; w/o top 2 −0.202; t −4.91 / −5.17; at the quote −0.306R; excess −0.055R (t −1.88 / −1.95) | R >= +0.05, quote > 0, excess >= +0.05 |

Best-day share is not defined for the losing DEV rows (total negative).

Placebos and controls scored in the same run, as registered: NC1 (the same two rankers on the UP list, W7), NC2
(next-session carry), B1m (good-earnings mirror, Y5), P1 (shifted-calendar placebo, Y6, band +/- 2 points), P2
(control against control). Descriptive rows: lane A 24, lane B anatomy tables BA / BB / BC / BD / BT (a row is
"marked" only at abs t >= 3.03 on the holdout, and never under about 2 points: matcher residual on DEV), lane C
C2-C4 and K1-K4. Ex-post day-type rows are description only.

## 5. Verdict rules (PREREG section 8, final)

- **WHO** (A1 only): PASS = W1-W7; PROMISING = W1-W3 hold and one of W4-W7 fails; FAIL otherwise. W1's DEV leg
  (A1 > 0, t >= 3.14) is NOT met, so WHO = FAIL already; the holdout A1 is reported as registered.
- **WHICH WAY** (B1 only): PROMISING = Y1-Y6 (abs t >= 2.54; same sign w/o best and w/o top 2, best-day share
  < 50%; same sign on both tiers; abs >= 5 points; mirror agrees; P1 inside +/- 2 points); FAIL otherwise.
  INFRA floor: 60 sessions with >= 3 marks and 600 marked name-sessions (builder count: 66 and 836, thin).
- **CAPTURE** (C1 only): PASS = T1-T4; PROMISING = T4 holds and T1 or T2 fails; FAIL = T4 fails. T4's DEV leg
  (excess > 0) is NOT met, so CAPTURE = FAIL already; the holdout rows are reported as registered.
- INFRA floors re-counted on the holdout before any verdict: 120 sessions; 30 up-state sessions (builder: 47);
  1,500 shortable C1 events; F3 rows 35 live-ingested sessions (builder: 44).
- Rule 26: nothing here is proposed as a day-type switch, a gate on proven setups, a hedge or a sizing tilt.
