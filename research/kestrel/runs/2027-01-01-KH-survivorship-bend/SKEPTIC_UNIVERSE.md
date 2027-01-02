Educational only — not financial advice

# KH-20 SKEPTIC — universe and leak lens

Run 2027-01-01-20 KH, area KH-20 (survivorship bend). Written 2027-01-02 by the adversarial skeptic for the
universe / leak lens. **BAR STUDY** on **Live session bars** (2026-10-06..12-31) and **2-year history bars**
(2025-04-07..2026-10-05). The two tiers are never mixed in one number. No trade is formed and no R is shown, so
no cost model applies. Nothing was committed.

**Short answer.** The analysts' arithmetic is right (my own rebuild matches the builder to 0.0 in all five
universes). The data are clean: no look-ahead, no split artefact among the dropped names, no locked-block read.
What does not hold is the reading. The "survivor-style" universes are partly the wrong names, and no row of
this run shows that dead names bend a rate by more than deleting any names of the same size would.

## Findings, ranked by how much they change the answer

### 1. The Live comparison does not test the stored 2-year tier, and its differences are noise-sized

- **All four really-dead Live names are in the actual 2-year packs.** KVUE, ROKU, VAL and VRNS were still on
  the list when the packs were pulled (2026-11-17..20). S-LIST is a rebuild imagined on 2027-01-02, not the
  tier we hold.
- **Against the actual pull, the Live block loses no dead name.** On the 30 Live sessions to 2026-11-16, the
  names the real pull did not carry are 3 entities / 22 eligible rows: KOLD (partnership flag) and two new
  listings (AIOK, VYLR). Base rate −0.0025 pts (−0.06%, mechanical); repeat rate 0; recall −0.074 pts
  (t −1.00, one session).
- **Placebo: drop 5 random kept names on the same sessions (400 draws).** Every observed Live difference sits
  inside the placebo spread.

| row | observed mean d | placebo mean | placebo sd | two-sided p |
|---|---|---|---|---|
| L1 base rate | −0.00353 | −0.00358 | 0.00077 | 0.99 |
| L2 repeat rate | −0.0205 | −0.0060 | 0.0102 | 0.16 |
| L3 repeat ratio (PRIMARY) | −0.0038 | −0.0003 | 0.0026 | 0.16 |
| L4 opening-range lift | +0.0142 | +0.0042 | 0.0080 | 0.18 |
| L5 gap lift | +0.0126 | +0.0058 | 0.0058 | 0.23 |
| L6 recall@50 | +0.037 pts | −0.011 | 0.038 | 0.22 |

- L1's day t of −5.91 is the same number any 5 deleted names give. It is arithmetic, as analyst A said.
- One name at a time: ROKU alone gives L3 −0.0026 and all of L6; KVUE gives L3 −0.0016; VRNS +0.0003.
- **Corrected verdict input: 4 entities / 55 name-sessions** (44 in the repeat-scored sessions), against the
  FAIL line of 8 / 100. See finding 2 for the fifth name.

### 2. Two "gone" names are renames the strict rule missed

Alpaca corporate actions (GET) and daily bars show the same history under both symbols, to the cent and share:

| old symbol | new symbol | date | effect |
|---|---|---|---|
| INDV | SUPN | 2026-11-03 | S-LIST drops 4 entities / 55 rows, not 5 / 56 |
| PSKY | SKYD | 2026-10-06 | P-GONE drops 14 entities / 2,287 rows, not 15 / 2,481 |

- The rule missed them because the new symbol was already in the packs on the same dates.
- Live rows barely move with INDV kept: L1 −0.00347 (t −5.91), L3 −0.00387 (t −1.10), L6 unchanged.
- **PSKY was the hottest "gone" name** (mover on 9.79% of rows, repeat rate 12.86%). Without it:

| 2-year history bars, pooled | rows | mover rate | repeat rate | ratio |
|---|---|---|---|---|
| removed names, builder (15) | 2,481 | 5.32% | 6.28% | 1.18 |
| removed names, corrected (14) | 2,287 | 4.94% | 5.31% | 1.07 |
| kept names | 402,971 | 4.19% | 6.37% | 1.52 |

