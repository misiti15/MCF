Educational only — not financial advice

# KQ-16 setup-mix check for pooled Live cuts — PRE-REGISTRATION

Run 2027-01-01-09 KQ, area KQ-16, lane Q (tool + re-read). Written 2027-01-01 (US market holiday) BEFORE any average
R by bucket, setup or cell was computed in this run. The earlier steps (SOURCES.md, DATA.md) produced counts, coverage
and definitions only. Research only: nothing here changes a setup, exit, rule, config, account or the ledger, and no
protected item is proposed for change. The charter (research/kestrel/KESTREL.md), docs/RESEARCH_RULES.md and
docs/GLOSSARY.md override this file where they differ.

## 1. The question in plain English

MCF's memory holds several "pooled cuts": all lots are split into two buckets (wide stop / tight stop, before / after
13:00, low / high spread share, with / against the day's tide, since / before ARENA) and the buckets' average R is
compared. A pooled gap can come from two different things:

- **inside setups**: the same setup does differently in the two buckets, or
- **which setups**: different setups fill the two buckets, and those setups differ anyway.

KQ-01's second skeptic found one pooled gap of -0.059R (day t -1.9) that was -0.013R inside setups, because
tight-stop setups filled one bucket. Nobody has re-read the standing cuts that way. This run builds ONE helper that
shows any pooled Live gap three ways (pooled / inside setup / inside setup x time bucket) and re-reads the five
standing cuts with it. The answer reported is a count: of the 5 cuts, how many live inside setups, how many are
which-setup effects, and how many this much data cannot settle.

## 2. The one outside method and its source

**Kitagawa's two-part split of a difference between two rates** (E. M. Kitagawa, "Components of a Difference Between
Two Rates", Journal of the American Statistical Association 50(272), 1955; SOURCES.md S1, tagged search-confirmed, so
the formula is re-derived and unit-tested here, not trusted). It splits the pooled gap exactly into an inside-group
part and a mix part, using the average of the two buckets' weights.

Supporting pieces, all from SOURCES.md, used only as stated there: the fixed-effects (within) estimator as the
precise inside-setup figure (Gormley and Matsa 2014, S3), session-clustered error bars (Petersen 2009, S6), the
three-prints layout and per-unit tally (Bickel et al. 1975, S2), a fixed scan list (Alipourfard et al. 2018, S4) and
"group only on things fixed before entry" (Pearl 2014, S5).

## 3. Why it matters to the north star

The north star is finding moves beforehand and turning them into setups. Pooled cuts are where MCF's "what works"
list and several protected items come from, and they are the natural seed for new entry conditions. A cut that is a
which-setup effect says "these setups are better than those", which the per-setup records already say; it carries no
new information about WHEN or HOW a given setup should trade. A cut that holds inside setups is a real lead on
conditions. Knowing which is which stops research time going into conditions that are only a relabelling of the setup
list, and gives every later pooled cut a standard check. Mechanism being tested: setups differ by construction in
stop width, trigger window, side and the names they trade, so any bucket defined on those things is partly a setup
list.

## 4. Data and exact source labels

- **Source: Live** (journal run 1, kind `paper`, closed lots) from the 10 account journals (tips 2026-12-31 about
  21:00 UTC, hashes in data/hashes.txt), loaded by `code/make_lots.py` into the scratch panel
  `lots.parquet` (DATA.md section 4). 49,368 lots counted once (duplicate key setup|symbol|date|HH:MM), 316 setups,
  61 sessions 2026-10-06..2026-12-31.
- **Arena** = Testing A-H + Setup Generator, 32,905 lots (24,865 before ARENA, 8,040 since). **Graveyard** = 16,463
  lots, always in its own tables, never pooled with the arena and never in a verdict. No account leads a summary; a
  per-account population appears only where the published cut was defined on one (cut C2, side table W1).
- **R** = trade R after costs on ONE LR8 basis: `mcf.costs.cost_r_lr8` (rows before 2026-11-12 re-costed with the LR8
  model, later rows keep the booked after-cost P&L). Column `r`. Before-cost R (`r_gross`) is shown beside it as a
  description only.
