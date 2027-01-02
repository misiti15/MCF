Educational only — not financial advice

# KH-20 — How far, and which way, does survivorship bend Move Hunt rates? — NOTES

**Verdict: FAIL (could not be measured).** In 57 recent sessions only 4 truly dead liquid names turned up (55 of
64,754 name-sessions, 0.09%; the pre-set line was 8 names / 100). Distance covered: 0-3 months. The hole in the
2-year tier before 2026-10-06 is projected, not measured.
**Which way, where anything shows (liquid names, $75-95M a day and up):** a survivor-only universe reads per-name
rates (base rate, repeat rate) slightly HIGH and lifts slightly LOW, each by about the share of names dropped. That
is pool-size arithmetic, not a fact about dead names: deleting any random names of the same count gives the same.
**How far:** base rate −0.09% (Live) / −0.59% (2-year, visible later-gone names); gap lift +0.35% / +0.85%;
opening-range lift +0.27%; repeat ratio −0.22% (sign unknown) / −0.17%; recall@50 +0.04 / −0.02 points. No standing
Move Hunt number moves by as much as 1% of itself.
**Names we could trade:** above $95M a day the dead names were tradable (54 of 56 rows inside 30 bp) but there were
only 3 movers among them. POST-HOC lead: with a $5M floor dead names are top-50 movers 3 times as often as matched
kept names (5.80% vs 1.86%, 14 names), yet 14 of those 18 extra movers fail the spread gate (after the gate: 4 vs 2).
**Correction to what we believed:** KH-04's lead "survivors understate the repeat rate" was not survivorship: 97 of
its 110 "gone" names are alive and had fallen under the $5 floor; the truly dead ones repeat at their base rate.

Run 2027-01-01-20 KH, lane H (Move Hunt). Written 2027-01-02 (market closed). **BAR STUDY** on **Live session bars**
(2026-10-06..2026-12-31, 57 good sessions, 52 with repeat flags) and **2-year history bars** (2025-04-07..2026-10-05,
373 good sessions). Not Live trades, not a 2-year backtest, not a Session replay. The two tiers are never mixed in
one number. No trade is formed and no R is shown, so no cost model applies. Facts are read at 09:50 ET; movers are
measured from 09:50 on. Rule-change context: none applies to a bar study; the bar tier changes at 2026-10-06
(minute-built daily bars with a $75M floor before, `1day` packs with a $95M floor after). No fresh holdout: every
session to 2026-12-23 had already been scored by KH-04.

Convention: d = full universe − survivor-style universe, per session. Negative d = survivor-style OVERSTATES.
Where a skeptic and an analyst disagree, the skeptic's number is used and the analyst's is shown beside it.

## 1. Failures first

1. **Too few dead names: the run fails its own line.** S-LIST drops 4 entities / 55 eligible name-sessions
   (KVUE 19, ROKU 23, VRNS 12, VAL 1; none after 2026-11-06; 44 rows in the 52 repeat-scored sessions). The builder
   counted 5 / 56; INDV is a rename to SUPN (Alpaca corporate action 2026-11-03, identical history), found by the
   universe skeptic. Either count is under PREREG's 8 / 100. The analysts' tables below still use the builder's
   5 / 56; with INDV kept, L1 is −0.00347 (t −5.91) and L3 −0.00387 (t −1.10), so nothing changes.
2. **"FIRM-NONE" on the Live tier could not have failed.** One event moves the Live repeat rate by 0.14% of itself;
   reaching the 2% line needs about 14 same-sign events, and the dropped names supplied 3 movers and 8 repeat-flag
   rows (all ROKU). The Live FIRM-NONE rows mean "3-4 names cannot move a rate", not "dead names behave like kept
   ones". Scaled to a 2.4% missing share, the Live interval for the primary is −25%..+2.9% of the ratio: a material
   bias is not excluded by the Live tier.
3. **The sign of the primary (L3, repeat ratio) is unknown.** Mean d −0.0038, but 16 of the 20 sessions that differ
   are positive; two sessions (2026-11-02, 11-04) are 128% of the sum and the sign flips without them.
4. **The Live comparison is not a test of the 2-year tier we hold.** All four dead names are in the actual 2-year
   packs (pulled 2026-11-17..20). Against that real pull the 30 Live sessions to 11-16 lose 0 dead names.
