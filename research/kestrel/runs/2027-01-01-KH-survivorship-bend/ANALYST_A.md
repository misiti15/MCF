Educational only — not financial advice

# KH-20 Survivorship bend — ANALYST A: base rate, repeat rate, repeat ratio

Run 2027-01-01-20 KH, lane H (Move Hunt). Written 2027-01-02 by independent analyst A (own code; no other
analyst's file was read). **BAR STUDY** on **Live session bars** (2026-10-06..2026-12-31, rows L1 / L2 / L3 / L7)
and on **2-year history bars** (2025-04-07..2026-10-05, rows Y1 / Y2). Not Live trades, not a 2-year backtest,
not a Session replay. The two tiers are never mixed in one number. No trade is formed and no R is shown, so no
cost model applies. Movers are measured from 09:50 ET on; nothing is decided before 09:50.

**Configurations scored by A: 6** (L1, L2, L3, L7, Y1, Y2 — exactly those PREREG section 8 assigns).
**POST-HOC looks: 2** (section 6), labelled, they can pass nothing.

## 1. Failures and limits first

1. **Too few dead names: the S-LIST rows rest on 5 entities (4 in the repeat rows).** L1 has 5 dropped entities /
   56 dropped name-sessions; L2 / L3 have 4 / 45 (KVUE 14, ROKU 18, VRNS 12, INDV 1; VAL's one session is in the
   5 warm-up sessions). PREREG's FAIL line is 8 entities / 100 name-sessions. The classes below are printed as
   PREREG asks, but the run verdict input is under the line: this is "too few dead names at 0-3 months".
2. **The primary (L3) is not different from zero and its sign is not stable.** Day t −1.10; the two largest days
   (2026-11-04 and 11-02) are 127% of the sum, and without them the sign flips to plus.
3. **KH-04's post-hoc lead (survivors UNDERSTATE the repeat ratio, 1.50 against 1.68) is not confirmed.** On the
   Live block the point estimate has the opposite sign (survivor-style slightly HIGHER); on the 2-year block the
   difference is zero to four decimals.
4. The only firm differences are the base-rate rows (L1, Y1) and they are arithmetic: fewer names, same ~46
   movers.
5. Holm needs all 12 p-values; B's six were not read. Both bounds are shown (B's six all larger / all smaller
   than mine). No class depends on which bound is used.
6. Sessions are not independent (the same 3 names sit in neighbouring sessions); the 5-session block t is shown.

## 2. Headline numbers

d = rate on the full universe − rate on the survivor-style universe, per session. Negative d = the
survivor-style universe **OVERSTATES** the rate.

| # | tier | full vs survivor-style | rate | sessions | full | survivor-style | mean d | relative bias | day t | block-5 t | w/o best day | w/o top 2 days | best-day share | sessions d = 0 | dropped entities / name-sessions | class |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Live session bars | TRUE vs S-LIST | base rate % | 57 | 4.0961 | 4.0996 | −0.0035 | **−0.09%** | −5.91 | −2.65 | −0.0034 | −0.0032 | 5.9% | 57.9% | 5 / 56 | FIRM-SMALL (mechanical) |
| L2 | Live session bars | TRUE vs S-LIST | repeat rate % | 52 | 7.2773 | 7.2977 | −0.0205 | −0.28% | −1.41 | −1.49 | −0.0100 | +0.0002 | 51.9% | 88.5% | 4 / 45 | FIRM-NONE |
| **L3 PRIMARY** | Live session bars | TRUE vs S-LIST | repeat ratio | 52 | 1.7691 | 1.7729 | −0.0038 | **−0.22%** | −1.10 | −1.23 | −0.0013 | +0.0011 | 65.9% | 61.5% | 4 / 45 | FIRM-NONE |
| L7 | Live session bars | TRUE vs S-REBUILD | repeat ratio | 52 | 1.7691 | 1.7650 | +0.0041 | +0.23% | 1.19 | 1.17 | +0.0038 | +0.0035 | 10.6% | 0% | 11 / 312 | FIRM-NONE |
| Y1 | 2-year history bars | PACK vs P-GONE | base rate % | 373 | 4.2485 | 4.2762 | −0.0277 | **−0.65%** | −17.97 | −16.90 | −0.0271 | −0.0268 | 2.5% | 0% | 15 / 2,481 | FIRM-SMALL (mechanical) |
| Y2 | 2-year history bars | PACK vs P-GONE | repeat ratio | 373 | 1.5161 | 1.5162 | −0.0001 | −0.01% | −0.04 | −0.02 | +0.0003 | +0.0007 | n/a (sum near 0) | 0% | 15 / 2,481 | FIRM-NONE |

