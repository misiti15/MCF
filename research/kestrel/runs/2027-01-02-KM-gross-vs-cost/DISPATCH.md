Educational only — not financial advice

# KM-05 dispatch (dedup record) — "Gross vs cost split of the v0 null" = Kestrel-M v5

Run 2027-01-02-00 KM. Research only, report only. Written before any pre-registration or number of this run.
Searched: `research/kestrel/REGISTRY.md` (all lanes), `KNOWLEDGE.md`, `research/explorer/TOPICS.md` and
`INDICATORS.md`, `research/backlog.jsonl` titles (110 hits on cost / slip / spread / fill / scorer), the 213
`research/` folder names and the NOTES / REPORT headlines of every neighbour below, `docs/RESEARCH_RULES.md` rule 26,
`docs/PROTECTED.md`, `mcf/costs.py`, `mcf/execution/runner.py` (cost filter).

## Verdict
- **Not a duplicate: about 35-40% of KM-05 is already answered, under half.** dup = false.
- **Not guardrailed as a measurement.** It becomes rule-26 territory the moment a result is worded as a skip, gate,
  floor, size or entry-speed idea (see "Guardrails"). Report only.
- Already answered: what LR8 charges and that it is arithmetic; that paper fills sit about 5 bp / 0.04R behind the
  reference price and the spread ranks that slip; that the v0 / v3 scores read on gross R inside setups show no
  more than on net R.
- Not answered anywhere: (1) a scorer TRAINED on a before-cost label (gross R, R from the reference price), scored
  the PLAN.md section 6 way across setups; (2) the v0 null split into its four pieces with session error bars;
  (3) a walk-forward forecast of a lot's realised entry slip judged against a no-fit arithmetic baseline.

## Overlap table
All numbers Live (paper fills), LR8 basis, unless the row names another source.

