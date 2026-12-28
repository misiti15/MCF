Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — SKEPTIC (LEAK): timing, look-ahead, clocks

Written 2026-12-28 after the single holdout run. RESEARCH ONLY: nothing in config, setups, rules, backlog, ledger or
accounts is touched; nothing committed by this pass. Alpaca requests made: 0.

Every number is a **bar study** ("KH-03 bar-return event study"), not Live trades and not the MCF backtest engine.
DEV = 2025-03-31..2026-05-21, 285 sessions on **2-year history bars**. HOLDOUT = 2026-06-01..2026-12-23, 141
sessions = 88 on 2-year history bars + 53 on **Live session bars**. Hedged drift is in bp **before costs**; nothing
here is stated as a trade. For scale, the run's own cost figures (HOLDOUT.md): the stock leg costs 11-14 bp on
LR8-strict (2 × (1 cent + 1 bp) + 1.4 bp) and 5-7 bp on LR8 (`mcf.costs` formulas as copied in the KH-02 run's
`lr8_cost_per_share`). No MCF rule or config change bears on a bar study; the only dated change inside the window
is the bar source (2026-10-06).

**In plain words.**
1. I rebuilt the three frozen cells from the 1-minute grids with my own code. Every one of 3,012 events
   (1,199 + 555 + 1,258) matches the run to 0.00000000001 bp. The run's arithmetic is right.
2. I found **no look-ahead, no clock error and no stale-bar artefact** in the registered numbers. The locked block
   was never read (earliest stamp 2025-03-01 00:00 UTC for crypto, 2025-03-03 14:30 UTC for stocks).
3. A FAIL can also be wrong, so I looked for a lead the design could have hidden. There is none at one-minute
   resolution: even pricing the entry at the shock bar's own close (not takeable), the primary cell is +3.7 bp on
   DEV and +4.2 bp on the holdout (per event +1.1 bp). Bitcoin spot and the IBIT fund move in the same minute.
4. **My view: FAIL is the correct verdict.** One label is closer than the run says: cell 7's miss on the placebo
   condition depends on how placebo minutes are picked (day t 1.38 as frozen; 1.44 and 1.93 on two other readings).
   That could only move the label from FAIL to PROMISING, and cell 7 is a market-jolt effect, not a crypto lead.

## 1. The primary number, recomputed (own code, `skeptic_leak/s1_recompute.py`)

| cell | block | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| **P0 = cell 2** (IBIT 1-minute, 3 sigma, 18 stocks, 15 min) | DEV | 753 / 254 | +1.82 | +1.73 | +1.39 | +1.11 | 20% | +0.91 |
| **P0 = cell 2** | HOLDOUT | 431 / 128 | +2.02 | −0.55 | −1.23 | −1.61 | n/a (total ≤ 0) | +0.68 |
| cell 7 (IBIT 1-minute, 4 sigma, 18 stocks, 5 min) | DEV | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 |
| cell 7 | HOLDOUT | 223 / 103 | +6.31 | +4.46 | +3.93 | +3.43 | 13% | +2.27 |
| cell 22 (ETHA 1-minute, 3 sigma, ether set, 5 min) | DEV | 832 / 262 | +2.98 | +2.25 | +2.10 | +1.98 | 7% | +3.03 |
| cell 22 | HOLDOUT | 410 / 126 | +0.89 | +2.19 | +1.87 | +1.59 | 16% | +0.60 |

- Difference to the run on every row: 0.00 bp, same n, same sessions. Largest event-level gap 1e-11 bp; 0 events
  in one list and not the other; 0 events with a different follower count.
- Inputs: trailing sigma matches to 2e-13 (431 sessions); the IBIT-leg beta to 2e-13 (10,254 name-sessions); the
  point-in-time flag differs on 0 of 11,206 name-sessions. My loops read sessions `i − 20 .. i − 1` only.
- All 24 registered cells on DEV (appendix A9): cells 7, 8 and 22 are the only ones over the DEV bar, in the order
  22 (3.03), 7 (2.69), 8 (2.67). The freeze picked the right cells.
- Code path: `sk_lib.py` (`World.sigma`, `World.betas`, `World.pit`, `World.shocks`, `World.follower`,
  `day_stats`) → `s1_recompute.py`. Written from PREREG sections 3-6; it imports nothing from the builder or the
  analysts.

## 2. Findings, ranked by effect on the verdict

No finding changes the mechanical verdict. None is a leak. The first three change how the result should be read.

### F1 (medium, label only). Cell 7's placebo condition is fragile to how placebo minutes are chosen

- The run failed cell 7 on condition 4a: placebo excess day t +1.38 against 1.5. I reproduce that exactly.
- The registered rule (PREREG D12) is written for P0. For cell 7 the builder applied it "by analogy" (no 4-sigma
  event within 30 minutes either side), stated in BUILD.md before anything was scored.
- Two other defensible readings, both robustness checks, exploratory and post-hoc:

| placebo reading (cell 7, HOLDOUT) | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| as frozen: no 4-sigma event within 30 min either side | 213 / 101 | +4.68 | +3.00 | +2.51 | +1.99 | 18% | +1.38 |
| also no 3-sigma event within 30 min either side | 175 / 89 | +5.40 | +2.95 | +2.20 | +1.47 | 26% | +1.44 |
| backward only: nothing after the placebo minute is consulted | 221 / 103 | +6.37 | +3.97 | +3.53 | +3.04 | 13% | +1.93 |

- The frozen rule keeps a placebo minute only if no shock follows it within 30 minutes. That is not look-ahead
  for a trade (the placebo session is always earlier than the event: 0 of 144,623 placebo rows are not), but it
  does pick placebo minutes by what happened after them. Dropping that part moves t from 1.38 to 1.93.
- **Effect on the verdict:** none mechanically. The reading was fixed before the holdout and no bar may be crossed
  by re-windowing. On the backward-only reading cell 7 would be PROMISING (conditions 1-4 hold, 5 fails), not PASS.
  Condition 5 fails by a wide margin on any reading: 4-6 bp of drift against an 11-14 bp stock leg.
- The same check for the other two cells changes nothing: P0 stays at t −0.05 (frozen) / +0.65 (backward only);
  cell 22 at +0.43 / +1.20 (appendix A6).

