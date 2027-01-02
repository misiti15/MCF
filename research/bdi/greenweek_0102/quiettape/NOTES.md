Educational only — not financial advice

# GW16 quiettape — setups that pay on ordinary (quiet) tapes (results)

**Verdict: FAIL.** Part 1 found no Live setup that pays on quiet tapes more often than chance would give. Part 2 tested
6 new quiet-tape setups (pre-registered) and 0 of 6 pass. 5 of the 6 are "really bad" under the admission rule.
There is no proposal to admit anything. Pre-registration: `PREREG.md` (part 1 commit d5b985ad5e, part 2 commit
04c5050798, both before any number was computed). Scripts: `spy.py`, `live.py`, `screen.py` (part 1), `engine.py`,
`score.py` (part 2), `supp.py` (descriptive extras). Outputs: `part1_setups.csv`, `part1_setups_q30.csv`,
`part1_summary.txt`, `part2_results.csv`, `score_out.txt`, `supp_out.txt`.

**Rule-change context.** The Live window (10-06..12-31) holds 267 ledger entries. Most are seat moves and
promotions. The big one is ARENA from 12-02: 1R = 0.125% of equity in every account, and a −2R per-setup stop
everywhere. HALT-SCALE (12-03) and the GEN seat batches (12-21..12-30) come after it. Part 1 pools setups across
these changes. Every R is after costs on the LR8 basis. The Part 2 numbers come from fixed historical bars, so no
ledger rule applies to them.

## Part 1 — Live quiet-tape payers (Live, journal run 1, 9 non-Graveyard journals, 10-06..12-31, LR8)

- 32,926 lots, 316 setups, 61 sessions. Quiet sessions (SPY 09:50→15:55 range ≤ 0.89%): **24 of 61** (16 of them in
  October, then 11-03, 12-02, 12-07, 12-21..24, 12-28, 12-29).
- **214 setups have ≥ 30 lots. 18 are "payers"** (quiet-session avg R > 0 and > 0 without the best quiet day).
  **0 are robust** (≥ 30 quiet lots, quiet day t ≥ 1, quiet w/o top 2 days > 0).
- **Chance control** (500 random relabellings of which 24 sessions count as quiet): 23.3 payers on average (p95 33),
  robust 2.9 (p95 7). P(relabel ≥ observed) = 0.86 for payers and 1.00 for robust. **The real quiet days produce
  fewer "quiet payers" than random day-sets do.** The Q30 definition (09:30→15:55 ≤ 0.89%, 21 sessions) gives 14
  payers and 0 robust, with 12 names shared with the main list.
- Only 62 setups have ≥ 30 quiet lots. 4 of them are payers, and each fails at least one robustness check:

| setup (side) | full record n / avg R / w/o best day | quiet n (days) | quiet avg R / w/o best / w/o top 2 / day t | non-quiet avg R |
|---|---|---|---|---|
| MF2-open-rsimidhi-flowsell-FD (S) | 187 / −0.194 / −0.393 | 53 (11) | +0.539 / +0.017 / −0.187 / −0.59 | −0.484 |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD (S) | 419 / +0.030 / −0.016 | 167 (20) | +0.138 / +0.031 / −0.041 / −0.37 | −0.042 |
| GEN-261020-09-…-MID-QQQltm0p3-holdtr-long (L) | 389 / +0.200 / +0.016 | 40 (3) | +0.106 / +0.050 / −0.048 / +1.43 | +0.210 |
| MF3-open-flowsell-rsi5hi (S) | 176 / −0.076 / −0.114 | 42 (9) | +0.104 / +0.045 / −0.041 / +1.08 | −0.132 |

  The full list of 18 is in `part1_setups.csv`. The top quiet-tape figures belong to thin records: GEN-261027-07 has
  2 quiet lots, NM-PM-gapdn has 2, and NM-ETF-late-dip has 8 (+0.374, day t 5.1 on 4 days). The positive lot-weighted
  averages come from a few days. Day t is negative or below 1.5 for every payer with ≥ 30 quiet lots.
- **Descriptive finding (not pre-registered, `supp_out.txt`):** outside December, quiet tapes were not the problem.
  - Over the whole window, quiet sessions averaged **−39.0R per session against −101.3R** on the other sessions
    (green 21% vs 24%).
  - Before ARENA, quiet sessions were better than the others on both sides: longs −0.135 vs −0.184 per lot, shorts
    −0.089 vs −0.202.
  - Under ARENA, quiet-session losses are almost all **short-side: −0.134R per lot (−179.5R on 1,344 lots)**. Quiet
    longs are flat (−0.014, 874 lots), and shorts on the other ARENA sessions earn +0.037.
  - So GW10's "the book loses on low-range tapes" is in December a story about the short book (GW1's shorts move
    together). It is not a missing quiet-tape long edge.

## Part 2 — 6 new quiet-tape setups (2-year backtest, GW16 bar engine, LR8 + 1.2 bp short borrow)

**Engine and data.** The GW16 bar engine follows the GW3 longcover bar-engine rules, extended to shorts.
- Data: the 1,226-symbol 1-minute cache, 2024-09-16..2026-12-03, with the locked block dropped (assert).
- Sessions: DEV 245, HOLDOUT 232 (2026-01-02..12-03, scored once).
- SPY 09:50→15:55 range terciles over the 2-year record: low ≤ 0.636% < mid ≤ 1.036% < high.
- **Configs 6. Cumulative on this mechanism family: 235** (B2 64 + B3 96 + B7 48 + ex30 micro 15 + 6 here).