| neighbour | what it already answered | KM-05 must NOT redo |
|---|---|---|
| **v0** `model/V0_RESULTS.md` | Net LR8 R only: per-session rank corr +0.015 (day t 0.59), top tenth −0.067R vs rest −0.106R, gap +0.003R (t 0.05); 36 OOS sessions, 34,811 lots, OOS avg −0.128R; 6 configs | Re-fit v0 as a "new" result. Use it frozen as the reference row |
| **KM-01 / v1** `runs/2026-12-28-KM-move-target/SKEPTIC_LEAK.md` §4, `SKEPTIC_STATS.md` | Reference price → fill +0.0103 ATR (day t 16.8), about 0.04R, 5.3 bp mean / 4.7 bp median, 63% of fills worse than the reference; given back by the next 5-min bar open (−0.0104 ATR, t −18.8). `spread_bps` ranks the slip +0.186 (t 19.7), `stop_atr` +0.718 (t 39.6). Best tenth by `mhat60`: about 0.00R before costs against a 0.04R cost; realised gross R of that tenth −0.027 (−0.054 w/o best day, day t −0.66) | Re-measure the average slip or "does the spread rank the slip": known. Count a slip forecast as skill only above the arithmetic baseline |
| **KM-02 / v2** `runs/2026-12-30-KM-never-worked/SKEPTIC_STATS.md` §4 | `p_nw` against gross R +0.037 (t 1.69) vs +0.052 (t 2.31) net: part of it is cost (low-`p_nw` lots carry 0.063R of cost). Geometry + cost 8 columns = the whole model (AUC 0.600 vs 0.598) | A never-worked or excursion label (KM-15 / KM-16) |
| **KM-03 / v3** `runs/2026-12-31-KM-within-setup/SKEPTIC_STATS.md` §8, `SKEPTIC_LEAK.md` claims 11-13 | INSIDE (setup, session) cells, net → gross: W1 +0.0183 → +0.0143 (t 1.18); W2 +0.0228 → +0.0198 (t 1.67); geometry control W3 +0.0427 → +0.0349 (t 3.66), gap +0.030R → +0.027R; v0 re-fit W6 +0.0352 → +0.0231 (t 1.71), gap +0.013R → +0.006R. Every fitted score ranks "minus cost" at 0.04-0.13, worth 0.002-0.007R of gap. W3 on R from the reference price +0.011 (t 1.17). Cost inside a cell: mean 0.043R, median 0.028R, sd 0.045R vs 0.71R for net R. `slip_r` median +0.036R, against the trade on 63%; `spread_bps` ranks it +0.194 (t 21.0), `stop_pct_dec` −0.063 | The within-setup question and the geometry-control story. KM-05 is the ACROSS-the-book read (PLAN.md section 6); inside-setup lines are secondary at most and need the KM-03 cautions |
| **KM-04 / v4** (claimed, running) `runs/2027-01-01-KM-2y-pretrain/PREREG.md` §8 | Registers cost-arithmetic controls: PL and L read on Live `r_gross`, a no-fit LIVE-L cost table (B4), one gross-label fit PG on LAB trades (diagnostic) | 2-year lab trades, LIVE-L cost table as a score, any `v4_*` file. KM-05 is Live-only training |
| **KM-19** (open) | Frozen v3 geometry fit + a no-fit friction rank, once, on sessions from 12-28, net / gross / reference price | Any read of sessions from 2026-12-28; any new "friction rank" inside setups. A KM-05 fit that should be re-scored forward gets its own proposed row |
| **KM-12** (open) | Stock-only move label starting after the fill, cost-tied inputs out | A move label or a market-adjusted label |
| **KM-09 / 11 / 17** (open) | Frozen forward re-scores of v0-v2 | Reserved sessions |
| **KM-13 / KM-20** (open tools) | Null and error-unit harness; shared-path-safe measure | Building the tools; borrow their rules (30+ shuffled-target refits, session unit) |
| **KQ-01** `runs/2026-12-27-KQ-vol-forecast` | Fifths of range forecast / stop distance: top minus bottom −0.179R (t −3.9) before ARENA, +0.007R from it. A pooled "x / stop distance" cut is a setup mix (−0.059R pooled = −0.013R inside setups) | Pooled cuts by stop width without the inside-setup line beside them |
| **Explorer A5** `explorer/2026-12-24-A-cost-audit` | LR8 charges 0.032R per trade on top of the paper fill; tape shows 0.003R; cushion +0.029R in all 18 groups (entry +0.008, stop +0.052, market exit +0.013, target −0.005). LR8 −0.113R vs tape basis −0.084R: costs are not why testing loses | LR8 vs tape; whether LR8 is conservative; real-money cost (unknowable on paper) |
| **Explorer A22** `explorer/2027-01-01-A-cost-refresh` | Frozen LIVE-L cells on December: charge 0.107R vs real 0.121R, short by 0.014R; stop exits short by 0.046R; market −0.006, target +0.010. Read sessions to 12-31 (outside KM-05's fence) | Cell-level backtest cost models; its December-to-12-31 numbers are context only, never rebuilt here |
| **Explorer A81 / A79 / A82 / A84** (open) | A81 = which backtest-knowable setup traits explain a SETUP's cost error (fit Oct-Nov, score Dec once). A84 = quick stop-outs fill better than the decision price | Setup-level cost error. KM-05 is lot-level and entry-time. Do not fit on October-November and score December as a fixed split (that is A81's design) |
| **Explorer A3** = `guild/1112/obs-fillclock` + `fillcost` | Order lag costs about zero R (14,615-14,740 trades): entry slip 3.6-5.4 bp = +0.009 to +0.024R by account, about half the spread; decision → order 26-73 s; slope of slip on bar age −0.11R/min (t −13) is confounded | Latency as a cause or lever (rule 26). Never use `bar_age_min` as a "wait longer" finding |
| **Explorer A9** `2026-12-25-A-signal-funnel`; A39, A40 open | Spread rules block losers (−0.17R, −0.30R per signal); cost filter and daily stop not readable in 15 sessions | What-if on blocked signals; the cost filter's value |
| **Explorer B15** `2026-12-26-B-long-loss` | Longs −0.169R before ARENA, −0.076R since; the one named part is a steady cost of 0.10-0.13R that shorts pay too; before costs no proven gain or loss | The long / short loss split by market, cost, stock choice |
| **Explorer B8 / B16 / B3** | 2-year screen: stock picking earns 0.072R before costs against 0.108R cost; random rules make about 0 before costs and lose 0.12R after; usual pull-back 2 bp vs 7 bp cost | Bar-study "edge before costs" |
| **shortcost_1127** `REPORT.md` | LIVE-L cost 0.06-0.19R per trade, fairly flat; stops under 50 bp 0.17-0.19R; "gross R, not cost, sets the ranking"; skip rules R2 / R3: 0 of 4 history configs pass, Live kept trades no better | Cost zones, a cost-threshold skip rule |
| **stopfloor_1127**, **spreadfloor_1127**, **spread_floor_1217** | Tight stops lose more and the cause is cost: realised cost 0.38R under 25 bp, 0.15R at 25-50 bp, 0.05R at 250+ bp; stops under 6 spreads −0.31R vs −0.135R at 20+. Floors: 0 of 18 pass; spread floor is LOG-ONLY with its own pre-registration (F6 / F8), and touches PROT-01 | Any floor, F6 / F8 re-score, or "skip the expensive tenth" |
| **primshorts_1126** | LIVE-L cost cells (price × exit kind) fitted on Live to 11-25 | Another cell model |
| **steady_1201/round5** | Meta-label gate 0 of 8, walk-forward AUC 0.49-0.53, net labels | A gate |
| INDICATORS I20 (open), backlog `sw-w5-cost-tod-multiplier`, `sw-w5-fill-audit`, `ops-stop-slippage` (ideas) | Not run | Nothing; they are cost-MODEL changes, out of scope |

