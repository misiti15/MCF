Educational only — not financial advice

# I1 pre-registration: VWAP distance and VWAP std bands (Indicator Explorer, 2026-12-28)

**Question.** Does a stock's position against its session VWAP help guess Hunch's next 3-minute bar, does it add anything to what Hunch v2 already
reads, and does it separate winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows from this.
Protocol: `../INDICATORS.md`. Written before any reading was compared with any outcome.

**Known before writing (not blind).**
- **Hunch v2 already has two VWAP inputs:** `vwap_atr` (context half) and `vwap_z` (micro half). So "incremental" has two parts: what v2 loses
  without them (FULL over NOVWAP) and what extra VWAP readings add (PLUS over FULL).
- B16: VWAP crosses and distance were not worth their cost over 15-120 minutes; the usual pull-back is about 2 bp against about 7 bp of cost.
  A next-bar lift found here is therefore a guess-quality result, not a trade.
- v2's authors saw bid-ask bounce in the label: a bar that closes on the bid tends to be followed by a higher close. VWAP distance could pick that up.
- **These bars are not a virgin holdout.** The v2 study used dates to 2026-12-09, and Hunch v1 was validated on 2026-03..10-07. Apr-Jun 2026 and
  09-16..10-05 2026 (setup holdouts, rule 2) are inside the test months; Hunch already used them, no setup is chosen here and the T3 screen leaves them out.
  Only the live v2 guesses of 12-10..12-24 are fully out of sample.
- Looked at while planning, with no outcome attached: trade counts, setup rules, session counts, file layouts.

