Educational only — not financial advice

# KH-03 DISPATCH — crypto → crypto-linked equities lead (dispatcher + data scout, 2026-12-28 ~08:30-09:10 ET)

Research only. **Nothing scored, no outcome read, 0 configurations tried.** No lagged (lead-lag) number of any kind
was computed: the only cross-series numbers below are same-time correlations used as a data-quality check.
Alpaca: 183 crypto-bar GETs (23 + 160), at most 37 a minute, all before the 09:30 open; keys from env, never
written. No equity pull from Alpaca. Scratch (not in git): `/home/user/kh03-scratch/scout/` (about 0.5 GB).

## Verdict in 8 lines

1. **PROCEED, but the overlap is about 45-50%, not the "untested" the registry says.** The closest prior study is
   guild **SC2** (2026-11-09), which is not in REGISTRY or KNOWLEDGE: IBIT 15-minute shock → MSTR, COIN, MARA, RIOT,
   CLSK, HUT, CIFR, WULF, HOOD, held 30 / 60 minutes. 0 of 12 configs passed; crypto group −0.033 to −0.079R.
2. What is still new: a **1-minute** shock (SC2 used a 15-minute z), the **5 and 15 minute** horizons, the
   response of **every** follower beyond its beta (SC2 traded laggards), an **ETH** leg, and the spot series.
3. Bar packs: **458 sessions, 2025-03-03..2026-12-24**, none missing (every absent weekday is a market holiday).
   401 are 2-year history bars, 57 are Live session bars (from 2026-10-06). 6.6 GB of 1-minute packs in total.
4. **Alpaca BTC/USD is not safe as the trigger.** Bars are sparse from 2025-03-14 to 2025-09-15 (a typical session
   has a bar in 67-88% of minutes), the venue trades $40-170 thousand of bitcoin per session, 60%+ of bars hold no
   trade (they are built from quotes), and it prints off-market trades (2025-09-10 12:02 ET: −113 bp, then +104 bp).
5. **Recommended trigger: IBIT 1-minute bars (SIP)** for bitcoin and **ETHA** for ether. Same clock as the
   followers, 390 of 390 minutes, $1.2-2.0 billion a day. BTC/USD is the cross-check from 2025-09-16 on.
6. Where BTC/USD is complete it agrees with IBIT: 5-minute returns correlate 0.987 (median of 23 sample days).
7. Split: warm-up 2025-03-03..03-28, **DEV 2025-03-31..2026-05-21 (285 sessions)**, purge 5 sessions,
   **HOLDOUT 2026-06-01..2026-12-23 (141 sessions, 32.7%)**, scored once.
8. Cost warning before any design: the miners are cheap stocks. LR8-strict round trip is about 19-23 bp on MARA /
   CLSK / CIFR / WULF and 4-5 bp on COIN / MSTR. A 5-30 minute lead has to beat that.

---

## Part 1 — Dedup confirmation

Searched: `research/kestrel/REGISTRY.md`, `KNOWLEDGE.md`, `research/explorer/TOPICS.md`, `INDICATORS.md`,
`research/backlog.jsonl` (7 titles with crypto / bitcoin / IBIT / MSTR), `research/` folder names, and every `.md`,
`.py`, `.jsonl`, `.txt` under `research/` and `docs/` that mentions IBIT, bitcoin, MSTR, BTC/USD or crypto
(about 85 folders; most only list IBIT as a sector ETF or name crypto tickers in a daily trade log).

### The nearest prior items

