Educational only — not financial advice

# KM-02 — Kestrel-M v2 "never-worked lots at entry": analyst C, structure (2026-12-30)

**Every number on this page is post-hoc and descriptive. It decides nothing and does not change analyst A's
verdict (FAIL, mechanical).** Nothing here is a skip rule, filter or gate.

- Source: **Live** lots (paper fills), R after LR8 costs. Never-worked = journal `mfe_r` < 0.15R (`nw_j`).
- Whole window: sessions 2026-10-06..2026-12-24; 46,538 labelled lots in 53 sessions (labels start 2026-10-12;
  1,284 lots have no `mfe_r` and are left out). The lots come from ten journals, Graveyard included as data.
- Out of sample (OOS): 36 sessions 2026-11-04..2026-12-24, 34,656 scored lots, walk-forward scores from analyst A.
- Rule-change context: ARENA from session 2026-12-02 (19 OOS sessions before, 17 from); LR8 basis on every row.
- No session after 2026-12-24 was loaded; the locked block was not read; no Alpaca request was made.
- Script `analyst_c.py` (this folder); output `/tmp/claude-0/-home-user-MCF/34cc748c-fa12-5b9f-b61c-db8f0f36d0f1/scratchpad/km02/analyst_c.json` (scratch).
- "Day t" = t of the per-session statistic. Best-day share is shown only where the group's total R is positive.

## Short answers

1. **Size:** never-worked lots are 23% of lots, 43% of gross losses, and more than the whole net loss
   (−8,617R against a net −6,542R). Every other lot together made +2,075R (+0.058R per lot, day t 3.7).
2. **Where the skill sits:** in the stop / cost geometry group (AUC falls 0.061 when it is scrambled, day t 9.2),
   and almost all of it in one corner: the widest fifth of stops in ATR units (AUC 0.69 there, 0.51-0.55 elsewhere).
3. **Mechanics, not foresight:** inside stop × spread cells the full model scores 0.560, the same as geometry
   alone (0.562). Flagged lots are not worse than their own setup-mates (−0.015R per lot, day t −0.53).
4. **Ceiling:** dropping every never-worked lot with perfect knowledge would leave +0.072R per lot OOS (uses the
   future). The model's top tenth captures none of it: the lots kept average −0.133R against −0.129R for all.

## 1. How big is the never-worked class? (post-hoc)