## Data
- **2-year backtest bars** (1-min SIP, split-adjusted, Hunch's 200 names, 2025-03-03..2026-12-24, about 22 months; starts after the locked block, which is never read).
  First 24 sessions are warm-up. The pack holds 434 sessions, 2025-04-04..2026-12-24.
- **Rows:** Hunch's 3-min bars closing 09:51..15:51 that had a trade, with a next bar that had a trade. **Label M1:** next close > this close, a tie = no.
- **Folds** (`ielib.Pack.folds`): test months 2025-09..2026-12, 332 sessions; fit on up to 240 sessions strictly before the month.
  The window is still growing at first (102 sessions for 2025-09) and is full from 2026-04 on. December 2026 stops at 12-24: **15 full months + 1 part month.**
- **Live** (paper): closed trades of 2026-10-06..12-24, LR8 costs in, run kind "paper", 1-min raw SIP bars. Graveyard always separate.
- **2-year screen:** see T3.
- Caveats: the 200 names were picked with late-2026 liquidity (survivorship); cents-based v2 inputs are off for later-split names, equally in every T2 model;
  features are stored as float16. Fixed readings: `code/build.py` as committed with this plan.

**The 15 readings** (at bar b's close, bars <= b): `vwap_atr` (distance / 3-min ATR), `vwap_z` (/ bar sigma), `v_pct` (%), `v_datr` (/ prior 14-day daily ATR), `v_sd` (/ volume-weighted sd = the std bands),
`v_band` (band number: cut at -2, -1, 0, 1, 2 sd), `v_slope5` (VWAP change over 5 bars / ATR), `v_side` (bars on this side, signed), `v_cross` (crosses since 09:51),
`v_reclaim` (cross up / down in the last 3 bars), `v_width` (band sd / bar sigma), `v_touch` (touched and held or rejected), `v_breadth` (share of the 200 above VWAP), `v_spy_sd`, `v_qqq_pct`.

## Statistics (all tests)
- Skill = 100 x (1 - loss / reference loss), for Brier (**primary**) and log-loss. 95% CI clustered by day (`ielib.skill`), always with the best day's share and the value without it.
- **T1 multiple testing:** two-sided p from the day-clustered t (331 df), positive skill required. Holm across the 15 (first step |t| >= 2.96).
  **Queue bar:** 15 indicators x 15 variants = 225 tests, Bonferroni, **t >= 3.73**.
- Every fit is run once with the settings below. A bug fix means a re-run, recorded in AMENDMENTS.md. Anything not in this plan is marked [added] and counted.

## T1. Each reading alone
- Model `ielib.Bin1`, fixed: 20 training-quantile bins, shrink weight k = 2000 rows toward the training base rate; `v_band`, `v_reclaim`, `v_touch` as categories. All training rows.
- Against the training base rate: Brier and log-loss skill, hit rate next to the majority rate (guess = p > 0.5; majority = the training base rate's side), ECE (20 groups), calibration slope (logistic of y on logit p).
- **Splits (described, no verdict):** the 5 time buckets; hindsight SPY day type (terciles of SPY open-to-close, cut on the 332 test sessions only).
- **Controls (counted):** `ret1` alone in the same model, and a per-ticker base rate (training up-rate by ticker, same k).
- **Second baseline, only for readings that pass Holm:** p = logit(ticker rate) + logit(Bin1) - logit(base), scored against the ticker rate. It shows whether the reading does more than sort tickers that tie often.
- **Bounce check, all 15:** same model refitted on label "next bar's close > the close of its own first minute" (tie = no; bars without a first-minute trade dropped), against that label's training base rate. This label shares no price with the reading.

## T2. On top of Hunch v2
- **v2-like model per month,** on 1.0M training rows drawn without replacement (seed 0; the same rows for every version; all rows if fewer):
  logit mean of the **micro half** (plain mean of HistGradientBoosting 300 rounds, lr .04, 31 leaves, min leaf 5000, l2 1, no early stopping, seed 0; and `ielib.LR` l2 100 without ticker intercepts, i.e. one dummy group)
  on `meta.micro`, and the **context half** (`ielib.LR`, l2 100, with ticker intercepts) on `meta.ctx`.
- "v2-like", not v2: the real context half used a 250-session window, and the real micro logistic used median / IQR scaling and no time dummies. Reported once without a bar: FULL's skill over base, and its correlation with the real live p_v2.

| Version | Inputs |
|---|---|
| FULL | as v2 |
| NOVWAP | FULL minus `vwap_atr`, `vwap_z` |
| PLUS | FULL + the 13 `v_*` readings in both halves |
| L-FULL | logistic parts only (micro LR and context LR, logit mean) |
| L-distance / L-bands / L-path / L-market | L-FULL + (`v_pct`, `v_datr`) / (`v_sd`, `v_band`, `v_width`) / (`v_slope5`, `v_side`, `v_cross`, `v_reclaim`, `v_touch`) / (`v_breadth`, `v_spy_sd`, `v_qqq_pct`) |

- **Primary: paired skill of PLUS over FULL and of FULL over NOVWAP** on the same test rows. The four groups are against L-FULL and only describe where a gain sits.
- Two primary comparisons give two chances, so the 97.5% CI is printed too; the verdict uses 95% as fixed below.
- **Bounce check:** FULL, NOVWAP and PLUS refitted on the first-minute label (same rows where it exists); same paired skills.
- **Forward check, scored once:** logit(PLUS) - logit(FULL) from the December fold (fitted on data before 12-01) added to the logit of the REAL live `p_v2`, against `p_v2` itself, with the outcome in the file.
  Source: `origin/mcf-data-hunch`, guesses/2026-12-10..12-24, backfill rows out. Only 11 sessions: it can contradict or agree, not prove. Its standard error is printed first, and it carries no verdict weight.

## T3. In setups
- **Reading at entry:** the last 1-min bar complete at the signal time. Side-signed (x = side x reading): `v_sd` and `v_datr` **primary**; `v_slope5`, `v_side`, `v_cross` (unsigned), `v_width` (unsigned) described.
  Bars after 09:30 of that day only. `v_datr` needs the prior 14 daily ranges: daily SIP bars by GET outside market hours; symbol-days changed by a later split are dropped and counted.
- **USES VWAP** = an entry condition that is really evaluated for that setup reads the stock's own VWAP. A word search is not enough: several modules (the ST family) carry VWAP code that their rule never runs.
  Setups that read only market VWAP (QQQ's, or breadth above VWAP) are listed and counted as NOT. Exits do not count. **The list is written to a file before any R is loaded.** Rules that cannot be read: "unknown", left out.
- **Test:** R after costs on x, both centred within setup (setups with >= 20 trades), x scaled to one within-setup sd and clipped at 5: slope in R per sd, day-clustered.
  Next to it: mean R of the top minus the bottom within-setup third, day-clustered, with best-day share and value without the best day; AUC for win / loss; how many setups lean each way.
- Live primary = 4 tests (2 readings x USES / NOT), Holm. The USES minus NOT difference is described. A setup that selects on VWAP has a narrow range of x, so a flat slope there does not mean its rule is useless.
- **Live** and **Live Graveyard** are separate tables. **2-year screen** separate again, never pooled: A14's method (`../2026-12-27-A-seat-overlap/build/`), every Live lab setup run with its own module,
  first qualifying bar per stock-day, own exit geometry, screen costs (not LR8), months 2026-01..03, 2026-08, 2026-09-01..15. Same tests, `v_sd` rebuilt from the same packs' 1-min bars.
  If the frames do not fit the disk or time budget: the same months on the 200 Hunch names only, labelled so. If that fails too: "not run".
- Rule changes inside the Live window to print with every figure: ARENA 12-02 (0.125% size, -2R per-setup stop), halt scaling 12-03, lineup changes 11-16, 11-20, 12-07, 12-09, 12-10, 12-15, 12-17, 12-21; 12-24 is a half day.
  A before / after 12-02 split is shown (described).

## T4. Stability
- **Months:** Brier skill per calendar month for the 15 readings, PLUS over FULL and FULL over NOVWAP. "Share of months positive" uses the 15 full months; December is shown, not counted.
- **Horizon:** the 15 readings refitted on "close h bars later > this close" for h = 2 and 3 (h = 1 is T1), each against its own base rate.

## Verdict rule (fixed)
"Incremental" = PLUS over FULL **or** FULL over NOVWAP; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1, **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 15**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**9 of 15**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- Gaps closed now: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings + 2 controls + 15 bounce | up to 15 second baselines | 32 to 47 |
| T2 | 8 versions + 3 bounce + 1 forward | | 12 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) | | 36 |
| T4 | 15 readings x 2 horizons (months are splits, not fits) | | 30 |
| **Total** | **110** | **15** | **110 to 125** |

Splits, monthly tables and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted.

## Changed or filled in against the brief
- Full months are 15, not 16 (December stops at 12-24); the 75% and 60% bars are written as 12 and 9 months.
- Day-type terciles are cut on the test sessions only; the library cuts them on all pack days, training days included.
- The per-ticker second baseline is combined with the reading, because a reading without ticker information cannot fairly be scored against one that has it.
- VWAP use is decided by the rule that runs, not by the word in the code. "2-year" bars cover 22 months here.
- Added: the bounce check for all 15 readings, the definition of "partly bounce", the log-loss tie-break, the screen fallback.

## Not allowed
No tuning after a result, no threshold or band picked from the tables, no per-setup Live filter or gate proposal from short samples (rule 26), no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