| # | Item (file) | What it did | Verdict numbers | What it did NOT cover |
|---|---|---|---|---|
| 1 | **Guild SC2 "cross-asset laggard", CRYPTO group** (`research/guild/1109/sc2/PLAN.md`, `sc2_out.txt`; backlog `guild-1109-sc2-cross-asset-laggard`, parked). **Not in REGISTRY / KNOWLEDGE; the closest of all.** | Driver IBIT. Event: 15-minute return z ≥ 1.5 / 2.0 / 2.5 (fresh crossing) at 5-minute bar closes 10:00-15:00. Followers MSTR COIN MARA RIOT CLSK HUT CIFR WULF HOOD that had moved less than 0.3 / 0.5 × beta × the driver ("laggards"). Entry next 5-minute bar, stop 0.25 ATR, target 1R, time exit 30 / 60 minutes. 12 configs (shared with OIL and GOLD groups). 1-minute SIP cache, 2024-09-16..2026-11-09, locked block absent. Engine: its own bar simulator, not Live. | **0 of 12 pass.** All groups pooled: −0.004 to −0.083R (856-5,244 trades, 196-397 days; day t −0.09 to −4.88). CRYPTO group alone: **−0.033 to −0.079R** after costs (median cost 0.081-0.090R). Laggard minus already-moved followers per event: −0.027 to +0.094R, about zero (pooled t ≤ 1.5). Driver-hedged R: −0.08 to −0.17 (t −1.8 to −12.5). Events: 164-566 down and 165-522 up IBIT shocks. Its words: "driver momentum, not catch-up". Without-best-day by group: not reported. | A 1-minute trigger. Horizons under 30 minutes. The plain beta-adjusted response of all followers as a curve (it reported R of a stop / target trade). ETH. Spot BTC. Crypto ETFs and leveraged ETPs as followers. |
| 2 | **BDI-MH4 `mh-1121-crypto-complex-follow`** (`research/bdi/mh4_1122/REPORT.md`; parked) | IBIT already ≥ 0.5 / 0.75 ATR from the prior close **at 09:50**; trade lagging crypto ETFs / miners for the rest of the day. 16 configs. 2-year screen. | **No edge out of sample.** Long pick +0.148R FIT (114 trades, 16 sessions, best day 74%) → **−0.157R** CHECK (269 trades, t −1.49, w/o best −0.201, w/o top 2 −0.233). Short pick −0.086 / −0.014 (t −0.71 / −0.15). "Mostly a high-beta basket." | Anything after 09:50 as the event; minutes-scale horizons; beta adjustment at the minute level. |
| 3 | **crypto_found / crypto_r1..r3 / crypto_setups1** (`research/crypto_found/ANATOMY.md`) | BTC → alts inside crypto, hourly; 1,477 configs. | 0 survivors after costs. BTC leads alts +38 bp at 1 hour, of which **+59 bp when the alt had barely traded (a stale print) and +6 bp (t 0.8) when it really traded**. | The equity leg. **Its warning applies here directly: a thin series fakes lead-lag.** |
| 4 | Hunch v2 (`research/hunch/v2_1209/`) | Uses IBIT's 1-bar return as the "sector" input for crypto names in a next-bar direction model. | Model-level only: +0.50 pp accuracy over always-down, "much of it bid-ask bounce". No crypto-only number. | Not an event study; 3-minute bars; no crypto cut. |
| 5 | Board idea `board-1201-crypto-daily-trend-filter` (backlog, idea) | A daily crypto trend filter (owner: "crypto = swing"). | Not tested. | Different question (daily on/off). Note: an intraday crypto-shock trade on **equities** is not a crypto trade, but the next agent should say so plainly. |

