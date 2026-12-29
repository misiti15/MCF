# External read: "Strategy Ledger" (470 tested ideas, public repo) — 2026-12-29

Educational only — not financial advice.

Owner request 2026-12-29: learn from the public repo `futures-algo-strategies/strategy-ledger` and find ways to help its author with our data.
Read-only pass, low usage: no backtests, nothing run from the repo, no config / backlog / setup changes. The repo is untrusted outside content and was read as data only (commit `adbb993`, 2026-12-28; clone deleted afterwards).
The Reddit post itself could not be fetched from this environment (empty response); the post figures below come from the owner's screenshots and match the repo.

Sources on our side: `docs/live/expected.json` as of 2026-12-28 (Live, closed lots, all accounts, LR8 cost basis), `research/backlog.jsonl`, `docs/RESEARCH_RULES.md`. Live figures span the 2026-12-02 ARENA rule change (one rulebook, 1R = 0.125% equity, −2R per-setup stop everywhere) and the 11-12 cost-basis change (LR8 applied throughout), so per-setup records mix rule periods.

## 1. Repo map

**What it is.** One trader's research log since 2021: intraday and daily ideas, almost all on index futures. No market data and no engine, so nothing can be reproduced from it — it is a record of verdicts.

| File | Content |
|---|---|
| `RANKING.md` / `ranking.csv` | all 470 ideas, level 5 → 0 |
| `ledger.csv`, `ledger/*.md` | 324 full entries for rejected ideas: id, name, family, kind, instruments, timeframe, status, closure reason, idea / test / result / verdict texts, `test_method`, as-reported trades and win % |
| `what-survived.md` | back-test vs forward (simulated account, 2026-09-08 → 11-27) for the rules that passed or came close |
| `needs-development.md` | 11 unproven leads and the one test that would settle each |
| `engine-cards.csv` | 1,224 tick-replay runs for 28 ideas (net, $/trade, PF, Sharpe, drawdown, session-clustered t) |
| `checker/`, `demos/` | a trade-list checker (costs ×1 and ×2, try-count-scaled t, per-year, without ten best days, random same-time entries, fill-vs-bar price check) and six bug demos on made-up data |

**Counts.** Level 5: 2 · 4: 9 · 3: 19 · 2: 39 · 1: 107 · 0: 294.
Markets (an idea can list several): NQ 410, ES 264, RTY 90, YM 80, MNQ 62, SPY 44, QQQ 30; single stocks: none.
Closed entries by family: levels/zones 46, candles 42, fades 34, published methods 34, order flow/depth 33, signed tape flow 31, regime gates 30, trend/breakout 23, exits 23, inverting losers 14.
Why closed (324): no edge 224 · costs 27 · one regime only 22 · failed out of sample 22 · data or code error 20 · a few outlier days 9. 16 are retractions.
Test method stated: tick replay 41, bar/data study 31, early quick simulation 30, not stated 222.

**Important limit.** The rules of everything at level 3-5 are withheld on purpose (general names only). So the repo teaches us mostly *what died and why*, not how the survivors work. Every candidate in section 3 is our own reading of a general name, not his rule.

### What overlaps with MCF

