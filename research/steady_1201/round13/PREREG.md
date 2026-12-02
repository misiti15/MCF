# STEADY_1201 ROUND 13 — portfolio of existing MCF setups + in-play momentum rows (pre-registration, 2026-12-02)

*Educational only — not financial advice.* Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (5-minute SIP bars 2022-10..2024-09 for T2, refetched with round-5 `t2fetch.py`).
No secrets written. The locked block 2024-11-01..2025-02-28 is never requested or read (2-year frames via
research/history2y/lib, which refuses it; T2 bars end 2024-09-14; `asm13.split_of` asserts on every row).

Owner direction (2026-12-02): combine many weak setups into a portfolio so that the DAILY total is steadier than any
single setup. Written after the FIT step (`fit13.py`, FIT outcomes only) and **before any CHECK or T2 outcome was
computed or printed** (`asm13.py` prints FIT outcomes and row counts only). Nothing below changes after this commit.

## Question
Does a portfolio of existing MCF setups (bench trades) plus the in-play momentum rows of rounds 9/10, with setup-level
weights, inclusion and day-level rules fixed on FIT only, reach the strict steady bar at the portfolio-DAY level on
both CHECK and T2?

## Data
- **Units.** (a) Every setup the round-5 bench covers, active and Graveyard: 167 (`out/inventory.csv` = round-5
  `bench.inventory()` on today's `docs/live/assignments.json`; 136 active + 31 Graveyard; not covered: 10 structural
  exit, 11 symbol allow-list, 9 + 1 classic, 1 heat, 1 daily-context). Trades regenerated with the unchanged round-5
  `bench.py` / `t2build.py` (`run13.py`): one trade = 1R, entry at the signal bar close, 5-minute walk, stop first,
  flat 15:55. Each setup is its own book (no cross-setup symbol de-duplication; weights are sizes).
  (b) In-play momentum rows R9A, R9D, R9E, R9F, R10A-R10F (committed `trades_{CHECK,T2}.csv.gz`; the fades R9B/R9C
  are not momentum rows and are excluded). Their FIT trades were never committed, so on FIT they enter only through
  the committed FIT summaries (n, R, t, trades/day; daily sd from the committed daily Sharpe or mean·√days / t), with
  zero assumed FIT correlation to everything else; FIT-halves stability cannot be checked for them; they add 0 to FIT
  portfolio statistics. Their FIT figures were themselves selected among 7,170 / 51,916 FIT cells (selection bias).
