Educational only — not financial advice

# GY-REVIEW 0102 — Workbench results (scored after PREREG.md, commit a4bcc752e)

**How it was tested (engine labels, ENG1-A).** E1 = the WB-TOP30-1204 lab-frame engine, unchanged (each parent's live module + live Graveyard
YAML block, raw qualifying bars -> first-hit chain -> 1-minute exit walk -> LR8-basis costs + borrow -> the testing book as live since 12-02).
CHECK = E1 replay of the live sessions after the fit half through **2026-12-31** (engine disk extended 12-04..12-31 by a GET-only Alpaca SIP
fetch, see PREREG.md); 2Y = E1 2-year backtest 2024-10-01..2026-10-08, locked block never read. Columns: n / avg R / avg R w/o best day / worst
day R. T3 / T2 clean windows were not run: no copy met the Workbench rule, so there was nothing to take to the deploy bar. Rule-change context:
CHECK sessions span 12-02 ARENA U2 (-2R latch, 100 lots) and 12-03 halt scale (research/ledger.jsonl); the replay applies the 12-02 book to
parent and copy alike. 12-24 was a half day; 01-01 a market holiday.

**Configurations tried: 22 (FIT screen) + 5 parent-only 2-year runs. Copies: 2. Workbench-rule passes: 0. Nothing deployed; no PR.**

| Parent | role | copy | part changed (one gate step) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|---|---|
| `ULT-07-pm-volatile-dip-long` | archive | `WB1` | window starts 30 min later (1430) | 50 / -0.094 / -0.119 / -3.0 | 18 / -0.186 / -0.225 / -1.2 | 1,846 / -0.088 / -0.098 / -98.1 | 900 / -0.132 / -0.143 / -86.1 | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |
| `ULT-07-pm-volatile-dip-long` | archive | `WB2` | daily ATR <= 4% of price (skip the wildest names) | 50 / -0.094 / -0.119 / -3.0 | 26 / -0.141 / -0.192 / -1.7 | 1,846 / -0.088 / -0.098 / -98.1 | 815 / -0.094 / -0.101 / -33.9 | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |

## Parents on every leg (E1)

| Parent | role | live (all accounts, n / R) | CHECK (E1 replay) | 2Y (E1 backtest) | E1 CHECK trades vs live CHECK trades |
|---|---|---|---|---|---|
| `ULT-07-pm-volatile-dip-long` | archive | 77 / -17.3R | 50 / -0.094 / -0.119 / -3.0 | 1,846 / -0.088 / -0.098 / -98.1 | 50 vs 53 |
| `CWT13-vwapstretch-z075-long` | archive-parent-only | 102 / -43.3R | 31 / -0.101 / -0.259 / -3.1 | 1,502 / -0.029 / -0.036 / -12.6 | 31 vs 25 |
| `RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230` | archive-parent-only | 139 / -30.9R | 64 / -0.126 / -0.189 / -6.7 | 2,539 / -0.052 / -0.058 / -20.7 | 64 vs 72 |
| `RW3-gapdn-rsi5pop-flowsell-short-FD-WB4` | archive-parent-only | 211 / -33.3R | 123 / -0.141 / -0.187 / -5.9 | 3,035 / -0.039 / -0.047 / -17.9 | 123 vs 117 |
| `GEN-261020-08-FlowShiftlem0p41-Compress6le0p077-OPEN-QQQup-t05s05-long` | archive-parent-only | 109 / -81.7R | 23 / -0.272 / -0.392 / -5.3 | 125 / +0.378 / +0.151 / -4.7 | 23 vs 90 |
| `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230` | promise-parent-only | 103 / -14.5R | 56 / -0.094 / -0.142 / -7.0 | 1,951 / -0.058 / -0.066 / -12.5 | 56 vs 51 |

Engine vs live (coverage): the E1 lab universe is 1,226 symbols and its book is the testing book as of 12-02; parent and copy always share the
identical pipeline. **GEN-261020-08 is thinly covered** (E1 CHECK 23 trades vs 90 live; 2Y only 125 trades): most of its live entries are
broad-index / low-volatility ETFs outside the lab universe (SCHK, DFUS, VEA, IEFA, MOAT ...), so its 2-year number describes a different, much
smaller population than what it trades live.