Name-sessions behind the rates (full / survivor-style): L1 64,754 / 64,698; L2, L3 59,144 / 59,099 (repeat-flag
rows 9,531 / 9,532); L7 59,144 / 58,832 (9,531 / 9,532); Y1, Y2 405,452 / 402,971 (69,253 / 69,202).
"Rates" are means of the per-session values. Pooled over name-sessions they read the same:
Live TRUE 7.26% / 4.08% = 1.779, S-LIST 7.28% / 4.08% = 1.783, S-REBUILD 7.28% / 4.10% = 1.774;
2-year PACK 6.37% / 4.19% = 1.518, P-GONE 6.41% / 4.22% = 1.519.
KH-04's A5 (repeat rate − base rate, points): Live TRUE +3.19, S-LIST +3.21, S-REBUILD +3.19; 2-year PACK +2.16,
P-GONE +2.17.

**Direction and size, in one line each.**
- **Base rate:** the survivor-style universe OVERSTATES it, by 0.09% of the rate at 0-3 months (Live) and 0.65%
  on the 2-year tier with its 15 visible later-gone names removed. Firm, and purely the dropped share of names.
- **Repeat rate / repeat ratio (primary):** no measurable bias. Live point estimate: survivor-style 0.2-0.3%
  HIGHER (t −1.1 to −1.4, carried by two sessions); 2-year: 0.01% (t −0.04). Mean ± 2 standard errors as a share
  of the survivor-style rate: L2 −0.68%..+0.12%, L3 −0.61%..+0.18%, L7 −0.16%..+0.63%, Y2 −0.37%..+0.36%.
  All inside PREREG's ±3% band.

## 3. The pre-registered bar, applied

| # | raw p | Holm p (B's six larger .. smaller) | Bonferroni x12 | sign holds w/o top 2 days | sign holds with largest dropped entity put back | block-5 t >= 2 | \|rel. bias\| < 2% and ±2 SE inside ±3% | class |
|---|---|---|---|---|---|---|---|---|
| L1 | 2.1e-07 | 2.3e-06 .. 1.0e-06 | 2.5e-06 | yes | yes (ROKU back: −0.0021) | yes (−2.65) | yes | **FIRM-SMALL** |
| L2 | 0.165 | 1.00 .. 0.66 | 1.00 | **no** | yes (ROKU back: −0.0082) | no | yes | **FIRM-NONE** |
| L3 | 0.276 | 1.00 .. 0.72 | 1.00 | **no** | yes (ROKU back: −0.0013) | no | yes | **FIRM-NONE** |
| L7 | 0.239 | 1.00 .. 0.72 | 1.00 | yes | yes (AGQ back: +0.0026) | no | yes | **FIRM-NONE** |
| Y1 | 2.0e-52 | 2.4e-51 .. 1.2e-51 | 2.4e-51 | yes | yes (KVUE back: −0.0235) | yes (−16.9) | yes | **FIRM-SMALL** |
| Y2 | 0.969 | 1.00 .. 0.97 | 1.00 | no | no (KVUE back: +0.0006) | no | yes | **FIRM-NONE** |

- L1 and Y1 meet FIRM-SMALL (Holm p < 0.05, both sign checks, relative bias under 10%, block t above 2). They
  also sit inside the FIRM-NONE band; FIRM-SMALL is the class because PREREG lists it first. Read: "firmly
  measured and tiny".
- L2, L3, L7, Y2 meet FIRM-NONE by the letter (relative bias under 2%, mean ± 2 SE inside ±3%).
- **For the verdict:** of A's gated rows, L1, L2, L3 are firm (1 FIRM-SMALL + 2 FIRM-NONE). But the S-LIST
  dropped set (5 entities / 56 name-sessions; 4 / 45 on the repeat rows) is below the FAIL line of 8 / 100, so
  the FIRM-NONE rows mean "3-4 names could not move the rate", not "dead names behave like live ones".
  Reverse check Y2 against L3: both FIRM-NONE, no opposite firm sign.