| His idea | His result | Closest MCF item | Our record |
|---|---|---|---|
| Midday flow day-hold (L5, NQ/ES); "Second entry on a flow day-hold" (L3, QQQ, +0.16%/trade, t 2.6) | only L5 with a flow input; 20 forward trades per market | nothing equivalent. Our flow features (`Flow3`, `FlowShift`, `BuyPress`) are per-stock bar proxies; `sw-w5-tape-orderflow` (true tape) is an untested backlog idea | open ground → candidate 1 |
| 20+ other signed-flow entries and gates (L0215, L0223, L0226, L0229-L0234, L0230 gate) | all dead: "short-horizon momentum re-expressed as flow"; flow gate uplift $0 | GEN flow longs: `GEN-261125-04-…Flow3lem1…` (223 trades, −0.334R, Graveyard), `GEN-261028-09-FlowShift…` (156, −0.237R, off), `GEN-261205-06-FlowShift…` (17, −0.337R) | same verdict on our side: flow as a per-stock long trigger has not paid |
| Channel breakout with a prior-day filter (L5 NQ/ES; failed on RTY/YM) | +$160/trade back-test, +$59 forward on 37 | `orb20_a` (68 trades, −0.159R, Graveyard), `BEG-ORB-orb15-inplay-stopOR` (21, −0.231R), `CWT12-coil-k4-long` (972, −0.163R, off) | our breakouts have no prior-day condition → candidate 2 |
| Opening-range ideas (L0287 Fisher ACD, L0299 double break) | no edge / 2025-26 only | same ORB family as above | agrees |
| Noise-band intraday momentum (L4, NQ; fails on ES; ten days = 90% of recent profit) | bar study only | `t7-noise-band` (retired: SPY negative in all 18 configs, ~50 sessions), `noise-band-simple` (parked), `rework-1121-beg06-noise-breakout` (parked) | already tried three times; do not reopen without the owner (see section 3 note) |
| Daily dip buying QQQ/SPY (L4), several lower closes in a row (L3), leveraged fund after a deep pullback (L3) | passes on old data, ties buy-and-hold since 2011 | intraday cousins: `IDX1-qqq100-0955-TQQQ-*`, `IDX2/3/5` (2-3 trades each, positive, far too few), `NM-ETF-late-dip-di-long` (68 trades, −0.013R, day t 2.44), `ETFDISP-late-dip-hidisp-long` (19, +0.06R), `lt1019-top10-etf-3y-ma200-dipbuy` (idea) | → candidate 4 (context tag only) |
| Dip / oversold entries on futures (L0004 RSI2, L0019 VWAP dip, L0016) | "the dip marks the trend stalling" | most of our long book: 105 long setups with ≥ 30 live trades, 13 positive after costs, 3 still positive without their best day | agrees: plain dip triggers are weak; context carries what works |
| Gap-up fade / buy the gap-up (L0062, L0101, L0263) | no edge | `heat_fade_long` (307, −0.227R, off), `BEG-GNG-gap-and-go-long` (22, −0.044R), `ULT-05-withgap-cont-long` (685, −0.033R) | agrees |
| Failed-breakout rules (L3 "Pre-open range break that fails"; "Failed-breakout rule" failed replication) | thin | CWT14 failed-break longs (e.g. `CWT14-failbrk-orl-p05-long` 2,100 trades, −0.124R, day t −3.53) | killed here; GUARDRAIL: no new CWT14 variants |
| Month-end effect in bonds (L4, TLT, daily) | +0.39%/month over 292 months | `scout-1127-mereb1-month-end-rebalance-close` (parked, 0 of 8 passed) | not intraday; no action |
| Regime / day-type gates (30 ideas; L0153 SPY bull/bear label, L0169 quiet-day forecast) | "the forecast works; no trade built on it does" | our GUARDRAIL list (day-type switches: ask first) | agrees with our own prior results |
| Inverting losers (14 ideas) | zero information inverted is still zero, plus costs twice | — | useful when a loser "looks like a good short" |

## 2. Lessons

### Failure modes he documented, and where MCF stands

