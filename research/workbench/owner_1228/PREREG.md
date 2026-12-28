Educational only — not financial advice

# OWNER-1228 Workbench — pre-registration (written 2026-12-28 before any CHECK or 2-year scoring)

Owner request 2026-12-28 13:40 ET: run **Panic Flush Reversal (deep, 3x volume)** `CWT05-flush-m075-v3-long`, **RSI Collapse Dip Buy
(all day)** `ST7-rsi50dn-long-pm-t1s1-FD` and its copy **— WB1: skip when SPY up > 0.10% since 09:50** `ST7-rsi50dn-long-pm-t1s1-FD-WB1`
through the Workbench for possible improvements, before considering a move to the Graveyard. Research only: nothing in any config,
setup, exit or account is changed by this study, and no copy is deployed by it.

## Fixed before scoring
- **Engine (ENG1-A label): E1**, the WB-TOP30-1204 lab-frame engine, unchanged (code/ = copies of wb_top25_1216 wbcore / walk / parts and
  gy_review_1226 evalx / screen / score / sigraw): each parent's live module + live YAML block -> raw qualifying bars -> first-hit chain ->
  1-minute exit walk -> LR8-basis costs -> the testing book as live since 12-02 (ARENA U2: 100 lots per setup, <= 3 per symbol, stop-cost
  filter 0.15R, -2R per-setup latch). Parent and copy go through the identical pipeline. No new simulator.
- **Data = stored bars only** (market hours; no bulk pull from the shared Alpaca account): research/history2y lab frames and the stored
  1-minute cache, both ending **2026-12-03**. So the Session replay covers live sessions 2026-10-12..12-03; sessions 12-04..12-24 are NOT
  replayed (a limit of this run, stated in the results).
- **Tests (the same for parent and copy):** CHECK = E1 Session replay of the sessions after the parent's fit half through 12-03;
  2Y = E1 2-year backtest 2024-10-01..2026-10-08. **Locked block 2024-11-01..2025-02-28 never read** (asserted in code).
- **Split (C3-WB rule 3).** D = live traded sessions in all accounts (journals run kind paper, identical signals once) to 2026-12-24;
  FIT = first ceil(D/2) sessions (choice only); CHECK = later sessions.
  - `CWT05-flush-m075-v3-long`: D 22, fit to 2026-11-10; CHECK replay 11-11..12-03.
  - `ST7-rsi50dn-long-pm-t1s1-FD`: D 36, fit to 2026-11-18; CHECK replay 11-19..12-03.
  - `ST7-rsi50dn-long-pm-t1s1-FD-WB1`: D 15 (live from 11-17), own fit half ends 12-07, so its own later half (12-08..12-23) is entirely
    outside the stored bars. **Deviation, fixed now:** the WB1 rule is replayed on the parent ST7's calendar (FIT 10-12..11-18, CHECK
    11-19..12-03). A CHECK leg with < 10 trades is "no evidence", never a pass.
- **C3-WB rule 1.** All three parents are losing on the Live record with **< 100 live trades** (36 / 91 / 29 to 12-24, LR8 R after
  costs): small losing parent -> **at most ONE threshold or gate step per copy** (menu = G family only, no 2-part combinations, no exit
  changes). ST7 is at 91 live trades: at 100+ it falls under "no tunes and no copies". Guardrails (rule 26): no -FD copies, no stacking,
  no CWT12 / CWT14 variants; the Workbench hold (WB2) is noted. 'Meets parent' alone is never a deploy pass (rule 26).
- **Menu and pick rule = GY-REVIEW 1226 / 1219 unchanged** (parts.py G family incl. the market-state gates; pick = up to 2 single-part
  copies per parent with FIT n >= max(8, 40% of the parent's), FIT avg R >= parent + 0.02 and avg R w/o best day >= parent's, ranked by
  (avg R gain + w/o-best-day gain), one per part family). Added for this round, before the screen: the ST7 modules keep their thresholds
  in FILTERS, so the three module conditions (RSI <= 30, from open < -1%, 19-bar buy pressure > 0) are tightened by the menu's standard two
  steps each, and WB1's own gate (SPY since 09:50 <= +0.10%) by 0.10 / 0.20. CWT05's flush depth and volume multiple sit inside the
  signal library on the flush bar (not a feature of the entry bar), so they cannot be scored by E1 and are left out (not counted); its
  threshold neighbours already trade live as separate setups (m05-v3, m05-v5, m075-v5) and are reported from their Live records instead.
- **Pass rule (RULES.md, C3-WB rule 4).** The copy meets or beats the parent's avg R after costs on CHECK and on 2Y (meets = within
  0.01R or >= 95%), is not worse on avg R w/o best day or worst day by more than 0.02R / 10%, and has >= 10 CHECK trades. A Workbench-rule
  pass is reported as IMPROVEMENT FOUND (research record); the clean-window deploy bar (T3 / T2) and the paired shadow A/B are NOT run here
  and would still be owed before any testing copy.
