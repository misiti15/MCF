Educational only — not financial advice

# KH-16 SKEPTIC LEAK — data and look-ahead attack on the short-restriction ceiling

Run 2027-01-01-14 KH, lane H, area KH-16. Written 2027-01-01 after the holdout was scored (nothing re-tuned, no
definition changed, nothing committed). Sources: **2-year history bars** and **Live session bars** (raw release
packs re-downloaded), plus an **Alpaca SIP trades / corporate-actions sample** (GET only, 143 requests, paced
under 48 a minute; 0 MarcoFlow). Every number is a **bar study**; no Live trade, no 2-year backtest. The locked
block 2024-11-01..2025-02-28 was not read (only packs from 2025-08 on were opened). Raw packs were deleted after use.
Post-hoc statistic rows scored here: 27 (15 halt rows, 4 ATR rows, 1 survivor row, 7 C1 rows), all exploratory,
none can be a finalist. Code `code/skeptic_leak_01..05_*.py`, tables `skeptic_leak/`.

**In plain words (what broke first).**
1. **The data build did not break.** 18 sessions rebuilt from raw packs with separate code: reference close,
   carry-over, trip minute, restriction state: 0 differences on 87,000+ names; the 25-name down list and its
   blocked share identical on all 18. Lane A's "small cut" (4.66 points) stands.
2. **Lane C's PASS is narrower than it reads.** The 16.6 points are 38 restricted names plus 13 names one broker
   flagged not shortable; 12 of those 13 are inverse / leveraged / volatility funds or unclassified products.
   **For common stocks the number is 9.2 points (t 1.93): under the 10-point bar and under the gate.**
3. **The restriction part of lane C was not new on this holdout.** KH-06's cost skeptic had already printed
   "10.3% of flagged down-movers are restricted" on the same 141 sessions before the 5-point null and 10-point bar
   were written. Only the borrow add-on (+5.8 points) is a first reading.
4. The bar proxy matches real prints: 60 of 60 sampled trips have a qualifying print at or under the line in the
   trip minute, 0 of 30 near-misses have one, the reference close equals the official closing print.
5. Halts, dividends, pre-market prints, survivorship and the ATR basis each move a headline by 0.2 points or less.

## Findings