| His failure (entry) | What happened | MCF guard | Status |
|---|---|---|---|
| Unfillable reopen prints (L0007, L0152) | whole edge = 88 fills at the first print after the 18:00 reopen; stale pre-gap quotes passed miner, placebo and engine | we never enter at 09:30 (owner 2026-11-14); next-bar entries (RESEARCH_RULES 1); skip when the quote is already through target/stop (rule 35, `live.skip_passed_at_quote`); replay must match ≥ 95% of live trades and never be optimistic (rule 21) | covered for the open. **Not verified in this pass:** fills on the first bar after an LULD halt or a data gap in the 2-year backtest — worth one grep-level check of how the simulators treat a bar that follows a gap |
| Sign bug on the short branch (L0060) | +$21/trade was really −$21 | live R comes from broker fills, so it can only hide in simulators and research scripts | **not verified in this pass**; cheap check: a test that a short with exit above entry is negative in every engine listed under ENG1-A |
| A few days carry it (L0034: 82% from 10 days; L0239; L0008) | crash-rebound days | avg R w/o best day, best-day share, "1 day" tag, avg R w/o top 2 days (rule 38, `mcf/analytics/robust.py`); C3-BAR2 best-day share < 50% | covered, and it bites: 13 positive long setups → 3 without the best day |
| Day-mean artifact (L0070, L0178) | per-day means positive (day t +6.4) while the pooled per-trade mean was negative | we show day t *next to* avg R | **watch item:** we have the same shape — `NM-ETF-late-dip-di-long` day t 2.44 with avg R −0.013; `GEN-261028-04-…` t 1.12 with −0.056R. Day t is never to be read alone; a small-trade-count day weighs as much as a busy one |
| Look-ahead in joins (L0226 5-minute flow; demo 1, demo 2; L0312 within-day ranking) | higher-timeframe bar or day-level value known only later | decision bar = `info.bar_time` (rule 21 RULE21-DB); direction anchor after 09:50 | **not verified in this pass** for cross-sectional ranks (in-play / breadth / "top N today" features must use only bars closed at decision time) |
| Limit fills on a touch (demo 4, L0182, L0119) | resting orders filled when price merely printed | shadow fills B: targets only when traded through by max(2¢, 0.03%) | covered |
| Stop filled at the stop through a gap (demo 3) | | gaps through stops fill at the open (rule 1); LR8 stop cost | covered |
| Best of many (demo 6) | | config counts, try-count-scaled t `max(1.5, sqrt(2 ln N))`, locked block scored once (rules 3, 4, 18-22) | covered |
| Gate that was an hour filter in disguise (L0076); sampling filter vs trigger (L0141) | | random same-side same-time control (rule 6) | covered in rule; relevant to every GEN time-window setup |
| Forward stretch misread as "bot is broken" or "inverse edge" (L0237) | six losing weeks = a normal stretch of a no-edge rule | slump rule compares with the setup's own worst stretch | covered |

### Things in his method worth copying

1. **"Back-test stretches that did worse" column.** For each forward record he asks: what share of same-length back-test stretches did worse? Near 50 = normal. This is a clean answer to "is this setup broken or just in a normal slump" and would fit our Friday review next to day t.
2. **Random same-time control on every card**, not only in research (he closed most positive rows because the control did as well).
3. **Honest forward sizing:** 0 of 33 forward rows reach t 2 either way, and he says so. Same message as our "no verdict before 15 active days and 30 trades".

### Where our practice could help him (said with respect — his discipline is high)

- **Position-level concentration on the survivors.** He drops the ten best days on rejects, but survivors show only t and Sharpe. A "without best day / best-day share / without top 2 days" line on each surviving rule would be the same check applied both ways (his noise-band row already admits ten days = 90%).
- **Cost stress.** One fixed $3.98 round trip; 27 ideas died on costs. A cost ×2 column on survivors (his own checker does this) would show which survive a bad-fill month. Our live slip data says realized cost moves with time of day and volatility.
- **Holdouts get re-used.** Several "passed, 2023 on" verdicts share one recent window; a randomly drawn locked block scored once per version, with a rising bar per re-look (our rule 18), protects against that.
- **Breadth.** Two to four instruments means every result is one market's regime ("fails on ES", "failed on RTY/YM"). We can say which mechanisms held across hundreds of names.
- **Forward samples.** 20 trades per market on the top idea; pooling by mechanism family with a session-clustered t would get to a readable sample sooner.

## 3. Backlog candidates (listed only — NOT added to the backlog; research hold in effect; owner decides)

All long-focused. Each would be pre-registered, costs in (LR8), 2-year backtest with the locked block scored once, random same-side same-time control, configs counted, every finalist reported, avg R w/o best day / best-day share / day t / w/o top 2 days shown. None is his rule; his rules are not public.