- **Splits.** FIT = 2024-10 + 2025-03..09. CHECK = 2025-10-01..**2026-11-04** (the bench's 2-year frames end 11-04;
  the in-play rows' 11-05..11-25 trades are dropped so that one day set is used). T2 = 2023-01-03..2024-09-13.
  Days = every bench session in the split (SPY sessions); a day with no trades counts as 0 (not green).
- **Cost views** (`asm13.costs`): **LIVE-L** (official; round-4 `livel`, stop exit → stop cell, else market cell);
  **P11-hi** (PROPOSAL, not approved, information only; round-12 mapping for rows without a separate spread:
  LR8 + spread + (16.09 bps + 3 bps on stop exits) / stop width; in-play rows: round-12 rescore formula);
  **LR8 + spread** (round-4 `lr8s`; in-play rows: committed `R_lr8`).

## Portfolio
Day P&L = Σ_units w_u × (unit's net R that day). R per trade = Σ day P&L / Σ w_u × trades. Weights are frozen in
`out/configs13.json` (normalised to mean 1; they do not change on CHECK / T2).
Unit FIT statistics on LIVE-L daily series (zero on no-trade days): n trades, daily mean, sd, t = mean / sd · √days,
mean in FIT half 1 / half 2 (first / last 85 sessions).

## Configurations (6; scored once on CHECK and T2)
Chosen on FIT only by robust criteria (FIT t, stability across FIT halves, FIT walk-forward), not by top R. The FIT grid
(`out/fit_grid.csv`) showed every uncapped portfolio losing in the FIT walk-forward (select + weight on FIT half 1,
score on half 2: daily Sharpe −1.1 to −4.4), and the per-setup-day cap the only rule positive out-of-half (mean
walk-forward Sharpe by cap: none −2.15, k=1 +0.89, 2 −1.21, 3 −1.52, 5 −1.54). So C2-C6 use **k = 1** (each setup takes only
its first trade of a day; causal), the cap with the best mean walk-forward Sharpe; C1 is the uncapped broad book (the
plain "many weak setups" idea) kept as the reference. Pool statistics, weights and the long/short scaling are computed
on the (capped) FIT LIVE-L day series. Covariance (ERC, MDIV): FIT daily correlation shrunk a fixed 50 % toward
identity (Ledoit-Wolf's own estimate was 1.0 on these sparse day series, i.e. it zeroed every correlation; a first grid
run with it made ERC = inverse-vol and the greedy step arbitrary, and is counted).

| ID | Rule | units (in-play) | long / short / mixed | FIT in-sample R · t · green d · Sharpe | FIT walk-forward H2 R · t · Sharpe |
|---|---|---|---|---|---|
| C1 | inverse-vol over every unit with ≥ 30 FIT trades and FIT mean > 0; no cap | 98 (10) | 46 / 42 / 10 | +0.094 · 2.48 · 51 % · 3.02 | −0.049 · −1.28 · −2.20 |
| C2 | C1 rule on capped series + cap k = 1 | 53 (10) | 24 / 19 / 10 | +0.084 · 3.68 · 62 % · 4.48 | +0.002 · 0.07 · 0.12 |
| C3 | greedy max-diversification from the C2 pool (start at the highest FIT t; add the unit that most raises the diversification ratio of the inverse-vol set; stop at 30 or gain < 1 %), inverse-vol, cap 1 | 30 (8) | 12 / 10 / 8 | +0.090 · 4.21 · 64 % · 5.12 | +0.024 · 0.69 · 1.20 |
| C4 | risk parity (equal risk contribution) over units with FIT mean > 0 in both FIT halves, cap 1 | 34 (10) | 15 / 9 / 10 | +0.126 · 4.78 · 65 % · 5.82 | +0.032 · 0.62 · 1.07 |
| C5 | inverse-vol over FIT t ≥ 0.5 and mean > 0 in both FIT halves, cap 1 | 23 (7) | 10 / 6 / 7 | +0.161 · 5.23 · 67 % · 6.36 | +0.108 · 1.26 · 2.17 |
| C6 | C5 + long/short balance (long-only and short-only sleeves scaled to equal FIT daily vol; in-play rows unchanged) | 23 (7) | 10 / 6 / 7 | +0.153 · 5.13 · 69 % · 6.25 | +0.137 · 1.51 · 2.60 |

Members and frozen weights: `out/configs13.json`. FIT in-sample figures are selection-biased by construction (FIT chose
the members); the walk-forward column is the honest FIT estimate and it is weak (t ≤ 1.5). In-play rows add 0 to every
FIT figure (no FIT day series). FIT: `out/fit_frozen.json`.

## Controls
Random portfolio (per config, split and cost view): 1,000 random unit sets of the config's size from every unit with
≥ 30 FIT trades, weighted by the same FIT recipe (method, long/short rule, cap), accepted only when the set's split
trades/day is within ±30 % of the config's (equal size and turnover); p95 of R per weighted trade. Seed 20261202.

## Pass bars (portfolio-day level; each on CHECK and on T2; LIVE-L decides)
**Strict:** R > 0 with day-clustered t ≥ 2.5; ≥ 60 % green days; ≥ 70 % green weeks; ≥ 75 % positive months; total R
> 0 on SPY up (open→close > +0.25 %), down (< −0.25 %) and flat days; best day < 20 % of total R; R per trade above the
random-portfolio p95. **SOLID** (information, never a pass): R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks,
annualised Sharpe ≥ 1.5. Also reported: deflated Sharpe (N = 3,133,615 prior + this round's count), avg R without the
best day and that day's share (one-big-day check), per-unit and per-family contribution (help vs hurt, total R and
drop-one Sharpe change), long / short / in-play totals, rule-change context.

## Configuration count
FIT grid: selection tmin {mean > 0 only, 0.5, 1.0, 1.5, 2.0} × halves {off, on} × method {IV, ERC, MDIV} × long/short
{off, on} × cap {none, 1, 2, 3, 5} = 300 cells (each scored in-sample and walk-forward on FIT), run twice (Ledoit-Wolf
covariance, then the fixed 50 % shrink) = 600; + 6 frozen configs counted again = **606**. Cumulative ≈ 3,133,615 →
**≈ 3,134,221** (deflated Sharpe uses N = 3,134,221).

## Hashed files (`PREREG.sha256`)
PREREG.md, run13.py, inv13.py, asm13.py, lib13.py, fit13.py, score13.py, out/inventory.csv, out/configs13.json,
out/fit_frozen.json, out/fit_grid.csv.