5. **Every firm row is what deleting any names gives.** Placebo (5 random kept names, same sessions, 400 draws):
   L1 observed −0.00353 vs placebo −0.00358 (p 0.99); L3 p 0.16; L2 0.16, L4 0.18, L5 0.23, L6 0.22. 2-year (15
   random names, 150 draws): Y1 p 0.20; Y3 placebo +0.0238 against +0.0392 observed (p 0.04 builder rule, about
   0.09 clean).
6. **The builder's "gone" sets held two renames.** INDV -> SUPN and PSKY -> SKYD. PSKY was the hottest "gone" name
   on the 2-year tier (mover rate 9.79%, repeat rate 12.86%); without it "later-gone names move more often" drops
   from +1.11 points (day t 2.45) to +0.68 (t 1.54), and it was already weak by name (entity t 0.79).
7. **The 2-year packs hold two companies twice.** PSKY / SKYD on 179 sessions and ECHO / SATS on 200 (SATS is a
   re-used ticker): 758 rows, 0.19% of the tier. Effect on the stored rates: base rate −0.11% (t −9.83), repeat
   ratio +0.22% (t 1.77), gap lift +0.14% (t 1.89). Small, but the same size as the effect being measured.
8. **The time slope is not a measurement.** Analyst C's +0.114 points of the eligible universe per 21 sessions
   (t 10.3, Newey-West 5.7) is a step made by 5 exits. PREREG's PASS clause needed this slope; it does not have it.
9. **Three analyst readings did not survive:** "merely went quiet" (C; they fell under $5), "names do not go out
   with a bang" (C; 7 of 73 last-week rows are movers at a $5M floor), "projected bias at most −2.6%" (C; a point
   value, range −2.4%..+9.8% from the same inputs, about −6% to −7% at the outer attrition edge).
10. **Unplanned Alpaca use.** PREREG planned no pull. 775 GET requests were made after scoring (analyst C 168 and
    the meaning skeptic 578, SIP quotes at 09:50 on Live dates; the universe skeptic 29: asset lookups, corporate
    actions, daily bars from 2025-03-03 on). All under 60 a minute, keys never printed, no order endpoint, no
    MarcoFlow, locked block not touched (earliest stamp read 2025-03-03).
11. Two analyst processes were killed for memory (shared limit) and rerun cleanly; outputs were re-read afterwards.

## 2. The 12 pre-registered configurations

All three analysts and all three skeptics rebuilt the five universes with own code: 0 cells differ from the builder.
Name-sessions full / survivor-style: Live 64,754 / 64,698 (S-REBUILD 64,402); repeat-scored Live 59,144 / 59,099
(S-REBUILD 58,832); 2-year 405,452 / 402,971.