## Read
- **New Promise (no copies, C3-WB: 103 live trades, -14.5R): RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230** — Promise only through last 5
  Graveyard sessions > +3R (+3.2R; 32 Graveyard trades, -4.3R, avg R w/o best day -0.244, day t +0.81, w/o top 2 days -0.287). Parent 2Y **-0.058**
  (w/o best day -0.066, 1,951 trades), CHECK -0.094. Teardown (live, all accounts): it loses on SPY-up days (50 trades -20.7R) and is about flat to
  positive on flat / down days (53 trades +6.2R); entries before 10:00 +5.1R (8 trades), the 10:00 hour -9.7R (32), the 12:00 hour -8.3R (22);
  stops 34 trades -39.4R vs targets 33 trades +29.2R; best day 12-09 +6.5R (8 of 8 winners). It is itself a Remedy-Q copy of a Primary-born
  setup, and the -FD / stacking guardrails (rule 26) also rule out another copy. Stays in the Graveyard, unchanged.
- **New archive candidate, small parent (diagnosis + 2 copies): ULT-07-pm-volatile-dip-long** (Afternoon Volatile Dip Buy (broad), 77 live trades,
  -17.3R; 0 green Graveyard sessions of 6, day t -3.88). WB1 *window from 14:30* and WB2 *daily ATR <= 4%* looked better on the fit half
  (+0.115 / +0.094 on 10 trades each vs -0.056) and both got worse on CHECK (-0.186 / -0.141 vs -0.094); WB1 also loses on 2Y (-0.132 vs -0.088).
  Parent 2Y **-0.088** (w/o best day -0.098, 1,846 trades). Teardown: 57 of 77 trades leave on the 45-minute time stop (-17.5R), 15 targets
  (+6.0R), 5 stops (-5.8R); none of the sampled fit-half losers ever reached +0.5R; 16 of 20 live days are losing. No copy passes and the parent
  is negative on both legs -> **archive-ready (owner's yes)**.
- **New archive candidates under C3-WB (diagnosis + parent 2Y only):**
  CWT13-vwapstretch-z075-long 2Y **-0.029** (w/o best -0.036, 1,502 trades), CHECK -0.101 — loses on SPY-down days (75 trades -47.1R) and in the
  14:00 hour (45 trades -27.1R); RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230 2Y **-0.052** (w/o best -0.058, 2,539), CHECK -0.126 — loses on
  SPY-up days (60 trades -29.6R) and in the 10:00 hour (68 trades -22.0R); RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 2Y **-0.039** (w/o best -0.047,
  3,035), CHECK -0.141 — its SPY exit books 77 trades at -28.8R and stops 30 at -34.7R, 0 green Graveyard sessions of 8. Parent negative, no copy
  allowed -> **archive-ready (owner's yes)**. Both RW3 setups are copies (Remedy-Q, WB4); archiving them does not touch the RW3 parent.
  GEN-261020-08 Generated: Open Tight-Range Sell-Off Buy 2Y **+0.378** (w/o best day +0.151) but on only **125 trades** -> by the step-3 rule
  **HOLD** — with the coverage caveat above. Live it is the worst Graveyard record of the period: -70.8R on 78 Graveyard trades in 5 sessions
  (worst day -36.7R on 12-30). Teardown: it fires on many index ETFs in the same minute (28 entries on 12-30, 10:25-10:27) and its 0.5R stop on
  low-volatility ETFs costs about -1.5R per stop after costs (50 stops, -73.7R; 11 targets +7.6R). The -2R per-setup latch acts on closed R, so a
  same-minute burst is already open when it fires. That is a cost-structure failure (stop distance small next to the spread), not a gate problem;
  no copy is allowed (109 live trades, C3-WB).
- Families (Remedies rule): one gate step per copy (2 copies): entry window 1, volatility cap 1. 0 rule passes, 0 deploy passes.

Teardown files: diag/<setup>.json (E1 helpers on the live record, all accounts: component tables, 5 worst / 5 best trades with MFE / MAE, per-day
table, best day vs losing days) for the 6 engine parents, and gy_teardown.json (Graveyard-period record only, every Promise / archive setup).
Educational only — not financial advice