### F2 (medium, interpretation). Cell 7 is a market-jolt effect, not a crypto lead, and it is gone on the newest bars

`skeptic_leak/s4_rows_facts.py`, own code; robustness, 2 configurations.

| cell 7 (hedged drift, bp) | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| DEV, SPY moved 2 sigma in the shock minute or the one before | 194 / 111 | +6.13 | +5.66 | +4.87 | +4.34 | 15% | +2.70 |
| DEV, crypto-only shock (no SPY move) | 131 / 98 | +1.44 | +2.27 | +1.63 | +1.08 | 29% | +0.52 |
| HOLDOUT, SPY moved 2 sigma | 112 / 65 | +10.32 | +7.25 | +6.23 | +5.51 | 16% | +3.01 |
| HOLDOUT, crypto-only shock | 111 / 64 | +0.98 | +1.65 | +0.98 | +0.29 | 41% | +0.27 |
| HOLDOUT, 2-year history bars (to 2026-10-05) | 128 / 62 | +9.26 | +7.30 | +6.41 | +5.74 | 14% | +2.72 |
| HOLDOUT, Live session bars (from 2026-10-06) | 95 / 41 | +1.86 | +0.64 | −0.71 | −1.89 | 206% | +0.40 |

- When bitcoin jumps 4 sigma on its own, the stocks drift about +1 bp (t 0.3-0.5) in both blocks. The whole
  effect sits on minutes when the stock market jumped too. The KH-03 question is a crypto lead; this is not one.
- Condition 3 ("above zero on both bar tiers") is met on the Live-session-bar tier only by one day: +1.86 as a mean
  of day means, −0.71 without the best day.
- On the holdout about half of the drift is the hedge leg: +6.31 = stocks +2.89 (t +0.64) + 3.26 from IBIT giving
  back 4.25 bp (t −1.91) + 0.17 from SPY. The stocks followed only 0.73 (se 0.09) of the beta-implied IBIT move in
  those 5 minutes. On DEV the mix was the opposite (stocks +4.37, hedge leg +0.42). Same sign, different source.
- It is not purely a hedge-ratio artefact: with the IBIT hedge at half size the holdout drift is +4.69 (t +1.60),
  with none +3.06 (t +0.93); the regression intercept is +4.00 bp (session-clustered t +1.85). Appendix A4, A5.
- **Effect on the verdict:** supports FAIL as the right reading even if F1 is granted.

### F3 (low to medium). Cell 22's holdout fail on condition 1 depends on the averaging

`skeptic_leak/s5_estimator.py`; robustness, 3 configurations.

| cell 22, HOLDOUT | n events / sessions | value | t |
|---|---|---|---|
| registered: mean of per-session means | 410 / 126 | +0.89 bp | day t +0.60 |
| per event, session-clustered standard error | 410 / 126 | +2.19 bp | +1.98 |

- Robust rows for both: w/o best day +1.87, w/o top 2 days +1.59, best-day share 16%.
- The registered statistic weights a one-event session like an eleven-event session. It is the registered one and
  it stands. P0 and cell 7 do not depend on this choice (P0 holdout per event −0.55, clustered t −0.25; cell 7
  +4.46, +2.02).
- **Effect on the verdict:** none. Even per event, cell 22 is 2 bp against a 5-17 bp stock leg, its Live-session-bar
  tier is +1.03 per event and +0.08 without the best day, its placebo excess is t +0.43, and every trade form is
  below zero after costs.

### F4 (low). The 1x funds show a "lead" of 0.5-1.2 bp at the shock bar's close: pure bar timing

- Pricing the entry at the shock bar's close, the three 1x bitcoin funds "drift" after IBIT:

| 1x funds FBTC, GBTC, BITO (hedged drift, bp) | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| 3-sigma shocks, 15 min, entry at the shock bar's close, DEV | 752 / 254 | +0.62 | +0.65 | +0.62 | +0.60 | 5% | +4.33 |
| same, HOLDOUT | 431 / 128 | +0.75 | +0.75 | +0.68 | +0.65 | 10% | +3.69 |
| 3-sigma shocks, 15 min, registered entry (t + 2 open), DEV | 752 / 254 | −0.03 | −0.05 | −0.08 | −0.10 | n/a (total ≤ 0) | −0.25 |
| same, HOLDOUT | 430 / 128 | +0.03 | +0.09 | +0.04 | −0.01 | 61% | +0.14 |

- A copy of the trigger cannot lag it. The +0.6 to +1.2 bp is the last trade of a thinner fund printing earlier in
  the minute than IBIT's. It is gone at the registered entry.
- So the registered numbers are clean of this artefact. Any number priced at the shock bar's close carries about
  1 bp of it: the speed table's "86% done at the shock-minute close" overstates the stocks' lag slightly.
- Same picture in plain lag correlations (IBIT minute t against a group's minute t + 1, DEV / holdout 2-year /
  holdout Live): 18 stocks 0.041 / 0.026 / 0.038; 1x funds 0.054 / 0.056 / 0.072. The stocks' one-minute "lead" is
  no larger than the 1x funds' bar-timing floor (`s2_timing.py`, 1 exploratory configuration).
- **Effect on the verdict:** none.

### F5 (low). A faster entry would not rescue the primary cell

| P0 (hedged drift, 15 min, bp) | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| entry at the shock bar's close (NOT takeable), DEV | 753 / 254 | +3.73 | +4.16 | +3.79 | +3.46 | 10% | +1.74 |
| same, HOLDOUT | 431 / 128 | +4.23 | +1.06 | +0.42 | −0.04 | 61% | +1.48 |
| entry at the t + 1 open (row D8), DEV | 753 / 254 | +3.24 | +3.70 | +3.33 | +3.01 | 11% | +1.50 |
| same, HOLDOUT | 431 / 128 | +4.09 | +0.83 | +0.18 | −0.28 | 79% | +1.40 |
| registered: t + 2 open, DEV | 753 / 254 | +1.82 | +1.73 | +1.39 | +1.11 | 20% | +0.91 |
| same, HOLDOUT | 431 / 128 | +2.02 | −0.55 | −1.23 | −1.61 | n/a (total ≤ 0) | +0.68 |