| # | tier, universes | rate | sessions | full | survivor-style | mean d (relative) | day t / 5-session block t | w/o best / w/o top 2 days | best-day share | class by the letter | how to read it (skeptics) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Live, TRUE vs S-LIST | base rate % | 57 | 4.0961 | 4.0996 | −0.0035 (−0.09%) | −5.91 / −2.65 | −0.0034 / −0.0032 | 6% | FIRM-SMALL | an identity (residual 7e-16); same as any 5 deleted names |
| L2 | Live, TRUE vs S-LIST | repeat rate % | 52 | 7.2773 | 7.2977 | −0.0205 (−0.28%) | −1.41 / −1.49 | −0.0100 / +0.0002 | 52% | FIRM-NONE | not measured (6 sessions differ) |
| L3 PRIMARY | Live, TRUE vs S-LIST | repeat ratio | 52 | 1.7691 | 1.7729 | −0.0038 (−0.22%) | −1.10 / −1.23 | −0.0013 / +0.0011 | 66% | FIRM-NONE | not measured, sign unknown; put-back range −0.0041..−0.0013 |
| L4 | Live, TRUE vs S-LIST | opening-range lift | 57 | 5.3307 | 5.3165 | +0.0142 (+0.27%) | 1.61 / 1.35 | +0.0055 / +0.0050 | 62% | FIRM-NONE | positive on all 24 sessions that differ; 39% pool arithmetic, the rest one ROKU morning |
| L5 | Live, TRUE vs S-LIST | gap lift | 57 | 3.6318 | 3.6193 | +0.0126 (+0.35%) | 1.44 / 1.27 | +0.0038 / +0.0035 | 70% | FIRM-NONE | positive on all 23 sessions that differ; 31% arithmetic, the rest the same morning |
| L6 | Live, TRUE vs S-LIST | recall@50 % | 57 | 23.800 | 23.762 | +0.037 pts (+0.16%) | 1.00 / 1.00 | 0 / 0 | 100% | FIRM-NONE | one session (ROKU, 2026-11-02); t 1.00 is a constant for one non-zero session |
| L7 | Live, TRUE vs S-REBUILD | repeat ratio | 52 | 1.7691 | 1.7650 | +0.0041 (+0.23%) | 1.19 / 1.17 | +0.0038 / +0.0035 | 11% | FIRM-NONE | a flag change between two list pulls, not survivorship |
| L8 | Live, TRUE vs S-REBUILD | recall@50 % | 57 | 23.800 | 23.836 | −0.037 pts (−0.15%) | −0.57 / −0.55 | +0.001 / +0.039 | 102% | FIRM-NONE | three one-hit sessions (funds AGQ, UGL); not survivorship |
| Y1 | 2-year, PACK vs P-GONE | base rate % | 373 | 4.2485 | 4.2762 | −0.0277 (−0.65%) | −17.97 / −16.90 | −0.0271 / −0.0268 | 3% | FIRM-SMALL | arithmetic (placebo p 0.20) |
| Y2 | 2-year, PACK vs P-GONE | repeat ratio | 373 | 1.5161 | 1.5162 | −0.0001 (−0.01%) | −0.04 / −0.02 | +0.0003 / +0.0007 | n/a (sum near 0) | FIRM-NONE | two equal mechanical shifts cancel |
| Y3 | 2-year, PACK vs P-GONE | gap lift | 373 | 4.2387 | 4.1995 | +0.0392 (+0.93%) | 5.01 / 4.78 (4.41 with 75 blocks) | +0.0366 / +0.0347 | 7% | FIRM-SMALL | 67% pool arithmetic (+0.0264); real recall part +0.0128, t 1.65 |
| Y4 | 2-year, PACK vs P-GONE | recall@50 % | 373 | 28.193 | 28.174 | +0.018 pts (+0.06%) | 0.41 / 0.43 | +0.010 / +0.002 | 44% | FIRM-NONE | rank-shuffle noise (names removed one at a time sum to −0.065) |

Dropped entities / name-sessions as the builder defined them: S-LIST 5 / 56 (4 / 45 on L2, L3); S-REBUILD 12 / 352
(11 / 312 on L7); P-GONE 15 / 2,481. Corrected for the two renames: S-LIST 4 / 55, P-GONE 14 / 2,287.

**Exact Holm over the 12** (statistics skeptic; the analysts left it open): L1 2.3e-06, Y1 2.4e-51, Y3 8.4e-06,
the other nine 1.00. No class changes by the letter; nothing is MATERIAL. With 5-session block p-values L1's Holm p
is 0.24, and across its 5 entities t is −2.47: it is "firm" only because it is arithmetic.

