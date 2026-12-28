Educational only — not financial advice

# KQ-02 shared-day t — the Live panel (builder note)

Run 2026-12-28-04 KQ, area KQ-02. This step is DATA ONLY: descriptive counts, no t-stats, no comparisons, no
configurations tried (0). Nothing in the repo outside this run folder was changed; journals were read, never written.

## In plain words
1. The panel holds every closed Live lot: 47,843 rows, 57 sessions, 2026-10-06..2026-12-24, 10 accounts, 306 setups.
2. It matches the fable review to the lot: 47,822 counted once, 31,831 arena, 6,966 since ARENA at −0.027R.
3. There is no session after 12-24 (12-25 was the holiday; the journals' last commits are 12-25 / 12-26).
4. Market-adjusted R was rebuilt for every lot and matches the fable figures (−0.069R per arena lot since ARENA).
5. Things an analyst must know before using it are in "Flags" below — the big one: lots are far from independent
   inside a session (13,108 lots share symbol + minute + side with another setup's lot).

## Files

| File | Rows | Size | What |
|---|---|---|---|
| `data/lots.csv.gz` | 47,843 | 1.76 MB | one row per closed Live lot, duplicates KEPT and flagged (`dup`) |
| `data/setup_day.csv` | 4,525 | 1.06 MB | one row per session × setup × pool (arena / Graveyard), accounts pooled, duplicates counted once |
| `data/setups.csv` | 436 | 89 KB | one row per setup × pool: labels and plain counts |
| `data/sessions.csv` | 57 | 10 KB | one row per session: counts, flags, bar-pack facts, ledger entries effective that day |
| `data/build_log.txt` | — | 8 KB | the builder's printed counts (source of every number here) |
| `code/build_panel.py` | — | — | regenerates all of the above (byte-identical on a second run) |
| `code/fetch_journals.sh`, `code/fetch_packs.py` | — | — | the read-only fetches the builder needs |
| `code/madj_copy.py` | — | — | beta helpers copied verbatim from `mcf/analytics/madj.py` (commit 4a6cc13eb, PR #345; that module is not on the research branch) |

Regenerate (repo root of the research worktree; scratch outside the repo):

```
S=$(mktemp -d)
bash research/kestrel/runs/2026-12-28-KQ-shared-day-t/code/fetch_journals.sh $S
python research/kestrel/runs/2026-12-28-KQ-shared-day-t/code/fetch_packs.py $S/packs <owner/repo> <57 session dates>   # optional, 0.8 GB
python research/kestrel/runs/2026-12-28-KQ-shared-day-t/code/build_panel.py $S/db research/kestrel/runs/2026-12-28-KQ-shared-day-t/data $S/packs
```

Without the pack folder the builder still writes every file; only the market-adjusted columns and the split-basis
flag are empty (checked: same 4,525 rows, same R sums). Needs `pyarrow` for the packs.

## Source and basis
- **Source: Live** (paper) only: `trades` rows of run 1, kind `paper`, with an exit time, from `journal.db` at the tip
  of `mcf-data`, `-testing`, `-testing2`, `-gen`, `-graveyard`, `-livelab`, `-explore1`, `-testingd`, `-testinge`,
  `-testingf` (tips 2026-12-25 19:53Z; `mcf-data` 2026-12-26 19:28Z). Shadow (run 3) and what-if (run 2) rows are
  never read. No open run-1 lot exists in any journal.
- **R after costs (`r`)**: `mcf.costs.cost_r_lr8`, the one LR8 basis (rule 32), called exactly as
  `fable_review_1226/analysis/load.py` calls it. **R before costs (`r_gross`)**: side × (exit − entry) / |entry − stop|
  (fable `a1.py`). `r_journal_raw` is the journal's broker R, for checks only.
- The fable loader does not pass the `meta` column, so the 114 pre-11-12 lots booked in several exit parts are
  re-costed as one part. Kept that way to match the review; the difference is −0.04R in total (largest lot 0.10R).
- **Session date** = the ET date of the entry fill (equals the journal's `date` on every row).
- **Market-adjusted R** (`r_adjb`, `r_adj1`, `mkt_rb`, `beta_used`): `tools/build_madj.py` as corrected 12-27: lot R
  minus side × beta × SPY's return from the entry minute to the exit minute × entry / |entry − stop|; beta fitted on
  the prior ≤ 10 sessions' 5-minute returns, shrunk halfway to the leveraged-ETF prior, bounded −4..+4 (`r_adj1` uses
  beta 1). Filled on 47,843 of 47,843 lots; 99.4% have a fitted beta. Bars: Live session 1-minute packs
  (releases `bars-2026-10/11/12`); for the two short packs (12-02, 12-15) SPY's full session came from 2 Alpaca data
  GETs (SIP), identical to the pack on every overlapping minute. A measurement, not a hedge.
- **Rule changes inside the window** (results on either side are different regimes): LR8 cost model booked from
  11-12 (re-costed here on one basis); ARENA rulebook from session 12-02 (1R = 0.125% of equity, −2R per-setup stop,
  one rulebook; 8 ledger entries effective 12-02) — column `arena_era`; HALT-SCALE 12-03 and lineup moves 12-03 /
  12-09 / 12-15 / 12-21 per the fable review (the research branch's ledger copy ends at 12-02, so `sessions.csv`
  `ledger_entries_effective` is 0 after it); 17 / 29 / 27 ledger entries effective 11-12 / 11-17 / 11-19.

## Reconciliation with `fable_review_1226/REVIEW.md` (all Live, LR8 after costs)

| Figure | REVIEW.md | This build | Diff |
|---|---|---|---|
| Lots counted once, 10-06..12-24 | 47,822 | 47,822 (47,843 raw − 21 exact duplicates) | 0 |
| Sessions | 57 | 57 | 0 |
| Arena lots (Testing A–H + Setup Generator) | 31,8xx (24,865 + 6,966) | 31,831 | 0 |
| Arena before ARENA: lots / avg R / before costs | 24,865 / −0.173 / −0.124 | 24,865 (40 sessions) / −0.173 / −0.124 | 0 |
| Since ARENA: sessions / lots / setups | 17 / 6,966 / 200 | 17 / 6,966 / 200 | 0 |
| Since ARENA: total R / avg R / before costs | −188.8 / −0.027 / +0.005 | −188.8 / −0.027 / +0.005 | 0 |
| Since ARENA longs: lots / total R | 3,551 / −264.5 | 3,551 / −264.5 | 0 |
| Since ARENA shorts: lots / total R | 3,415 / +75.7 | 3,415 / +75.7 | 0 |
| Generator longs / shorts, hand-built longs / shorts (total R) | −141.3 / +144.0 / −123.2 / −68.3 | −141.3 / +144.0 / −123.2 / −68.3 | 0 |
| Testing H since ARENA | 744 / −43.8 | 744 / −43.8 | 0 |
| Graveyard since ARENA: lots / total R / avg | 3,956 / −401.1 / −0.101 | 3,956 / −401.1 / −0.101 | 0 |
| Market-adjusted, arena since ARENA: market part / adjusted avg (beta) / (beta 1) | +0.042 / −0.069 / −0.066 | +0.0422 / −0.0693 / −0.0655 | 0 |

Nothing differs. The journals have not moved since the review (same lots, same R). One trap found on the way: with the
release packs alone the market part came out +0.031 instead of +0.042, because the 12-02 and 12-15 packs stop at
12:02 / 10:43 ET and SPY's move was cut short for 1,177 lots; the full-session SPY series fixes it.
**Sessions after 12-24: none.**

The descriptive lines every table must carry (avg R w/o best day, best-day share, day-clustered t, avg R w/o top 2
days) are inference figures and are left to the analysts; the builder reports counts and sums only.

## Counts

| Cut (lots counted once) | Lots | Sessions | Setups | Setup-days | Total R | Avg R | Before costs |
|---|---|---|---|---|---|---|---|
| Arena, whole window | 31,831 | 57 | 306 | 3,424 | −4,479.3 | −0.141 | −0.095 |
| Arena, before ARENA (10-06..12-01) | 24,865 | 40 | 249 | 2,342 | −4,290.5 | −0.173 | −0.124 |
| Arena, since ARENA (12-02..12-24) | 6,966 | 17 | 200 | 1,082 | −188.8 | −0.027 | +0.005 |
| Graveyard, whole window (from 10-21) | 15,991 | 46 | 130 | 1,101 | −2,158.8 | −0.135 | — |
| Graveyard, since ARENA | 3,956 | 17 | 71 | 427 | −401.1 | −0.101 | — |

- All 130 Graveyard setups also traded in the arena at some time (176 arena-only); never both on the same session.
- Arena setups per session: median 63 (4 to 97); since ARENA median 66 (35 to 82). Graveyard: median 24.5.
- Active days per arena setup: median 9; 77 setups have ≥ 15 active days, 175 have ≥ 8, 18 have one. Since ARENA:
  median 5; **only 6 setups have ≥ 15 active days**, 45 have ≥ 8.
- Lots per arena setup-day: median 3; 880 of 3,424 setup-days are a single lot.
- Lots by account (raw): Testing H 2,348 (57 sessions), G 5,730 (54), A 7,968 (53), B 1,764 (35), C 1,594 (35),
  D 2,047 / E 2,172 / F 2,193 (30 each), Setup Generator 6,036 (48), Graveyard 15,991 (46).

## Labels (rule used)
- **`side`** (lot): long / short from the journal's side. **`side`** (setup, in `setup_day.csv` / `setups.csv`): the
  one side its lots have, or `both`. 155 long, 144 short, 7 both (`orb20_a`, `orb20_a-WB3`, `intraday_momentum`,
  `BEG-ORB-orb15-inplay-stopOR`, three `SR-*`; 304 lots). `setup_day.csv` has `n_long` / `n_short` per row.
- **`family`** = the setup id up to its first `-` (`mcf.research.shadow_calib.family_of`, the repo's own map, used by
  the shadow trust check and the fable review): **61 families** (40 in the arena since ARENA).
- **`family_group`** = `family` with the version number stripped: CWT04..CWT14 → CWT, RW1..RW7 / RW3S / RW6G1 → RW,
  NS1..NS5 / NS3V1 → NS, MF1..5 → MF, ST1..8 / ST7Q → ST, LD* → LD, IDX* → IDX, NM1 → NM, heat_fade_long / _short →
  heat_fade, orb20_a → orb20; L3 stays L3. **19 groups** (14 in the arena since ARENA).
- **`origin`** = `generator` for `GEN-*` ids, else `hand-built` (the fable review's split).
- **`gen_trigger`** (GEN only) = the first condition word of the id (ORBfailUp, MACDh, NewLOD, ...): 29 values. The
  150 GEN setups are one `family`; this is the only finer handle on them.
- **`copy_of`** = the id without `-WB<n>` / `-RQ<x>` / `-FD` copy endings: 306 setups → 253 parents.
- `mcf/rotation.py family_caps` uses id prefixes too (CWT14, GEN) and docs/PROTECTED.md names families by the same
  prefixes (L3, RW3, RW5, RW7), so these labels agree with both. No config-based mechanism tag exists per setup.
- These are naming labels, not tested mechanisms. A "family" of one setup is common (see table).

Arena family groups × side (lots counted once; whole window | since ARENA):

| Group | Side | Setups | Setup-days | Lots | Sessions | Since ARENA: setups / setup-days / lots / sessions |
|---|---|---|---|---|---|---|
| GEN | long | 93 | 657 | 7,107 | 48 | 63 / 275 / 2,588 / 17 |
| GEN | short | 57 | 501 | 4,128 | 46 | 48 / 208 / 1,440 / 17 |
| CWT | long | 20 | 329 | 5,941 | 53 | 6 / 46 / 352 / 17 |
| CWT | short | 13 | 122 | 1,131 | 37 | 5 / 26 / 56 / 10 |
| RW | short | 23 | 395 | 4,114 | 54 | 14 / 133 / 1,065 / 17 |
| L3 | short | 10 | 167 | 2,668 | 53 | 8 / 48 / 391 / 17 |
| MF | short | 12 | 224 | 1,236 | 52 | 5 / 23 / 82 / 14 |
| ULT | long | 6 | 79 | 896 | 24 | 6 / 51 / 275 / 17 |
| ULT | short | 4 | 35 | 292 | 16 | 4 / 24 / 165 / 11 |
| NS | short | 7 | 124 | 842 | 46 | 3 / 18 / 53 / 9 |
| NS | long | 4 | 88 | 276 | 45 | 2 / 12 / 22 / 10 |
| NM | short | 11 | 108 | 503 | 41 | 10 / 35 / 101 / 16 |
| NM | long | 5 | 101 | 389 | 41 | 5 / 32 / 86 / 14 |
| heat_fade | short | 2 | 17 | 493 | 10 | — |
| heat_fade | long | 2 | 18 | 288 | 11 | — |
| exhaustion_short | short | 2 | 52 | 406 | 31 | — |
| ST | long | 9 | 129 | 389 | 47 | 5 / 40 / 81 / 14 |
| ST | short | 3 | 52 | 181 | 26 | 3 / 16 / 37 / 9 |
| LIQ | long | 2 | 8 | 148 | 7 | — |
| SR | both | 3 | 41 | 98 | 17 | 3 / 41 / 98 / 17 |
| LD | long | 7 | 61 | 87 | 27 | 5 / 17 / 21 / 8 |
| intraday_momentum | both | 1 | 28 | 74 | 28 | — |
| orb20 | both | 2 | 38 | 71 | 34 | 2 / 12 / 16 / 9 |
| BEG | long / both | 1 / 1 | 14 / 14 | 22 / 20 | 14 / 14 | 1 / 10 / 15 / 10 and 1 / 9 / 13 / 9 |
| ETFDISP | long | 1 | 10 | 19 | 10 | 1 / 6 / 9 / 6 |
| IDX | long | 5 | 12 | 12 | 3 | — |

Graveyard groups by lots: CWT 7,339, GEN 3,490, heat_fade 1,282, RW 1,249, MF 765, NS 667, ST 412, LIQ 249, L3 233,
ULT 127, exhaustion_short 110, NM 44, intraday_momentum 15, orb20 9.

## Flags (columns in `lots.csv.gz`; counts on raw lots unless stated)
- **`dup` — exact duplicates: 21.** Same setup | symbol | session | entry HH:MM in two accounts; all Testing H +
  Testing G, 10-09..10-20; the Testing H copy is kept (loader order). 16 of the 21 pairs have a different R in the two
  accounts (different fills / size). `setup_day.csv` counts them once.
- **`same_setup_symday_n` — near-duplicates, KEPT: 2,467 lots in 1,022 groups** share setup + symbol + session with
  another lot at a different minute (re-entries, or the same setup in two accounts a minute apart: 55 groups span
  two accounts). The fable key does not merge these. 40 arena setup-days pool more than one account (`n_accts`).
- **`sym_min_side_n` — cross-setup twins: 13,108 lots** (27% of the 47,822 counted once) share symbol + session + entry minute + side with a lot
  of ANOTHER setup (e.g. RW3 and RW5 both short BTI at 13:25, identical R). **`sym_day_setups_n`: 34,302 lots** (72%)
  sit on a symbol-day traded by more than one setup. Same trade, several setup ids: this is shared-day dependence
  inside a session, on top of the tape.
- **`half_day`: 2 sessions** — 11-27 (672 lots; last entry 12:53) and 12-24 (296 lots; last entry 12:52).
- **`short_pack`: 2 sessions** — 12-02 (740 lots; pack ends 12:02 ET) and 12-15 (575 lots; pack ends 10:43 ET). The
  SESSION was full (entries to 15:30 / 15:01); only the bar pack is short. R is not affected. SPY's move for
  `r_adjb` was patched (above); the beta fit on later days sees fewer 5-minute bars from these two days.
- **`split_basis`: 78 lots, 7 symbols** (EFG, EMBJ, ITA, MTUM, RWM, SNDK, SOXX; 10-09..11-18): entry fill more than
  25% away from its minute bar in the release packs. The KM-01 build found 195 lots / 17 symbols on a different bar
  cache (adjusted as of a later pull date); that list is not stored in the repo, so only this pack-based flag is given.
  799 lots have no bar within 5 minutes of the entry (mostly the short packs) and are unchecked. **R and
  market-adjusted R do not use the stock's price level from bars** (journal prices only; the beta fit uses same-day
  5-minute returns), so these lots need no repair here.
- **`overnight`: 24 lots** closed on a later calendar day (entered 10-12 in Testing G / A, 8 lots; 11-13 in Setup
  Generator / Graveyard, 16 lots; all `flatten`, total −11.6R). Their SPY move stops at the entry day's close.
  `exit_after_pack` (80 lots) = these plus 56 same-day flattens stamped just after 16:00 on 10-06 / 10-07 / 11-13.
- **`stop_mismatch`: 0** (the stop column agrees with pnl / r_multiple on every lot). **`date_mismatch`: 0.**
- **Sessions missing in an account: none.** Every account has at least one closed Live lot on every session between
  its first and last (first lots: H 10-06, G 10-09, A 10-12, Generator 10-19, Graveyard 10-21, B / C 11-05, D / E / F
  11-12). Before those dates the account did not exist in this record; 10-06 and 10-07 have 44 and 16 lots in all.
- Outliers kept as booked: 21 lots with |R| > 5 (max +16.63, min −12.38). No entry before 09:50 ET.
- Testing B's 12-14 bar holes (KNOWLEDGE §7) concern live bars, not the journal; 12-14 has lots in all 10 accounts.

## Not done / limits
- No inference of any kind (by design). No per-setup stat lines: analysts compute them from `setup_day.csv`.
- `setup_day.csv` pools accounts inside a pool; per-account work must start from `lots.csv.gz`.
- Family labels come from names. GEN (150 setups; 4,028 of the 6,966 since-ARENA arena lots = 58%) is one
  label; `gen_trigger` is a rough split, not a mechanism test.
- Scratch (journals, 0.8 GB of packs) was outside the repo and is deleted. Nothing was committed.