Put-back range (mean d when each of the 5 largest dropped entities is returned, one at a time; `putback.csv`):

| # | largest dropped (name-sessions) | mean d, largest put back | range over the 5 (4 for L2 / L3) |
|---|---|---|---|
| L1 | ROKU 23, KVUE 19, VRNS 12, INDV 1, VAL 1 | −0.0021 | −0.0035 .. −0.0021 |
| L2 | ROKU 18, KVUE 14, VRNS 12, INDV 1 | −0.0082 (t −0.84) | −0.0205 .. −0.0082 |
| L3 | same | −0.0013 (t −0.55) | −0.0041 .. −0.0013 |
| L7 | AGQ 52, EPD 52, ET 52, GS 52, UGL 51 | +0.0026 | +0.0002 (ET back) .. +0.0026 |
| Y1 | KVUE 373, ROKU 373, WBD 334, TECH 302, QRVO 283 | −0.0235 | −0.0250 .. −0.0227 |
| Y2 | same | +0.0006 | −0.0017 (WBD back) .. +0.0007 |

## 4. Where the numbers come from

- **L1 / Y1 are an identity.** On all 57 Live sessions both universes have the same number of distinct movers
  (mean 46.46): a dropped mover is replaced by the next name. So d = movers x (1/n_TRUE − 1/n_S-LIST) exactly:
  dropped share of names 0.087% -> bias −0.086%. On the 2-year tier the dropped share is 0.619% -> −0.0268 of the
  −0.0277 points; the remaining −0.0010 is the distinct-mover count differing on 24 of 373 sessions.
- **L2 differs on only 6 of 52 sessions** (2026-10-28, 11-02, 11-04, 11-05, 11-06, 11-09). Two of them carry it:
  11-04 (9.39% against 9.94%) and 11-02 (7.34% against 7.87%). On each, a dropped name was a mover; in the
  survivor-style catalogue its place goes to the next name, which happened to carry a repeat flag.
- **The dropped names themselves (Live session bars, TRUE universe, repeat-scored sessions):** 45 name-sessions,
  3 movers (6.7% against 4.08% for kept names: ROKU 2 of 18, KVUE 1 of 14, VRNS 0 of 12 — VRNS is the pinned
  buy-out type), 8 repeat-flag rows, all ROKU, **0 repeats**. Three movers is the whole evidence.
- **L3 is non-zero on 20 sessions** because the ratio also carries the base-rate shift; none after 2026-11-09
  (no dropped name is eligible after 11-06, flags run 5 sessions on).
- **L7** (S-REBUILD) has the opposite point sign (+0.23%): the extra names it drops are still-listed,
  every-day names (AGQ, EPD, ET, GS, UGL) that almost never make the list (1-3 movers in 52 sessions each), so
  removing them lifts the base rate a little more than the repeat rate. Not different from zero (t 1.19).
- **Y2:** the 15 later-gone names of the 2-year tier are movers more often than kept names (5.32% against 4.19%;
  132 movers in 2,481 rows, led by WBD 32, KVUE 21, PSKY 19) but repeat at the same rate once flagged (6.28%
  against 6.37%; 34 of 541). Net effect on the ratio: nil.

## 5. Basis check against KH-04 (PREREG section 8)

KH-04's A5 on the TRUE universe, Live session bars, sessions shared with KH-04 and repeat-scored here
(2026-10-13..2026-12-23, **48 sessions**, 55,129 name-sessions, 8,891 repeat-flag rows):

| | sessions | repeat-flag rows | repeat rate | base rate | ratio | A5 points | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|---|---|
| KH-04 published (minute basis) | 53 | 9,800 | 7.11% | 3.95% | 1.80 | +3.16 | +2.99 | +2.81 | 7.3% | 7.66 |
| this build (daily basis), pooled | 48 | 8,891 | 7.02% | 4.03% | 1.74 | +2.97 (mean of sessions) | +2.81 | +2.68 | 7.3% | 7.38 |