- **Market-adjusted R** (secondary view only), column `r_adjb` = r - side x beta x SPY return from the entry minute
  to the exit minute (1-minute closes, forward-filled) x entry / abs(entry - stop). Beta is per symbol, fitted on the
  PRIOR <= 10 sessions' 5-minute log returns only (>= 3 sessions and >= 150 paired returns), shrunk 50% to its prior
  (signed ETF leverage, else 1.0), bounded -4..+4; the lot's own session is never in the fit. Built by the KQ-10
  loader (`add_madj`), available on 49,368 of 49,368 lots. Bars: the Live-session 1-minute packs (61 sessions) plus
  SPY patches for the short packs 12-02 and 12-15.
- **What-if rows** (journal run 2, signals not taken, simulated outcome, no costs charged) are NOT Live. They appear
  only in side table W1, labelled "What-if vs Live, two sources".
- **Not read:** the locked block 2024-11-01..2025-02-28 (every input starts 2026-10-06); Shadow, Session replay and
  all 2-year sources (not used at all).
- **KQ-10's holdout:** no average R by mechanism group, information source or family group is computed on
  12-02..12-31. Groups in this run are setups and setup x time (or setup x session) cells only.

## 5. Windows and rule changes inside them

Nothing is fitted, so there is no train / test split; windows are by date only. Each cut's **primary window is the
window its standing figure was published on**. Later and longer windows are pre-declared secondary rows.

| Name | Sessions | Dates |
|---|---|---|
| PUB-1119 | 33 | 2026-10-06..2026-11-19 (whatworks_1120 figures: PROT-01, 08, 10) |
| LATER | 28 | 2026-11-20..2026-12-31 (sessions the whatworks figures never saw) |
| PRE | 40 | 2026-10-06..2026-12-01 (before ARENA) |
| ARENA | 21 | 2026-12-02..2026-12-31 (since ARENA) |
| ARENA-PUB | 17 | 2026-12-02..2026-12-24 (STRENGTHS figures) |
| FULL | 61 | 2026-10-06..2026-12-31 |

Rule and config changes inside these windows, printed beside every table: FD windows 10-12; stacking and re-entry
10-13/14; twin cap and -2R per-setup limit 10-20; latch and ST-A 10-23; -2R latch in Primary 10-29; CF cost filter
10-30; LR1 / LR3 / LR8 11-12; TSZ1 half-size testing lots 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT
11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02** (26 setups change account); HALT-SCALE 12-03; Friday moves to
the Graveyard 12-07 / 12-14 / 12-21; rotation blocks through December. Half-days 11-27 and 12-24. Session 11-25 holds
2,778 lots on its own. The setup list differs by era (249 setups traded before ARENA, 244 since), so every
inside-setup figure prints the lots and setups it keeps.

## 6. Exact definitions

### 6.1 The helper (`code/setup_mix.py`, one function, no tuning knobs)

Input: a lot table, a two-bucket flag (A / B), the R column, the group column, the session column. Sign convention:
**A is the bucket the standing claim favours**, so every published gap is expected positive.

- Pooled gap `G` = mean R of A lots - mean R of B lots.
- For group s: nA(s), nB(s), mA(s), mB(s); shares pA(s) = nA(s) / NA, pB(s) = nB(s) / NB. Overlap groups = at least
  1 lot in each bucket.
- R is first re-centred on the mean R of all A and B lots together (this changes no gap; it makes the two
  which-setup lines below free of the arbitrary zero of R).
- **Inside part** `I` = sum over overlap groups of (pA + pB) / 2 x (mA - mB).
- **Mix part** `M` = sum over overlap groups of (mA + mB) / 2 x (pA - pB).
- **No-overlap line** `N` = sum over A-only groups of pA x mA, minus sum over B-only groups of pB x mB.
- Identity, unit-tested: `G = I + M + N`. **Which-setup part** `W = M + N`. **Inside share** = I / G.
- **Fixed-effects gap** `F` = sum of w(s) x (mA(s) - mB(s)) / sum of w(s), w(s) = nA x nB / (nA + nB). This equals the
  regression of R on the flag with one dummy per group. R is never "setup-adjusted" on its own.