- The ceiling with zero latency is about 4 bp, of which about 1 bp is bar timing (F4). Costs are 11-14 bp.
- Spot against the fund (`s2_timing.py`, 903 P0 shocks in spot-eligible sessions): in the shock minute IBIT moves
  30.1 bp and BTC/USD 28.8 bp. In the minute before, spot moves +1.4 bp and IBIT +1.3 bp. Spot's move is at least
  half the fund's in the same minute on 99.1% of shocks; the minute before is the bigger one on 1.0%.
  The fund is not late against spot, with or without trades in the spot bar (525 with, 378 quote-built: same).
- Spot as the trigger clock (robustness, 2 configurations): 3-sigma 1-minute BTC/USD shocks on their own sigma,
  same hedge and entry.

| spot BTC/USD shocks as the clock, 18 stocks, 15 min | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| DEV (spot-eligible sessions only) | 442 / 143 | +0.93 | +0.10 | −0.38 | −0.86 | 496% | +0.37 |
| HOLDOUT | 435 / 129 | +1.93 | +0.89 | +0.39 | −0.09 | 57% | +0.73 |

  648 of 893 spot shocks are the same minute as an IBIT event; only 16 are spot shocks the fund had not followed
  (15 DEV, 1 holdout: bad prints, too few to read). Using the fund as the clock hid nothing.
- **What cannot be tested here:** anything inside a minute. One-minute bars cannot show a lead of seconds, and a
  lead of seconds is a latency project (rule-26 ask-first), not a setup.
- **Effect on the verdict:** confirms that FAIL is not hiding a lead.

### F6 (low). All three cells are weaker on Live session bars; feed or period cannot be told apart

| HOLDOUT by bar tier (hedged drift, bp) | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| P0, 2-year history bars | 260 / 81 | +3.67 | +1.47 | +0.87 | +0.33 | 41% | +0.89 |
| P0, Live session bars | 171 / 47 | −0.83 | −3.63 | −5.47 | −6.54 | n/a (total ≤ 0) | −0.22 |
| cell 7, 2-year history bars | 128 / 62 | +9.26 | +7.30 | +6.41 | +5.74 | 14% | +2.72 |
| cell 7, Live session bars | 95 / 41 | +1.86 | +0.64 | −0.71 | −1.89 | 206% | +0.40 |
| cell 22, 2-year history bars | 262 / 77 | +2.38 | +2.84 | +2.43 | +2.08 | 17% | +1.36 |
| cell 22, Live session bars | 148 / 49 | −1.44 | +1.03 | +0.08 | −0.38 | 93% | −0.54 |

- No session exists in both tiers, so a feed effect and a period effect cannot be separated.
- The bars look the same on both sides of 2026-10-05 / 10-06 (40 sessions each side): IBIT 390 bars a session on
  both, lag-1 return autocorrelation −0.007 / +0.002, median open-against-prior-close gap 1.02 / 1.06 bp, zero
  returns 6.6% / 6.6%; COIN 2.32 / 2.49 bp; MARA 2.61 / 3.48 bp. Both tiers are full-volume bars.