Also seen, not overlapping: CWT35 "crypto rotation" (catalogue only, "needs crypto data"); bdi 1105 / 1120 / 1121 /
1127 daily notes (crypto ETFs among the day's movers; the source of mh-1121); `owner1120/inverse` (H1-crypto, 0 live
trades); `steady_1201/neutral`, `ultimate_1119` (IBIT in a sector-ETF list); `options_1206` (MSTR / IBIT in an
options liquidity list); fable_review_1226 (ranks KH-03 #7: "cheap, clear mechanism, 24-hour data").

### Overlap and verdict

- With SC2 crypto group: about 30-35% (same driver, same nine followers, same clock window, 30 / 60 minutes).
- With mh-1121: about 10-15% (same complex, but a 09:50 daily state and a rest-of-day hold).
- With crypto_found: about 5% (the method warning, not the population).
- **Total about 45-50%: at the edge of "half covered". Verdict: PROCEED**, on these conditions so the run does
  not repeat SC2:
  1. Cite SC2's crypto numbers as the prior. The family count starts at **28** (12 SC2 + 16 mh-1121).
  2. The primary test must be something SC2 could not see: the 1-minute shock and the 5 / 15 minute beta-adjusted
     response. A 30-minute result that only matches SC2 is a replication, not a find.
  3. SC2's window ran to 2026-11-09, so the proposed holdout dates are not virgin for the 15-minute / 30-60 minute
     form. They are untouched for a 1-minute trigger.
  4. The note-writer should add SC2 to the KH-03 registry row (its why-new line is wrong as written).

---

## Part 2 — Data scout

### (a) Bar packs (GitHub Release assets, repo `misiti15/MCF`)

25 release tags. Used here: `bars2y-2025-03` .. `bars2y-2026-10` (2-year history bars) and `bars-2026-10` ..
`bars-2026-12` (Live session bars). `bars2y-2024-09` / `2024-10` exist and are not needed. No tag exists for
2024-11..2025-02 (the locked block).

| Fact | Number |
|---|---|
| 1-minute packs from 2025-03-01 | **458**, 2025-03-03..2026-12-24, 6.62 GB (about 14.5 MB each) |
| 2-year history bars | 401 packs, to 2026-10-05 |
| Live session bars | 57 packs, from 2026-10-06 |
| Weekdays with no pack | 16, all market holidays. No session is missing. |
| Half-days (small packs) | 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24 |
| Short packs | 2026-12-02 (6.2 MB, ends 12:02), 2026-12-15 (3.3 MB, ends 10:43) |
| Thin but full day | 2025-12-26 (11.9 MB): keep, subject to the FULL test |
| Columns | `symbol, ts (UTC, bar start), open, high, low, close, volume`. **No quote or spread column.** |
| Universe in a pack | Point-in-time by trailing liquidity (4,334 symbols on 2025-03-10; 5,165 on 2026-11-10). A name drops out of the packs on days it was not liquid enough. Split-adjusted. |
| Footer check | Done on all 23 sample packs: every min `ts` is on the session date, ≥ 2025-03-01. |

For this study the builder should read each pack with a symbol filter (about 40 names), keep the reduced file and
delete the raw pack: the whole span is then well under 1 GB. **Do not open `1day` packs dated before 2025-05-20**
(they reach into the locked block): build daily bars from the 1-minute packs instead.

### (b) Crypto-linked tickers in the packs

Sample: 23 packs, one per month (the first session on or after the 10th) plus 2025-03-03. "$ volume" = sum of
close × volume of the 1-minute bars, 09:30-16:00. "2026 H2" = median of the 6 sample days from July 2026.
"1-min range" = median (high − low) ÷ close: a volatility number, **not a spread** (the packs have no quotes).
"Cost" = LR8-strict round trip 2 × (1 cent + 1 bp) + 1.4 bp at the median price (the prior run's gate cost;
plain LR8 is a little lower).

| Symbol | Sample days present (of 23) | First seen | Median $ volume | 2026 H2 | Lowest day | Median price | 1-min range | Cost, bp |
|---|---|---|---|---|---|---|---|---|
| IBIT (trigger) | 23 | 2025-03-03 | $1,959M | $1,179M | $741M | $46 | 9.6 bp | 7.7 |
| ETHA (trigger) | 23 | 2025-03-03 | $429M | $394M | $234M | $53 | 14.0 bp | 7.2 |
| COIN | 23 | 2025-03-03 | $1,675M | $813M | $682M | $198 | 19.4 bp | 4.4 |
| MSTR | 23 | 2025-03-03 | $2,400M | $1,485M | $1,142M | $187 | 21.0 bp | 4.5 |
| HOOD | 23 | 2025-03-03 | $2,375M | $1,176M | $869M | $89 | 17.6 bp | 5.7 |
| IREN | 23 | 2025-03-03 | $1,154M | $1,159M | $70M | $39 | 30.9 bp | 8.5 |
| MARA | 23 | 2025-03-03 | $449M | $399M | $133M | $12.6 | 25.8 bp | 19.2 |
| WULF | 23 | 2025-03-03 | $414M | $467M | $63M | $13.7 | 33.3 bp | 18.0 |
| CIFR | 23 | 2025-03-03 | $365M | $380M | $21M | $14.2 | 33.8 bp | 17.5 |
| CLSK | 23 | 2025-03-03 | $253M | $125M | $80M | $10.1 | 27.1 bp | 23.2 |
| RIOT | 23 | 2025-03-03 | $240M | $233M | $110M | $16.0 | 23.0 bp | 15.9 |
| HUT | 23 | 2025-03-03 | $216M | $237M | $62M | $50 | 25.4 bp | 7.4 |
| CORZ | 23 | 2025-03-03 | $201M | $123M | $80M | $15.8 | 20.6 bp | 16.1 |
| BTDR | 23 | 2025-03-03 | $63M | $78M | $37M | $12.1 | 25.5 bp | 19.9 |
| BITO | 23 | 2025-03-03 | $543M | $664M | $88M | $19 | 10.0 bp | 13.9 |
| FBTC | 23 | 2025-03-03 | $303M | $155M | $77M | $71 | 7.6 bp | 6.2 |
| GBTC | 23 | 2025-03-03 | $186M | $66M | $33M | $63 | 6.1 bp | 6.6 |
| BITX (2x BTC) | 23 | 2025-03-03 | $217M | $87M | $55M | $30 | 16.3 bp | 10.0 |
| MSTU (2x MSTR) | 23 | 2025-03-03 | $186M | $96M | $62M | $93 | 44.0 bp | 5.5 |
| MSTX (2x MSTR) | 23 | 2025-03-03 | $169M | $59M | $41M | $43 | 34.6 bp | 8.1 |
| ETHU (2x ETH) | 23 | 2025-03-03 | $138M | $59M | $22M | $27 | 21.6 bp | 10.9 |
| CONL (2x COIN) | 23 | 2025-03-03 | $98M | $49M | $37M | $12.7 | 31.5 bp | 19.2 |
| ETHE | 23 | 2025-03-03 | $88M | $23M | $18M | $19 | 10.1 bp | 13.9 |
| BITB / ARKB / BTC / ETH / FETH / BITU / MSTY | 23 each | 2025-03-03 | $55-77M | $20-45M | $12-31M | $22-44 | 5-12 bp | 8-12 |
| CRCL | 19 | 2025-06-10 (listed June 2025) | $690M | $493M | $298M | $88 | 19.9 bp | 5.7 |
| BMNR | 19 | 2025-06-10 ($0.3M that day; $685M+ from July 2025) | $653M | $414M | $0.3M | $23 | 24.8 bp | 12.2 |
| GLXY | 19 | 2025-06-10 | $97M | $83M | $43M | $24 | 20.2 bp | 11.6 |
| FIGR | 15 | 2025-10-10 | $92M | $82M | $28M | $37 | 19.5 bp | 8.8 |
| SBET | 18 | 2025-06-10 (absent 2026-12-10) | $55M | $47M | $21M | $8.5 | 19.5 bp | 26.9 |
| BLSH | 16 | 2025-09-10 | $47M | $20M | $16M | $35 | 13.7 bp | 9.1 |
| ETOR | 19 | 2025-06-10 | $38M | $29M | $20M | $37 | 9.4 bp | 8.8 |
| SBIT (−2x BTC) | 23 | 2025-03-03 | $59M | $22M | $14M | $40 | 11.3 bp | 8.4 |
| MSTZ (−2x MSTR) | 15 | 2025-03-03 (absent 2025-05..08, 2026-05, 2026-09..11) | $139M | $86M | $62M | $10.8 | 37.4 bp | 21.9 |
| BITI (−1x BTC) | 20 | 2025-03-03 (absent 2026-02..04) | $32M | $22M | $8M | $22 | 4.7 bp | 12.5 |
| BTCZ (−2x BTC) | 9 | 2025-03-03 (absent 2025-05..2026-01 and more) | $49M | $66M | $2M | $5.9 | 16.5 bp | 37.3 |
| Thin or rare | HODL $22M, ETHT $21M, ETHD $17M, CONY $17M (23 days each); GEMI 7 days ($13M); BTCS 2 days; HIVE 1 day | | | | | | | |
| **Not in any sample pack** | BITF, BTBT, CAN, SMLR, ETQ | | | | | | | |

Notes. (1) MARA to CONL trade full 390-bar sessions; the thin funds (BITI, ETHD, CONY, HODL) have 250-355 bars.
(2) The inverse ETPs are patchy: only SBIT is present on all 23 days, and it is thin. mh-1121 had the same gap.
(3) FBTC and IBIT 5-minute returns correlate 0.989 (median): the 1x spot funds are copies of the trigger.
(4) Tickers checked for context only: SPY ($37 billion, the beta leg), QQQ, SOXL, APLD, XYZ, PYPL (all 23 days).
(5) A true spread is not available from the packs. Use the LR8 cost function and, if needed, the measured
spread table of the prior run (`2026-12-28-KH-midsession-news/SKEPTIC_COSTS.md`).

### (c) Alpaca crypto 1-minute bars (BTC/USD, ETH/USD; `v1beta3/crypto/us/bars`)

Pulled: the whole span 2025-03-01..2026-12-24, all hours, 1,518,214 bars (BTC 813,165; ETH 705,049) in 160
requests, plus 23 session-window requests. Fields `t, o, h, l, c, v, n, vw`. Nothing before 2025-03-01 was asked for.

| Fact | BTC/USD | ETH/USD |
|---|---|---|
| Sessions with bars (of 458) | 458 | 458 |
| Minutes with a bar, 09:50-15:55 ET, median session | **100%** | 91.5% |
| Same, mean over sessions | 92.1% | 88.8% |
| Sessions with ≥ 95% of minutes | **335** | 161 |
| Sessions under 80% | 99 | 88 |
| Sparse period | **2025-03-14..2025-09-15** (monthly median 67-88%; gaps up to 13 minutes). After that, complete except 2026-03-12 (72%, one 102-minute gap) and single gaps of 11-13 minutes in 2025-10 and 2025-12. | Sparse on and off the whole span (monthly median 73-95%); complete only from **mid-October 2026**. |
| Trades per bar (mean, by month) | 0.43-1.44 | 0.23-0.80 |
| Bars with no trade at all | about 60% | about 80% |
| Minutes with a trade | 18-52% by month | 12-38% by month |
| $ traded per session 09:50-15:55, monthly median | $38-168 thousand | $12-97 thousand |
| What a no-trade bar is | It still has moving open / high / low / close (quote-based). In the sparse period 23-45% of bars are flat and unchanged-quote minutes are simply missing. | Same. |
| 1-minute moves ≥ 30 bp after 09:50 | 1,546 on 277 sessions | 4,204 on 418 sessions |
| Of those, "spike and snap back" (≥ 40 bp, ≥ 70% undone within 2 bars) | 85 on 44 sessions | 191 on 89 sessions |

**Bad prints are real.** 2025-09-10, 12:02 ET: an 11-trade bar closed at 112,679 against 114,047 one minute
earlier (−113 bp); the next bar (12:06) opened at 110,887 and closed at 113,859 (+104 bp). IBIT did not move like
that. A "sharp 1-minute BTC move" rule on this series would fire on such prints.

**Quality check against IBIT / ETHA (same-time 5-minute returns from 09:50; not a lead-lag number).**

| Sample day | BTC/USD minutes with a bar | BTC/USD vs IBIT | ETH/USD minutes with a bar | ETH/USD vs ETHA |
|---|---|---|---|---|
| 2025-06-10 (sparse period) | 68% | 0.953 | 92% | 0.987 |
| 2025-09-10 (sparse, bad print) | 58% | **0.403** | 82% | 0.975 |
| 2026-02-10 | 100% | 0.994 | 93% | 0.984 |
| 2026-11-10 | 100% | 0.996 | 100% | 0.996 |
| All 23 sample days: median (lowest) | 100% (58%) | **0.987** (0.403) | 95% (61%) | **0.985** (0.920) |
| 17 sample days with ≥ 99% of minutes: lowest | | 0.963 | | |

The 5-minute return sizes match too (median standard deviation 19.0 bp BTC/USD vs 15.8 bp IBIT over all days;
equal on complete days, e.g. 22.4 vs 22.4 bp on 2026-12-10). Disclosure: as a clock check I also computed the
**same-minute** 1-minute correlation (median 0.94 BTC, 0.94 ETH). No shifted or lagged correlation was computed.

**How often the trigger would fire (trigger series only, 23 sample days, 09:50-15:55).** IBIT 1-minute return
standard deviation 7.1 bp (median). Minutes with |return| ≥ 20 bp: median 6 a session (mean 19; 21 of 23 days have
at least one); ≥ 30 bp: median 1 (mean 6.7); ≥ 3 own-day standard deviations: 4 a session. ETHA: 11.4 bp; ≥ 30 bp
median 7 a session. So on 285 DEV sessions a 3-sigma rule gives roughly 1,100 IBIT events and a 30 bp rule somewhere between
300 and 1,900 (quiet and wild days differ a lot), before any merging of neighbouring minutes: enough for a day-clustered test, and the builder should count them exactly before fixing a
threshold (counting triggers is not reading outcomes).

---

## Part 3 — Recommendations

### Trigger series
- **Primary trigger = IBIT 1-minute bars (SIP), ETHA for the ether leg.** Reasons: complete in every session,
  same clock and feed as the followers, real size behind each bar. BTC/USD is under 95% complete on 111 of the 285 DEV
  sessions and prints off-market trades; ETH/USD is worse.
- **BTC/USD = cross-check, sessions from 2025-09-16 (minus 2026-03-12).** Suggested pre-registered form: report the
  primary cell again using only IBIT events that BTC/USD confirms (same sign, at least half the size, in the same
  or the previous minute), and say how many events BTC/USD does not confirm. That is one extra counted cell.
- Honest limit: with IBIT as the trigger this is "does a bitcoin-fund shock lead the crypto equities", measured
  bar to bar on one tape. Whether spot led IBIT by seconds cannot be seen in 1-minute bars and is a latency
  question (rule 26: latency projects are ask-first), so it stays out.
- Stale-bar guard (crypto_found's lesson): a follower's "lag" must be measured only from minutes in which the
  follower itself has a bar; the liquid list below trades 390 of 390 minutes, the thin funds do not.

### Date span and split (by date only)
| Block | Dates | Sessions | Note |
|---|---|---|---|
| Warm-up (betas, ATR, volume medians; not scored) | 2025-03-03..2025-03-28 | 20 | Daily bars built from the 1-minute packs; no `1day` pack before 2025-05-20 |
| **DEV** | 2025-03-31..2026-05-21 | 285 | 2-year history bars. Contains April 2025 (tariff shock weeks): show results with and without that month. If betas need 60 sessions, score from 2025-05-28 instead and say so. |
| Purge | 2026-05-22..2026-05-29 | 5 | |
| **HOLDOUT, scored once** | 2026-06-01..2026-12-23 | 141 (32.7%) | 88 on 2-year history bars + 53 on Live session bars (from 2026-10-06): label both, never blend silently. BTC/USD is ≥ 95% complete on all 141. |

Excluded everywhere (decided here, before any outcome): half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27,
2026-12-24; short packs 2026-12-02, 2026-12-15; plus any session failing the prior run's FULL test (SPY ≥ 385
one-minute bars and ≥ 2,000 symbols with a bar after 15:00). That leaves 431 scored sessions of 458.

### Equity list (fixed by liquidity facts above, not by any outcome)
One point-in-time rule for every name: in that session's pack, prior close ≥ $5, and median dollar volume of the
prior 20 sessions ≥ $50M. Applied to this fixed candidate list:

- **Group A, stocks present on all 23 sample days (12):** COIN, MSTR, HOOD, MARA, RIOT, CLSK, HUT, CIFR, IREN,
  WULF, CORZ, BTDR; plus BMNR from the day it first passes the rule (July 2025).
- **Group B, later listings, each from the day it first passes the rule:** CRCL, GLXY, FIGR (and SBET, BLSH while
  they pass; both hover near the $50M line).
- **Group C, leveraged ETPs (report apart; their "beta" is mechanical):** BITX, MSTU, MSTX, ETHU, CONL.
- **Control group, not followers:** FBTC, GBTC, BITO (1x bitcoin funds). They are copies of IBIT; any "lead"
  found on them measures bar-timing noise, and it is the floor a real stock lead has to clear.
- **Inverse ETPs: out of the primary test.** Only SBIT is always present, at $22M a day lately. At most one
  report-only line for SBIT and MSTZ.
- Not usable: BITF, BTBT, CAN, SMLR, ETQ (not in the packs), HIVE, BTCS, GEMI (a handful of days), the thin
  funds HODL, ETHT, ETHD, CONY, ETHE, BITB, ARKB, BITU, MSTY (under or near $50M; nothing they add over IBIT).
- ETH leg followers: BMNR, SBET, ETHU, COIN, HOOD (decide the list in the PREREG; ETH-linked names are few).
- Caveats to state: IREN, CORZ, WULF, CIFR are now partly AI-data-centre stocks (their beta to bitcoin drifted
  over the span, so use a trailing beta); the candidate list was written in December 2026 (membership hindsight);
  shorts count only for easy-to-borrow names (the leveraged ETPs were 0% easy-to-borrow in mh-1121).

### Design points the pre-registration should settle (suggestions, nothing tested)
1. "Beyond their beta" = follower return minus beta × the trigger's return over the same minutes after the shock
   (trailing 20-60 session beta on 1- or 5-minute returns from 09:50), and also minus a SPY term. SC2 found the
   raw follower move is the driver continuing: show the trigger's own after-shock move beside every number.
2. The under-reaction form: at the shock minute, how much of beta × shock has the follower already made? The
   mechanism (slow cross-venue diffusion) predicts the shortfall is filled in 5-15 minutes.
3. Decision at the close of the shock minute, entry at the next bar's open, never before 09:50; merge shocks
   within a few minutes of each other into one event.
4. Costs: LR8 (`mcf.costs` formulas as copied in the prior run's `code/build_events.py lr8_cost_per_share`) and
   LR8-strict, per name. The 4-6 bp names (COIN, MSTR, HOOD, CRCL, MSTU) and the 16-23 bp miners should be shown
   apart: a 10 bp lead is a trade on the first and a loss on the second.
5. Every cell carries n, sessions, avg, avg w/o best day, best-day share, day-clustered t, avg w/o top 2 days.
   Many followers on one shock are one bet: cluster by session, and count events, not follower-rows, as n.

### Problems the next agent should know
1. REGISTRY's why-new for KH-03 ("the equity leg is untested") is wrong: SC2 tested it at 15 minutes. KNOWLEDGE
   has no SC2 line.
2. BTC/USD and ETH/USD bars exist for every session, so a naive loader will not notice the sparse period;
   check minutes-with-a-bar per session (`scout/crypto_session_cov.csv` in scratch has it for all 458).
3. The packs' universe is liquidity-gated per day: a missing symbol-day means "not liquid enough then", not a halt.
4. Sample-day figures above come from 23 days, one per month; the builder should recompute liquidity on all sessions.
5. The scratch folder has a Python venv (`/home/user/kh03-scratch/venv`, pyarrow + pandas); the system Python has
   no pyarrow.
6. Bitcoin fell a long way over the span (about $93 thousand in March 2025, about $122 thousand in October
   2025, about $48 thousand in December 2026 by these bars), so the holdout is a falling market for the complex:
   long and short legs must be shown apart.

Scout files (scratch, not git): `scout/releases.txt`, `assets.txt`, `eq_scout.csv`, `eq_summary.csv`,
`crypto_scout.csv`, `crypto_session_cov.csv`, `crypto_full/*.parquet` (the full BTC/ETH pull, reusable by the
builder), `packs/` (23 raw sample packs, 324 MB), scripts in `/home/user/kh03-scratch/code/`.