| config | DEV avg R (t) | HOLDOUT avg R / w/o best / w/o top 2 (day t) | HOLDOUT random mean / p95 | HOLDOUT low / mid / high tercile | DEV low tercile | longs / shorts HOLDOUT | corr short book (Live, 42 sess.) | verdict |
|---|---|---|---|---|---|---|---|---|
| Q1a NN-VWAP k 0.30 | −0.144 (−4.3) | −0.035 / −0.042 / −0.048 (−1.03) | −0.097 / −0.070 | **+0.089** / −0.071 / −0.126 | −0.183 | +0.011 / −0.084 | −0.05 | FAIL (really bad) |
| Q1b NN-VWAP k 0.45 | −0.133 (−2.5) | −0.111 / −0.121 / −0.131 (−1.86) | −0.119 / −0.078 | −0.014 / −0.133 / −0.184 | −0.158 | −0.159 / −0.059 | +0.02 | FAIL (really bad) |
| Q2a OR-BOX → mid | −0.102 (−7.1) | −0.078 / −0.080 / −0.083 (−5.14) | −0.091 / −0.072 | −0.087 / −0.075 / −0.072 | −0.117 | −0.060 / −0.096 | −0.27 | FAIL (really bad) |
| Q2b OR-BOX → far edge | −0.116 (−4.8) | −0.035 / −0.039 / −0.042 (−1.83) | −0.068 / −0.043 | −0.072 / +0.005 / −0.045 | −0.120 | −0.050 / −0.021 | −0.23 | FAIL (really bad) |
| Q3a ETF-QUIET-DIP k 0.25 (L) | −0.101 (−2.2) | −0.096 / −0.107 / −0.118 (−1.64) | −0.130 / −0.104 | **+0.079** / −0.097 / −0.317 | −0.044 | long only | −0.22 | FAIL (really bad) |
| Q3b ETF-QUIET-DIP k 0.40 (L) | **+0.094** (+0.46) | −0.126 / −0.154 / −0.179 (−0.37) | −0.165 / −0.111 | **+0.177** / +0.006 / −0.450 | **+0.207** | long only | 0.00 | FAIL (not really bad) |

- Trades per session: Q1/Q2 8–10 (K = 10 cap), Q3a 5–6, Q3b 1.7–1.8. STRICT (+2 bp a side) makes every config
  0.04–0.08R worse.
- **"Pays on quiet tapes" does not hold up across splits.** Q1a and Q3a are positive in the HOLDOUT low tercile
  (+0.089, day t 1.58; +0.079, t 1.59) but negative in the DEV low tercile (−0.183, t −3.78; −0.044). It is a
  sign flip between splits, not a mechanism.
- **Q3b** (ETF dip buy, derived from NM-ETF-late-dip-di-long) is the only config that is positive in the low
  tercile in both splits: DEV +0.207 on 81 trades (w/o best day +0.129, w/o top 2 +0.064, day t 0.39), HOLDOUT
  +0.177 on 104 (+0.118 / +0.060, day t 1.21, best-day share 38%). It still fails, for four reasons:
  - Its whole HOLDOUT record is −0.126R (random −0.165).
  - The high tercile is −0.450R (day t −2.16).
  - It has been negative for 5 straight quarters (2025Q4..2026Q4: −0.09, −0.03, −0.09, −0.20, −0.22).
  - The SPY range tercile is only known at the close, so a real-time version would take the whole distribution.
- Beating random is not stable either. Q1a and Q2b beat the random p95 in HOLDOUT (−0.035 vs −0.070 / −0.043) but
  are worse than random in DEV (−0.144 vs −0.117; −0.116 vs −0.099).
- The range-fade designs (Q2) are slightly negatively correlated with the Live short book (−0.23 / −0.27 over 42
  sessions). A diversifier would need that, but with an avg R of −0.08 there is nothing to add.
- 5 of 6 configs meet the pre-registered "really bad" rule (pooled avg R ≤ −0.05 with day t ≤ −2). Their pooled
  2-year t runs from −2.8 to −8.6.

## Proposals

**None recommended.** Q3b meets the pre-registered letter of the "debatable / derived from NM-ETF-late-dip-di-long"
route: it is not really bad, and its HOLDOUT low-tercile avg R is > 0. The study advises against admitting it:
- HOLDOUT overall −0.126R, with a 5-quarter decline.
- Its quiet-tape edge would need an SPY-range gate, which is a **day-type switch (GUARDRAIL — owner must ask)**, and
  that range is not known in real time.
- It trades the same leveraged / inverse ETFs as its parent, so the same symbols at the same time would stack.

If the coordinator lists it anyway, label it "debatable / derived from NM-ETF-late-dip-di-long, study recommends
no". Nothing here needs the setup freeze: no setup, config or backlog file was changed.

**Follow-up lead (analysis only, not a setup):** the December quiet-tape red days come from the short book on quiet
sessions (ARENA −0.134R per lot). That lead belongs with the short-book studies (GW1 anatomy / REVIEW §1). It is not
a new quiet-tape long. A short-side remedy tied to day type is a GUARDRAIL item.

**Green-day impact: none shown.** No setup tested here adds green quiet days. Part 1's per-session figures say the
December quiet-day losses come from the short side, not from a missing long.