- Price ratio across the tier change: only BITO is adjusted (0.50, the builder's known break); the other 29
  symbols are 0.997-1.028, ordinary overnight moves. No hidden split adjustment in the followers.
- **Effect on the verdict:** none; it weakens cell 7 further (F2).

### F7 (low). One forward-looking count was made on the holdout dates before the pre-registration

- The dispatcher's `kh03-scratch/code/crypto_cov.py` counted "spike-and-revert" minutes on the Alpaca BTC/USD and
  ETH/USD series for every session, holdout dates included (a 40 bp spot bar reversed 70% within two bars).
- That is the spot series' own two-bar path. It is not a follower outcome and not IBIT, and it only fed the
  choice "use the fund, not spot, as the clock". PREREG's sentence "no return of any follower after any shock was
  computed" is true; "no forward return" is not quite true for the spot series.
- The scout's equity and correlation files hold liquidity, coverage and same-minute correlations only.
- **Effect on the verdict:** none.

### F8 (low, process). Holdout outcomes sat on disk for 37 minutes before the freeze

- The builder wrote `rows_holdout.parquet` and the un-suffixed full tables at 14:25; the freeze was committed at
  15:02:02 and the holdout scored at 15:02:20.
- Evidence that nobody opened them early: every analyst script opens `*_dev.parquet` only (A and B by name, C
  through a guard that refuses other files); C's own grid loads sessions up to 2026-05-21 and crypto months up to
  2026-05; the committed scorer's hash (69e6aa6e…f8724efa1) equals the file in commit acb174b5.
- File access times cannot prove it either way: the builder's own hashing read every file at 14:26.
- **Effect on the verdict:** none found. For the next run: write holdout outcomes only at the holdout step.

### F9 (info). Small items, all checked, none material

- **Future-conditioned validity.** A follower row needs an exit bar in the last 3 minutes of its window. That
  test alone drops 0 / 3 / 4 of 116,121 rows at 5 / 15 / 30 minutes.
- **Exit timing.** 99.9% of exits are on the window's last minute; 134-183 rows a horizon exit 1-2 minutes early
  while the hedge is priced at the window end (C's 27-row difference at P0).
- **Hindsight known to the run.** The equity list and the easy-to-borrow flag are December 2026 facts.
- **Placebo level.** At cell 7's placebo minutes the stocks drift in the direction of the fund's small move by
  +2.78 bp on DEV (n 311 / 160, per event +2.44, w/o best day +2.25, w/o top 2 days +2.07, best-day share 8%,
  day t +2.40) and by +0.94 bp on the holdout (n 213 / 101, per event +1.23, w/o best day +0.84, w/o top 2 days
  +0.58, best-day share 32%, day t +0.54). One of six placebo levels; I read it as noise, but it is why the
  placebo row matters for that cell.

## 3. Checks that passed

| check | how | result |
|---|---|---|
| Locked block 2024-11-01..2025-02-28 never read | footers of 44 crypto files, 23 sample packs, 458 pack records, file names of every grid (`s0_locked_block.py`) | earliest crypto stamp 2025-03-01 00:00 UTC, earliest pack stamp 2025-03-03 14:30 UTC, no release tag before 2025-03 |
| DEV / HOLDOUT files apart | session ranges of all 21 tables | dev files end 2026-05-21, holdout files start 2026-06-01, purge only in the full files |
| Placebo never from the future | placebo session against parent session | 0 of 144,623 rows and 0 of 18,687 candidate minutes on or after the parent's date |
| Sigma and beta from the past only | recomputed from loops over earlier sessions | match to 2e-13 |
| Stock bar stamps = bar start | first bar 13:30 UTC on 330 packs, 14:30 UTC on 128, each matching the US clock calendar (0 mismatches); SPY's 09:30 bar is larger than 09:31 on 99.6% of sessions, median 2.2x; the 15:59 bar larger than 15:58 on 99.8% | pass, both clock regimes, both bar tiers |
| Reduced grids = raw packs | 255,039 raw bars of the 30 symbols on 23 sample days (16 summer-time, 7 winter-time, 3 Live-tier), minutes from my own fixed UTC offset (`s6_raw_pack_check.py`) | 0 bars at a different minute or price, 0 missing |
| Crypto stamps = bar start, UTC → ET right | same-minute correlation of BTC/USD with IBIT per session, minutes from a fixed offset, not the time-zone database (`s2_timing.py`) | 0.951 at lag 0, 0.031 / −0.004 at one minute either way, 0.004 / 0.009 at ±60 minutes; lag 0 best on 99.7% of 383 sessions; summer-time 0.940, winter-time 0.969 |
| The weeks around each clock change | same, 5 sessions each side of 2025-11-02, 2026-03-08, 2026-11-01, and the 25 sessions when Europe and the US are on different clocks | 0.888-0.981 at lag 0; lag 0 best on 100% except 4 of 5 in one week; ±60 minutes always under 0.07 |
| ETH/USD against ETHA | same | 0.930 at lag 0, best on 100% of 411 sessions |
| No entry or decision before 09:50; entry after the shock is known | 238,352 scored rows (`s4_rows_facts.py`) | earliest shock bar 09:50, earliest registered entry 09:52; entry minus shock minute is 2 (116,052 rows) or 3 (107); 0 entries at or before the decision; the hedge and SPY entry prices are bar opens on every row |
| Freeze before the holdout | git reflog, file times, hash | freeze commit 15:02:02, merge 15:02:08, holdout results 15:02:20, one log line, scorer refuses a second run |
| Finalists picked correctly | all 24 cells on DEV, own code | cells 22, 7, 8 pass; 8 excluded by the one-per-set rule |
| 60-session beta (PREREG skeptic item) | own 60-session betas | P0: DEV +2.08, t +1.00 (n 657 / 220, w/o best day +1.55, w/o top 2 +1.26, best-day share 17%); HOLDOUT +2.51, t +0.82 (n 431 / 128, w/o best day −0.97, w/o top 2 −1.54, best-day share n/a). No change |
| "H is only a too-low beta times the trigger's continuation" (PREREG skeptic item) | decomposition, appendix A5 | not for P0: IBIT gives back 1.4 / 2.2 bp, so a higher beta adds drift (x1.5: DEV t +1.16, HOLDOUT t +0.90) and still fails. For cell 7 see F2 |

## 4. Verdict

- **P0: FAIL** on DEV and on the holdout. Reproduced exactly; no timing or leak problem found; no hidden lead.
- **Cell 22: FAIL.** Its condition-1 miss depends on the averaging (F3), but it fails the tier, placebo and trade
  conditions on either averaging.
- **Cell 7: FAIL as frozen.** A different placebo reading would label it PROMISING (F1). I would not: it is a
  stock-market-jolt effect that is absent on crypto-only shocks and on the newest 53 sessions (F2), and it is 4-6 bp
  against 11-14 bp of cost.
- **Run: FAIL.** "Repriced within the minute" holds at one-minute resolution. No backlog proposal.
- Worth one line in KNOWLEDGE.md if the orchestrator edits it: after a 4-sigma IBIT minute that coincides with a
  2-sigma SPY minute, the 18 crypto stocks beat their betas by 6-10 bp over 5 minutes (DEV t +2.70, HOLDOUT t +3.01),
  below costs and not present on the Live-session-bar tier. That is a market-shock question, not KH-03.

## 5. Configurations counted

- Registered rows re-computed: the 24 DEV cells, the 3 frozen cells on both blocks, rows D8, D9 and D12. Not new.
- Robustness rows added by this pass, all exploratory, post-hoc, never finalists: **46** by the scripts'
  conservative count (`s2` 1, `s3` 40 with each block counted, `s4` 2, `s5` 3).
- With this pass alone the run total is 190 + 46 = 236 and the family 218 → 264; the other skeptic passes add
  their own counts on top.

## 6. Files (`skeptic_leak/`)

| file | what |
|---|---|
| `sk_lib.py` | own loader, sigma, beta, point-in-time rule, shocks, follower row, statistics |
| `s0_locked_block.py` / `.json` | locked-block footers and split ranges |
| `s1_recompute.py` / `.json` / `.log` | the three frozen cells on DEV and HOLDOUT, event-by-event match to the builder |
| `s2_timing.py` / `.json` | stock and crypto clocks, spot around shock minutes, tier boundary |
| `s3_robust.py` / `.json` / `.log` | 24 DEV cells, entry ladder, hedge checks, placebo readings, spot as the clock |
| `s4_rows_facts.py` / `.json` / `.log` | entry-clock facts from the builder's rows; cell 7 by market move and by tier |
| `s5_estimator.py` / `.json` / `.log` | per-event clustered statistic; placebo levels |
| `s6_raw_pack_check.py` / `.json` | reduced grids against 23 raw sample packs |
| `s7_tables.py` | prints the appendix tables from the JSON files |

Scratch files added (not git, 3.4 MB): `kh03-scratch/skeptic_leak_*`. Re-run, about 4 minutes:
`cd skeptic_leak; PY=/home/user/kh03-scratch/venv/bin/python; for s in s0_locked_block s1_recompute s2_timing s3_robust s4_rows_facts s5_estimator; do $PY $s.py; done; $PY -I s6_raw_pack_check.py; $PY s7_tables.py`

## Appendix: full tables (generated by `skeptic_leak/s7_tables.py`)

Row labels: `close_t` = entry priced at the shock bar's own close (not takeable); `registered` placebo = as frozen;
`no_K3_event_within_30` = also no 3-sigma event within 30 minutes; `backward_only` = nothing after the placebo
minute consulted; `2y` = 2-year history bars; `live` = Live session bars.

### A1. The three frozen cells, own code (hedged drift, bp before costs)

| row | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min) - DEV | 753 / 254 | +1.82 | +1.73 | +1.39 | +1.11 | 20% | +0.91 |
| P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min) - HOLDOUT | 431 / 128 | +2.02 | -0.55 | -1.23 | -1.61 | n/a (total <= 0) | +0.68 |
| P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min) - HOLDOUT, 2-year history bars | 260 / 81 | +3.67 | +1.47 | +0.87 | +0.33 | 41% | +0.89 |
| P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min) - HOLDOUT, Live session bars | 171 / 47 | -0.83 | -3.63 | -5.47 | -6.54 | n/a (total <= 0) | -0.22 |
| cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min) - DEV | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 |
| cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min) - HOLDOUT | 223 / 103 | +6.31 | +4.46 | +3.93 | +3.43 | 13% | +2.27 |
| cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min) - HOLDOUT, 2-year history bars | 128 / 62 | +9.26 | +7.30 | +6.41 | +5.74 | 14% | +2.72 |
| cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min) - HOLDOUT, Live session bars | 95 / 41 | +1.86 | +0.64 | -0.71 | -1.89 | 206% | +0.40 |
| cell 22 (ETHA 1m 3 sigma, ether set, 5 min) - DEV | 832 / 262 | +2.98 | +2.25 | +2.10 | +1.98 | 7% | +3.03 |
| cell 22 (ETHA 1m 3 sigma, ether set, 5 min) - HOLDOUT | 410 / 126 | +0.89 | +2.19 | +1.87 | +1.59 | 16% | +0.60 |
| cell 22 (ETHA 1m 3 sigma, ether set, 5 min) - HOLDOUT, 2-year history bars | 262 / 77 | +2.38 | +2.84 | +2.43 | +2.08 | 17% | +1.36 |
| cell 22 (ETHA 1m 3 sigma, ether set, 5 min) - HOLDOUT, Live session bars | 148 / 49 | -1.44 | +1.03 | +0.08 | -0.38 | 93% | -0.54 |