- **Flag variance inside groups** `V` = 1 - (between-group variance of the 0/1 flag / its total variance).
- **Tally**: groups with >= 10 lots in EACH bucket; count with mA > mB and with mA < mB; two-sided exact sign test.
  Lots kept and setups kept are printed.

Three levels, same function, different group column:
1. pooled (no groups: G only);
2. group = setup (the journal `strategy` id; copies such as -WB / -FD are their own setups, per the owner's rule);
3. group = setup x time bucket, buckets 09:50-10:29, 10:30-12:29, 12:30-close by ET entry minute (the tod_1216
   buckets). For cut C2, where the time of day IS the flag, level 3 is setup x session instead.

Only things fixed before entry define groups. Exit reason, hold time and whether a latch later fired are never used.

### 6.2 Error bars (session-clustered; one rule for every figure)

- **Gap figures (G, I, W, F at each level):** delete-one-session jackknife. Each session's lots are removed in turn
  and the figure is recomputed (breakpoints and tags stay frozen; the overlap set is re-formed). t = figure /
  jackknife standard error. This works for every cut, including those whose flag is a whole-session property.
- Where both buckets trade inside the same session (C1, C2, C3), the **paired day t** is printed next to it: t of
  the per-session gap over sessions carrying both buckets, with that session count.
- **w/o best day / w/o top 2 days** for a gap figure: the figure recomputed without the session whose removal shrinks
  it most, then (greedy) without the next one. **Best-day share** = 1 - (figure w/o best day / figure); shown as
  "> 100%" if the sign flips.
- **Every bucket cited** (each A and B, each 4-cell row) carries the standard columns from `mcf/analytics/robust.py`:
  lots, sessions, avg R, avg R w/o best day, best-day share, day-clustered t (t of per-session mean R), avg R w/o top
  2 days.

### 6.3 The cuts (closed list; none will be added)

| Id | Standing figure (source) | Population | A (favoured) vs B | Primary window |
|---|---|---|---|---|
| C1 | Short stop terciles -0.187 / -0.074 / -0.045, 40 of 64 setups better wide (PROT-10) | arena short lots | wide third vs tight third of stop_pct | PUB-1119 |
| C2 | Core before 13:00 +0.207 vs -0.148 from 13:00 (PROT-08) | the 3 gap-down core setups in Testing H (then Primary): L3-gap-slope-fromopen-FD, RW3-gapdn-rsi5pop-flowsell-short-FD, RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | entry before 13:00 ET vs from 13:00 | PUB-1119 |
| C3 | "R falls steadily as spread / stop rises" across accounts, the Live half of PROT-01 (whatworks_1120 row 1) | arena lots with a quote (both sides) | low third vs high third of spread_frac | PUB-1119 |
| C4 | Tide cells: shorts on down days +0.238R, longs on up days +0.134R; with-tide +568R vs against -482R (STRENGTHS section 6) | arena lots on up and down days | with the tide (short on a down day, long on an up day) vs against it | ARENA-PUB |
| C5 | -0.173R per lot before ARENA vs -0.027R since (STRENGTHS section 1) | arena lots | since ARENA vs before | 10-06..12-24 |

Details, fixed now:
- `stop_pct` = abs(entry - stop) / entry. `spread_frac` = (ask - bid) / abs(entry - stop) from the quote stored on
  the lot (the fill-time quote, not the decision-time quote the gate read; 3 lots without a quote are dropped).
- **Tercile breakpoints** (C1, C3) = the 1/3 and 2/3 quantiles of the variable over the cut's population lots in
  PUB-1119. They are frozen and applied unchanged to every other window (so LATER is a forward read: PROT-10's own
  change guard asks for "stop tercile, per setup, on later sessions only"). The middle third is printed as a
  description and is not part of the gap. The whatworks finder script is not in the repo, so C1 and C3 are
  **re-measured under this definition, not reproduced**; the pooled figure obtained is printed next to the published
  one.
- **C2** uses entry minute `hm` < 780 (13:00 ET). DATA.md matched 530 core lots and 428 before 13:00.
- **C4 day tag** = `tide3` in data/spy_days.csv (written before this file, no R involved): SPY's 09:49 bar close
  (the 09:50 state) to the calendar close (13:00 on half-days), up above +0.25%, down below -0.25%, else flat. Flat
  days are outside the gap and printed as a description. The STRENGTHS tag script is not in the repo (its 5 / 7 / 5
  days against this tag's 6 / 5 / 6 on the same 17 sessions), so C4 is **re-measured, not reproduced**. The tag is
  known only at the close: C4 is a description of what happened, never a signal, and day-type switches are a rule-26
  topic that this run does not touch. The full side x day-type table (6 cells) is printed with the standard columns.
- **C5**: a whole-session flag. The inside-setup gap exists only for setups trading on both sides of 12-02, and it
  mixes the rulebook with the market of those weeks; the run cannot separate the two and will say so.
- **Graveyard**: C1, C3, C4, C5 on FULL in separate tables (C2's setups are not a Graveyard population).

### 6.4 Side table W1 (two sources, outside the Live table and outside every count of verdicts)

PROT-01's headline (blocked -0.41R vs taken -0.12R, t -4.16) compares what-if rows with Live lots. W1 re-reads it as
"What-if vs Live": blocked = what-if rows with reason "spread is #% of stop distance", counted once per
setup|symbol|date|HH:MM; taken = Live lots of the same accounts and window; **both before costs** (what-if
`r_multiple` vs Live `r_gross`), which understates the gate because blocked lots would have paid the wider spread.
Rows: Testing H (then Primary) on PUB-1119 (132 blocks, as published) and all arena accounts on PUB-1119. Groups:
setup, then setup x time bucket; tally over setups with >= 5 blocked rows and >= 10 taken lots. The published "same
basis" adjustment cannot be rebuilt, so W1 is a re-measurement. A what-if sum is never reported as "the rule cost /
saved R".

## 7. Walk-forward and look-ahead statement

- No model, threshold or weight is fitted to R. The only frozen quantities are the tercile breakpoints (from
  PUB-1119 lot attributes, applied forward) and the day tag bands (taken from the published cut).
- Betas for the market-adjusted view use prior sessions only.
- The C4 day tag uses the same day's close by design (hindsight label of a published descriptive table).
- Each primary figure is computed once on its registered window. No window is moved, shortened or extended to cross
  a line; the secondary windows below are the complete list.

## 8. Configurations (counted now) and multiple-testing control

A configuration = one cut x population x window x R view. The three levels are three prints of one configuration.

| Block | What | Count |
|---|---|---|
| **Primary** | C1-C5, arena, primary window, R after LR8 costs | **5** |
| Secondary windows | C1: LATER, PRE, ARENA, FULL. C2: FULL for Testing H, FULL for the 3 setups in all arena accounts, ARENA for Testing H. C3: LATER, PRE, ARENA, FULL. C4: ARENA (to 12-31), PRE. C5: FULL (to 12-31) | 14 |
| Market-adjusted view | C1-C5 on the primary window and on the longest window of each (FULL; for C4 ARENA) | 10 |
| Own-setup thirds | C1 and C3 on PUB-1119 and FULL: lots ranked into thirds INSIDE each setup with >= 30 lots, top vs bottom third (the KQ-01 skeptic form) | 4 |
| Graveyard | C1, C3, C4, C5 on FULL | 4 |
| Side table W1 | Testing H and all arena accounts, PUB-1119 | 2 |
| **Total** | | **39** |

- **Primary family = 5 tests**: the jackknife t of the level-2 fixed-effects gap F of each cut. Bonferroni, two-sided
  0.05 / 5 = 0.01 each: bar = the Student-t 99.5% point with (sessions in the figure - 1) degrees of freedom (2.74 at
  33 sessions, 2.92 at 17, 2.67 at 57). If tool check T5 shows the jackknife t over-rejects, the placebo's own 99th
  percentile of abs(t) replaces the bar where it is higher.
- **Secondary 34 cells**: description only. Benjamini-Hochberg at 10% across the 34 level-2 F tests, flagged in the
  table, never a verdict and never a basis for a proposal.
- Tool checks and placebo draws are not configurations (no result is chosen from them).

## 9. Read-outs and bars (numbers decided now)

### 9.1 Tool checks (must pass before a real figure is trusted)

| Id | Check | Pass |
|---|---|---|
| T1 | Synthetic lots, zero gap inside every group, different mix | abs(I) and abs(F) < 0.005R; W within 0.005R of G |
| T2 | Synthetic lots, true inside gap +0.10R, identical mix | I and F within 0.01R of +0.10; abs(W) < 0.005R |
| T3 | Identity on every real table | abs(I + M + N - G) < 1e-9 |
| T4 | Known case: KQ-01 skeptic 2 on its own window (arena, 10-06..12-24), pre-entry range / stop thirds rebuilt from the packs (analyst_c.py `pk_rr` definition) | pooled active-minus-quiet gap within 0.015R of -0.059 AND own-setup-thirds gap (setups >= 30 lots) within 0.015R of -0.013. If the pre-entry range cannot be rebuilt in 20 minutes of compute, T4 is reported "not run" |
| T5 | Placebo, 500 draws per cut: flag shuffled inside (setup, session) for C1-C3; session labels permuted for C4, C5 | mean F within 0.005R of 0; share of draws with abs(t) above the two-sided 5% point <= 7.5% (else the bar is raised as in section 8) |
| T6 | F from the weight formula equals the dummy-variable regression | difference < 1e-8 |
| T7 | Panel anchors | 24,865 and 6,966 arena lots (before / since to 12-24); 530 core lots, 428 before 13:00 |

T1, T2 and T6 run before any real R is read. T4 "not run" does not fail the tool; T4 run and missed does.

### 9.2 Verdict word per cut (primary window, level 2, applied in this order)

1. **cannot tell** if V < 0.20, OR lots in setups with >= 10 lots in each bucket are under 30% of the A + B lots, OR
   fewer than 15 sessions carry those setups' lots, OR (whole-session flags C4, C5) fewer than 5 sessions on either
   side.
2. **which-setup effect** if the inside share I / G is under 0.5, or F has the opposite sign to G. Marked "with an
   inside part" if F still clears the Bonferroni bar with G's sign.
3. **inside setups** if I / G >= 0.5 and F has G's sign; "established" if F clears the Bonferroni bar, otherwise
   "not established at this sample".

Also printed, not part of the word: whether the pooled gap itself clears abs(jackknife t) >= 2 on the window ("pooled
gap not established" if not); whether level 3 moves the answer (inside share changes by more than 0.25 or F changes
sign); the market-adjusted view; the later-window row.

### 9.3 Verdict for the run

- **INFRA**: any of T1, T2, T3, T5 (mean), T6, T7 fails, or T4 is run and missed, or the two analysts' lot counts
  differ and cannot be reconciled.
- **PASS**: tool checks pass; analysts A and B agree (section 10); at least 4 of the 5 cuts get a word other than
  "cannot tell".
- **PROMISING**: tool checks pass, analysts agree, 2 or 3 of 5 cuts get a word other than "cannot tell".
- **FAIL**: tool checks pass but 0 or 1 cut can be settled, or the analysts end with different verdict words on 2 or
  more cuts.

PASS means "the tool works and settles most standing cuts". It is not a statement that any cut is good or bad for
trading. The reported answer is the count of cuts by word; "all five hold inside setups" and "most are which-setup
effects" are equally valid results. No figure here is change-guard evidence for a protected item unless it meets
that item's own guard in docs/PROTECTED.md, and this run proposes no change either way.

## 10. Work split

- **Analyst A (registered primary computation).** Writes `code/setup_mix.py` and its tests; runs T1-T7; computes the
  5 primary configurations and the 14 secondary-window rows on R after LR8 costs from the scratch panel; writes
  ANALYST_A.md with one table per cut (three levels, all columns of section 6.2, lots and setups kept, rule-change
  line).
- **Analyst B (independent rebuild).** Own code from the raw journals (own SQL, own time conversion, own duplicate
  rule, own tags; `mcf.costs.cost_r_lr8` is the one shared piece because it IS the cost basis); own implementation of
  the split (must not import A's helper); recomputes the 5 primary configurations blind to A's numbers, then the
  pre-declared secondaries: market-adjusted view (10), own-setup thirds (4), Graveyard (4), W1 (2). Writes
  ANALYST_B.md.
- **Agreement**: lot counts per bucket equal; G, I and F within 0.002R; same verdict word on each cut. Differences
  are traced to a cause and reported, failures first; where they cannot be, the skeptic's numbers win.
- **Skeptic (separate pass) must try to break:**
  1. look-ahead: tercile breakpoints, the day tag, betas using the lot's own session;
  2. survivorship: setups retired, archived or moved to the Graveyard dropping out of one bucket (C5 above all), and
     what the no-overlap line hides;
  3. cost basis: LR8 on every Live lot, the 11-12 switch inside PUB-1119, W1's before-cost basis;
  4. one-day carry: 11-25 (2,778 lots), 10-22 and 11-12 for the core setups, jackknife vs paired day t;
  5. data gaps: short packs 12-02 and 12-15, half-days, 3 lots without a quote, fill-time vs decision-time spread;
  6. mixing sources: W1 kept out of the Live table; no Shadow or 2-year number anywhere;
  7. setup-mix shifts between eras: account moves on 12-02, sizing changes 11-17 and 12-02, same id with a different
     window or account, copies counted as separate setups;
  8. multiple testing: 39 configurations, 5 in the family; any claim resting on a secondary cell;
  9. the split itself: dependence on the zero of R, on the >= 10 lots rule, on time-bucket edges, whether "inside
     setups" is being read as "tradeable", and whether C1 and C3 are one cut counted twice (rank correlation of
     stop_pct and spread_frac, no R);
  10. reporting rules: no account leading, Graveyard apart, KQ-10 holdout untouched by mechanism groups, no rule-26
      topic turned into a proposal.

## 11. Compute and limits known now

About 1 hour: the panel is built; each configuration is a few group-bys times 61 jackknife deletions; T5 is 2,500
cheap draws; T4 needs one pass over the packs. No part of the window is unreachable. Known limits stated in advance:
61 sessions (21 since ARENA) is a small number of clusters; C2 has only 3 setups, so its inside-setup answer is
nearly the pooled one by construction; C1 and C3 share the stop distance; C4 and C5 flags are whole-session
properties, so their inside-setup gaps compare different days, not the same day.

---

## Amendment 1 (pre-score design review), 2027-01-01

Written by the design skeptic BEFORE any average R by bucket, setup or cell was computed in this run (the only new
numbers are lot / session counts and flag statistics from `code/prereg_review_counts.py`, which reads no R column).
Sections 1-11 above stand except where this amendment says otherwise; where they differ, this amendment binds.
Reasons are in PREREG_REVIEW.md.

### A1. Counts known before scoring (no R read)

| Cut, primary window | A lots | B lots | Sessions | Setups | Setups with >= 10 lots each side | Share of A + B lots in them | V |
|---|---|---|---|---|---|---|---|
| C1 | 2,910 | 2,911 | 33 | 112 | 29 | 61% | 0.50 |
| C2 | 428 | 102 | 25 | 3 | 3 | 100% | 0.96 |
| C3 | 6,132 | 6,131 | 33 | 213 | 96 | 86% | 0.86 |
| C4 | 3,788 | 1,713 | 12 (6 up, 6 down) | 185 | 26 | 38% | 0.51 |
| C5 | 6,966 | 24,865 | 57 (17 / 40) | 306 | 85 | 45% | 0.54 |

So the section 9.2 step-1 screen is already decided: C1, C2, C3 and C5 clear it; **C4 is "cannot tell" on its
primary window** (12 tide sessions, under the 15-session rule, which applies to every cut as written). C4's tables are
still printed; its ARENA-to-12-31 row (15 tide sessions) stays a description. The primary window is NOT moved to
rescue it.

### A2. Frozen numbers (replace "the 1/3 and 2/3 quantiles" wording in 6.3)

- C1 breakpoints (8,731 arena short lots, PUB-1119, `stop_pct` in percent of entry): **0.8487 and 1.6256**.
  Tight third = stop_pct <= 0.8487; wide third = stop_pct > 1.6256; the rest is the middle third.
- C3 breakpoints (18,394 arena lots with a quote, PUB-1119): **0.04782 and 0.09724**. Low third = spread_frac <=
  0.04782; high third = spread_frac > 0.09724.
- Short lot = `side_lbl == "short"`. Analyst B must land on the same breakpoints to 4 significant figures from its
  own build, or the difference is traced before any R is read.
- Own-setup thirds (section 8): inside each setup with >= 30 lots in that window, lots ranked on the variable with
  ties broken by order of entry time (`rank(method="first")`), cut into three equal parts; top vs bottom. Setups
  where the variable takes one value only are dropped and counted.
- Jackknife standard error = sqrt((n - 1) / n x sum of (figure without session i - mean of those)^2), n = sessions
  with at least one lot in the figure.

### A3. Verdict word per cut (replaces section 9.2; level 2, primary window, in this order)

The original rule gave a word from the point value of I / G alone. With the A1 counts every cut but C4 would get a
word whatever the data say, and a share taken over a pooled gap that is itself noise means nothing. New rule:

1. **cannot tell**: the section 9.2 step-1 screen, unchanged.
2. **pooled gap not re-measured**: the pooled gap G under this run's definition has the opposite sign to the
   published one, or abs(jackknife t of G) < 2. I, W and F are still printed; no split word is given.
3. Otherwise compute **D = I - W** (= 2 x I - G; it is positive exactly when the inside share is above one half, and
   does not divide by G) and its jackknife t:
   - **inside setups (firm)**: D >= 0, F has G's sign, and t of D >= +2.
   - **which-setup effect (firm)**: D < 0 or F has the opposite sign to G, and t of D <= -2.
   - **leaning inside setups / leaning which-setup**: the same point rule, abs(t of D) < 2.
   - **depends on setup weighting**: I and F have opposite signs (SOURCES S3); not firm.
4. Modifier, unchanged in meaning: "with an inside part established" when F clears the Bonferroni bar with G's sign.

Bonferroni bars (two-sided 0.01 each, 5 tests), with the degrees of freedom fixed now: C1 and C3 32 (bar 2.74); C2
24 (2.80); **whole-session flags use the smaller side's sessions - 1**: C5 16 (2.92), C4 5 (4.03). The T5 placebo
override in section 8 still applies where it is higher.

### A4. Verdict for the run (replaces the PASS / PROMISING / FAIL lines of section 9.3; INFRA unchanged)

Counted over the 5 primary cuts (C4 is already out by A1, so at most 4 can be firm):

- **PASS**: tool checks pass with T4 run and met; analysts agree; **at least 3 cuts get a firm word** (either
  direction).
- **PROMISING**: tool checks pass, analysts agree, 1 or 2 firm words; or 3+ firm words with T4 "not run".
- **FAIL**: tool checks pass and no cut gets a firm word, or the analysts end with different words on 2 or more cuts.

The headline stays the count by word: firm inside / firm which-setup / leaning (each way) / depends on weighting /
pooled gap not re-measured / cannot tell. Any of these is a valid result.

### A5. Other binding changes

1. **Cost is partly a function of the cut variable (C1, C3).** R after LR8 costs charges more to tight stops and
   wide spreads, and rows before 2026-11-12 (27 of PUB-1119's 33 sessions) carry the MODELLED LR8 cost. For C1 and C3
   the before-cost gap (`r_gross`: G, I, W, F, jackknife t) is a required companion line at every level, with the
   cost part (after-cost minus before-cost figure) shown. The word still rests on R after costs. This adds no
   configuration (same cut, same window, a stated second print) and matches PROT-10's guard wording ("net and gross").
2. **C2 level 3 (setup x session) is description only.** Of 63 setup-sessions 30 have lots on both sides of 13:00,
   28 are before-only, 5 after-only, and 1 has >= 10 lots each side. Sessions where a setup was stopped for the day
   by a per-setup latch before 13:00 (Primary from 10-29) can only be before-only, so the both-sides cells leave out
   the worst mornings and lean toward the morning. The before-only / after-only counts and the no-overlap line are
   printed beside it; no tally or sign test is read at that level. The same caution (afternoon lots exist only where
   the setup was not already stopped) is printed under every table that uses time buckets since 12-02.
3. **C1 / C3 published population.** The whatworks figures were "all accounts", which then included the Graveyard
   (trading from 10-21). This run's verdict population is the arena only. To let a reader see why a re-measured
   pooled figure differs from the published one without pooling the two, **2 description rows are added: Graveyard
   C1 and C3 on PUB-1119** (own table). Configurations: 39 -> **41** (secondary, description only; Benjamini-Hochberg
   now over 36 cells).
4. **T4 is one more read of real R** (the KQ-01 known case, a different variable): counted as **1 reproduction, not
   a configuration**; total reads of R = 41 + 1. T4 is fixed as: arena lots 2026-10-06..2026-12-24 with a pre-entry
   range, `pk_rr` built by the KQ-01 code (`research/kestrel/runs/2026-12-27-KQ-vol-forecast/code/analyst_c.py`),
   pooled thirds by `qcut`, own-setup thirds by `rank(method="first")` inside setups with >= 30 lots, R after LR8
   costs, gap = active third minus quiet third. Count anchors first: 31,530 pooled lots; 204 setups and 30,388 lots
   inside. A count miss above 1% is traced before the gap is read. T4 "not run" caps the run at PROMISING (A4).
5. **T5 placebo: 1,000 draws per cut** (was 500; the 99th percentile of 500 draws rests on 5 values). For C5 the
   permuted labels break the "one block of dates" shape of the real flag, so the placebo checks the size of the
   error bar only; C5's note that rulebook and market cannot be separated stands.
6. **C1 and C3 are not one cut counted twice**: Spearman rank correlation of stop_pct and spread_frac is -0.28 on
   PUB-1119 arena lots (-0.28 on shorts); of the 2,910 wide-stop short lots 1,377 are also low-spread and 404
   high-spread. Both stay in the family of 5. Skeptic item 9 (second half) is answered and need not be re-run.
7. **C4 is a hindsight description** (already stated) and, being "cannot tell" on its primary window, supports no
   statement about the tide inside setups beyond its printed tables. STRENGTHS section 6 already reports that every
   tide cell is negative once market-adjusted; this run does not present that as new.
8. **Order of the report**: cuts are listed C1, C3, C5, C4, C2, so the one cut defined on a single account (C2,
   Testing H) does not lead the summary.
9. **No proposal of any kind** follows from a word: not a 13:00 cut-off (PROT-08 backlog remedy), not a stop or
   spread change (PROT-10, PROT-01), not a day-type switch, not a gate (rule 26). Words describe where a gap sits.

### A6. Final configuration count

Primary 5; secondary windows 14; market-adjusted view 10; own-setup thirds 4; Graveyard 6 (was 4); side table W1 2.
**Total 41 configurations + 1 reproduction (T4).** Primary family 5 (Bonferroni); 36 description cells
(Benjamini-Hochberg 10%, flag only).