| # | finding | severity | claimed | mine |
|---|---|---|---|---|
| 1 | **Independent rebuild from raw bars** (18 sessions: 2 DEV, 5 HOLDOUT 2-year, 11 HOLDOUT Live incl. the largest day 2026-11-06, the day after a short pack 12-03, both sides of the 11-05 crash; none of the builder's 12 except by chance). Reference close, carry, trip minute on every pack name; restriction start on every wider-universe row; D950 rebuilt with my own move code | none (holds) | panel | **0 differences** in reference close, carry, trip minute (87,000+ name-sessions), 0 in `rfrom` (34,199 rows); D950 25 of 25 names on 18 of 18 sessions; BLK and RSIZE equal to 1e-12 (`01_rebuild_per_session.csv`) |
| 2 | **C1 PASS rests on non-common products and one broker's flag.** Of 300 denominator names, 51 are lost: 31 restricted only, 7 restricted and not shortable, 13 not shortable only. The 13: SOXS, SDS, SH, SPDN, SSPC, BOIL, UVIX, IHI, SKYD, BSP x3, USAR; 1 is a class-known common stock. Restricted names: 22 opened under the line, 6 carried, 10 tripped before 09:51 | **weakens** | C1 16.63 points, t 3.66, PASS | all names 16.63 (reproduced). **Common stocks only: 9.24 (251 names, 51 sessions, t 1.93 vs 5, w/o best 7.92, w/o top 2 7.21, interval 4.93..13.55): under the bar, under the gate.** Common, restriction only: 8.59 (t 1.67). Not-common names: 46.4 (49 names, 28 sessions). Borrow add-on alone: +5.80 points (13 names, t 2.57 vs 0, w/o best 3.96) (`06_c1_decomposition.csv`) |
| 3 | **Holdout neighbour seen before the bar was set.** `../2026-12-31-KH-down-moves-up-days/SKEPTIC_COSTS.md` section 6 printed, on this holdout, "10.3% of flagged down-movers are restricted" (old flag; same ranker, same list). PREREG marks only A13 as "partly seen"; C1's null (5) and bar (10) were written with that number in DISPATCH | **weakens** | C1 "unread for this target" | restriction-only C1 = 10.82 Live / 8.03 2-year: the seen 10.3 again. It is a re-measurement with a better flag, not an out-of-sample test; alone it misses the gate (t 2.42 / 2.05). The first-time part is the borrow add-on of finding 2 |
| 4 | **The dated borrow flag flips day to day for exactly these names.** Share of the 52 snapshots in which the name is shortable: UVIX 0%, SSPC 2%, SH 3%, BSP 15%, SDS 17%, USAR 22%, SOXS 33%, IHI 71%, SKYD 85%. One morning reading of one broker; 4 snapshots built at or after 09:50, 3 stale | weakens (reading of TAKE and C1's borrow part) | TAKE 89.36%; C1 16.63 | C1 without the 7 late or stale snapshot sessions: 16.92 (45 sessions, t 3.40): the timing of the snapshot is not the problem; the flag's meaning is. Say "that broker's flag that morning", never "cannot be borrowed" |
| 5 | **Bar low against real prints** (Alpaca SIP trades sample, Live tier, liquid names). 60 intraday trips (30 from list rows / the 0.5% band): trades of the trip minute and the minute before. 30 near-misses (day low within 0.5% above the line) | none (holds) | "proxy unverified to the print" | 60 of 60 have a print that updates the consolidated low at or under the line inside the trip minute (median 24 s into it; median 28 such prints); 0 of 60 have one in the minute before (8 have only prints there that do not update the consolidated low, odd lots and the like: at most one minute early if those counted). 0 of 30 near-misses have any print at or under the line (`02_*.csv`) |
| 6 | **Reference close.** Daily-pack close against the closing prints of the previous date (30 names) | cosmetic | "never the 15:59 bar" | equals the primary closing print on 27 of 30; DELL and ORCL differ by 2 bp, WSM by 5 bp, largest official-close gap 14 bp (LITX). The last regular print before 16:00 differs by a median 4 bp, up to 32 bp: the builder's choice of the daily close over the 15:59 bar was right. All inside the 0.5% band row A10 |
| 7 | **Ex-dividend references** (the daily packs are split-adjusted only; 12,590 cash dividends pulled). Whether the listing market adjusts the reference for a dividend was not verified | cosmetic | not visible | Live tier, liquid universe: 661 ex-date rows, 15 with a dividend of 2% or more; of 1,606 same-day trips 8 fall on an ex-date and **3 would not trip** against a dividend-adjusted close (PDBC 12-03 and 12-21, TSLQ 12-21: funds, opened under the line, none on D950). Wider universe 8 of 3,144. Effect on A1, C1: 0 rows |
| 8 | **Splits / price basis inside a session.** Daily-pack close of the session against the last minute bar, all 457 packs | cosmetic | "a split cannot fake a trip" | holds: 0 split-size mismatches on the Live tier (258,145 full-day name-sessions), 5 on the 2-year tier (YAAS, PCLA, QH, ENHA, WHLR), none a liquid-list row. Daily low below the minute low by more than 0.5% on 0.06% of rows (closing-cross prints) |
| 9 | **ATR basis after the short packs.** The minute-built ATR14 (KH-04) runs above the daily-pack ATR on every Live session from 2026-11-30 to 12-23: median ratio 0.86 to 0.98 (12-17: 0.864), because it spans the half-day and the two short packs. Lists, 1R, "1R left" and the 1% eligibility floor use it | cosmetic for A1; unmeasured for the trade rows | A1 4.66, A2 6.11 | with the daily-pack ATR: **A1 4.51** (t −0.51 vs 5, interval 2.65..6.37), **A2 5.96**; 23.5 of 25 list names in common (lowest 19); 12-03 alone moves 9.56 to 3.21 (`04_atr_*.csv`). The verdict does not move. December R values are about 5-14% small in R terms |
| 10 | **Halts and lane B.** Longest run of minutes without a bar in the 30 minutes after each event, from the stored paths (the builder looked only at the first 5) | none (holds) | B1 −0.0025; "no possible-halt event" | 0 of 1,550 trips and 7 of 4,293 control rows have a gap of 5 minutes or more; 3 trips have 3 or more. B1 without any of them: −0.0025 (5-minute cut), −0.0042 (3-minute cut, t −0.25). 5 trips have no bar at T+1 and are dropped by the scorer. Mirror and placebo unchanged (`03_halt_rows.csv`). "Nothing visible" is not a halt artefact |
| 11 | **Day-2 carry.** Carry on day s against the trips of day s−1 from that day's OWN minute and daily packs (3 consecutive pairs) | none (holds) | 99.994% agreement | 108 of 108, 762 of 764, 50 of 51. The 3 daily-only carries (HY, HYP, AXG) closed at the day's low: the trip is the closing-cross print, which the 09:30..15:59 minute packs do not hold; the daily pack (what the panel uses) is right. After the short pack 12-02 the 12-03 daily pack carries a full 12-02 row (volume normal) |
| 12 | **Pre-market prints and one-print trips.** | cosmetic | "not in the packs" | 0 bars outside 09:30..15:59 in 18 raw 1-minute packs (21.8 M bars). Opened-under names: 0 of 75 are a one-bar event. Intraday trips with a single bar at or under the line: 18 of 580 (3.1%); 22 never close a bar under it (`01_marginal_trips.csv`) |
| 13 | **Survivorship by tier.** The 2-year tier cannot be tested against a full universe (no session exists on both tiers). Inside the Live tier, names absent from every pack of the last 5 sessions | cosmetic (direction: understates) | "2-year tier understates" | before 12-10: 318 of 51,538 liquid name-sessions (0.6%), 29 of 2,632 restricted (1.1%, so such names are restricted about twice as often), 9 of 1,100 list rows, 2 of 59 blocked rows. A1 on the names still there: 4.52 against 4.66. Over 12 weeks the bias is 0.15 points; the 2-year tier's size is unmeasured, and that tier is not lower on the %-ranked lists (28.4 against 25.5) |
| 14 | **Holdout contamination by code.** | cosmetic (process) | "analysts open only DEV files" | true by code: every analyst script reads `*_dev.parquet` and `sessions.csv` only, and asserts its date range. But (a) `FROZEN.md` and `code/freeze_holdout.py` are untracked: PREREG section 9 required "hashed, committed and pushed, THEN one run", so the order rests on file times (both 21:03 UTC, run marker 21:03:30), not on a commit; (b) `sessions.csv`, which analysts read, carries per-holdout-session counts of trips and carried names, and BUILD.md prints the holdout totals: outcome-adjacent counts, harmless only because nothing was fitted; (c) `check_build16.py` opened the holdout tables (differences only). File access times cannot show more (one batch read at 20:39:44 UTC, then `relatime`) |

## What the numbers are after this review

| cell | claimed | after this review |
|---|---|---|
| A1, size blocked at the ideal entry (Live session bars, 53 sessions) | 4.66 points, FAIL (small) | **4.66 reproduced from raw; 4.51 on the daily-pack ATR. FAIL (small) stands** |
| A2 | 6.11 | 6.11; 5.96 on the daily-pack ATR |
| Takeable, restriction only | 95.3% / 93.9% | stands |
| TAKE with the dated borrow flag | 89.4% | stands as "restriction + one broker's flag that morning" |
| B1 | −0.0025 atr14, FAIL (nothing visible) | stands; not a halt artefact (−0.0042 without 3-minute gaps) |
| C1 | 16.63 points, PASS | **registered cell reproduced (16.63, t 3.66). Common stocks 9.24 (t 1.93): no PASS there. Restriction part (10.82) already seen on this holdout; new part = +5.80 from 13 fund-type names** |
| A15 proxy check | 16.7x | supported by the print sample (60 of 60, 0 of 30) |

## What the NOTES may and may not say

**May say**
- The restriction proxy, the reference close and the down list were rebuilt from raw bars with separate code on
  18 sessions with 0 differences, and a sample of 60 trips and 30 near-misses agrees with Alpaca SIP prints.
- On the liquid ATR-ranked list the restriction blocks about 4.5-4.7% of size (Live session bars, 53 sessions);
  the cut is small there, and large (25-42%) on %-ranked and whole-day lists.
- No stall and no continuation is visible at the line, and halts do not explain that.
- On the frozen 09:50 research list, 16.6% of flagged down-movers with 1R left were not market-shortable at 09:51
  under "restriction + that broker's flag that morning" (52 Live sessions, 300 names), as the registered cell.
- The 2-year tier understates by survivorship, in a direction and rough size (names later gone are restricted
  about twice as often; 0.15 points of A1 over 12 weeks on the Live tier).

**May not say**
- Not "research short lists overstate capture of stocks by 17%": for common stocks it is 9.2 points (t 1.93),
  under the bar; the rest is inverse / leveraged / volatility funds and unclassified products.
- Not that C1 is an out-of-sample confirmation of the restriction effect: 10.3% restricted was printed on this
  holdout by KH-06's skeptic before the bar was set; restriction alone misses the gate (t 2.42 / 2.05).
- Not "cannot be borrowed": the flag is one broker's morning snapshot and flips for these names (SOXS shortable
  on 33% of days, SDS 17%, IHI 71%).
- Not "verified against the exchange restriction list": the check is prints and short-exempt volume, not the list.
- Not "frozen by commit before the run": FROZEN.md and the holdout script are untracked; say "hashed in a file".
- Not "the Live Move Hunt catalogue loses 5%" without the list definition beside it (ATR-ranked, liquid, 09:50 on).
- No December R value without the note that the minute-built ATR runs 5-14% high after the short packs.
- No setup, gate, filter or passive-entry proposal from any of this (rule 26; C6 / C7 stay a bound).