### A2. Stocks' raw carry and the trigger's own continuation (bp)

| row | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min) - DEV stocks' raw carry | 753 / 254 | +1.14 | +2.25 | +1.48 | +0.88 | 35% | +0.36 |
| P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min) - DEV trigger's own continuation | 753 / 254 | -1.44 | -0.84 | -1.39 | -1.92 | n/a (total <= 0) | -0.82 |
| P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min) - HOLDOUT stocks' raw carry | 431 / 128 | +1.12 | -4.51 | -5.80 | -6.65 | n/a (total <= 0) | +0.22 |
| P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min) - HOLDOUT trigger's own continuation | 431 / 128 | -2.15 | -3.72 | -4.54 | -5.17 | n/a (total <= 0) | -0.88 |
| cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min) - DEV stocks' raw carry | 325 / 161 | +4.37 | +6.94 | +5.84 | +5.01 | 19% | +1.43 |
| cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min) - DEV trigger's own continuation | 325 / 161 | -0.27 | +2.24 | +1.21 | +0.64 | 48% | -0.15 |
| cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min) - HOLDOUT stocks' raw carry | 223 / 103 | +2.89 | +1.14 | +0.29 | -0.48 | 75% | +0.64 |
| cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min) - HOLDOUT trigger's own continuation | 223 / 103 | -4.25 | -3.37 | -3.99 | -4.43 | n/a (total <= 0) | -1.91 |
| cell 22 (ETHA 1m 3 sigma, ether set, 5 min) - DEV stocks' raw carry | 832 / 262 | +2.13 | +3.11 | +2.64 | +2.25 | 16% | +1.13 |
| cell 22 (ETHA 1m 3 sigma, ether set, 5 min) - DEV trigger's own continuation | 832 / 262 | -1.07 | +0.07 | -0.45 | -0.85 | 791% | -0.73 |
| cell 22 (ETHA 1m 3 sigma, ether set, 5 min) - HOLDOUT stocks' raw carry | 410 / 126 | +0.69 | +2.68 | +1.78 | +0.98 | 35% | +0.23 |
| cell 22 (ETHA 1m 3 sigma, ether set, 5 min) - HOLDOUT trigger's own continuation | 410 / 126 | -0.44 | +0.28 | -0.79 | -1.31 | 377% | -0.25 |

### A3. Entry ladder (hedged drift, bp). close_t = priced at the shock bar's own close: not takeable

