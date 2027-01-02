Educational only — not financial advice

# KH-20 Survivorship bend — PRE-REGISTRATION

Run 2027-01-01-20 KH, lane H (Move Hunt), area KH-20. Written 2027-01-02 about 02:15 UTC, committed and pushed
BEFORE any rate is scored. RESEARCH ONLY: a measurement on stored bars. No trade, no setup, no config, no rule.
Dedup, rule checks and the data scout: `DISPATCH.md` in this folder.

**In plain words.**
1. Our long history ("2-year history bars") was built from today's list of stocks, so stocks that have since
   disappeared (bought out, delisted, renamed) are missing from it. The recent packs ("Live session bars", from
   2026-10-06) hold the names we really had each day.
2. We take the recent sessions and score the standing who-moves numbers twice: once with every name (TRUE), once
   with only the names a rebuild today would still carry (SURVIVOR-STYLE). The difference is the bias.
3. 12 configurations, fixed below. One primary: the repeat ratio (KH-04's post-hoc lead said survivors
   understate it: 1.50 against 1.68).
4. Honest limit, known before scoring: at most 3 months separate these sessions from today's list, and only
   about 0.3% of liquid names are gone in that time (4 of 1,215 on 2026-10-06). The bias measured here can be
   firm and still small. "No material bias at this distance" is a valid result.
5. What cannot be measured here: names that died before the 2-year packs were pulled (2026-11-17..20) were never
   in any 2-year pack. For that tier we can only measure the visible part and project the rest (labelled MODEL).
6. There is no fresh holdout. Sessions to 2026-12-23 were already scored by KH-04. Every number describes these
   sessions; one forward check is fixed in section 10.

Looked at before this file (DISPATCH section 4): release and asset lists, pack metadata of 5 Live sessions, the
Alpaca asset list of 2027-01-02, symbol counts, and the pre-open eligibility count of ONE session (2026-10-06,
daily bars before the session only). No mover list, no move after 09:50, no rate, no recall, no return was
computed or read by this stage. KH-04's published numbers are known (they are the prior). **Configurations
scored so far: 0.**

## 1. Question, mechanism, what we expect

**Question.** Decision time 09:50:00 ET. For each standing Move Hunt rate R: what is
bias(R) = R on the TRUE universe − R on the SURVIVOR-STYLE universe, per session, on the same dates; is it
different from zero, in which direction, and how large against the rate itself? Does it grow with the distance
between the session and the date the name list was pulled?

**Mechanism (why a survivor-only universe could bend each rate).** Names leave the list for different reasons,
and the reasons pull in opposite directions:
- *Distress / squeeze / delisting.* Wild before they go: more big moves, more repeats. Dropping them LOWERS the
  repeat rate and the repeat ratio (survivors understate). KH-04 post-hoc points this way.
- *Cash buy-outs.* One huge gap on the announcement morning, then the price is pinned to the deal price for
  weeks. On that morning the name has a top gap and a top opening range and then does NOT move after 09:50: a
  false alarm for any gap / opening-range score. Dropping them RAISES the gap lift and recall (survivors
  overstate). Once pinned, ATR falls under 1% and the name drops out of eligibility by itself.
- *Renames.* Not a real loss: a rebuild carries the history under the new symbol. Handled as kept (section 4).
- *Mechanical.* Fewer names in the universe, still 50 movers: the base rate is higher in the survivor universe
  by exactly the dropped share.

| rate | expected sign of TRUE − SURVIVOR-STYLE | expected size |
|---|---|---|
| base rate of being a top-50 mover | negative (mechanical) | about the dropped share: under 1% of the rate |
| repeat rate, repeat ratio | positive (survivors understate) | small: 0.3% of names cannot move a 6% rate far |
| gap lift | negative (buy-out mornings are false alarms) | small |
| opening-range lift, recall@50 | unclear, two-sided | small |

**Arithmetic prior, stated so it can be checked.** If about 0.3% of eligible names are lost per quarter, about
2% are missing at the far end of the 2-year tier. If the missing names repeat like KH-04's "gone" names (9.64%
against 6.36%), the pooled repeat rate moves by about 0.02 x 3.3 = 0.07 points, near 1% of the rate. So the
expectation is that survivorship does NOT explain the gap between the tiers in KH-04 (ratio 1.54 on 2-year
history bars against 1.80 on Live session bars). This run can confirm or refute that.