- Per-session mover-rate gap, removed minus kept: **+0.68 pts, day t 1.54** (block t 1.55; w/o best day +0.59,
  w/o top 2 +0.51). The builder's set gave +1.11 pts, t 2.45. "Later-gone names move more often" is no longer
  firm.
- All 14 other removed names are real mergers: each has a merger record whose effective date is the day of or
  after its last bar.
- Of the 111 off-list pack symbols, 46 have a rename record and 34 point to a symbol a rebuild would carry.
  The builder carried 13. Only INDV and PSKY of the 21 missed ones were ever eligible.
- Analyst C's "36 off-list names in the Live packs" includes 8 such renames (BKHA, IHD, INDV, IPFX, IPXG, MSGY,
  VIDI, VUSE). Corrected mean per session: 9.3, not 10.6 (19, not 22, on 2026-10-06).

### 3. The 2-year packs hold two companies twice

- **PSKY / SKYD** on 179 sessions (2025-09-26..2026-10-05) and **ECHO / SATS** on 200 sessions
  (2025-06-05..2026-06-23): identical bars under two symbols. SATS is a re-used ticker (today a preferred
  stock) that serves EchoStar's old history.
- 758 rows (0.19% of the tier); on 32 sessions one company holds two mover places; 244 repeat-flag rows.
- Effect on the PACK rates (PACK minus de-duplicated PACK, 373 sessions):

| rate | mean d | relative | day t | w/o best / top 2 |
|---|---|---|---|---|
| base rate | −0.0047 pts | −0.11% | −9.83 | −0.0045 / −0.0043 |
| repeat ratio | +0.0033 | +0.22% | 1.77 | +0.0029 / +0.0024 |
| gap lift | +0.0061 | +0.14% | 1.89 | +0.0045 / +0.0032 |
| recall@50 | +0.009 pts | +0.03% | 0.44 | +0.001 / −0.007 |

- Small, but the same size as the survivorship effect being measured. P-GONE's removal of PSKY was a
  de-duplication, not a death.
- The Live packs have one such pair on one session (INDV / SUPN, 2026-11-02, neither a mover).

**Clean 2-year rows** (duplicates out of both sides, PSKY kept as SKYD; 14 entities / 2,287 rows):

| # | rate | full vs survivor | mean d (relative) | day t (block t) | w/o best / top 2 | analysts had |
|---|---|---|---|---|---|---|
| Y1 | base rate % | 4.2532 vs 4.2783 | −0.0251 (−0.59%) | −17.60 (−16.34) | −0.0247 / −0.0244 | −0.0277, t −17.97 |
| Y2 | repeat ratio | 1.5006 vs 1.5032 | −0.0026 (−0.17%) | −1.07 (−0.97) | −0.0022 / −0.0018 | −0.0001, t −0.04 |
| Y3 | gap lift | 4.2325 vs 4.1970 | +0.0355 (+0.85%) | 4.99 (4.42) | +0.0339 / +0.0324 | +0.0392, t 5.01 |
| Y4 | recall@50 % | 28.184 vs 28.200 | −0.016 pts (−0.06%) | −0.36 (−0.39) | −0.006 / +0.001 | +0.018, t 0.41 |

- Y2 here uses 368 sessions (my own flags skip the first 5, whose warm-up lists are not in the file).
- Classes do not change: Y1 and Y3 FIRM-SMALL, Y2 and Y4 FIRM-NONE. Y4's sign flips; both values are zero.
- Not pre-registered, same cut: repeat rate −0.048 pts (−0.76%, t −4.55); opening-range lift +0.036
  (+0.62%, t 4.17). Both are the pool-size effect below.

### 4. The firm rows are what deleting any 15 names gives

Placebo on the 2-year tier: 15 random kept names, each dropped on one real name's sessions (150 draws).