| row | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| P0 = cell 2 - close_t (ceiling) - DEV | 753 / 254 | +3.73 | +4.16 | +3.79 | +3.46 | 10% | +1.74 |
| P0 = cell 2 - close_t (ceiling) - HOLDOUT | 431 / 128 | +4.23 | +1.06 | +0.42 | -0.04 | 61% | +1.48 |
| P0 = cell 2 - open t+1 (D8) - DEV | 753 / 254 | +3.24 | +3.70 | +3.33 | +3.01 | 11% | +1.50 |
| P0 = cell 2 - open t+1 (D8) - HOLDOUT | 431 / 128 | +4.09 | +0.83 | +0.18 | -0.28 | 79% | +1.40 |
| P0 = cell 2 - open t+2 (registered) - DEV | 753 / 254 | +1.82 | +1.73 | +1.39 | +1.11 | 20% | +0.91 |
| P0 = cell 2 - open t+2 (registered) - HOLDOUT | 431 / 128 | +2.02 | -0.55 | -1.23 | -1.61 | n/a (total <= 0) | +0.68 |
| P0 = cell 2 - open t+3 - DEV | 753 / 254 | +1.87 | +1.42 | +1.14 | +0.88 | 20% | +0.97 |
| P0 = cell 2 - open t+3 - HOLDOUT | 431 / 128 | +0.81 | -1.28 | -1.99 | -2.47 | n/a (total <= 0) | +0.27 |
| P0 = cell 2 - open t+5 (D9) - DEV | 753 / 254 | +1.82 | +1.18 | +0.84 | +0.52 | 29% | +0.86 |
| P0 = cell 2 - open t+5 (D9) - HOLDOUT | 431 / 128 | -1.43 | -4.06 | -4.82 | -5.19 | n/a (total <= 0) | -0.49 |
| P0 = cell 2 - 1x funds close_t (ceiling) - DEV | 752 / 254 | +0.62 | +0.65 | +0.62 | +0.60 | 5% | +4.33 |
| P0 = cell 2 - 1x funds close_t (ceiling) - HOLDOUT | 431 / 128 | +0.75 | +0.75 | +0.68 | +0.65 | 10% | +3.69 |
| P0 = cell 2 - 1x funds open t+2 (registered) - DEV | 752 / 254 | -0.03 | -0.05 | -0.08 | -0.10 | n/a (total <= 0) | -0.25 |
| P0 = cell 2 - 1x funds open t+2 (registered) - HOLDOUT | 430 / 128 | +0.03 | +0.09 | +0.04 | -0.01 | 61% | +0.14 |
| cell 7 - close_t (ceiling) - DEV | 325 / 161 | +9.28 | +8.58 | +7.95 | +7.63 | 8% | +4.55 |
| cell 7 - close_t (ceiling) - HOLDOUT | 223 / 103 | +6.37 | +4.98 | +4.42 | +3.77 | 15% | +2.22 |
| cell 7 - open t+1 (D8) - DEV | 325 / 161 | +8.77 | +8.11 | +7.48 | +7.17 | 9% | +4.31 |
| cell 7 - open t+1 (D8) - HOLDOUT | 223 / 103 | +5.80 | +4.51 | +3.96 | +3.31 | 16% | +2.05 |
| cell 7 - open t+2 (registered) - DEV | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 |
| cell 7 - open t+2 (registered) - HOLDOUT | 223 / 103 | +6.31 | +4.46 | +3.93 | +3.43 | 13% | +2.27 |
| cell 7 - open t+3 - DEV | 325 / 161 | +6.39 | +4.10 | +3.54 | +3.18 | 15% | +3.38 |
| cell 7 - open t+3 - HOLDOUT | 223 / 103 | +4.44 | +1.83 | +1.22 | +0.68 | 34% | +1.74 |
| cell 7 - open t+5 (D9) - DEV | 325 / 161 | +2.83 | +0.35 | -0.27 | -0.69 | 176% | +1.36 |
| cell 7 - open t+5 (D9) - HOLDOUT | 223 / 103 | +4.89 | +2.14 | +1.41 | +0.74 | 35% | +2.10 |
| cell 7 - 1x funds close_t (ceiling) - DEV | 325 / 161 | +0.45 | +0.39 | +0.35 | +0.32 | 11% | +2.55 |
| cell 7 - 1x funds close_t (ceiling) - HOLDOUT | 223 / 103 | +1.16 | +0.98 | +0.90 | +0.85 | 9% | +4.16 |
| cell 7 - 1x funds open t+2 (registered) - DEV | 325 / 161 | -0.21 | -0.21 | -0.27 | -0.32 | n/a (total <= 0) | -1.23 |
| cell 7 - 1x funds open t+2 (registered) - HOLDOUT | 223 / 103 | +0.19 | +0.32 | +0.24 | +0.17 | 27% | +0.70 |
| cell 22 - close_t (ceiling) - DEV | 832 / 262 | +5.38 | +4.15 | +3.96 | +3.84 | 5% | +5.45 |
| cell 22 - close_t (ceiling) - HOLDOUT | 410 / 126 | +0.86 | +2.69 | +2.31 | +2.11 | 16% | +0.59 |
| cell 22 - open t+1 (D8) - DEV | 832 / 262 | +4.75 | +3.45 | +3.25 | +3.11 | 7% | +4.82 |
| cell 22 - open t+1 (D8) - HOLDOUT | 410 / 126 | +0.26 | +2.06 | +1.73 | +1.51 | 18% | +0.18 |
| cell 22 - open t+2 (registered) - DEV | 832 / 262 | +2.98 | +2.25 | +2.10 | +1.98 | 7% | +3.03 |
| cell 22 - open t+2 (registered) - HOLDOUT | 410 / 126 | +0.89 | +2.19 | +1.87 | +1.59 | 16% | +0.60 |
| cell 22 - open t+3 - DEV | 832 / 262 | +2.26 | +2.10 | +1.93 | +1.79 | 9% | +2.52 |
| cell 22 - open t+3 - HOLDOUT | 410 / 126 | +1.82 | +2.58 | +2.23 | +1.96 | 15% | +1.34 |
| cell 22 - open t+5 (D9) - DEV | 832 / 262 | +0.56 | +1.16 | +0.99 | +0.83 | 16% | +0.62 |
| cell 22 - open t+5 (D9) - HOLDOUT | 410 / 126 | +1.76 | +1.59 | +1.16 | +0.87 | 29% | +1.30 |

### A4. Hedge-ratio checks (hedged drift, bp)