| Live, LR8 R | whole window (53 sessions) | OOS (36 sessions) |
|---|---|---|
| labelled lots | 46,538 | 34,656 |
| never-worked lots | 10,807 = 23.2% | 8,342 = 24.1% |
| share per session: mean, sd, range | 23.1%, sd 5.4, 12.7%..42.9% | 23.7%, sd 4.8, 14.6%..36.0% |
| share of gross losses (sum of losing lots' R) | 43.0% (−8,744R of −20,342R) | 43.7% (−6,448R of −14,759R) |
| the same per session: mean, sd, range | 43.3%, sd 6.4, 32.6%..62.1% | 43.8%, sd 6.0, 33.7%..56.3% |
| net R, all lots | −6,542R | −4,469R |
| net R, never-worked lots | −8,617R (132% of the net loss) | −6,356R (142%) |
| net R, all other lots | +2,075R | +1,887R |
| gap never-worked − other, per session | −0.897R, sd 0.288, day t −22.7 | −0.837R, sd 0.202, day t −24.9 |

| group, whole window | lots | sessions | avg R | w/o best day | best-day share | w/o top 2 days | day t |
|---|---|---|---|---|---|---|---|
| never-worked | 10,807 | 53 | −0.797 | −0.797 | n/a | −0.797 | −28.7 |
| all other lots | 35,731 | 53 | +0.058 | +0.052 | 15% | +0.047 | +3.72 |
| all labelled lots | 46,538 | 53 | −0.141 | −0.146 | n/a | −0.150 | −7.15 |

- Never-worked lots leave by stop 62%, flatten 22%, target 8%, time stop 7%. 10% of them still closed above zero.
- Other cut-offs on the same lots: `mfe_r` < 0 is 3.8% of lots and 8.7% of gross losses; < 0.25R is 34.5% and
  58.9%; < 0.5R is 60.0% and 82.8%.
- The class is not a few setups: the 10 setups with the most never-worked lots hold 26% of them and 20% of all
  lots. Among the 130 setups with 100+ lots the rate runs 15% (10th percentile) to 31% (90th), median 21%.

### By side (whole window)

| side | lots | never-worked rate | rate per session (mean, sd) | share of gross losses | avg R never-worked | avg R other | other w/o best day | other best-day share | other w/o top 2 | other day t |
|---|---|---|---|---|---|---|---|---|---|---|
| long | 24,890 | 23.5% | 23.6%, sd 7.2 | 43.9% | −0.773 | +0.052 | +0.037 | 31% | +0.027 | 1.09 |
| short | 21,648 | 22.9% | 22.2%, sd 9.5 | 42.1% | −0.826 | +0.065 | +0.037 | 46% | +0.025 | 1.65 |

No side difference: the rate gap against the session's own rate is +0.9 points for longs (day t 0.94).

### By minutes from the open (whole window)

| minutes | lots | never-worked rate | per session (mean, sd) | minus the session's rate (day t) | share of gross losses | avg R all | avg R never-worked | avg R other | other w/o best day | other best-day share | other w/o top 2 | other day t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20-30 | 3,221 | 19.8% | 20.4%, sd 9.5 | −2.5 pts (−1.61) | 33.1% | −0.191 | −0.836 | −0.031 | −0.075 | n/a | −0.095 | −0.63 |
| 31-60 | 8,558 | 23.2% | 23.5%, sd 6.9 | +0.7 (0.73) | 42.1% | −0.176 | −0.820 | +0.019 | +0.004 | 78% | −0.007 | −0.76 |
| 61-120 | 14,183 | 21.4% | 21.1%, sd 6.7 | −1.6 (−2.15) | 40.7% | −0.127 | −0.875 | +0.077 | +0.066 | 18% | +0.056 | 2.53 |
| 121-240 | 12,869 | 26.3% | 24.0%, sd 9.1 | +1.3 (1.45) | 46.8% | −0.182 | −0.795 | +0.036 | +0.025 | 33% | +0.018 | 2.61 |
| 241-360 | 7,707 | 22.9% | 23.1%, sd 7.3 | +0.8 (0.91) | 48.7% | −0.036 | −0.628 | +0.140 | +0.121 | 19% | +0.104 | 4.67 |

The rate is flat across the day (20%..26%). What changes is the cost of each never-worked lot: −0.63R late against
−0.80..−0.88R earlier.

### By family (15 largest by lots, whole window)

"Minus session" = the family's rate minus that session's overall rate, sessions with 20+ lots of the family.

| family | lots | never-worked rate | sessions 20+ | minus session (day t) | share of gross losses | avg R all (day t) | avg R never-worked | avg R other | other w/o best day | other best-day share | other w/o top 2 | other day t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GEN | 14,547 | 19.3% | 44 | −3.2 pts (−3.96) | 38.7% | −0.096 (−3.22) | −0.909 | +0.099 | +0.084 | 20% | +0.072 | 1.19 |
| CWT14 | 11,210 | 26.2% | 45 | +4.8 (2.47) | 49.1% | −0.146 (−2.82) | −0.684 | +0.045 | +0.031 | 33% | +0.024 | −0.18 |
| L3 | 2,896 | 29.1% | 25 | −5.5 (−2.24) | 47.6% | −0.365 (−2.66) | −0.925 | −0.135 | −0.177 | n/a | −0.211 | −0.61 |
| RW7 | 1,678 | 21.2% | 30 | −3.0 (−1.00) | 46.8% | −0.061 (−2.33) | −0.886 | +0.162 | +0.128 | 25% | +0.106 | 0.53 |
| ULT | 1,315 | **54.1%** | 19 | **+27.5 (12.87)** | 77.3% | −0.064 (−3.82) | **−0.207** | +0.103 | +0.090 | 19% | +0.079 | 3.85 |
| heat_fade_short | 1,310 | 18.5% | 27 | −4.6 (−1.99) | 34.4% | −0.224 (−2.95) | −0.992 | −0.049 | −0.087 | n/a | −0.123 | −1.23 |
| CWT12 | 1,226 | 22.6% | 21 | +0.5 (0.24) | 46.0% | −0.168 (−1.38) | −0.960 | +0.063 | +0.036 | 46% | +0.018 | 0.43 |
| NM | 916 | 19.9% | 11 | −4.3 (−0.80) | 47.3% | −0.041 (−0.85) | −0.848 | +0.160 | +0.121 | 35% | +0.097 | 2.17 |
| CWT13 | 761 | 18.9% | 11 | −3.9 (−1.54) | 36.8% | −0.221 (−2.37) | −0.951 | −0.050 | −0.075 | n/a | −0.094 | −0.57 |
| RW3 | 676 | 21.4% | 12 | +0.8 (0.15) | 45.4% | −0.047 (−0.55) | −0.813 | +0.163 | +0.124 | 27% | +0.095 | 1.44 |
| RW3S | 612 | 18.1% | 12 | −5.1 (−1.96) | 36.3% | −0.204 (−1.68) | −1.042 | −0.019 | −0.065 | n/a | −0.091 | 0.27 |
| RW5 | 576 | 24.5% | 10 | +8.9 (1.50) | 54.9% | −0.006 (−0.33) | −0.800 | +0.252 | +0.219 | 19% | +0.185 | 1.68 |
| heat_fade_long | 519 | 24.5% | 7 | +8.7 (1.59) | 44.2% | −0.322 (−1.61) | −1.066 | −0.081 | −0.118 | n/a | −0.163 | −0.21 |
| NS2 | 494 | 22.3% | 5 | +8.6 (1.02) | 43.4% | −0.156 (0.04) | −0.958 | +0.074 | −0.055 | 162% | −0.081 | 2.20 |
| MF3 | 492 | 17.1% | 9 | −6.8 (−1.28) | 36.4% | −0.135 (−0.89) | −1.020 | +0.048 | +0.023 | 54% | −0.001 | 1.51 |

- 13 of 15 families sit between 17% and 26%. ULT is the outlier: 54% never-worked, but each costs only −0.21R.
  Its stops are wide, so 0.15R is a long way in price and "never worked" there mostly means "drifted", not "stopped".
- L3's pooled rate (29%) is above average while its per-session gap is negative: its lots bunch in high-rate sessions.
- NS2, MF3, CWT12 and the short side have "other" records carried by one day (best-day share 46% or more).
- Before ARENA 23.5% of lots (35 sessions), from ARENA 22.5% (17 sessions): the rate did not move with the rule change.
  Avg R of the other lots went from +0.028 (w/o best day +0.018, best-day share 39%, w/o top 2 +0.010, day t 1.97)
  to +0.154 (w/o best day +0.147, share 12%, w/o top 2 +0.138, day t 3.98).

## 2. Where does the skill come from? (post-hoc, OOS)

### Per family (500+ OOS lots), per side, per half

Per-session AUC of the full model M1 `p_nw`; a session counts with 20+ lots and 5+ in each class.

| split | lots | sessions | never-worked rate | M1 AUC | day t | w/o best session | geometry-only AUC | M1 − geometry (day t) | M1 − setup's prior rate (day t) |
|---|---|---|---|---|---|---|---|---|---|
| GEN | 13,453 | 36 | 19.0% | 0.537 | 3.79 | 0.534 | 0.553 | −0.016 (−1.15) | +0.024 (1.35) |
| **CWT14** | 6,177 | 27 | 29.9% | **0.685** | 8.67 | 0.678 | 0.680 | +0.005 (0.55) | +0.120 (3.92) |
| L3 | 2,507 | 13 | 31.6% | 0.595 | 2.62 | 0.581 | 0.551 | +0.045 (1.18) | +0.113 (4.11) |
| RW7 | 1,372 | 12 | 22.2% | 0.522 | 0.55 | 0.497 | 0.576 | −0.053 (−1.35) | +0.084 (1.26) |
| ULT | 1,315 | 19 | 54.1% | 0.605 | 3.95 | 0.592 | 0.625 | −0.020 (−0.81) | +0.115 (2.55) |
| NM | 773 | 5 | 20.1% | 0.569 | 1.17 | 0.518 | 0.605 | −0.036 (−0.55) | +0.094 (1.59) |
| heat_fade_short | 616 | 7 | 19.5% | 0.560 | 1.41 | 0.533 | 0.620 | −0.060 (−2.64) | +0.033 (0.36) |
| RW3 | 591 | 8 | 23.0% | 0.591 | 1.44 | 0.538 | 0.547 | +0.045 (0.53) | +0.088 (1.78) |
| RW3S | 588 | 7 | 18.2% | 0.580 | 2.39 | 0.567 | 0.603 | −0.024 (−0.63) | +0.232 (6.79) |
| CWT12 | 507 | 8 | 21.1% | 0.529 | 0.52 | 0.502 | 0.547 | −0.018 (−0.37) | +0.088 (1.53) |
| longs | 17,998 | 36 | 24.2% | 0.629 | 11.11 | 0.625 | 0.610 | +0.019 (1.94) | +0.055 (3.90) |
| shorts | 16,658 | 36 | 24.0% | 0.588 | 6.46 | 0.583 | 0.608 | −0.020 (−1.90) | +0.057 (3.69) |
| before ARENA | 23,737 | 19 | 24.8% | 0.596 | 5.38 | 0.590 | 0.608 | −0.012 (−1.23) | +0.035 (2.11) |
| from ARENA | 10,919 | 17 | 22.5% | 0.601 | 7.39 | 0.595 | 0.592 | +0.008 (0.66) | +0.054 (2.64) |

- No family has the full model clearly ahead of geometry alone. The one |t| above 2 goes the other way
  (heat_fade_short −0.060, t −2.64, 7 sessions).
- CWT14 is the strong family (0.685), and geometry alone does it (0.680). GEN, 39% of OOS lots, is near 0.54.
- The skill is the same size in both halves (0.596, 0.601): ARENA did not create or remove it.
- Inside a family the setup's prior rate is weak or reversed (RW3S 0.35), so "M1 − prior rate" is large there.
- Between or within setups: scoring every lot by its setup's mean score that session gives 0.566 (day t 5.0);
  using only pairs of lots from the same setup and session gives 0.590 (day t 8.4) for M1 and 0.583 (day t 9.7)
  for geometry alone; M1 − geometry +0.007 (t 0.70). The ranking works inside setups as well as across them,
  and geometry does it there too.

### Feature groups: AUC lost when one group is scrambled inside each OOS session

The registered M1 was refit on its 8 folds (scores identical to analyst A's, largest difference 0.0); each
group's values were shuffled jointly across lots of the same session, 5 repeats. Base AUC 0.598, 36 sessions.

| group | features | AUC lost | day t | sessions with a loss | AUC left |
|---|---|---|---|---|---|
| **geometry / cost** (stop %, stop in ATR, spread, stop cost, target R, price, side) | 7 | **0.061** | 9.25 | 97% | 0.537 |
| setup form (setup and family prior R, prior never-worked rate, family) | 9 | 0.013 | 2.17 | 69% | 0.585 |
| clock (minutes from the open) | 1 | 0.010 | 2.63 | 69% | 0.588 |
| stock state (gap, ATR %, volume, VWAP, range position, …) | 11 | 0.008 | 1.84 | 58% | 0.590 |
| crowding (lots before, by day / setup / symbol) | 3 | 0.002 | 1.23 | 61% | 0.596 |
| market state (SPY against the open and 09:50) | 2 | −0.005 | −0.93 | 44% | 0.603 |

Geometry carries about 0.06 of the 0.098 above 0.5. The other five groups together are worth about 0.03, and
analyst A's M4 (no geometry at all) reaches only 0.558. Stock state and market state — the groups that would
show foresight about the stock — add nothing that can be told from noise.

## 3. Mechanics or foresight? (post-hoc, OOS)

### Inside stop-distance × spread strata

Fifths of `stop_atr` (edges 0.234, 0.257, 0.275, 0.304) × fifths of `spread_bps` (edges 3.8, 7.5, 11.9, 18.0).
"Stratified AUC" counts only pairs of lots in the same cell and the same session (36 sessions).

| score | stratified AUC, 25 cells | day t | unstratified |
|---|---|---|---|
| M1 `p_nw` full model | 0.560 | 5.26 | 0.598 |
| M2 `p_geo` geometry + cost | 0.562 | 6.31 | 0.600 |
| M4 `p_nogeo` no geometry | 0.535 | 2.54 | 0.558 |
| B1 setup's prior rate | 0.531 | 2.63 | 0.554 |

- M1 − M2 inside cells: −0.002 (t −0.16). M1 − M4: +0.025 (t 3.98).
- About 40% of the edge over 0.5 goes when lots are compared only inside a cell (0.098 → 0.060), and what stays
  is matched by geometry alone (the other geometry fields still vary inside a cell).

| `stop_atr` fifth | lots | never-worked rate | avg R | M1 AUC | day t | geometry AUC | M1 − geometry day t |
|---|---|---|---|---|---|---|---|
| 1 (tightest) | 6,932 | 15.5% | −0.191 | 0.550 | 3.76 | 0.557 | −0.47 |
| 2 | 6,931 | 21.0% | −0.133 | 0.509 | 0.59 | 0.534 | −1.49 |
| 3 | 6,931 | 22.9% | −0.117 | 0.522 | 1.43 | 0.525 | −0.26 |
| 4 | 6,931 | 23.2% | −0.116 | 0.522 | 1.37 | 0.525 | −0.25 |
| **5 (widest, > 0.304 ATR)** | 6,931 | **37.7%** | −0.089 | **0.690** | 12.99 | 0.659 | +3.35 |

- **The skill lives in the widest fifth of stops.** In fifths 2-4 the full model is at chance (0.51-0.52).
- The five cells of the widest fifth score 0.68-0.71 (day t 6.0-9.0) at every spread level. Of the other 20 cells,
  11 are above 0.5 and one reaches t ≥ 2 (0.603, t 2.82, 13 sessions).
- By spread fifth the AUC is 0.56-0.62 everywhere, so spread is not what drives it.
- The widest fifth is the one place the full model beats geometry alone (+0.031, t 3.35). It is one of 10 one-way
  strata looked at, and it is where a wide stop makes 0.15R far away in price.
- **Correction to a note in analyst A's summary:** the flagged lots have WIDE stops, not tight ones. Median
  stop 2.30% of price / 0.40 ATR for flagged lots against 1.27% / 0.26 ATR for the rest; median spread 13.4 bps
  against 9.2.
- Wide stops also give the lowest-loss fifth (−0.089R against −0.191R for the tightest), which is why a
  higher never-worked probability goes with slightly better R.

### The bar-rebuilt label (5-minute bars that start at or after the fill)

34,811 OOS lots, never-worked rate 27.0% on this label.

| score | AUC against `nw_bar` | day t | w/o best session |
|---|---|---|---|
| M1 `p_nw` (fit on the journal label) | 0.575 | 6.53 | 0.572 |
| M2 `p_geo` | 0.576 | 8.58 | 0.573 |
| M5 `p_nw_bar` (fit on this label) | 0.569 | 6.17 | 0.566 |
| M4 `p_nogeo` | 0.546 | 3.22 | 0.542 |
| B1 setup's prior rate | 0.548 | 4.14 | 0.544 |

- M1 − M2 on this label: −0.001 (t −0.08). Stratified over the 25 cells M1 scores 0.552 (day t 4.36).
- The two labels agree on 95.8% of lots (8,112 both, 25,090 neither, 230 journal only, 1,224 bars only).
- About a quarter of the edge goes when the entry minute's prints are left out (0.598 → 0.575). What remains is
  still geometry.

### Flagged lots against their own setup-mates in the same session

Flagged = top tenth of `p_nw` inside each session (3,484 lots). Mates = unflagged lots of the same setup in the
same session; 2,923 flagged lots (84%) have at least one.

| group (Live, LR8 R) | lots | sessions | avg | w/o best day | best-day share | w/o top 2 days | w/o worst day | day t |
|---|---|---|---|---|---|---|---|---|
| flagged, raw R | 3,484 | 36 | −0.093 | −0.099 | n/a | −0.104 | −0.086 | −5.40 |
| flagged that have mates, raw R | 2,923 | 36 | −0.089 | −0.093 | n/a | −0.101 | −0.078 | −3.53 |
| **flagged − mates' mean R** | 2,923 | 36 | **−0.015** | −0.023 | n/a | −0.031 | −0.006 | **−0.53** |
| flagged − setup's own session mean (all its lots) | 3,484 | 36 | −0.004 | −0.012 | n/a | −0.015 | +0.000 | −1.00 |
| flagged − mates, before ARENA | 2,142 | 19 | −0.015 | −0.026 | n/a | −0.037 | −0.003 | −0.82 |
| flagged − mates, from ARENA | 781 | 17 | −0.016 | −0.043 | n/a | −0.057 | +0.012 | −0.13 |

- Mates' mean R (weighted by flagged lot): −0.074. Per-session gap flagged − mates: −0.013R, sd 0.147, range
  −0.32..+0.35.
- The flag does find never-worked lots inside a setup: 47.1% of flagged lots against 33.3% of their mates.
  **It does not find worse R: the gap is −0.015R with day t −0.53.**
- Why (uses the future): a flagged never-worked lot loses −0.327R; an unflagged one loses −0.870R. A flagged lot
  that worked makes +0.119R (75% winners) against +0.068R for the rest. The flag picks the cheap kind of
  never-worked lot, the wide-stop drifter.

## 4. The ceiling (uses the future; an upper bound, not a forecast)

**If every never-worked lot were known at entry and dropped** — knowledge nobody has at entry:

| group (Live, LR8 R) | lots | sessions | total R | avg R | w/o best day | best-day share | w/o top 2 days | w/o worst day | day t |
|---|---|---|---|---|---|---|---|---|---|
| whole window, all lots | 46,538 | 53 | −6,542 | −0.141 | −0.146 | n/a | −0.150 | −0.122 | −7.15 |
| **whole window, kept with perfect knowledge** | 35,731 | 53 | +2,075 | **+0.058** | +0.052 | 15% | +0.047 | +0.073 | +3.72 |
| OOS, all lots | 34,656 | 36 | −4,469 | −0.129 | −0.136 | n/a | −0.141 | −0.102 | −4.76 |
| **OOS, kept with perfect knowledge** | 26,314 | 36 | +1,887 | **+0.072** | +0.064 | 16% | +0.057 | +0.093 | +3.66 |
| OOS, kept after dropping the model's top tenth | 31,172 | 36 | −4,144 | −0.133 | −0.138 | n/a | −0.146 | −0.103 | −4.43 |
| OOS, kept after dropping a tenth with perfect knowledge | 31,172 | 36 | −1,770 | −0.057 | −0.065 | n/a | −0.073 | −0.028 | −1.41 |

- The ceiling is +0.20R per lot (from −0.129 to +0.072 OOS; from −0.141 to +0.058 on the whole window), with green
  days at 78% OOS. It drops 24% of lots and it is an upper bound: perfect knowledge of the future, and it ignores
  that removing lots changes slots, latches and halts.
- Even the ceiling is modest per lot: +0.06..+0.07R, before ARENA only +0.028R (section 1).

**What the model's top tenth captures (OOS):**

| measure | perfect knowledge | model's top tenth | captured |
|---|---|---|---|
| never-worked lots removed | 8,342 | 1,659 of 3,484 dropped (48% precision) | 19.9% of the class |
| avg R of the lots kept, against all lots | +0.201 | **−0.004** (per session −0.002, day t −0.66) | **−2% (none)** |
| total R removed | −6,356R | −325R | 5.1% |
| the same, against a perfect drop of the same size (a tenth) | −2,699R | −325R | 12.1% |

- Dropping a random tenth would remove about −449R on average. The model's tenth removes −325R, so it is worse
  than random on R.
- The −325R is −542R from the never-worked lots it caught and +217R given up on the 1,825 flagged lots that worked.
- Same reading for the other scores (avg R of lots kept, against all): geometry only −0.004, geometry + setup rate
  −0.001, setup's prior rate −0.008. None captures any of the ceiling.

## 5. Post-hoc cell count

- **Post-hoc cells: 114** (section 1: 30, section 2: 24, section 3: 53, section 4: 7), all descriptive, none
  registered, none a pass bar. With this many cells a few |t| above 2 are expected by chance.
- New model configurations: 0. The only fits are refits of the registered M1 on its 8 folds (identical scores),
  used for 6 groups × 5 permutations.
- Nothing was re-windowed and no threshold was moved to reach a result.

## 6. Limits

- Paper fills; 36 OOS sessions, one market stretch; lots overlap inside a session.
- The stop × spread fifths are cut on the pooled OOS lots; cell-level numbers rest on 12-31 sessions each.
- The journal `mfe_r` counts the whole entry minute, so the journal label is slightly easier to "predict" than
  the bar label.
- The ceiling uses the future. It says how large the class is, not what could be captured.
- Report only. Prior result for any gate idea: guardrail STOP2 (rule 26), 0 of 31 live per-setup conditions
  passed, −58.2R (`research/crunch/w4_conditions/RESULTS.md`).