| row | observed (builder rule) | clean | placebo mean | placebo sd | p observed / clean |
|---|---|---|---|---|---|
| Y1 base rate | −0.0277 | −0.0251 | −0.0262 | 0.0013 | 0.20 / 0.36 |
| Y2 repeat ratio | −0.0002 | −0.0026 | +0.0021 | 0.0029 | 0.43 / 0.09 |
| Y3 gap lift | +0.0392 | +0.0355 | +0.0238 | 0.0071 | 0.04 / 0.09 |
| Y4 recall@50 | +0.018 | −0.016 | −0.043 | 0.036 | 0.07 / 0.43 |

- Y1 is pure arithmetic. Y3's excess over arithmetic is +0.015 (builder rule) or +0.012 (clean), about 1.7 to
  2.2 placebo sd. This agrees with analyst B's split (+0.026 arithmetic, +0.013 real, t 1.65).
- The clean column is compared with a placebo built on the builder's 15 patterns, so its p is approximate.

### 5. S-REBUILD (L7, L8) is not what the stored tier lacks

- AGQ, EPD, GS, UGL, ET and DDS are all in the actual 2-year packs. Their partnership flag or exchange code
  is on the 2027-01-02 list only. Of S-REBUILD's 7 still-listed names, only KOLD (7 rows) is absent.
- L7 and L8 describe a flag change between two list pulls. They say nothing about survivorship.

### 6. How much of the 2-year tier is missing is less certain than the model says

- **The bulk list is not a clean clock.** AES, TECH, OGN, IRDM, MKTX and VRNS died 5 days to 1 month before
  the snapshot and are already off it. QRVO and WBD had been dead 6 weeks at the November pull and were still
  carried. DNB (dead 16 months), CIVI and CADE are still listed as inactive.
- A single-symbol lookup returns every one of these as "inactive". Only the bulk list call, the one the pack
  builder uses, omits them. I pulled the bulk list again; it matches the scout's snapshot.
- **Deaths the packs hold are bunched at the end.** Ever-eligible names with a merger record: 11 in
  2026-10..12, 3 in the 18 months before. The stored tier very likely misses most earlier deaths, so the hole
  may be larger than D6's 2.4%.
- MODEL, not a measurement: with the corrected dead-name rates, even 5% of names missing moves the base rate by
  about +0.04 pts (+0.9%) and the repeat rate by about −0.05 pts (−0.8%). The conclusion "too small to explain
  the 1.52 vs 1.77 tier gap" holds at any plausible hole size.

### 7. KH-04's lead was not survivorship (confirms analyst C)

My reproduction of "gone from the last 20 packs" on the first 280 scored sessions (an approximation of KH-04's
DEV block): 110 names, 6,671 rows, 1,431 repeat rows, repeat rate 9.71% against a 5.79% base. KH-04 published
111 names, 9.64% and 5.75% on the same 1,431 repeat rows.

| what the "gone" names are | names | rows | base | repeat | ratio |
|---|---|---|---|---|---|
| still listed and active (left the volatility screen) | 97 | 4,813 | 6.13% | 11.48% | 1.87 |
| off the list, really gone (mergers) | 9 | 1,598 | 4.88% | 4.36% | 0.89 |
| inactive on the list (mergers) | 3 | 117 | 1.71% | 0% of 13 | — |
| rename (PSKY) | 1 | 143 | 7.69% | 9.30% | 1.21 |
| names still in the last 20 packs | 1,753 | 290,691 | 4.22% | 6.26% | 1.48 |

The KNOWLEDGE line of 2026-12-30 ("survivorship can understate a Move Hunt rate") rests on the first row,
which is names that went quiet, not names that died.

### 8. Leak and data checks: nothing broke

- **09:50 facts.** Session 2026-10-06 recomputed from the raw pack with separate code, using only minute bars
  stamped before 09:50 ET and daily bars dated before the session: 1,122 eligible rows, largest relative
  difference 4e-16 on prior close, ATR14, gap, opening range and relative volume. KVUE and ROKU match exactly.
- **Split adjustment.** Alpaca raw and split-adjusted daily bars are identical for all 16 dropped names. On
  Live, 56 of 56 prior closes equal the raw close, and every best move fits inside the raw day range. The 3
  Live mover rows are real.