| row | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| P0 = cell 2 - DEV - trigger hedge x 0.0 | 753 / 254 | +0.55 | +0.82 | +0.33 | -0.15 | 60% | +0.23 |
| P0 = cell 2 - DEV - trigger hedge x 0.5 | 753 / 254 | +1.19 | +1.27 | +0.91 | +0.54 | 29% | +0.56 |
| P0 = cell 2 - DEV - trigger hedge x 1.5 | 753 / 254 | +2.46 | +2.18 | +1.74 | +1.44 | 21% | +1.16 |
| P0 = cell 2 - HOLDOUT - trigger hedge x 0.0 | 431 / 128 | +0.43 | -3.49 | -4.68 | -5.37 | n/a (total <= 0) | +0.12 |
| P0 = cell 2 - HOLDOUT - trigger hedge x 0.5 | 431 / 128 | +1.23 | -2.02 | -2.79 | -3.48 | n/a (total <= 0) | +0.39 |
| P0 = cell 2 - HOLDOUT - trigger hedge x 1.5 | 431 / 128 | +2.81 | +0.92 | +0.23 | -0.20 | 75% | +0.90 |
| P0 = cell 2 - DEV - 60-session beta | 657 / 220 | +2.08 | +1.85 | +1.55 | +1.26 | 17% | +1.00 |
| P0 = cell 2 - HOLDOUT - 60-session beta | 431 / 128 | +2.51 | -0.30 | -0.97 | -1.54 | n/a (total <= 0) | +0.82 |
| cell 7 - DEV - trigger hedge x 0.0 | 325 / 161 | +4.34 | +5.85 | +5.28 | +4.77 | 13% | +1.97 |
| cell 7 - DEV - trigger hedge x 0.5 | 325 / 161 | +4.54 | +5.07 | +4.74 | +4.34 | 8% | +2.45 |
| cell 7 - DEV - trigger hedge x 1.5 | 325 / 161 | +4.96 | +3.52 | +2.64 | +2.31 | 26% | +2.52 |
| cell 7 - HOLDOUT - trigger hedge x 0.0 | 223 / 103 | +3.06 | +2.19 | +1.60 | +1.10 | 28% | +0.93 |
| cell 7 - HOLDOUT - trigger hedge x 0.5 | 223 / 103 | +4.69 | +3.32 | +2.85 | +2.40 | 15% | +1.60 |
| cell 7 - HOLDOUT - trigger hedge x 1.5 | 223 / 103 | +7.94 | +5.60 | +5.05 | +4.45 | 11% | +2.74 |
| cell 7 - DEV - 60-session beta | 286 / 143 | +4.26 | +4.14 | +3.79 | +3.49 | 10% | +2.35 |
| cell 7 - HOLDOUT - 60-session beta | 223 / 103 | +7.25 | +5.20 | +4.60 | +4.17 | 12% | +2.51 |
| cell 22 - DEV - trigger hedge x 0.0 | 832 / 262 | +1.83 | +2.33 | +1.93 | +1.65 | 17% | +1.23 |
| cell 22 - DEV - trigger hedge x 0.5 | 832 / 262 | +2.40 | +2.29 | +2.06 | +1.84 | 10% | +2.18 |
| cell 22 - DEV - trigger hedge x 1.5 | 832 / 262 | +3.56 | +2.21 | +2.06 | +1.92 | 7% | +2.95 |
| cell 22 - HOLDOUT - trigger hedge x 0.0 | 410 / 126 | +0.30 | +2.15 | +1.42 | +0.79 | 35% | +0.12 |
| cell 22 - HOLDOUT - trigger hedge x 0.5 | 410 / 126 | +0.60 | +2.17 | +1.71 | +1.29 | 22% | +0.32 |
| cell 22 - HOLDOUT - trigger hedge x 1.5 | 410 / 126 | +1.19 | +2.21 | +1.76 | +1.46 | 22% | +0.73 |

### A5. Decomposition (means of day means, bp) and realised hedge slope

| cell, block | H | stocks raw | beta x trigger | beta x SPY | realised slope on beta x trigger (se) | intercept bp (session-clustered t) |
|---|---|---|---|---|---|---|
| P0 = cell 2, DEV | +1.82 | +1.14 | -1.27 | +0.58 | 1.16 (0.08) | +2.14 (+1.29) |
| P0 = cell 2, HOLDOUT | +2.02 | +1.12 | -1.59 | +0.69 | 0.89 (0.08) | -0.86 (-0.38) |
| cell 7, DEV | +4.75 | +4.37 | -0.42 | +0.03 | 0.91 (0.10) | +4.69 (+2.88) |
| cell 7, HOLDOUT | +6.31 | +2.89 | -3.26 | -0.17 | 0.73 (0.09) | +4.00 (+1.85) |
| cell 22, DEV | +2.98 | +2.13 | -1.15 | +0.30 | 0.94 (0.03) | +2.32 (+3.03) |
| cell 22, HOLDOUT | +0.89 | +0.69 | -0.60 | +0.39 | 0.86 (0.06) | +2.08 (+1.84) |

### A6. Placebo excess (event drift minus the mean of its placebo minutes, bp)

| row (events without a placebo) | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| P0 = cell 2 - registered - DEV (128) | 625 / 241 | -0.78 | -0.59 | -0.97 | -1.34 | n/a (total <= 0) | -0.31 |
| P0 = cell 2 - registered - HOLDOUT (88) | 343 / 116 | -0.18 | -2.43 | -3.30 | -3.92 | n/a (total <= 0) | -0.05 |
| P0 = cell 2 - backward_only - DEV (34) | 719 / 248 | -0.57 | -0.17 | -0.66 | -1.04 | n/a (total <= 0) | -0.23 |
| P0 = cell 2 - backward_only - HOLDOUT (20) | 411 / 128 | +2.36 | -0.44 | -1.10 | -1.65 | n/a (total <= 0) | +0.65 |
| cell 7 - registered - DEV (14) | 311 / 160 | +2.10 | +1.92 | +1.48 | +1.07 | 23% | +1.03 |
| cell 7 - registered - HOLDOUT (10) | 213 / 101 | +4.68 | +3.00 | +2.51 | +1.99 | 18% | +1.38 |
| cell 7 - no_K3_event_within_30 - DEV (69) | 256 / 149 | +3.73 | +3.88 | +3.37 | +2.89 | 14% | +1.64 |
| cell 7 - no_K3_event_within_30 - HOLDOUT (48) | 175 / 89 | +5.40 | +2.95 | +2.20 | +1.47 | 26% | +1.44 |
| cell 7 - backward_only - DEV (7) | 318 / 161 | +2.55 | +2.52 | +2.00 | +1.60 | 21% | +1.27 |
| cell 7 - backward_only - HOLDOUT (2) | 221 / 103 | +6.37 | +3.97 | +3.53 | +3.04 | 13% | +1.93 |
| cell 22 - registered - DEV (161) | 671 / 252 | +1.97 | +2.10 | +1.87 | +1.67 | 12% | +1.57 |
| cell 22 - registered - HOLDOUT (91) | 319 / 121 | +0.81 | +2.22 | +1.83 | +1.44 | 19% | +0.43 |
| cell 22 - backward_only - DEV (44) | 788 / 261 | +3.00 | +2.58 | +2.40 | +2.22 | 8% | +2.79 |
| cell 22 - backward_only - HOLDOUT (19) | 391 / 125 | +2.12 | +3.09 | +2.76 | +2.44 | 12% | +1.20 |

### A7. Spot BTC/USD 3-sigma 1-minute shocks as the trigger clock (18 stocks, 15 min, hedge IBIT + SPY, bp)

