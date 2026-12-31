Educational only — not financial advice

# B23 — how the IPO list and the lock-up days are built (method only, nothing scored)

Written 2026-12-31 during market hours. Source for everything below: Alpaca SIP daily / 5-minute bars of **first sessions only**,
the asset list, the trading calendar and the corporate-action announcement list ("10-year bars event study" data, not Live).
No price near any lock-up day was requested, viewed or summarised. Requests used for this note: **58 of the 60 allowed**
(all GET, 1.6 s apart, logged in `$B23_DATA/reqlog.txt`). The bulk pipeline was **not** run; it is ready for after 16:05 ET.

**Revised the same day after the data skeptic's review (11 findings, table in PREREG.md "Pre-scoring review"), still before any bulk
pull and before any outcome.** 3 more slow requests were used (as-traded first-session bars of S, AI, CART); 25 first-session probes
cached by the skeptic were reused at 0 requests. Sections 2-4 and 7-10 below are the revised text.

## 1. The short version

- No IPO calendar is reachable, so an "IPO" is inferred: **the first daily SIP bar of a ticker, as that ticker traded**, after 2016-01,
  that survives eight filters (funds, units, shells, spin-offs, ticker changes, mergers, thin, uplistings).
- 36 known cases are in the smoke test: **the first day is right in all 36** (12 IPOs, 5 direct listings, 19 non-IPOs), including three IPOs on reused tickers whose as-traded bars start with zero-volume placeholders. For 16 of them the class still waits for the after-close open step (`precheck`), which stops the run on any miss (section 4).
- Lock-up day = **first trading day + 180 calendar days, moved to the next session if that date is not one**. Self-check against two
  lock-up dates I remember from the news (not from data): UBER 2019-11-06 and RIVN 2022-05-09 — the rule gives exactly those.
- Three things **cannot** be separated cleanly and are flagged instead: direct listings, uplistings from OTC that trade heavily on day 1,
  and real lock-up terms (early releases, 90-day or staged lock-ups). Details in section 5.

## 2. What the 58 requests taught us about Alpaca (these facts shaped the design)