**2-year rows, clean** (universe skeptic, POST-HOC: duplicated companies out of both sides, PSKY kept as SKYD; 14
entities / 2,287 rows; these replace the analysts' values as the best estimate):

| # | rate | full vs survivor-style | mean d (relative) | day t (block t) | w/o best / top 2 days | sessions |
|---|---|---|---|---|---|---|
| Y1 | base rate % | 4.2532 vs 4.2783 | −0.0251 (−0.59%) | −17.60 (−16.34) | −0.0247 / −0.0244 | 373 |
| Y2 | repeat ratio | 1.5006 vs 1.5032 | −0.0026 (−0.17%) | −1.07 (−0.97) | −0.0022 / −0.0018 | 368 |
| Y3 | gap lift | 4.2325 vs 4.1970 | +0.0355 (+0.85%) | 4.99 (4.42) | +0.0339 / +0.0324 | 373 |
| Y4 | recall@50 % | 28.184 vs 28.200 | −0.016 pts (−0.06%) | −0.36 (−0.39) | −0.006 / +0.001 | 373 |

Classes unchanged. Y4's sign flips; both values are zero.

**By the letter of PREREG section 7:** six of L1-L6 carry a class, which would read PASS, but the same section reads
FAIL below 8 dropped entities / 100 name-sessions, and the time slope PASS needs is 5 events. **Verdict FAIL.** No
re-windowing, no added universe was used to cross a line.

## 3. What does hold (as description)

- **Direction is arithmetic.** In a smaller pool with the same 50 movers, every per-name rate reads high by about
  the dropped share (2-year repeat RATE −0.66%, t −3.55, 373 sessions, POST-HOC; same as the base rate's −0.65%),
  their ratio is left alone, and a lift (recall x names / 50) reads low by about 1.5 times the dropped share.
- **Best bound on the repeat ratio** is the 2-year row: about ±0.6 per 1% of name-sessions dropped by session,
  −0.86..+0.75 by entity, so about ±2% at a 2.4% missing share and −4.8%..+4.2% at 5.6%. It assumes the 14-15
  later-gone names (all alive for the whole 2-year block) stand for the invisible dead ones. Untested.
- **Who the dead liquid names are (Live, $95M+).** Quiet large caps near the end of a deal: median ATR 1.62% vs
  3.25% for the universe, ADV20 $305M, 0 eligible mornings with a gap of 3% or more. Movers 3 of 56 rows (5.4%;
  exact 95% range 1.1%..14.9%; kept 4.09%). Repeats 0 of 8 flag rows (0%..36.9%). Spread at 09:50 (Alpaca SIP
  quotes sample): median 5.7 bp vs 15.6 bp for 112 size-matched controls; 54 of 56 pass 30 bp, 43 of 56 pass with
  the spread at most 25% of an assumed quarter-ATR stop.
- **The buy-out false-alarm mechanism has no support.** On 2-year history bars the later-gone names' gap-list
  mornings hit more often, not less: 25 of 77 (32.5%) vs 17.5% for kept names; on Live the dropped names were on
  the gap top 50 twice in 56 rows.
- **KH-04's lead was not survivorship.** Its "gone from the last 20 packs" set reproduces (9.64% vs 5.75%, ratio
  1.68, 1,431 repeat rows; 110-111 names). Split by today's status, 2-year history bars, 280 sessions:

| group | names | repeat rows | base rate | repeat rate | ratio | per-session difference vs names still there |
|---|---|---|---|---|---|---|
| gone from the packs, still listed and active | 97 | 1,043 | 6.09% | 11.31% | 1.86 | +3.87 pts, 257 sessions, day t 3.26, w/o best +3.51, w/o top 2 +3.15 |
| gone, off the list (dead) | 10 | 372 | 5.03% | 5.11% | 1.02 | −0.59 pts, 216 sessions, day t −0.42, w/o top 2 −0.46 |
| still in the last 20 packs | 1,742 | 49,983 | 4.24% | 6.36% | 1.50 | — |

  The 97 did not go quiet: 78 are the distress type, 80% last traded under $5 (median $4.84, median −50%, last-10
  true range 8.6% of price). They left the packs by falling through the $5 price floor and are in the 2-year packs
  for every day they qualified, so they make no hole. Knowing a name will later fall under $5 is hindsight.
- **The tier gap is not survivorship.** TRUE repeat ratio 1.77 on Live session bars (52 sessions) against 1.52 on
  2-year history bars (373), shown side by side. Closing it would need survivors to understate by about +6 per 1%
  dropped; the measured upper ends are +1.2 and +0.75. It is also not shown to be a tier effect: the 2-year tier's
  own 52-session blocks run 1.80, 1.35, 1.32, 1.47, 1.69, 1.49, 1.49, and Live sits 1.4 block-sd above their mean
  (Welch t 2.55 by session, 1.87 on blocks). The highest 2-year block is the earliest, where a hole would be largest.
- **Basis checks.** KH-04's A5 on the TRUE universe, 48 shared sessions: repeat 7.02% vs base 4.03%, ratio 1.74,
  +2.97 points, t 7.38 (published 7.11% / 3.95% / 1.80 / +3.16 / t 7.66 on 53 sessions). TRUE recall@50 on the
  daily basis is 23.95% against KH-04's 25.56% on the minute basis (53 shared sessions, −1.61 points, t −2.43,
  Holm 0.63): under the 3-point flag, but a Live level here is not KH-04's Live level.
