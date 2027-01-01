Educational only — not financial advice

# I13 pre-registration: sector / ETF leadership — the sector fund against SPY, the stock against its sector (Indicator Explorer, 2027-01-01)

**Question.** Does it help to know whether a stock's sector is leading or lagging the market (its sector fund against SPY since 09:50 and over the last bars), whether the stock is leading or lagging its own sector, where the sector ranks among the sector funds, and how many sectors are beating SPY —
does that help guess Hunch's next 3-minute bar, does it add anything to what Hunch v2 already reads, and does it separate winners from losers in our setups?
**Report only.** This run measures next-bar guess quality. No order, setup, exit or Hunch change follows from it, and **no result here may be written up as a gate, a switch or a filter** (owner stop list, rule 26).
Protocol: `../INDICATORS.md`. **Method = I1's plan** (`../ind-vwap/PREREG.md`) in its newest form (`../ind-micro/PREREG.md`, I12): same rows, label, folds, models, settings, statistics and verdict rule, so results compare. Written before any reading was compared with any outcome.

## Known before writing (not blind)
- **Owner's anchor (2026-11-14):** the reference is the ~09:50 state, not the 9:30 open or the prior close. So the **headline readings are measured from 09:50**; the from-open forms that the code uses today are scored next to them.
- **Hunch v2 has two sector inputs, and for most names they are not sector inputs.** `sector_ret1` (the mapped fund's last-bar move) and `sector_fo` (its % from the open), both in the context half. Hunch's map (`mcf/hunch/data.py` `SECTOR`) covers **12 of the 200 names** (SOXL, SOXS, CRDO, MUU → SMH; MSTU, MSTX, CLSK, CORZ, HUT, CIFR, IREN, RIOT → IBIT). **For the other 188 names the two inputs are SPY's own values**, duplicates of `spy_ret1` / `spy_fo`.
- **Known by construction:** (1) so NOSECTOR (FULL minus those two) removes real information for 12 names only; FULL over NOSECTOR is expected near zero and a zero there says little about sectors. (I11's NOMKT already dropped the two together with seven index inputs.)
  (2) v2 also has `peer_*`: the move of the fund, out of 23, whose 3-min returns matched the name best over the previous 20 sessions. For many stocks that fund is its sector fund (a chip stock and SMH), so v2 already sees much of "the sector's last bar". PLUS over FULL asks only what a fixed sector map, the 09:50 anchor, the rank and the breadth of leadership add. The share of name-days where v2's peer is my mapped fund, and the linear R-squared of each new reading on FULL's inputs, are printed before any fit (input against input).
  (3) stock-vs-sector + sector-vs-SPY = stock-vs-SPY (I5's reading), exactly. The 1-bar stock-vs-sector reading is the last bar's move minus the sector's, so **one of the 1-bar readings will almost surely pass T1 through the last bar's move**; the over-`ret1` check is the one that matters.
  (4) `sec_lead950` and `sec_disp950` are one number per bar for all 200 names; I1 and I11 found such market-wide readings over-fit. `sec_disp950` has no direction at all.
  (5) For the 17 funds that are in the universe themselves, "the sector against SPY" is the name's own move against SPY.
- **Boundaries (stated so nothing is tested twice as a primary):** relative strength of the stock against **SPY / QQQ** is **I5**; beta / peer residuals, lead-lag and `peer_*` are **I19** (they stay in every version here except the described NOSECTOR-WIDE); SPY day type and Compass votes are **I11**; breadth of stocks is **I17**. I13 is the **fixed sector fund**: its move against SPY, the stock against it, rank and breadth of sector leadership. No beta is used in any reading.
- **Earlier result on a different question:** Explorer B4 (`../2026-12-24-B-sector-leaders/NOTES.md`, 10-year ETF bars): the leading minus the lagging sector ETF from the decision to 15:55 made −1.25 bp a day before costs (t −1.38); 0 of 124 trading rules passed; no sector ETF was seen to lead SPY. That was a hold-to-close trade in the funds; this run asks about the next 3-minute bar of the stocks. outsider_1222 s33 / s34 (sector ranks) had failed before it.
- **I1 on these rows** (`../ind-vwap/NOTES.md`): WEAK; `ret1` alone +0.0624% (t 9.2); the v2-like FULL +0.3136% over the base rate; extra columns cost skill even when scrambled (−0.0145%); every edge was gone after the next bar's first minute.
- **In the code** (rules read, no outcome):
  - `mcf/features.py` and `mcf/research/arena/indicators.py` have **no** sector column; the Setup Generator cannot pick one.
  - `mcf/report/compass_live.py`: `sector_up` = share of the 11 SPDR sector ETFs above their open; recorded (LEARN1), **not a vote**.
  - `mcf/strategies/steady_research.py` (`SECTOR_ETFS` = the 11 SPDR funds; `rs_sec` = the stock's return since the open minus that of the SPDR fund best correlated with it **today**): read by three research near-miss setups, live since 2026-12-02: **SR-R9D-inplay-sectorstrength-1130** (Testing C; ranks by `rs_sec`), **SR-R9F-inplay-momentum-vote** (Testing D, and a Graveyard block) and **SR-R10F-inplay-momentum-1100** (Testing B), where `rs_sec` is one of six votes. `mcf/options/watch.py` reads the same features (a watch list, no stock setup).
  - No other Live rule reads a sector fund. Setups that TRADE a leveraged sector fund (SOXL, SOXS) do not count as reading one.
- **These bars are not a virgin holdout.** The test months were used by the Hunch studies and by I1-I12. The setup holdouts Apr-Jun 2026 and 09-16..10-05 2026 lie inside them (no setup is chosen here; the T3 screen leaves them out). The live v2 guesses of 12-10..12-31 were scored by earlier Explorer runs for other indicators.
- Looked at while planning, no outcome attached: file layouts, rule texts, setup names, the company list of the 200 names, and the self-tests of `code/seclib.py` and `code/build.py` on **made-up bars** (random walks; shapes, ranges, identities with Hunch's own sector inputs, a plain-loop recomputation, a cut-off test). The real bars were still downloading when this was written; nothing real was read.

## Data
- **2-year backtest bars:** 1-min SIP, split-adjusted, Hunch's 200 names plus the sector funds XLB and XLRE (not Hunch names; read for the readings only), 2025-03-03..2026-12-31 (462 sessions; starts after the locked block 2024-11-01..2025-02-28, which is never read). First 24 sessions are warm-up: the pack holds about 438 sessions, 2025-04-04..2026-12-31.
- **Rows:** Hunch's 3-min bars closing 09:51..15:51 that had a trade, with a next bar that had a trade. **Label M1:** next close > this close, a tie = no.
- **Folds** (`ielib.Pack.folds`, unchanged): test months 2025-09..2026-12, **336 sessions, 16 full months**; fit on up to 240 sessions strictly before the month.
- **Parity check before any other fit:** FULL scored on I1's 332 sessions is printed next to I1's +0.3136%. Outside ±0.0005 points: look for a build bug first; if the cause is refetched bars, every T2 sentence carries both numbers.
- **Live** (run kind "paper"): closed trades 2026-10-06..2026-12-31, LR8 costs (`mcf.costs`), Graveyard always separate. **2-year screen:** see T3.
- Caveats as I1: the 200 names were picked on late-2026 liquidity; features are stored as float16. Plus: the sector map is one fixed table for the whole period (see below).

## The sector map (fixed before any data)
**Funds.** SPDR11 = XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC (Compass's list). **SECTOR17** = SPDR11 + SMH, XBI, KRE, IGV, IBIT, GDX. Not used as sector funds: SPY, QQQ, IWM (the market), SOXX (a copy of SMH), GLD, SLV, TLT, EWZ (not stock sectors).

**Hunch's 200 names: a hand table, `code/sector_map.csv`** (symbol, fund, sign, kind), written from what each company does, with no price looked at:
- **155 single stocks** → the industry fund where the list has one, else the SPDR sector fund: SMH 20 (chips), IGV 18 (software), XLK 22 (other technology), IBIT 8 (miners, MSTR, COIN), XLC 11, XLY 11, XLF 16, XLV 17, XBI 1 (MRNA), XLI 15, XLP 6, XLE 5, XLU 3, XLB 2.
- **6 leveraged / inverse funds, by their underlying:** SOXL, MUU, INTW → SMH; SOXS → SMH with sign −1; MSTU, MSTX → IBIT. They get the sector readings (signed), no stock-vs-sector reading.
- **17 funds that are a sector themselves:** the 15 of SECTOR17 that are Hunch names, plus SOXX → SMH and BITO → IBIT. Sector readings = the fund's; no stock-vs-sector reading.
- **22 with no sector** (SPY, QQQ, IWM, DIA, QQQM, IWF, TQQQ, SQQQ, PSQ, RWM, UVXY, GLD, SLV, TLT, USO, EWZ, EWY, EEM, EFA, IEMG, IEFA, VEA): only the two market-wide readings.
- Judgement calls, fixed now: big-cap biotech (ABBV, AMGN, GILD, VRTX) → XLV, MRNA → XBI; MSFT, ORCL and the software names → IGV; COIN and MSTR → IBIT; UBER → XLI; CRWV, NBIS, SHOP → XLK; BABA, MELI → XLY; USAR → XLB. It agrees with Hunch's own 12-name map. One table for the whole period (a company's sector rarely changes; not point-in-time).
- A wrong row found before scoring is corrected in AMENDMENTS.md; after a score exists the table is not touched.

**Any other traded symbol (Test 3): a point-in-time rule, `seclib.corr_pick`.** The fund of SECTOR17 whose **daily returns had the highest correlation with the symbol's over the 60 sessions before the first session of the trade's calendar month** (at least 40 paired days; re-picked monthly; earlier data only; daily closes from Alpaca daily bars, never before 2025-03-03). No fund reaches 0.30, or too little history → no sector (market-wide readings only).
A leveraged / inverse fund listed in `mcf.analytics.madj.ETF_BETA` gets that sign (its returns are multiplied by it first) and no stock-vs-sector reading. Described, no outcome: on the 155 hand-mapped stocks, how often this rule picks the hand table's fund.

## The 14 readings
Built by `code/seclib.py` (`sec_feats`, the one function for the pack and for T3; its docstring repeats these definitions) through `code/build.py`, both committed with this plan.
**Every reading at bar b's close uses only 1-min bars of that session that closed by then**: the name's, its fund's, SPY's and the 17 funds'. C = Hunch's 3-min close. **P950** = the last 1-min close of 09:45..09:49 (I5's anchor; no print in those five minutes = no since-09:50 reading that day). Moves are simple returns in %: **m950** = C against P950 (from the bar closing 09:51); **m1 / m3 / m5** = C against C one / three / five bars earlier in the session; **mfo** = C against the session's first print's open. E = the mapped fund; sgn = −1 for an inverse fund, else +1.

**(a) The sector against the market.**

| Reading | What it is |
|---|---|
| `sec_rs950` | sgn × (E's m950 − SPY's m950): the sector's lead over SPY since 09:50, in % points. **Headline** |
| `sec_rs1` | the same over the last bar |
| `sec_rs3` | over the last 3 bars |
| `sec_rs5` | over the last 5 bars |
| `sec_rsfo` | from the open (the form the code uses today: Hunch `sector_fo` − `spy_fo`) |

**(b) The stock against its sector** (single stocks only).

| Reading | What it is |
|---|---|
| `stk_rs950` | the stock's m950 − E's m950: leader or laggard inside its sector since 09:50 |
| `stk_rs1` | over the last bar |
| `stk_rs3` | over the last 3 bars |
| `stk_rsfo` | from the open (the form the SR- setups read, `rs_sec`) |

**(c) Leadership rank and breadth of leadership.**

| Reading | What it is |
|---|---|
| `sec_rank950` | E's place among the 17 funds by move since 09:50: 0 = weakest, 1 = strongest (needs 12 of 17; reversed for an inverse fund) |
| `sec_lead950` | share of the 11 SPDR sector funds beating SPY since 09:50, 0..1 (needs 8 of 11). One number per bar |
| `sec_disp950` | how far apart the sectors are: standard deviation across the 11 SPDR funds of (move since 09:50 − SPY's), % points. One number per bar |

**(d) Hunch v2's own — scored as they are.**

| Reading | What it is |
|---|---|
| `sector_ret1` | the mapped fund's last-bar move, % (Hunch's 12-name map; SPY's for the other 188) |
| `sector_fo` | the mapped fund's % from the open (same map) |

- The fixed numbers (09:45..09:49, 1 / 3 / 5 bars, 17 and 11 funds, 12 and 8 minimum, 60 / 40 sessions, 0.30) are set now; no variant of any of them is scored. No reading is a category.
- Not 14 independent ideas (see "known by construction"); Holm and the queue bar treat them as 14, the strict side. Missing = its own cell in `Bin1`, the mean in the logistic parts. So for names without a sector the group (a)/(b) readings sit in the "missing" cell, and that is said next to each result (names with a value: 178 of 200 for (a) and the rank, 155 of 200 for (b), all 200 for the market-wide two and v2's own).

## Statistics (all tests)
- As I1: skill = 100 × (1 − loss / reference loss), Brier (**primary**) and log-loss; 95% CI clustered by day (`ielib.skill`), with the best day's share and the value without it and without the top 2 days; the day-and-ticker t next to each primary.
- **T1 multiple testing:** two-sided p from the day-clustered t (335 df), positive skill required. Holm across the 14 (first step |t| >= 2.93). **Queue bar: t >= 3.73**, the same as I1.
- Every fit runs once with the settings below. A bug fix after a result exists goes in AMENDMENTS.md with both numbers. Anything not in this plan is marked [added] and counted.

## T1. Each reading alone
As I1: `ielib.Bin1`, 20 training-quantile bins, k = 2000, all training rows; against the training base rate: Brier and log-loss skill, hit rate next to the majority rate, ECE, calibration slope. The direction of each reading's link (up-rate in the top cells against the bottom cells) is printed: the stock follows its sector / keeps leading, or it reverts.
Splits (no verdict): the 5 time buckets; hindsight SPY day type (terciles on the 336 test sessions); the name's kind (single stock / leveraged / fund / no sector) and, for stocks, the mapped fund.
- **Controls (counted, 2):** `ret1` alone; the per-ticker base rate.
- **The three standing controls, for all 14 (counted, 4 each with the tie check):**
  1. **After-first-minute (bounce) label:** refit on "next bar's close > the close of its own first minute".
  2. **Last-bar control ("adds beyond the last bar's move"):** 20 `ret1` bins × the reading's cells, k = 2000, against the `ret1`-only table.
  3. **Over the ticker rate:** p = logit(ticker rate) + logit(Bin1) − logit(base), against the ticker rate.
  4. **Tie check:** refit and scored on rows whose next close changed.
  (The third standing control, scrambled dummy columns, is T2's PLACEBO.)
- Holm over 14 is printed for each check table. None changes the verdict, but **every sentence about a T1 pass carries those four numbers and the value without the top 2 days.**
- **Label fixed now:** if no reading passes Holm in the over-`ret1` table, a WEAK is written "WEAK (last bar's move only)"; if none passes on the first-minute label, "WEAK (bounce)". Scoreboard cell: best of 14 alone and best of 14 over `ret1`, side by side.

## T2. On top of Hunch v2
Same v2-like model, settings, 1.0M training rows and seed 0 as I1 (micro half = mean of HistGradientBoosting and `ielib.LR`; context half = `ielib.LR` with ticker intercepts; logit mean).

| Version | Inputs |
|---|---|
| FULL | as v2 |
| **NOSECTOR** | FULL minus v2's two own sector inputs: `sector_ret1`, `sector_fo` (context half) |
| NOSECTOR-WIDE | NOSECTOR minus v2's six `peer_*` inputs too (`peer_corr`, `peer_r1`, `peer_fo`, `peer_resid1`, `peer_r1_lag`, `peer_m1`; 8 inputs). An upper limit that belongs to I19; described, never a primary |
| **PLUS** | FULL + the 12 new readings in both halves |
| PLACEBO | PLUS with the 12 scrambled by whole sessions (I2's method: one swap per fold, seed 0, training within training, test within the test month, no session keeps its own; the 12 readings and 200 names stay together). The same number of added columns with the same shape |
| L-FULL | logistic parts only |
| L-secspy / L-stock / L-lead | L-FULL + group (a) 5 / group (b) 4 / group (c) 3 |

- **Primary: paired skill of PLUS over FULL and of FULL over NOSECTOR** on the same test rows, 95% CI (verdict) and 97.5% CI printed. The L-groups only describe where a gain sits.
- Printed before any fit (input against input): the linear R-squared of each removed input on the inputs kept (NOSECTOR, NOSECTOR-WIDE), of each new reading on FULL's inputs, and the share of name-days where v2's peer fund is the mapped fund.
- **Over-fitting or real harm? Fixed now, from PLUS over PLACEBO (paired) and PLACEBO over FULL:**
  - PLUS over FULL below 0 and PLUS over PLACEBO not below 0 (CI includes 0) = "costs skill the way scrambled columns do: over-fitting, no evidence the readings mislead".
  - PLUS over FULL below 0 and PLUS over PLACEBO with its CI below 0 = "worse than scrambled columns: real harm".
  - PLUS over FULL with its CI above 0 but PLUS over PLACEBO not above 0 = the verdict line carries "not told apart from scrambled columns".
  - PLUS over PLACEBO above 0 is never quoted alone as evidence of information.
- **Bounce check:** FULL, NOSECTOR and PLUS refitted on the first-minute label; the same paired skills. Ties: the two primaries on rows whose next close changed (a split, no refit). Split by kind of name (no refit): single stocks / Hunch's 12 mapped names / the rest.
- **Forward check, scored once, no verdict weight:** logit(PLUS) − logit(FULL) from the December fold (fitted on data before 12-01) added to the logit of the REAL live `p_v2`, against `p_v2` itself. Source: `origin/mcf-data-hunch`, guesses 2026-12-10..12-31 (all sessions available, expected 15), backfill rows out. Its standard error is printed first. These sessions were scored by earlier Explorer runs for other indicators, so it can agree or contradict, not prove.

## T3. In setups
- **Reading at entry:** `seclib.sec_feats` on the traded stock's own 1-min bars, its mapped fund's, SPY's and the 17 funds', at the last 3-min bar that closed at or before the signal time (`seclib.bar_at`). Map: the hand table for the 200 names, `corr_pick` for every other symbol. **Side-signed: x = side × reading** (higher = the sector, or the stock inside its sector, leaned the trade's way).
  **Primary: x1 = side × `stk_rs950` (the stock against its sector since 09:50), x2 = side × `sec_rs950` (its sector against SPY since 09:50).** Described: side × `stk_rsfo`, `sec_rsfo`, `stk_rs3`, `sec_rank950` (centred at 0.5). Signals before 09:51, symbols with no sector and symbols with no bars are dropped from the readings they lack and counted.
- **USES sector** = an entry condition that is really evaluated for that setup reads a sector fund's move or the stock's move against a sector fund: today the three SR- setups (`rs_sec`), plus any rule found on reading that does the same. Decided by the rule that runs, not a word search. **NOT** = everything else that can be read, including setups that only trade a sector fund and setups reading SPY / QQQ only (I5, I11). Unreadable = "unknown", left out.
  Start from I5's rule file (`../ind-rs/results/t3_live_rules.csv`), re-read for setups it lacks. **`results/t3_live_rules.csv` is written and committed before any R is loaded.**
- **Decided now, on counts:** a group with fewer than 2 setups of >= 20 trades, fewer than 200 trades or fewer than 20 traded sessions = "too few to test", still counted. (USES is three setups live since 2026-12-02, so it may well be too few; then the NOT group and the all-setups row carry T3, and that is said.)
- **Test (as I1):** R after costs on x, both centred within setup (setups with >= 20 trades), x scaled to one within-setup sd and clipped at 5: slope in R per sd, day-clustered; top minus bottom within-setup third; AUC; how many setups lean each way. **Primary = 4 Live slopes (x1, x2 times USES / NOT), Holm over 4**, p from t with (days − 1) df.
- **Checks of the 4 primary slopes (counted, 8):** one trade per bet (same stock, side, 5-min bar); I1's same-bar-same-side control.
- **Wording rule:** "passes" only if Holm p < 0.05 on raw trades and the one-per-bet t is at least 2. A USES setup already cuts on the reading, so its x has a narrow range and a flat slope there does not judge its rule. A slope is a description; it is not a gate proposal.
- **For every Live figure:** best day's share, without the best day and the top 2 days, day t, without 2026-11-25, before / after ARENA 12-02 (described: size 0.125%, −2R per-setup stop, cost filter and SHOCK-V all start that day), and the rule-change list for 2026-10-06..12-31 from `research/ledger.jsonl`. The share of trades mapped by the hand table and by the correlation rule is printed, and the primary slopes are shown for each (a split, no verdict).
- **Live** and **Live Graveyard** are separate tables, never pooled. **2-year screen** separate again, never pooled: I1's recipe (every Live lab setup with its own module, first qualifying bar per stock-day, own exits, screen costs, months 2026-01..03, 2026-08, 2026-09-01..15); if the frames do not fit the disk or time budget, the same months on the 200 Hunch names, labelled so; if that fails, "not run" with the reason.

## T4. Stability
- **Months:** Brier skill per calendar month for the 14 readings, PLUS over FULL and FULL over NOSECTOR. **All 16 months are full and all count.**
- **Horizon:** the 14 readings refitted on "close h bars later > this close" for h = 2 and 3, and on bar 2 alone and bar 3 alone, each against its own base rate; the h = 1 models of PLUS over FULL and FULL over NOSECTOR scored at h = 2 and 3.

## Verdict rule (fixed; I1's, with NOSECTOR in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NOSECTOR; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1 (t >= 3.73), **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 16**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**10 of 16**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- Gaps closed as I1: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it. Labels, qualifiers, controls, placebo rows, splits and the forward check are printed next to it and never raise or lower it.

## Planned configurations
| Test | Always scored | Count |
|---|---|---|
| T1 | 14 readings + 2 controls + 14 × 4 checks (bounce, over `ret1`, over ticker, tie) | 72 |
| T2 | 9 versions (FULL, NOSECTOR, NOSECTOR-WIDE, PLUS, PLACEBO, L-FULL, 3 L-groups) + 3 bounce refits + 1 forward | 13 |
| T3 | 6 readings × 2 groups × (Live, Graveyard, screen) = 36; + 4 primary slopes × 2 checks = 8 | 44 |
| T4 | 14 readings × 4 = 56; + 2 comparisons × 2 horizons = 4 | 60 |
| **Total** | | **189** |

Splits of the same predictions (time, day type, kind of name, fund, months, sub-windows, hand / correlation map rows of the same fit), day removals, before / after dates and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted. Skeptics' checks are counted on top and labelled.

## Changed or filled in against the brief
- 14 readings: 12 new + 2 of v2's own. v2 has no other sector input; its `peer_*` are left to I19 and appear only in the described NOSECTOR-WIDE.
- The map is a static hand table for the 200 names (so the pack needs no 60-session history and starts where I1's does) plus the 60-session correlation rule for every other symbol in T3.
- Sector funds = 17 (11 SPDR + 6 industry funds); rank over the 17, breadth and dispersion over the 11 SPDR funds. SOXX, GLD, SLV, TLT, EWZ, QQQ, IWM bars are fetched but enter no reading.
- No stock-level breadth and no Compass `sector_up` from the open (I17 / I11); the breadth here is of sector funds against SPY since 09:50.
- **16 full months:** the 75% and 60% bars are **12 of 16** and **10 of 16**. Holm's first step for 14 readings is |t| >= 2.93.
- `ielib.py` is I1's file, unchanged. `seclib.py` holds the reading definitions so T3 uses the same code.

## Not allowed
As I1: no tuning after a result, no threshold, bucket, bar count, fund list or map row picked from the tables, no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
And (rule 26): **no gate, filter, switch or per-setup Live filter proposal from a sector reading, for any setup or group, whatever T3 shows.** PROPOSALS goes only to the Hunch synthesis.