**What falsifies "the 2-year tier is materially survivor-biased for who-moves rates":** firm zero or firm-small
bias on the Live sessions AND a dropped share that grows too slowly with distance to matter AND the visible
later-gone names of the 2-year tier showing the same. **What would support it:** a material, stable bias on the
primary, growing with distance.

All tests are two-sided. No day-type condition, no direction call, no entry: nothing happens before 09:50
except facts being read; movers are measured from 09:50 on.

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| 1-minute bars 2026-10-06..2026-12-31 | **Live session bars** (`bars-2026-10/11/12` release assets `1min-<day>.parquet`) | the L configurations. Name list = the dated live `universe.csv` (+ lab list); 10-06 uses the 10-07 copy |
| Prior daily bars for those sessions | the same releases, `1day-<day>.parquet` of the SAME session | about 55 prior daily bars per name, dead names included. The session's own daily bar is dropped. Earliest stamp 2026-07-20 |
| 1-minute bars 2025-03-03..2026-10-05 | **2-year history bars** (`bars2y-2025-03`..`bars2y-2026-10`, `1min` only) | the Y configurations and the time profile. Survivor-biased as of the 2026-11-17..20 pull. Daily bars built from minutes as in KH-04. No `1day` pack of this tier is opened |
| Name list "today" | Alpaca `/v2/assets` (2 GET requests), snapshot 2027-01-02 about 01:45 UTC | scratch `scout/assets_2027-01-02.parquet`; the builder commits a names-only copy. Reference data, no secret |
| Ranker weights | `runs/2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json`, `holdout.main.B` | frozen by KH-04 on 280 sessions of 2-year history bars; not refitted |

This is a **BAR STUDY**: "Live session bars" and "2-year history bars". Not Live trades, not a 2-year backtest,
not a Session replay. The two tiers are never mixed in one number. No R is shown anywhere (no trade is formed);
if any R appears in a later stage it carries LR8 costs (`mcf.costs`). Footer check before every read:
min(ts) >= 2025-03-01; nothing dated 2024-11-01..2025-02-28 is opened; `bars2y-2024-*` is not used. Alpaca:
GET only, keys from the environment, never printed; no bar pull is planned (2 list requests made so far).
MarcoFlow: not used.

## 3. Sessions

Good session = not in the fixed exclusion list (half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27,
2026-12-24; short packs 2026-12-02, 2026-12-15) AND passes the FULL test (SPY >= 385 one-minute bars and >= 2,000
symbols with a bar after 15:00). Lags and trailing windows count GOOD sessions only.