- **Leak and data checks found nothing.** 09:50 facts of 2026-10-06 recomputed from the raw pack with pre-09:50
  bars only: 1,122 rows, largest difference 4e-16. Raw equals split-adjusted for all 16 dropped names; 56 of 56
  Live prior closes exact; the 3 Live mover rows are real. 2-year PACK recall equals KH-04's committed per-session
  numbers to 7e-15 on 88 sessions.

## 4. POST-HOC lead: the liquidity floor hides the dead names (meaning skeptic; passes nothing)

Live session bars, 57 sessions, same build with only the dollar floor changed.

| ADV20 floor | names a session | dead name-sessions (share) | dead movers | dead mover rate | kept mover rate | per-session difference | day t | w/o best / top 2 days |
|---|---|---|---|---|---|---|---|---|
| $95M (the study) | 1,136 | 56 (0.086%) | 3 | 5.36% | 4.09% | +0.13 pts | 0.05 | −1.17 / −2.56 |
| $5M | 2,365 | 345 (0.256%) | 20 | 5.80% | 1.90% | +4.66 pts | 3.03 | +3.82 / +3.28 |
| $1M | 2,447 | 351 (0.252%) | 20 | 5.70% | 1.81% | +4.69 pts | 3.07 | +3.85 / +3.31 |

- Against kept names of the same session, dollar-volume and ATR bucket: 5.80% vs 1.86%, +4.52 points, 53 sessions,
  day t 2.97, w/o best day +3.70, w/o top 2 +3.16, best-day share 20%. By name: 14 names, entity t 2.48, 10 above
  expectation, leave-one-out 4.21%..6.85%; PSNL is 7 of the 20 movers. Dead names are 0.78% of that catalogue.
- Caveats on the 14 names: INDV is a rename (16 rows, 0 movers; without it 20 of 329, 6.1%, 13 names: writer's
  arithmetic from `skeptic_meaning/wide_dead_quotes.csv` and the rename list); BIPC and BEPC (84 rows, 1 mover)
  may be renames too (without them 19 of 261, 7.3%). Not corrected for the 9 looks.
- **Tradable part (578 Alpaca SIP quote GETs at 09:50):** of the 18 dead movers below $95M, 10 pass 30 bp and 4
  pass the full gate (assumed quarter-ATR stop). Among gate-passing rows the mover rate is 3.39% (4 of 118) vs
  1.61% (2 of 124) for controls: not distinguishable. So the bend is mainly in bar rates, not in what could be
  traded. Shortability is unmeasured.
- MODEL only: carried in a straight line to the far end of the 2-year tier, about 4% of wide-universe names and
  about 13% of a wide catalogue's movers. Read as "could be material", not as a size.
- No standing KNOWLEDGE line uses 2-year history bars below a $75M floor for a who-moves rate, so this changes no
  standing number. It is a warning for wide-universe work on the 2-year tier (Explorer B29 included).

## 5. Other POST-HOC cells worth keeping (none passes a gate)

- **2-year recall, list rebuilt vs held fixed (analyst B, Holm over all 51 test cells by the statistics skeptic):**
  list effect from replacement movers +0.108 points (t 3.73, Holm 0.009, survives); pool effect −0.090 (t −2.51,
  Holm 0.45, does not); net +0.018 (t 0.41). "Dropped movers counted as misses" +0.129 is positive by construction.
- **Time profile (analyst C):** dead share of the eligible universe by date thirds 0.226% / 0.036% / 0.000%; no
  liquid name that traded in the last 38 sessions is off the list yet (lag or chance: not resolvable).
- **The bulk asset list is an irregular death clock (universe skeptic):** names dead 5 days to 1 month are already
  off it, QRVO and WBD were still carried 6 weeks after death, DNB is still listed after 16 months; single-symbol
  lookups return all of them as inactive. Merger exits of ever-eligible names held by the packs: 11 in 2026-10..12
  against 3 in the prior 18 months, so most earlier deaths are likely missing from the 2-year tier.