- **Live cross-check (labelled, not a pass leg).** For the CWT05 copies only (their gate is SPY from the open at the entry minute, which
  needs SPY bars alone): the gate is applied to the parent's Live check trades 11-11..12-17 (13 trades), SPY 1-minute bars 12-04..12-24
  from one single-symbol GET. The ST7 gates need per-stock 5-minute indicators that are not stored after 12-03, so no cross-check there.
- **Direction anchor note (owner 2026-11-14).** The menu's SPY gates read SPY from the 09:30 open (as in the four earlier rounds). If one
  passed, its deployable form would have to be re-measured from the ~09:50 state first.

## Fit screen and pre-registered copies
**Configurations tried in the fit screen: 86** (CWT05 24, ST7 30, ST7-WB1 32; each count includes the parent). Earlier Workbench work on
the same family, for the record: Mechanic 2026-11-16 scored 47 configurations on ST7 (-> WB1). **Copies pre-registered: 6** on 3 parents.

| Parent | live D / fit to | parent FIT n / avg / w/o best (E1 Session replay) | research copy | the ONE changed part | why it could help (mechanism) | FIT n / avg / w/o best |
|---|---|---|---|---|---|---|
| `CWT05-flush-m075-v3-long` | 22 / 2026-11-10 | 60 / +0.103 / +0.077 | `-WB1` | skip when SPY is down 0.3% or more from its open at the signal bar | A flush that is just the whole market sliding is not a stock-specific overreaction, so there is less of a snap-back to buy | 49 / +0.180 / +0.154 |
| 〃 |  |  | `-WB2` | only when SPY is at or above its open | Stricter form of the same idea: buy the panic low only in a green tape, where dip buyers are active | 38 / +0.147 / +0.108 |
| `ST7-rsi50dn-long-pm-t1s1-FD` | 36 / 2026-11-18 | 74 / +0.136 / +0.061 | `-WB2` | 19-bar buy pressure > 0.2 (was > 0) | The dip buy wants a stock that buyers still clearly control; a bare-positive reading lets in names already being distributed | 36 / +0.318 / +0.225 |
| 〃 |  |  | `-WB3` | RSI(14) <= 27 at the collapse bar (was <= 30) | A deeper one-bar collapse is a more stretched rubber band, so a stronger bounce | 35 / +0.242 / +0.119 |
| `ST7-rsi50dn-long-pm-t1s1-FD-WB1` | 15 / 2026-11-18 (parent's calendar) | 54 / +0.163 / +0.061 | `-WB1-WB1` | 19-bar buy pressure > 0.2 (was > 0) | as ST7 `-WB2`, on top of WB1's SPY gate | 26 / +0.402 / +0.303 |
| 〃 |  |  | `-WB1-WB2` | RSI(14) <= 27 (was <= 30) | as ST7 `-WB3`, on top of WB1's SPY gate | 25 / +0.324 / +0.160 |

Notes fixed now: (1) the Mechanic's 11-16 round already scored "buy pressure > 0.10" on ST7 (V05: replay fail, 2-year +0.023 vs +0.013);
the 0.2 step here is chosen by the fixed pick rule on the fit half and scored once. (2) The E1 replay of the fit sessions is far kinder
than the Live record on the same sessions (CWT05 fit: E1 60 trades +0.103 vs Live 23 trades about -0.20; ST7 fit: E1 74 / +0.136 vs
Live 50 / +0.08): E1 trades the full 1,226-symbol lab universe with the 12-02 book and no quote / spread blocks. Parent and copy share
that pipeline; live remains the judge of the parent itself.

Files: prereg.json, screen.json (every FIT configuration), split.json, blocks_live.json, code/. Educational only — not financial advice