## What is new in KM-05 (the part worth pre-registering)
1. **The four-way split of the null, by session.** For the 36 OOS sessions, per lot: (i) modelled LR8 cost =
   `r_gross − r`; (ii) entry slip `slip_r` (reference price → fill, stop units); (iii) gross R from the fill
   (`r_gross`); (iv) R from the reference price = `r_gross − slip_r`. Nobody has printed these four as one table with
   day-clustered error bars, before / from ARENA, by exit kind. (Window-wide pooled means exist: `r` −0.139,
   `r_gross` −0.091; KM-03 BUILD_CHECKS §1.)
2. **A scorer trained on a before-cost label, scored across the book.** v0-v3 trained on net R (or a move, or an
   excursion); only v3's scores were READ on gross R, and only inside setups. Whether a fit on gross R or on
   reference-price R ranks its own label and net R by the PLAN.md section 6 measures is untested on Live lots
   (KM-04's PG is lab-trained and diagnostic).
3. **Does cost eat a lift?** Needs the paired per-session difference (skill on gross minus skill on net) for the
   same score, not two separate t values.
4. **A lot-level, walk-forward forecast of realised entry slip**, judged against a no-fit baseline (half the quoted
   spread / stop distance) and against a setup-mean baseline. Known: the spread ranks it at about +0.19. Unknown:
   how much of its variance a fit explains out of sample, and whether anything beyond the quote helps.

## What to reuse
- `research/kestrel/model/v3_build_dataset.py` as the base (copy to `v5_build_dataset.py`, never edit v3): it
  already gives `r` (LR8 on `trades.meta`), `r_v2basis`, `r_gross`, `slip_r`, `ref_price`, `ref_missing`,
  `exit_reason`, `stop_dist`, the 24 inputs (GEOD 8 + STATE 16), the five `*_dec` decision-time columns, `twin_key`.
- `v3_train.py` walk-forward (20 training sessions, 5-session blocks, 1-session purge, OOS 36 sessions from
  2026-11-04), the 30-refit whole-window shuffled-target null, the session-level t, w/o best 1 / 2 sessions.
- KM-03 `PREREG.md` / `NOTES.md` as the house pattern; KM-03 `BUILD_CHECKS.md` figures as the parity gate for the
  rebuilt dataset (47,822 lots, 57 sessions, 306 setups; `r_gross` mean −0.091 / median +0.005; `slip_r` p50 +0.037).
- Scratch `/home/user/kestrel_scratch/` holds empty `bars/`, `journals/`, `logs/` only: the dataset has to be rebuilt.

## Known traps (from V0-V3 "corrections" and this search)
1. **LR8 cost in R depends on how the lot ended.** `mcf/costs.py`: stop exits pay max($0.02, 4 bp), market exits
   max($0.01, 1 bp), targets give back price improvement, entry 1 bp, plus fees. So "realised LR8 cost R" holds the
   exit kind, which is the outcome: forecasting it is partly forecasting stop-outs. Split the target into the
   entry-known part (1 bp entry + fee arithmetic + each exit kind's charge per R of stop) and the exit-kind mix,
   and always show a no-fit arithmetic baseline.
2. **`stop_cost_r` is not a cost outcome.** It is the cost filter's own number, exact arithmetic at the decision:
   `(2 × ($0.01 + 1 bp × price) + $0.02) / stop distance` (`runner.py` ~1629-1638, the old flat cost settings, not
   LR8). It is written only where a cost filter is on: missing on 100% of lots before 2026-10-30, 78% to 11-13,
   37% from 11-16, 48.6% of OOS lots; and capped at the limit (0.15R) on the lots that exist. "Features forecast
   stop_cost_r" is true by construction; at most a check line, never a result.
3. **The fill is mostly the quote.** The paper fill equals the decision quote on 69.3% of lots and is within 1 cent
   on 86.4%; the reference price is a bar close about 1.3 minutes old, inside the quote on only 34%. `slip_r` is
   therefore half-spread / stop distance plus 1.3 minutes of drift. Register the arithmetic baseline first.
4. **R from the reference price is not attainable** (nobody fills at a stale bar close). It separates friction from
   what happens after the fill; never present it as a return.
5. **Never read entry features from `trades.meta`** (rewritten at target exits; void v0 run: +0.61 rank corr).
   Quote fields from `signals.info` of the same broker order; hand `trades.meta` to `cost_r_lr8` for costing only
   (114 multi-part exits before 11-12 are otherwise mis-costed by up to 0.10R). `mcf.research.meta.entry_meta`
   does not exist.
6. **Fill-built inputs** (`stop_pct`, `stop_atr`, `tgt_r`, `log_price`, `dist_vwap_atr`) hold the slip. For a
   slip target or a reference-price label use the `*_dec` versions only.
7. **Rank skill on R can be the R unit.** A wide stop compresses R; in a losing book that alone lifts R. Register
   the win-rate gap and the rank against |R| beside every R gap (v3: W2 |R| rank −0.046, t −4.46, win-rate gap 0).
   Gross R in stop units has the same fault; a label in price or ATR units is the clean cross-check.
8. **Session is the error unit**: one slope had t 4.63 by lot, 0.94 by session. At 17 sessions the 5% line is 2.12.
9. **Nulls**: one shuffled fit is not a null (sd 0.011 over 30); shuffle over the whole window, not inside sessions;
   fitted scores are 1.4-2.0 times as spread as random scores. 36 sessions detect a rank skill of about 0.035.
10. **Shared tape and entry order** inside cells (side × SPY drift −0.114, t −9.98; entry order +0.054 on
    Graveyard-journal lots through the −2R latch): only matter for inside-setup lines; keep those secondary.
11. **Twins**: 23.3% of lots share symbol, side and minute with another setup; their slip and cost are near-identical.
    Show every primary with twins collapsed.
12. **Split-adjusted bars vs journal prices** (195 lots in v0 / v1): check the basis on every lot.
13. **Rule changes inside the window**: LR8 booked from 2026-11-12 (earlier rows re-costed by the model, later rows
    keep the booked cost); cost filter 0.15R (Testing 1 / 2 from 10-29, everywhere from ARENA); 11-19 target-quote
    check; 11-20 stop rounding; 11-21/23 burst brake; ARENA from session 2026-12-02 (1R halved: cost in R is
    unchanged because every charge is per share, A22). Split every number before / from ARENA.
14. **A pooled cut by stop width is a setup mix** (KQ-01). Show the inside-setup line beside any pooled line.
15. **Date fence**: A22 and A5 used sessions after 12-24 or SIP quote pulls; take nothing from them but the cited
    figures. Sessions from 2026-12-28 and the locked block are never read.

## Guardrails (rule 26, STOP2, PROT list)
- **Latency / streaming / limit-entry projects** (rule 26; A3 = about zero R from lag; backlog
  `guild-1111-limex-limit-at-signal` parked): a slip forecast must not turn into "enter faster / with a limit".
- **Gates on proven setups; live per-setup filters from short samples** (STOP2-2: 0 of 31 rules passed, 8 made
  their setup worse, −58.2R; `research/crunch/w4_conditions/RESULTS.md`): a cost or slip score is never a skip rule.
- **PROT-01** (spread ≤ 25% of stop: blocked −0.41R vs taken −0.12R, t −4.16) and the cost filter 0.15R: lots
  past those lines do not exist in the data, so every cost / slip distribution is truncated by the rules. State it;
  propose no tightening (spread floor lineage is log-only with its own pre-registration).
- **PROT-04** (costs-in scoring, never drop the cost haircut): a "lift before costs" is a diagnosis, never a pass.
  **PROT-27** (t1s1 stop): no stop-width proposal (B17 / stopfloor: wider stops = "a bigger 1R", not an edge).
- Top-5 execution tunes and the `cf_stopcost_le0.15` backlog rows (status rework): not reopened here.

## Suggested shape for the pre-registration (author decides)
- Two registered primaries at most for Holm: (P1) gross-trained scorer, per-session rank corr with `r_gross`
  across the book, and its bridge to net `r`; (P2) slip forecast skill over the arithmetic baseline (paired per
  session). Everything else descriptive. Count every fit, null and baseline.
- Required lines beside each score or group: avg R, avg R w/o best day, w/o top 2 days, best-day share,
  day-clustered t; before / from ARENA; twins collapsed; Graveyard-journal and GEN lots split out.