All 52 repeat-scored sessions (to 2026-12-31): A5 +3.19 points, day t 8.11, mean session ratio 1.769.
The levels agree within 0.1-0.2 points. Named basis changes: eligibility from the Live `1day` packs (not
minute-built daily bars), dollar floor $95M (KH-04 $75M), repeat flags from Live lists only (so the first 5
sessions are warm-up here; KH-04 fed them from 2-year lists), 48 against 53 sessions. The tier gap KH-04 saw
(about 1.8 on Live session bars against 1.5 on 2-year history bars) is still there on the TRUE universe
(1.77 against 1.52) and **is not closed or explained by removing or keeping dead names** in either tier.

## 6. POST-HOC looks (2, counted; they pass nothing)

1. **Dropped against kept names, pooled rates** (`dropped_vs_kept.csv`; quoted in section 4). Overlaps analyst
   C's D3 / D5; C's numbers govern.
2. **Date thirds of the Live block** (printed once while checking which sessions carry d; overlaps C's D4):
   mean d of L1 −0.0092 / −0.0014 / 0.0000 and of L3 −0.0117 / −0.0001 / 0.0000 for the early / middle / late
   third. The bias sits entirely in the sessions furthest from today's list, as it must: no dropped name is
   eligible after 2026-11-06.

## 7. What surprised me

- The prior sign for the repeat rows was wrong on the point estimate: dead names at this distance are not wild
  repeaters. The only dropped name with repeat flags (ROKU, 8 rows) repeated 0 times.
- Survivorship reaches the repeat rate through **replacement**, not through the dead name's own flags: the name
  that takes the vacated list place decides the sign. That channel is noise with 3 dropped movers.
- The dropped liquid names are large ordinary companies (KVUE, ROKU, VRNS), not distressed small caps: the
  $95M dollar floor keeps the distress / squeeze type out of E(s) before it dies.
- 33 of 57 Live sessions are identical row for row in TRUE and S-LIST; 88% of L2 sessions have d = 0 exactly.
- On the 2-year tier the later-gone names move more often (5.3% against 4.2%) yet the ratio does not change at
  all. Mover frequency and repeat behaviour are separate things.

## 8. Method notes and deviations

- Own code: `code/analyst_a_rates.py` rebuilds the catalogue (top 25 up + top 25 down, ties A-Z) and the
  repeat flags from the builder's raw `mv_up` / `mv_dn` / `entity` / `gidx`, and matches the builder's
  `n_E`, `y`, `rep5` columns on all five universes with **0 mismatches** (1,002,277 universe rows compared) before scoring.
  The same routine builds the put-back universes.
- Day t: `mcf.analytics.robust.day_t` on d(s); p two-sided, Student t, sessions − 1 degrees of freedom.
  "Best day" = largest d in the direction of the mean.
- Block t: consecutive 5-session blocks; a last block under 3 sessions joins the one before (11 / 10 / 75 blocks).
- 2-year put-back only: the 5 warm-up list sessions are not in the builder's file, so for the first 5 scored
  sessions the lag flags on warm-up dates use the builder's P-GONE flags (PACK flags for the returned name).
  Affects at most 5 of 373 sessions of the put-back column, nothing else.
- R3 is the mean of per-session ratios (PREREG section 6); pooled ratios are shown beside it.
- No bar pack was opened by this script; it reads only `universe_live.parquet`, `universe_2y.parquet` and
  `sessions.csv` in `/home/user/kh20-scratch/build/`. Nothing dated 2024-11-01..2025-02-28 is touched.
  Alpaca requests: 0. MarcoFlow requests: 0.
- Rule / config changes inside the window (ARENA rulebook from 2026-12-02 and others in `research/ledger.jsonl`)
  do not touch these numbers: they are bar facts, not trade results.

## 9. Files

- `code/analyst_a_rates.py` — the one script (run: `/home/user/kh20-scratch/venv/bin/python code/analyst_a_rates.py`, 11 s).
- `analyst_a/per_session.csv` — config, session, r_full, r_surv, d, n_E_full, n_E_surv, n_rep_full, n_rep_surv (959 rows).
- `analyst_a/cells.csv` — one row per configuration, every column of PREREG section 6, bounds and class.
- `analyst_a/putback.csv` — mean d and day t with each of the largest dropped entities returned.
- `analyst_a/dropped_vs_kept.csv` — POST-HOC look 1.
- `analyst_a/summary.json` — own-rebuild check, the base-rate identity, the KH-04 basis check.