| Question | Test | Answer |
|---|---|---|
| Does the asset list hold dead names? | `/v2/assets` active + inactive | 33,582 rows, 31,977 usable tickers (13,959 active). **APRN, SWCH, ZY, TWTR, ZI, SQ, UTX, AAIC, SRNG are missing** although their bars exist → the dead-ticker scan (s0) is required. |
| Renamed ticker, default request | META / FB, XYZ / SQ, RTX / UTX, GTM / ZI | The whole history sits under the **current** ticker; the old ticker returns nothing. A rename is not a new first bar. Good, but only when Alpaca knows the rename. |
| `asof=-` (no mapping) | same tickers | Bars exactly as traded: FB to 2022-06-08, ZI from 2020-06-04, SQ, UTX. |
| `asof=<date>` | ZI, FB, SQ as of 2020-06-30, bars of 2026-03 | **Follows the company forward** through the later rename (ZI returns ZoomInfo's 2026 bars). Used for all event pulls. |
| Rename Alpaca does NOT know | Arlington Asset: AI → AAIC, 2020-10-26 | No record. AAIC looks like a brand-new ticker on 2020-10-26. Must be caught by fingerprints (it is: section 4). |
| Reused ticker | AI (Arlington until 2020-10, C3.ai from 2020-12-09), PS (Pluralsight 2018-2021, Pershing Square Inc. 2026), FB (Facebook, now a ProShares ETF), META (a Roundhill ETF 2021-06..2022, then Facebook) | Default requests are **range-dependent and unreliable** here: "AI" over 2016-01..2020-06 returns Arlington, "AI" over 2016-01..2024-10 starts at C3.ai's 2020-12-09. → the list is built from **as-traded** bars (`asof=-`) and split into runs. |
| **Placeholder bars** (found by the data skeptic, confirmed here) | as-traded daily bars of S, AI, CART, CHK, VAL, DOW, HTZ | With `asof=-` a reused ticker returns **flat zero-volume bars (v = 0, n = 0)** at the previous owner's last price before the new owner lists and after an old owner left: S 31 rows before 2021-06-30, AI 30 before 2020-12-09, CART 34 before 2023-09-19, HTZ 30 straight sessions 8 months after it left. → **every bar without volume is dropped at ingestion** (`lib.live`: monthly, daily, 5-minute and 1-minute). Whether MONTHLY bars carry the same placeholders could not be tested in market hours; `s1_list.py precheck` tests it first thing after the close (S, AI, HTZ, CART, TWTR, APRN) and stops the run if a run does not start or end in the right month. |
| Corporate actions `/v1/corporate-actions` | name_change, spin_off, mergers, unit_split | Works, but **thin before 2020** (June 2017: 1 row; June 2019: 6 rows; June 2021: 103 rows). Spin-offs mostly appear as a name change from a when-issued line (CARR.WI → CARR, OTIS.WI → OTIS on 2020-04-03); the UTX spin-off itself has no `spin_off` row. De-SPAC closings appear as a name change (SRNG → DNA 2021-09-17). So the action list is a helper, never the only filter. |

## 3. The rules (one configuration, fixed before any outcome exists)

**Universe.** (a) every ticker on the asset list, active and inactive, matching `[A-Z]{1,5}(.[A-Z]{1,2})?`;
(b) every 1-4 letter ticker NOT on the list that has any SIP bar (s0_dead.py, 457,056 combinations, 1,000 per request).
Unlike B19 there is no volume floor in the dead scan: a small dead IPO is still an IPO.

**First trading day.** Monthly raw bars `asof=-` → runs of consecutive months per ticker (a missing calendar month starts a new run =
the ticker went away and came back; the locked-block hole is not a gap). For every run starting 2016-02..2026-06 the daily raw bars
of its first 45 sessions are pulled; the first bar is the first trading day. A first bar in **2016-01 = "unknown, already listed"**
(never a candidate). A first bar on **2025-03-03** (first session after the locked block) = "unknown_block": the name may have
listed inside the block, which we never read.

**Classes, first match wins** (`s1_list.py classify`):

| # | Class | Rule | In the event list? |
|---|---|---|---|
| 1 | before_2016 / unknown_block / after_range | by first day; `unknown_block` also when the first 45 sessions run into the locked block (first days from about 2024-08-28) | no |
| 2 | unit, fund | name filter: B19 `s2_elig` pattern (ETF / ETN / fund / leveraged / preferred / warrant / unit / right) widened with notes, bonds, "% ", depositary preferreds, closed-end and buffer / option-income fund families | no |
| 3 | spin_off | action list: name change from a `.WI` / when-issued line, or a `spin_off` record, within 10 days of the first bar | no |
| 4 | ticker_change / despac | Alpaca's own rename map shows an unbroken earlier history (`mapped_earlier`), OR a name-change record within 5 days, OR an old ticker whose last bar was the session before at the same price (3%) and volume (3x) while the IPO fingerprint (row 10) is absent. The day-1 open is pulled for every such price / record match that passed the volume test, so the fingerprint can really overturn a chance match (the `list` step prints how many were overturned and how many stood). If the old ticker was a shell → **despac** | despac: yes, **flagged and kept apart** (lock-up counted from the ticker-change day; real de-SPAC lock-ups run 6-12 months from closing and differ by holder) |
| 5 | spac | "Acquisition / Blank Check / SPAC / Merger Corp" in the name, or an unnamed ticker **pinned**: first 20 sessions with median close 9.40-11.00 and high-low range ≤ 12% of it, or any price with range ≤ 6% | no |
| 6 | despac_shell | pinned, but the ticker now carries an operating name (shell kept its ticker) | no |
| 7 | merger_newco | acquirer in a stock-merger record within 5 days of the first bar | no |
| 7b | relist_suspect | a later run of the SAME ticker that comes back within 6 months of its last bar and opens within 3x of its old last price (or the old price is unknown): a halt, suspension or OTC round trip, not a new company. Every later run is listed with gap and price ratio in results/reused_ticker_runs.csv | no |
| 8 | thin | fewer than 15 daily bars in the first 45 sessions | no |
| 9 | direct | hand list from memory (SPOT WORK ASAN PLTR RBLX COIN SQSP AMPL WRBY ZIP THRY WTRE SRFM BGXX), incomplete | yes, **flagged and kept apart** |
| 9b | uplist_like (pre-market) | volume test passed but the stock traded BEFORE 09:30 on day 1 (5-minute bars from 04:00 ET). A new issue is halted on every venue until its opening cross; spin-offs, relistings and uplistings are not | no |
| 10 | **ipo** | day-1 volume ≥ 2x the median of the next 20 sessions **AND** first regular-session trade at or after 09:45 ET **AND no pre-market print on day 1** | **yes — the main test** |
| 11 | ipo_unconfirmed | volume test passed, open time not pulled yet (only before `s1_list.py open` has run) | temporary |
| 12 | uplist_like | everything else: uplistings from OTC, relistings, unrecorded spin-offs and ticker changes, quiet fund listings under reused tickers | no |

**Lock-up day rule (exact).** `lock_day = first_trading_day + 180 calendar days`; if that date is not a trading session (weekend,
holiday), the next session. Why +180 from the first trade: a standard lock-up runs 180 days from the prospectus date, which is the
evening before the first trade, so the first session on which insiders may sell is first trade + 180 days. Events are **dropped and
counted** when the lock-up day falls in the locked block, when rolling forward would enter it, when the −25..+8 session window
crosses it, when the **−32..−26** sessions needed for ATR20 / DV20 / eligibility at D-11 cross it (own reason), or when the window
runs past the last finished session. In practice: first days from **2024-04-25 to about 2024-10-18 are dropped**,
2024-11-01..2025-02-28 cannot be dated at all, and the last usable first day is **2026-06-18**.

**Name filter (revised).** Partnership units ("Common Units", "Limited Partner", "L.P.") are ordinary equity and are no longer
classed `unit`; "the right to receive" in ADS names no longer reads as a right; fund-family words (Amplify, Simplify, Pacer, Innovator,
Strategy, Senior, Treasury, Subscription) count only in a fund context; six operating names are kept by ticker (MSDL AMPY MSTR ASPS
CPSS AVAT). The `list` step writes results/name_filter_eyeball.csv (names classed unit / fund that say Common Stock / Units / Shares)
for a 2-minute look. **ADR flag** (`adr`, by name: American Depositary / ADS / ADR): kept in the list, shown apart as C13.

**Borrow.** `etb_today` = Alpaca's easy-to-borrow flag **today** (no history exists), and False for every name that no longer
trades under that ticker. It says nothing certain about borrow on the lock-up day ~180 days after an IPO, when borrow is often
hardest. Report the easy-to-borrow split as "easy to borrow today", never as "was shortable then".

**Delisted names** are in: found by the dead-ticker scan, flagged `dead` (off the asset list) and `gone` (run ended).

## 4. Smoke test — expected vs found (10-year bars, first sessions only; file `smoke.csv`, 36 cases)

Run again 2026-12-31 after the fixes (3 new slow requests). **First day right: 36 of 36.** Class:

| Group | Cases | Result now (daily bars + the 7 old open checks) |
|---|---|---|
| IPOs with an open check | ABNB, UBER, APRN | `ipo` (first trade 13:35, 11:50, 10:25) |
| IPOs, open time not pulled yet | SNOW, RIVN, ZI, AI, S, CART, SWCH, ZY, PS | volume test passed (4.0x-37.3x), class waits for the open step. **S, AI, CART: 31 / 30 / 34 placeholder rows dropped, first day now right** (before the fix S was dated 2021-06-01 by the skeptic's measurement, 21 sessions early, with day-1 volume 0, and lost as `uplist_like`) |
| Direct listings (hand list) | SPOT, COIN, WTRE, SRFM, BGXX | `direct`, kept apart |
| Spin-offs on the action list | CARR, OTIS | `spin_off` |
| Non-IPOs that PASS the volume test | GTX 14.7x, BHF 7.9x, ALC 4.0x, DVMT 16.1x, LIN 9.6x, FYBR 6.2x, DEN 6.1x | **class waits for the open step**: only the 09:45 rule and the new pre-market rule can stop them. `precheck` runs them through the real open step and exits 1 if any comes out `ipo` |
| Non-IPOs that fail the volume test | DELL 1.4x, CHK 1.7x, VAL 0.6x, PSTH 0.9x, AAIC 0.3x, META ETF 2.0x (09:30 open) | `uplist_like` (not an event) |
| Shells and de-SPACs | SRNG, SPCE (first bar = shell IPOA), DNA | `spac`, `despac_shell`, `despac` (kept apart) |
| Already listed | XYZ (SQ) | `before_2016` |

What the table shows, honestly:
- All 12 true IPOs are dated correctly, including 8 that are off the asset list or sit on a reused / renamed ticker.
- **The volume test alone is not enough**: seven known spin-offs, merger shares and post-bankruptcy shares pass it. Before 2020 the
  action list is nearly empty, so the open-time rule and the pre-market rule are the only guards, and they are **not yet tested on
  these seven** (5-minute bars are not allowed in market hours). This is the main open risk of the list; `precheck` settles it.
- Direct listings look exactly like IPOs (SPOT 15.3x, opens 12:40, no pre-market print expected either). Only the hand list separates them.
- CHK and VAL (new shares on the old ticker after bankruptcy) were dated right only after the placeholder rows were dropped.
- FB → META (2022-06-09): under Alpaca's map META's history starts 2016-01-04, so the as-traded run that starts 2022-06 has earlier
  mapped history → ticker_change, never an IPO. That rule was exercised on DNA / SRNG; META's own 2022 run was not probed.

## 5. What cannot be separated — said plainly

1. **Direct listings**: same fingerprint as an IPO; hand list of 11 from memory, certainly incomplete (smaller ones will sit in `ipo`).
   They have no standard 180-day lock-up, so each one in the main sample dilutes the test toward zero.
2. **Uplistings from OTC with an offering** (common for micro-caps): heavy day-1 volume and a late open make them look like an IPO,
   and many do sign 90-180 day lock-ups. They stay in `ipo`. A liquidity floor in the study will remove most.
3. **Real lock-up terms.** We assume 180 days for everyone. We cannot see: 90-day or 1-year terms, staged releases, early releases
   tied to earnings or price (as I recall, ABNB and SNOW both had early partial releases before the rule's day), underwriter waivers, or
   follow-on offerings that reset the lock-up. Expect a real share of events to be on the wrong day; the placebo days in the
   −25..+8 window are the honest check on that.
4. **Funds, notes and preferreds on tickers without a name** (dead tickers, earlier owners of reused tickers): the name filter cannot
   see them. A quiet one fails the volume / open test; a busy new ETF on a dead ticker could slip into `ipo`. Suggested extra
   check at scoring time, from the daily file: correlation with SPY over the first 60 sessions above ~0.85 with a low range = fund.
5. **Tickers reused with no missing month**, and reuse inside the locked block: only flagged (`handover_suspects.parquet`: a month with
   ≥ 20x dollar volume and a ≥ 3x price jump), not turned into events. `asof` does not protect when Alpaca's map lacks the hand-over.
6. **Dead 5-letter tickers** are not scanned (11.9M combinations). Ordinary shares are almost never 5 letters, so the loss is small.
7. **IPOs listed inside the locked block** (2024-11..2025-02) and anything already trading on 2016-01-04: unknown by construction.
8. **Share classes / ADS** of one company listing the same day would count twice (rare; not de-duplicated).
9. **Alpaca's adjusted prices** miss some corporate actions (seen in B19); the event pulls are raw, the daily file has both.

## 6. Expected event count (rough, from memory — NOT measured; the `list` step prints the real table)

US operating-company IPOs priced per year, as I remember the commonly quoted counts: 2016 ~105, 2017 ~160, 2018 ~190, 2019 ~160,
2020 ~220, 2021 ~400, 2022 ~70, 2023 ~110, 2024 ~150 (about 45% of 2024 lost to the locked-block rule), 2025 ~200 (Jan-Feb
undatable), 2026 H1 unknown. That is roughly 1,700-1,900 before any liquidity floor, plus micro-cap listings the public counts leave
out. Treat it as an order of magnitude only. `results/list_counts.csv` and `results/event_counts.csv` are written by the run.

## 7. Request counts and run time (estimates; `s2_bars.py est` prints the plan once the list exists)

| Step | Requests (estimate) | Run time at 16 streams |
|---|---|---|
| Probes + smoke so far (market hours, 1.6 s apart) | 61 used | done |
| `s1_list.py assets` | 2 (already on disk; optional) | seconds |
| `s1_list.py precheck` | 2 monthly + 35 day-1 opens = ~37 | 1 minute |
| `s0_dead.py` | 916 + ~60 pages | 10-15 minutes (large answers) |
| `s1_list.py months` | ~450 as traded + ~350 rename map | 8-12 minutes |
| `s1_list.py actions` | ~25 | 1 minute |
| `s1_list.py first` | ~600 (first sessions + last month of ended tickers) | 3-5 minutes |
| `s1_list.py open` | one per distinct first day, ≤ ~2,500 | 5-8 minutes |
| `s2_bars.py daily` | ~850 | 5 minutes |
| `s2_bars.py minute` | 1-4 per ELIGIBLE event (34 sessions, up to 32,640 bars with pre/post-market = 4 pages): ~2,500-6,000 for ~1,500 events | 10-25 minutes |
| `s2_bars.py extra` | matched-control windows (13 sessions, merged when they overlap) + 2 placebo windows per event (15 sessions): ~6,000-9,000 | 20-35 minutes |
| `s2_bars.py index` | SPY only, 10 sessions per request: ~260 (+ paging) | 2 minutes |
| `s2_bars.py quotes` | 720 | 3 minutes |
| **Total** | **about 14,000-21,000** | **about 1.5-2.5 hours** of pulling; 3-4 hours if the key is held to 200 requests a minute (429 answers are waited out, up to 10 minutes each, and every step restarts where it stopped) |
| Scoring (`s3_match`, `score.py`) | 0 | selftest 10 minutes; inputs + match 5-10 minutes; power 5-10; fit and check 5-10 each |

## 8. Run commands, in order (after 16:05 ET; every request is refused in market hours unless slow mode is on)

```
export B23_DATA=/tmp/claude-0/-home-user-MCF/74c4baf5-bb2c-50ec-b0b6-b333efb20b86/scratchpad/b23
cd /home/user/MCF/research/explorer/2026-12-31-B-ipo-lockup/code
python lib.py                    # guard, placeholder-bar and name-filter self-test              0 requests
python s2_bars.py selftest       # grid, daylight saving, guards, D-32 window, run-keyed daily    0
python score.py selftest         # synthetic world end to end (about 10 minutes)                  0
python s1_list.py assets         # optional: assets.parquet is already there                      2
python s1_list.py precheck       # known cases through the real pipeline; EXIT 1 = STOP           ~35
python s0_dead.py                # dead tickers           -> dead_segs.parquet                    ~980
python s1_list.py months         # runs per ticker        -> segs.parquet, mapped_segs.parquet    ~800
python s1_list.py actions        # announcement lists     -> act_*.parquet                        ~25
python s1_list.py first          # first 45 sessions      -> first.parquet, ends.parquet          ~600
python s1_list.py open           # day-1 tape from 04:00  -> open.parquet                         <= ~2,500
python s1_list.py list           # classes + lock-up days -> ipo_list.parquet, events.parquet, results/list_counts.csv, event_counts.csv,
                                 #                           reused_ticker_runs.csv, name_filter_eyeball.csv          0
python s1_list.py sample         # -> results/validate_sample.csv; the blind checker fills label / reason_code BEFORE the minute pull   0
python s2_bars.py daily          # -> daily.parquet (raw + split-adjusted, keyed by ticker AND run, plus SPY)          ~850
python s3_match.py inputs        # frozen inputs at D-11, eligibility, drops by reason -> inputs.parquet, results/input_counts.csv   0
python s3_match.py match         # matched controls + placebo windows -> results/controls.csv, controls_meta.json, extra.parquet     0
#   -> coordinator pushes PREREG.md, code/ and results/ (controls.csv included) and writes the commit hash into PREREG "Deviations" 2
python s2_bars.py est            # request plan                                                   0
python s2_bars.py minute         # -> m1/<sym>_<run>_<lockday>.npz (eligible events, sessions -25..+8)     ~2,500-6,000
python s2_bars.py extra          # -> m1x/ (matched controls D-3..D+9, placebo days fake D-10..D+4)        ~6,000-9,000
python s2_bars.py index          # -> idx/<session>.npz (SPY)                                     ~260
python s2_bars.py quotes         # -> quotes.parquet (half-spreads in bp only)                    720
python score.py costs            # -> results/cost_cells.csv
python score.py power            # control days only -> results/power.csv, power.json, power_sessions.csv   (push)
python score.py fit              # FIT only; refuses if the planted-effect check failed -> results/fit.csv, frozen.json   (push BEFORE the next line)
python score.py check            # CHECK, once; refuses a second run -> results/check.csv, verdict.json
```

Every pull is checkpointed: finished part files (`$B23_DATA/parts/<step>/`) and finished npz files are skipped on restart, so a failed
step is simply run again. `B23_LAST` (default 2026-12-30) is the last session the pulls may touch. In market hours `lib.get` stops
every request unless `B23_SLOW>=1.5` and `B23_MAXREQ>0` are set (the cap counts the requests of that run only; one stream; a file lock
keeps the gap across processes). `python s1_list.py smoke` re-prints the smoke table from the cache at 0 requests.
If `precheck` exits 1: do not build the list. A fix may use first-day facts only, is list rule 2, and is counted.

## 9. Configurations counted

List rules: **1** (thresholds 9.40-11.00 / 12% / 6% pin, 2x volume, 09:45 open and no pre-market print, 3% / 3x ticker-change match,
relisting within 6 months and 3x, 180 days). None was tuned on an outcome. Design changes so far, all driven by first-day detection on
known cases and none by a lock-up outcome: (1) scanning as-traded (`asof=-`) instead of through Alpaca's rename map; (2) after the data
skeptic's review: zero-volume placeholder bars dropped, open step pulled for price-match ticker changes too, pre-market rule,
relisting-suspect class, D-32 window, name-filter repairs, ADR flag.
Costs are not used in this step; `lib.leg_cost_bp` carries the LR8 lines for the scorer (6.62 bp per leg round trip at $19, checked
against `mcf.costs.lot_costs`).

## 10. Not tested yet (be aware before trusting the bulk run)

- **Monthly bars with `asof=-`**: whether gap months come back as zero-volume rows, and 1,000-ticker chunks. `precheck` tests the
  first on six tickers; `s0_dead.py` prints the last month of TWTR, SIVB, ATVI, APRN, SWCH, ZY against the expected ones (from memory).
- **The pre-market rule and the 04:00 open pull** have never been run (5-minute bars are not allowed in market hours). If real IPOs
  show pre-market prints on day 1 (they should not), `precheck` fails on ABNB / UBER / SNOW and the rule has to go: list rule 2.
- `ends` matching was exercised for plumbing only; no real unknown ticker change was matched with it.
- `relist_suspect` has no real test case (it needs the monthly scan); it is unit-logic only.
- `s2_bars.py` pulls, `s3_match.py` and `score.py` have run only on synthetic data (`score.py selftest`) and in the offline self-tests.
- The quotes endpoint with `asof` was never called by this study (B19 / B6 used it without `asof`).