- **MODEL, not measured:** missing share of liquid names at 21 months about 2.4%, plausible 0.8%..5.6% (Poisson on
  5 exits; the fixed 2026-10-06 cohort gives 1.3%, 0.2%..4.6%). Repeat-rate bias with the 2-year later-gone rate
  (34 of 541): −1.4%..+1.0% at 2.4% missing, −3.4%..+2.4% at 5.6%. Even 5% missing moves the base rate about +0.9%
  and the repeat rate about −0.8%. No version reaches the 10% "material" line.

## 6. Configurations scored (counted)

| who | pre-registered | POST-HOC / other |
|---|---|---|
| Analyst A | 6 (L1, L2, L3, L7, Y1, Y2) | 2 looks (pooled dropped-vs-kept; date thirds) + the A5 basis check |
| Analyst B | 6 (L4, L5, L6, L8, Y3, Y4) | 12 fixed-list cells, 1 dropped-names look, 1 basis check |
| Analyst C | recomputes of L3, L6 (and L1, L5 for D4; not new) | 6 descriptive looks D1-D6 (in PREREG, no gate; D6 is a MODEL of 36 rows), 1 POST-HOC quote look PH-C1 |
| Skeptic, universe | rebuild of the 12 | 7 universe variants (42 cells), 5 single-name universes (20 cells), 2 placebo nulls (400 + 150 draws), pooled tables |
| Skeptic, statistics | rebuild of the 12 | 90 one-name-alone robustness cells, 8 POST-HOC cells, Holm over a family of 51 test cells |
| Skeptic, meaning | rebuild of the 12 | 9 POST-HOC looks (11 cells) |
| Writer | — | 1 arithmetic cell (wide dead set without INDV) |

**Total: 12 pre-registered configurations, scored once; about 200 post-hoc or robustness cells, all labelled, none
able to pass a gate.** Day t is shown as PREREG asked, but on differences that are 58-98% exact zeros it is the
wrong test; the sign-flip, placebo and entity versions above are the ones to read.

## 7. Still unmeasured

1. The real hole of the 2-year tier: names gone before 2026-11-17 that traded only before 2026-10-06. In no pack.
2. Death-event mornings on a true universe (0 in the Live window above $95M), and a name's last weeks on the
   2-year tier (P-GONE only moves the pull date by 6 weeks).
3. Any who-moves rate on 2-year history bars below the $75M floor; recall and lifts in the wide Live universe.
4. Distances beyond 3 months on the true tier.
5. Borrow / shortability of dead names; each live setup's own stop (the gate assumes 0.25 x ATR14, one quote minute).
6. Why each name left (no news source read); whether BIPC / BEPC are renames; whether SUPN's 5.70 ATR gap on
   2026-11-03 is a real fall or a join of two histories (it cancels in every difference here).
7. 80 PSKY rows before 2026-03 were not price-checked; 10 of 2,401 checked 2-year dropped rows have a prior close
   off by 0.5%-3.4%, all on the session after a half-day (kept names have the same issue).
8. The forward check of PREREG section 10 (first 40 good Live sessions from 2027-01-04, list snapshot at least 60
   days later) is still open and unchanged.

## 8. Files

- `PREREG.md`, `DISPATCH.md`, `BUILD.md`, `build/` (sessions, entity map, list snapshot, rename matches, counts).
- `ANALYST_A.md` + `analyst_a/`, `ANALYST_B.md` + `analyst_b/`, `ANALYST_C.md` + `analyst_c/`.
- `SKEPTIC_UNIVERSE.md` + `skeptic_universe/`, `SKEPTIC_STATS.md` + `skeptic_stats/`, `SKEPTIC_MEANING.md` +
  `skeptic_meaning/`.
- `code/` (builder, checks, one script set per analyst and skeptic; `build_kh03.py` / `build_kh04.py` are copies).
- `PROPOSALS.md` (nothing applied). Scratch data (reduced packs, quote caches) was deleted after the run and can
  be rebuilt from the public release packs with `code/build_kh20.py`; the Alpaca quote samples are kept as CSV in
  `analyst_c/ph_c1_quotes.csv` and `skeptic_meaning/wide_dead_quotes.csv`.