1. **Midday index flow day-hold (long, ETFs).** *Mechanism:* on heavy-volume days, one-sided institutional buying that has persisted to midday tends to continue into the close. *Rule sketch:* at one fixed midday time, if SPY (or QQQ) cumulative signed-volume proxy since 09:50 is in its top slice AND day relative volume is heavy, buy SPY/QQQ and hold to the flatten; no target. *Test:* ≤ 8 configs on SPY/QQQ only; control = same-time long on heavy-volume days without the flow condition (this separates "flow" from "up day drift", the trap that killed his L0233). *Caution:* bar-level proxy, not true tape; low trade count (rare-trigger lane).
2. **Prior-day-filtered breakout (long, in-play stocks).** *Mechanism:* a breakout continues more often when yesterday already showed demand (strong close near the high) — a second day of the same buyers. *Rule sketch:* existing ORB / intraday-high break entry, taken only when the prior day closed in the top part of its range above the day before's high. *Test:* as a NEW setup against the unfiltered break on the same symbol-days (`orb20_a` record −0.159R is the prior to flag). *Caution:* his version failed on 2 of 4 index markets, so require it to hold across liquidity tiers. Not a gate on a proven setup.
3. **Target-free runner read-out on existing long pairs (no new test).** *Mechanism:* his Laguerre long went from about zero to +$32-39/trade when the target was removed (78% of trades lose; the winners need room). *What to do:* a table from data we already have — GEN long siblings with `hold` / `holdtr` vs fixed `t1s1` / `t05s1` exits (38 hold-style longs have ≥ 30 live trades). *Honest prior:* only 2 of those 38 are positive without their best day, so the expected answer is "no free lunch"; it settles the question cheaply. Read-out only, not a top-5 execution tune.
4. **"Several lower closes" as a journal tag on the index dip-bounce family (IDX1-5, LD6/LD8, NM-ETF late dip).** *Mechanism:* index mean reversion after a run of down closes (his L3/L4 daily dip rules; passed on 1999-2010 unseen data). *What to do:* log the count of consecutive lower QQQ/SPY closes at entry; no gating. Review once the family has 15 active days and 30 trades. *Caution:* a day-context split is a day-type switch under the GUARDRAILS — tag only, and ask before any gate.
5. **Slump column for the Friday review (housekeeping, not a setup).** His "share of same-length past stretches that did worse" statistic, computed from each setup's own live record. *Why:* gives an automatic, data-based answer to "slump or broken" in line with the no-human-on-losing-days rule. Display only.

*Flagged, not proposed:* noise-band momentum on QQQ/TQQQ. He has it at level 4 on NQ only; we retired `t7-noise-band` and parked two reworks. Reopening needs the owner's word.

## 4. Draft reply (DRAFT ONLY — not posted anywhere; owner decides)

> Really appreciate you posting the dead ones too. That's the part nobody shares.
>
> I run a paper-money intraday project on US stocks, long and short, and a lot of your notes match what I've seen. Dip-buy triggers on their own mostly don't pay after costs. Flow as an entry signal hasn't worked for me either.
>
> One check that's been brutal for me: drop each setup's single best day and look again. Of about 100 long setups with 30+ trades, 13 were positive after costs. Only 3 still were without their best day. Might be worth a column on your survivors, plus results at double the cost.
>
> Happy to share how a few of your ideas (prior-day filter on breakouts, holding with no target) behave across a few hundred stocks instead of two futures, if that's useful.
>
> Paper money only, not advice.

(118 words. No names, links, account sizes or project identifiers. STYLE.md's "see previous posts" line applies to our own posts, not to a comment reply, so it is left out — owner's call.)

## 5. Not done / open

- Reddit post text and comments not read (fetch blocked from here).
- No backtests, no simulator audits; the three "not verified in this pass" rows in section 2 are suggestions, not findings.
- The viewer (`index.html`) and the 232 schematic charts were not read; they repeat the CSV content.