| row | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| all spot shocks, dev | 442 / 143 | +0.93 | +0.10 | -0.38 | -0.86 | 496% | +0.37 |
| all spot shocks, holdout | 435 / 129 | +1.93 | +0.89 | +0.39 | -0.09 | 57% | +0.73 |
| spot shocks the fund has NOT yet followed (fund move in t under half the spot move), dev | 15 / 14 | +8.75 | +7.20 | +2.37 | -3.15 | 69% | +0.79 |
| spot shocks the fund has NOT yet followed (fund move in t under half the spot move), holdout | 1 / 1 | +52.79 | +52.79 | n/a | n/a | 100% | +0.00 |

### A8. Cell 7 split by market move and by bar tier (hedged drift, bp)

| row | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| dev, SPY abs z >= 2 in t or t-1 | 194 / 111 | +6.13 | +5.66 | +4.87 | +4.34 | 15% | +2.70 |
| dev, no SPY move (crypto-only shock) | 131 / 98 | +1.44 | +2.27 | +1.63 | +1.08 | 29% | +0.52 |
| holdout, SPY abs z >= 2 in t or t-1 | 112 / 65 | +10.32 | +7.25 | +6.23 | +5.51 | 16% | +3.01 |
| holdout, no SPY move (crypto-only shock) | 111 / 64 | +0.98 | +1.65 | +0.98 | +0.29 | 41% | +0.27 |
| holdout, 2y, all | 128 / 62 | +9.26 | +7.30 | +6.41 | +5.74 | 14% | +2.72 |
| holdout, 2y, crypto-only | 69 / 41 | +2.59 | +2.07 | +0.99 | -0.12 | 53% | +0.61 |
| holdout, 2y, with SPY move | 59 / 36 | +14.54 | +13.42 | +11.67 | +10.54 | 16% | +3.22 |
| holdout, live, all | 95 / 41 | +1.86 | +0.64 | -0.71 | -1.89 | 206% | +0.40 |
| holdout, live, crypto-only | 42 / 23 | -1.89 | +0.96 | -0.80 | -2.23 | 179% | -0.28 |
| holdout, live, with SPY move | 53 / 29 | +5.07 | +0.38 | -1.47 | -3.04 | 466% | +0.98 |

### A9. All 24 registered cells on DEV, own code (hedged drift, bp; DEV bar: day t >= 2.52 and the other DEV conditions)

| row | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t | DEV bar |
|---|---|---|---|---|---|---|---|---|
| cell 1: IBIT 1m K3 STK h5 | 753 / 254 | +2.50 | +2.21 | +1.96 | +1.74 | 12% | +1.77 | |
| cell 2: IBIT 1m K3 STK h15 | 753 / 254 | +1.82 | +1.73 | +1.39 | +1.11 | 20% | +0.91 | |
| cell 3: IBIT 1m K3 STK h30 | 753 / 254 | +2.19 | +2.22 | +1.74 | +1.30 | 22% | +0.77 | |
| cell 4: IBIT 1m K3 MIN h5 | 753 / 254 | +2.10 | +2.02 | +1.77 | +1.51 | 13% | +1.14 | |
| cell 5: IBIT 1m K3 MIN h15 | 753 / 254 | +0.88 | +1.04 | +0.50 | +0.13 | 53% | +0.35 | |
| cell 6: IBIT 1m K3 MIN h30 | 753 / 254 | +0.87 | +1.54 | +0.70 | +0.11 | 55% | +0.23 | |
| cell 7: IBIT 1m K4 STK h5 | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 | pass |
| cell 8: IBIT 1m K4 STK h15 | 325 / 161 | +7.69 | +4.52 | +3.81 | +3.12 | 16% | +2.67 | pass |
| cell 9: IBIT 1m K4 STK h30 | 325 / 161 | +9.44 | +5.35 | +4.45 | +3.65 | 18% | +2.25 | |
| cell 10: IBIT 1m K4 MIN h5 | 325 / 161 | +5.18 | +4.94 | +4.43 | +4.05 | 12% | +2.18 | |
| cell 11: IBIT 1m K4 MIN h15 | 325 / 161 | +6.43 | +3.93 | +2.82 | +1.74 | 29% | +1.71 | |
| cell 12: IBIT 1m K4 MIN h30 | 325 / 161 | +7.59 | +4.48 | +2.95 | +1.76 | 35% | +1.27 | |
| cell 13: IBIT 5m K3 STK h5 | 479 / 210 | +1.46 | +0.89 | +0.62 | +0.41 | 30% | +0.86 | |
| cell 14: IBIT 5m K3 STK h15 | 479 / 210 | -0.56 | -1.30 | -1.75 | -2.19 | n/a (total <= 0) | -0.20 | |
| cell 15: IBIT 5m K3 STK h30 | 479 / 210 | +1.08 | -0.50 | -1.14 | -1.61 | n/a (total <= 0) | +0.29 | |
| cell 16: IBIT 5m K3 MIN h5 | 479 / 210 | +1.04 | +0.46 | +0.11 | -0.22 | 76% | +0.49 | |
| cell 17: IBIT 5m K3 MIN h15 | 479 / 210 | -3.64 | -3.93 | -4.60 | -5.13 | n/a (total <= 0) | -1.01 | |
| cell 18: IBIT 5m K3 MIN h30 | 479 / 210 | -1.63 | -2.22 | -3.05 | -3.85 | n/a (total <= 0) | -0.33 | |
| cell 19: IBIT 1m K3 LEV h5 | 753 / 254 | +3.60 | +1.58 | +1.27 | +0.97 | 20% | +1.70 | |
| cell 20: IBIT 1m K3 LEV h15 | 753 / 254 | +3.69 | +2.41 | +1.67 | +1.09 | 31% | +1.12 | |
| cell 21: IBIT 1m K3 LEV h30 | 753 / 254 | +5.41 | +1.40 | +0.68 | -0.03 | 51% | +1.30 | |
| cell 22: ETHA 1m K3 ETH h5 | 832 / 262 | +2.98 | +2.25 | +2.10 | +1.98 | 7% | +3.03 | pass |
| cell 23: ETHA 1m K3 ETH h15 | 832 / 262 | +2.80 | +2.06 | +1.74 | +1.51 | 16% | +1.70 | |
| cell 24: ETHA 1m K3 ETH h30 | 832 / 262 | +3.06 | +0.82 | +0.16 | -0.13 | 80% | +1.49 | |