- **2-year dropped rows.** 2,401 checked (80 PSKY rows before 2026-03 were not). 10 prior closes are off by
  0.5% to 3.4%, all on the session after a half-day (2025-07-07, 12-01, 12-26), where the prior close is built
  from half-day minute bars. Kept names have the same issue; 1 of the 10 is a mover row.
- **One glued history, in every universe.** SUPN on 2026-11-03 shows a 5.70 ATR gap (36.28 to 28.15 where
  INDV's history meets the merged company) and is a mover and a top-50 name. It cancels in every difference.
- **Locked block.** Earliest 1-minute stamp 2025-03-03. 61 `1day` packs opened, all Live, earliest row
  2026-07-20. No `bars2y-2024` tag. Analyst C's quote cache spans 2026-10-06..11-06. The analysts' scripts read
  only the builder's files. My own Alpaca bars start 2025-03-03.
- **Holm over all 12** (the step the analysts left open): Y1 p < 1e-9, L1 2e-6, Y3 8e-6; the other nine 1.0.
  No class changes.

## What I ran

- Own rebuild of catalogue, percentiles, score, top-50 lists and repeat flags inside any universe mask.
  Against the builder: largest difference 0.0 on all six rates in `t`, `sl`, `sr`, `p`, `pg`.
- POST-HOC, none can pass a gate: 7 universe variants (42 rate cells), 5 single-name universes (20 cells),
  2 placebo nulls (400 and 150 draws), the pooled tables above.
- Alpaca: 29 GET requests (19 single-asset lookups, 4 corporate-action pages, 4 daily-bar calls, 2 list
  calls), under 60 a minute, keys never printed. No MarcoFlow request. No order endpoint.

Files: `code/skeptic_universe_alpaca.py`, `code/skeptic_universe_rates.py`, `code/skeptic_universe_checks.py`,
`code/skeptic_universe_extra.py`, `code/skeptic_universe_placebo2y.py`, `code/skeptic_universe_actual_nov.py`;
results in `skeptic_universe/` (`rates.json`, `checks.json`, `extra.json`, `placebo_2y.json`,
`actual_nov.json`, `placebo_live.csv`, `off_list_renames.csv`, `dropped_price_basis.csv`,
`off_list_pack_per_session.csv`). The Alpaca reference cache stays in `/home/user/kh20-scratch/skeptic_universe/`.

## Limits of my own checks

- The rename list comes from Alpaca's corporate-action records for pack symbols that are off the list or
  inactive. A rename with no record would still count as dropped.
- The placebo matches each dropped name on sessions only (eligible on 80% or more of them), not on price,
  liquidity or volatility.
- My DEV window for the KH-04 reproduction is the first 280 scored sessions; KH-04's exact split was not
  re-read. Names and row counts differ by 1 and 50.
- The look-ahead recompute covers one Live session and five facts. The builder's perturbation test covers the
  rest and I did not repeat it.
- Whether SUPN's 2026-11-03 price step is a real fall or a join of two histories was not settled.

**Claims that survive:** verdict FAIL on the dropped-set line (now 4 entities / 55 name-sessions); every
analyst number as arithmetic; base-rate bias is mechanical (L1 −0.09%, Y1 −0.59% clean); no measurable bias on
the repeat ratio (L3 −0.22%, Y2 −0.17% clean, both inside noise); recall@50 unmoved; survivorship of this size
cannot explain the 1.52 vs 1.77 tier gap; KH-04's post-hoc lead was a volatility-screen effect; no look-ahead,
no split artefact, no locked-block read. **Claims that do not:** "5 dropped entities" and "15 later-gone
names" (INDV and PSKY are renames); "later-gone names are movers more often" as a firm result (+0.68 pts,
t 1.54 once PSKY is out); Y3 gap lift as a finding about dead names (p 0.04 to 0.09 against deleting any 15
names); any survivorship reading of L1's t −5.91, of L7 / L8, or of the Live rows as a test of the stored
2-year tier; the D2 slope and D6's 2.4% as a measured size of the hole; the KNOWLEDGE line that survivorship
understates the repeat rate.