| block | dates | expected good sessions | use |
|---|---|---|---|
| **LIVE** | 2026-10-06..2026-12-31 | 57 (KH-04's 53 + 12-28, 12-29, 12-30, 12-31) | L1, L4, L5, L6, L8 on all; L2, L3, L7 from the 6th good session (52), because the repeat flags need 5 prior Live catalogue lists |
| 2Y warm-up | 2025-03-03..2025-04-04 | 25 | as KH-04 (20 daily + 5 catalogue sessions); not scored |
| **2Y** | 2025-04-07..2026-10-05 | 373 (KH-04: 280 + 5 + 88) | Y1-Y4, time profile |

The builder recounts and states any difference. Sessions after 2026-12-31 belong to the forward check. The
repeat flags on the Live block are built from Live catalogue lists only (no 2-year list feeds a Live flag), so
the first 5 Live sessions are warm-up for L2 / L3 / L7.

## 4. Universes (fixed now)

**Entity.** A name is followed through a rename. Rename test for a symbol X that is off today's list: a symbol Y
on today's list whose daily closes, in a `1day` Live pack fetched after X's last pack session, equal X's own
closes within 0.5% on at least 5 dates on which X was in the packs (all common dates if fewer, minimum 3), and
Y was not in the packs on those dates. Then X and Y are one entity, X counts as carried, and flags follow the
entity in every universe. The builder lists every match (`entities.csv`); no outcome is used.

**Eligible name E(s)** (known before the open; KH-04's floors):
- LIVE block (daily basis): in the session's `1min` pack; >= 20 prior daily bars in the session's `1day` pack;
  prior close >= $5; atr14 / prior close >= 1% (`mcf/features.py atr(daily, 14)`); adv20 = mean of close x
  volume over the prior 20 daily bars **>= $95M** (the stored catalogue's own floor; KH-04's $75M was the
  minute-built equal of it); no price break (|ln(open / prior close)| >= ln 1.5) today or in the prior 14
  daily bars; coverage at 09:50 (>= 15 one-minute bars starting 09:30..09:49 and one starting 09:45..09:49).
- 2Y block: exactly KH-04's build (minute-built daily bars, adv20 >= $75M, price-break hold of 14 sessions).
Why the Live block uses the `1day` packs: names that died between 2026-10-06 and the 2-year pull are in no
2-year pack, so a chained history would make exactly the dropped names ineligible for their last weeks.

| universe | block | rule | meaning |
|---|---|---|---|
| **TRUE** | LIVE | every name of E(s) | what the live system could trade that day |
| **S-LIST** (primary survivor-style) | LIVE | E(s) minus entities with NO symbol on the 2027-01-02 list (any status) | pure survivorship: the dead names |
| **S-REBUILD** | LIVE | E(s) minus entities that fail `candidate_assets()` on the 2027-01-02 list (off the list, or not on a major exchange, or active and not tradable, or partnership flag) | what a 2-year-style rebuild today would literally carry |
| **PACK** | 2Y | every name of KH-04's E(s) | the stored 2-year universe |
| **P-GONE** | 2Y | PACK minus entities that are off the 2027-01-02 list or inactive on it (includes the packs' `inactive_now` names) | the visible later-gone names removed: the pull date moved 6 weeks later, active names only |

In a survivor-style universe EVERYTHING downstream is rebuilt inside it, as a real rebuild would: the catalogue
(top 25 up + top 25 down re-ranked among the kept names, so a dropped mover is replaced by the next name), the
per-session percentile ranks, the repeat flags (from that universe's own prior lists), the base rate. Raw facts
of a name (ATR, gap, its own best move) do not change.

**Cannot be measured, said plainly.**
1. Names that left the Alpaca list before 2026-11-17 and traded only before 2026-10-06: in no pack of either
   tier. The true hole of the 2-year tier is invisible here; only projected (section 8, MODEL).
2. Names gone before 2026-10-07 from the first Live universe copy (one day).
3. Asked symbols with no bars returned (4 of 4,909 on 10-06): counted per session, not recoverable.
4. Quiet names (ATR under 1%) are outside every universe by construction.
5. Distances beyond 3 months on the Live tier.

## 5. Catalogue, features, score (definitions copied from KH-04 PREREG sections 4 and 6)

- **Catalogue CAT (per universe).** Decision points every 5 minutes 09:50..15:00; decision price = last close
  before the decision minute; move = to the best high (up) / low (down) of the next 90 minutes capped at the
  15:54 bar, >= 5 bars in the window; in atr14 units; per name and side the best decision point; top 25 up +
  top 25 down among the universe's eligible names. **Mover y = 1** if in either list (both sides count once).
- **Repeat flag REP5** = mover on at least one of the prior 5 good sessions (same universe's lists; an entity
  not eligible on a lag session is not a member; a membership on a price-break session sets no flag).
- **Facts at 09:50** (per-session percentile rank 0-1 within the universe; missing -> 0.5, counted):
  `atr_pct`, `ladv`, `prng`, `rr5`, `pdv`, `gap` = |09:30 open − prior close| / atr14, `or20` = (high − low of
  bars 09:30..09:49) / atr14, `rvol20`, `fo20`; as KH-04. One stated change on the LIVE block only:
  `rvol20` = volume of bars 09:30..09:49 / mean daily volume of the prior 20 daily bars (KH-04 divided by the
  same window's mean over 20 prior minute sessions, which the dead names do not have). Same for all names and
  all universes.
- **09:50 who-moves score** = KH-04 frozen ranker B: intercept + sum of coefficient x percentile for the nine
  facts (`ranker_coefs.json`, `holdout.main.B`). Not refitted. On the LIVE block it is a stated fixed score
  (daily-basis facts); on the 2Y block it is KH-04's own ranker, in-sample for 280 of the sessions, which does
  not matter for a paired difference under one fixed score.
- **recall@50** = today's movers among the 50 highest-scored names / today's movers (ties A-Z).
- **Lift@50 of one fact** (movehunt_1127 K-style) = recall@50 when names are ranked by that fact alone,
  divided by the random rate 50 / n_E.

## 6. Rates, bias statistic, configurations (12, counted)

Per session s and universe u:
- **R1 base rate** = movers / n_E, in %.
- **R2 repeat rate** = movers among REP5 names / REP5 names, in %.
- **R3 repeat ratio** = R2 / R1 (KH-04 A5 shown as a ratio; the A5 difference R2 − R1 is printed beside it).
- **R4 opening-range lift** = lift@50 of `or20`.
- **R5 gap lift** = lift@50 of `gap`.
- **R6 recall@50** of the 09:50 score, in %.

**Bias, per session:** d(s) = R_full(s) − R_survivor(s), where full = TRUE (LIVE) or PACK (2Y). Reported for
every configuration: sessions, mean R_full, mean R_survivor, mean d, **relative bias = mean d / mean R_survivor**,
day-clustered t (`mcf/analytics/robust.py day_t` on d(s)), mean d without the best day and without the top 2
days ("best" = the largest d in the direction of the mean), best-day share of the sum of d, share of sessions
with d = 0, number of dropped entities and dropped name-sessions behind it.

| # | block | survivor universe | rate | role |
|---|---|---|---|---|
| L1 | LIVE | S-LIST | R1 base rate | gated |
| L2 | LIVE | S-LIST | R2 repeat rate | gated |
| **L3 = PRIMARY** | LIVE | S-LIST | R3 repeat ratio | gated |
| L4 | LIVE | S-LIST | R4 opening-range lift | gated |
| L5 | LIVE | S-LIST | R5 gap lift | gated |
| L6 | LIVE | S-LIST | R6 recall@50 | gated |
| L7 | LIVE | S-REBUILD | R3 repeat ratio | secondary |
| L8 | LIVE | S-REBUILD | R6 recall@50 | secondary |
| Y1 | 2Y | P-GONE | R1 base rate | reverse check |
| Y2 | 2Y | P-GONE | R3 repeat ratio | reverse check |
| Y3 | 2Y | P-GONE | R5 gap lift | reverse check |
| Y4 | 2Y | P-GONE | R6 recall@50 | reverse check |

**12 configurations. No other universe, floor, list size or score is scored.** Descriptive looks (section 8,
D1-D6) are labelled, counted (6) and can pass nothing.

## 7. Bars and verdict (fixed in advance)

Multiple testing: Holm over all 12 configurations, two-sided p from day t with (sessions − 1) degrees of
freedom. Each configuration gets one class:

| class | rule |
|---|---|
| **MATERIAL** | \|relative bias\| >= 10% AND Holm-adjusted p < 0.05 AND the sign holds without the top 2 days AND with the single largest dropped entity put back |
| **FIRM-SMALL** | Holm-adjusted p < 0.05, same two sign checks, \|relative bias\| < 10% |
| **FIRM-NONE** | \|relative bias\| < 2% AND mean d ± 2 standard errors lies inside ± 3% of the survivor-style rate |
| **UNSTABLE** | anything else |

Known weakness, stated now: d(s) is driven by the same few dropped names on neighbouring sessions, so sessions
are not independent and day t flatters. Therefore every gated row also shows (a) t on 5-session block means and
(b) the range of mean d when each of the 5 largest dropped entities is put back one at a time. If (a) falls
under 2 for a MATERIAL or FIRM-SMALL row, the row is downgraded to UNSTABLE. The number of dropped entities is
the real sample size and is printed in the headline.

| verdict | rule |
|---|---|
| **INFRA** | a floor of section 9 fails for data reasons (packs unreadable, list missing, sessions short of the floor) |
| **PASS** (bias measured firmly) | L3 and at least 3 more of L1-L6 are MATERIAL, FIRM-SMALL or FIRM-NONE, each with direction and size stated, AND the dropped share has a measured time slope (D2, \|t\| >= 2). PASS means "measured", not "large": four FIRM-NONE rows are a PASS that reads "no material bias at 0-3 months" |
| **PROMISING** | 2-3 of L1-L6 firm; or 4+ firm but a reverse check (Y2 against L3, Y3 against L5, Y4 against L6) is firm with the opposite sign |
| **FAIL** (cannot be measured / no stable answer) | at most 1 of L1-L6 firm, or fewer than 8 dropped entities / 100 dropped eligible name-sessions under S-LIST (too few dead names at this distance to say anything) |

The headline must carry three things whatever the verdict: the distance covered (0-3 months), the count of
dropped entities, and that the hole of the 2-year tier before 2026-10-06 is projected, not measured.
No re-thresholding, no re-windowing, no added universe after the first score.

## 8. Three independent analysts (own code each; no shared helpers beyond reading the builder's files)

**Analyst A — base and repeat rates.** L1, L2, L3, L7, Y1, Y2 with every column of section 6 and the classes of
section 7. Also prints KH-04's A5 on the TRUE universe for the Live sessions both analysts share with KH-04
(published: ratio 1.80 on Live session bars) as a basis check, with the daily-basis change named.
Files: `ANALYST_A.md`, `analyst_a/per_session.csv` (config, session, r_full, r_surv, d, n_E_full, n_E_surv,
n_rep_full, n_rep_surv), `analyst_a/cells.csv`.

**Analyst B — lifts and recall.** L4, L5, L6, L8, Y3, Y4, same columns and classes; the put-back range for the
5 largest dropped entities. Files: `ANALYST_B.md`, `analyst_b/per_session.csv`, `analyst_b/cells.csv`.

**Analyst C — who the dropped names are, and the time profile.** Descriptive looks (6, no gate):
- D1 Who: per session the number of dropped names in the pack and in E(s), by reason (off the list / rename
  carried / inactive / exchange / not tradable / partnership flag) and by type guess from bars only (pinned:
  mean true range of its last 10 pack sessions <= 0.5% of price; distress: last price under $5 or down 50%+
  over its last 20 sessions; other). List of names.
- D2 Time slope: dropped share of E(s) against the distance in good sessions to 2027-01-02 (slope per 21
  sessions, t); the same for the whole pack.
- D3 Share of the mover lists: dropped names' share of the TRUE catalogue, of the repeat-flag names and of the
  top 50 by score, against their share of E(s); pooled mover rate and repeat rate of dropped against kept names
  (the KH-04 PH6 cut, now on Live session bars), with name counts.
- D4 Does the bias grow with distance: mean d of L1, L3, L5, L6 in three equal date thirds of the Live block.
- D5 2-year tier, visible later-gone names: the same pooled rates for P-GONE's removed names, and for KH-04's
  "gone from the last 20 packs" names split by today's list status (dead against merely quiet); mover rate by
  sessions before the last pack appearance (0-5, 6-20, 21+).
- D6 **MODEL, not a measurement:** projected bias of R1 and R2 on the 2-year tier by distance, = (missing
  share from the D2 slope) x (rate of dropped names − rate of kept names), once with the Live dropped names'
  rates and once with D5's; shown for 3, 9, 15 and 21 months. Lifts and recall are not projected.
C also recomputes L3 and L6 from the builder's universe file with own code (tolerance 0.02 points / 0.002
ratio against A and B; a larger gap is reported, the skeptic's number wins).
Files: `ANALYST_C.md`, `analyst_c/dropped_names.csv`, `analyst_c/time_profile.csv`, `analyst_c/model.csv`.

## 9. Builder: deliverables and INFRA floors

The builder scores nothing: only counts, missing-data shares and numerical checks are printed. Code in
`code/` of this folder (copy `build_kh04.py` and the helpers of `build_kh03.py`; originals untouched). Data in
`/home/user/kh20-scratch/build/` (under 4 GB; venv at `/home/user/kh20-scratch/venv`).

| file | rows | columns |
|---|---|---|
| `sessions.csv` (also in git, `build/`) | one per pack session, both blocks | `session, block, tier, good, excluded, spy_bars, n_symbols, n_late330, asked, no_bars, n_universe_meta, universe_source, fetched_at, footer_min_utc, gidx, dist_sessions, dist_cal_days, scored_base, scored_repeat` |
| `assets_snapshot.csv` (git) | one per listed symbol | `symbol, status, exchange, tradable, ptp, is_candidate, cand_fail_reason` |
| `entities.csv` (git) | one per symbol ever in a pack | `symbol, entity, first_pack, last_pack, n_pack_sessions, n_elig_sessions, on_list, list_status, is_candidate, cand_fail_reason, successor, rename_match_n, rename_max_dev, drop_slist, drop_srebuild, drop_pgone, inactive_now_meta, last10_tr_pct, last_price, ret20_last, type_guess` |
| `universe_live.parquet` | one per eligible name-session, LIVE | keys `session, symbol, entity, gidx`; membership `in_slist, in_srebuild`; raw facts `prev_close, atr14, adv20, n_daily, atr_pct, ladv, prng, rr5, pdv, gap, or20, rvol20, fo20, <f>_miss`; own moves `mv_up, mv_dn` (ATR units); and per universe u in {`t`, `sl`, `sr`}: `n_E_<u>, y_<u>, y_up_<u>, y_dn_<u>, rank_up_<u>, rank_dn_<u>, <f>_pr_<u>` (nine), `mem1_<u>`..`mem5_<u>, rep5_<u>, cnt5_<u>, score_<u>, top50_score_<u>, top50_or_<u>, top50_gap_<u>` (null where the row is not in u) |
| `universe_2y.parquet` | one per eligible name-session, 2Y | the same with universes `p` (PACK) and `pg` (P-GONE), membership `in_pgone`, KH-04's minute-basis facts |
| `build/build_counts.json` (git) | | every count below, file hashes, script hashes, Alpaca request count |
| `BUILD.md` (git) | | first line "Educational only — not financial advice"; sessions, counts, checks, deviations |

Builder checks (no outcome compared between universes): footer and date guards; 12 sessions' catalogue rebuilt
twice identical; TRUE-universe catalogue of the Live block against KH-04's CAT75 on the shared sessions (names
overlap, stated; the daily basis differs); TRUE recall@50 level on the daily basis against the KH-04 minute
basis on the shared sessions (stated, difference over 3 points is flagged, not a floor); ranker coefficients
read with the file's sha256; every dropped entity listed with its reason.

| INFRA floor | limit |
|---|---|
| good LIVE sessions (base / repeat) | >= 50 / >= 45 |
| good 2Y scored sessions | >= 350 |
| eligible names a session, median, each block | >= 800 |
| REP5 names a session, median, TRUE | >= 40 |
| eligible names with a missing fact (any of nine), LIVE | <= 5% of rows |
| asked symbols with no bars, any LIVE session | <= 1% |
| asset snapshot | both statuses read, >= 10,000 active rows |
| earliest time stamp opened | >= 2025-03-01; no `1day` pack before 2026-10-06 |

Not a floor but a verdict input (section 7): dropped entities and dropped eligible name-sessions under S-LIST
(FAIL below 8 / 100: a true "too few dead names" result, not a data fault).

## 10. Forward check (fixed now, scored once, later)

On the first 40 good Live-session-bar sessions from 2027-01-04, with an Alpaca list snapshot taken at least 60
calendar days after the 40th session: L1-L6 unchanged, same script (hash in `build_counts.json`). Confirmed if
every configuration classed MATERIAL or FIRM-SMALL here keeps its sign, and every FIRM-NONE row stays inside
± 3%. Separate follow-up, NOT part of this run: putting the truly dead names back into the 2-year tier (bars for
delisted tickers, method of Explorer B6 `s0_dead.py`; Explorer B29 owns the setup re-scores) needs its own
pre-registration because of renames and re-used tickers.

## 11. What this study will NOT do

No trade, no R, no entry before or after 09:50, no direction call. No new catalogue floor, list size or score
to make the dropped set bigger. No read of the locked block, no `1day` pack of the 2-year tier, no Alpaca bar
pull. No change to KH-04's verdicts, to REGISTRY / KNOWLEDGE (the notes stage does that), to any setup, config,
ledger or backlog. No second look after the first score. A result only attaches a size and a sign to the
"survivor-biased" label; any use of it in another study is that study's own pre-registration.
