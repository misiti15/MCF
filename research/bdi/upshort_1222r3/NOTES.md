Educational only — not financial advice

# upshort_1222r3 — up-day shorts, round 3: the hedge pair (BDI, Tue 2026-12-22)

Research only: no config, setup, exit, ledger or account change; no PR, no owner message. **Owner override 2026-12-22,
research only, no promotion implied** ("Try the hedge pair", chat ~10:35 ET; lifts the rule 26 "hedge promotions" item
for this study only). Pre-registration: PREREG.md, committed and pushed (b80ce65181) before any pair was scored.

**Short version: nothing passed. 0 of 26 configs; all 26 are REALLY BAD.** The hedge does what a hedge should on up days
(it gives back +0.03..+0.08R there), but the pairs are open only 20–35 minutes, so the hedge earns little, and it costs
0.034R (SPY) to 0.06R (sector ETF) per pair. That is 0.7–2.0 times the whole news-drop edge over a random short. Even
before ANY costs on either leg the pairs make only −0.000..+0.028R. No DECISION; one parked backlog line.

## Engine (round 2's short leg, unchanged; **2-year screen**)
- Short legs (P1), all t05s1 (0.5R target, 1R stop, else 15:55), `prod_r` + 1.2 bp borrow — reproduced round 2 exactly:
  **H3-7** (round-1 H3, prior ≤ −7%) n 1,167 / −0.038R; **A1-ORB-7** (round-2 A1 finalist) n 962 / −0.029R;
  **A3-5** (round-2 A3 finalist) n 1,231 / −0.029R, excess over random +0.052.
- Hedge leg (P2 / P3): long the mapped sector ETF (round-2 `sector_map.csv`) or SPY, bought at the close of the SAME
  5-minute bar. Ratio 1.0 x dollar (D) or beta x dollar (B; daily-return beta over the map's fit window
  2023-10-02..2024-09-30, clipped 0.3–2.5; median beta 1.05–1.06 to the sector ETF, 1.25–1.30 to SPY). Exit together
  with the short (X) or hedge held to 15:55 (H). SECF = sector ETF with SPY for unmapped names.
- Pair R = short-leg R + hedge P/L ÷ the short's risk $ (1R = the short leg's risk). Hedge costs on the LR8 basis
  (entry 1c + 1 bp x time-of-day multiplier + 1 bp cushion; market exit 1c + 1 bp + max(1c, 1 bp); 2026 sale fees).
  That over-charges liquid ETFs a little (their spread is ~1c); see "what if costs were lower" below.
- Short exit time re-derived from the bars (frames to 15:00 + Alpaca 15:00–15:55, GET only): agrees with the frame's
  own target / stop / timed label on **99.94%** of 3,360 trades (engine_check.txt).
- FIT = 2024-10 + 2025-03..09; CHECK = 2025-10..2026-12. **Locked block 2024-11-01..2025-02-28 never read** (asserted on
  every table). Day type = SPY 09:50 → close (UP > +0.3%, DOWN < −0.3%), reporting only. No caps / latch / slot book.

## Results — every config (pair R after costs on both legs)
Best-day share is n/a everywhere (every total is negative). Max DD = peak-to-trough of cumulative daily pair R.
SPY corr = correlation of daily pair R with SPY 09:50 → close. Finalist = best FIT avg per idea (P2 sector / P3 SPY x
short leg).

| config | n | avg | w/o best day | w/o top 2 | day t | FIT / CHECK | max DD (R) | SPY corr | up n / avg / w/o best / t | flat avg (t) | down avg (t) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H3-7 SEC-D-X **(finalist)** | 1048 | -0.070 | -0.085 | -0.090 | -2.72 | -0.095 / -0.056 | 76.3 | +0.19 | 273 / -0.025 / -0.079 / -0.42 | -0.089 (-2.46) | -0.083 (-2.23) | REALLY BAD |
| H3-7 SEC-D-H | 1044 | -0.136 | -0.176 | -0.190 | -1.41 | -0.233 / -0.080 | 144.6 | +0.40 | 271 / +0.343 / +0.262 / 3.58 | -0.067 (-1.07) | -0.561 (-3.17) | REALLY BAD |
| H3-7 SEC-B-X | 1048 | -0.080 | -0.094 | -0.099 | -3.13 | -0.107 / -0.064 | 86.8 | +0.20 | 273 / -0.023 / -0.071 / -0.42 | -0.098 (-2.64) | -0.103 (-2.78) | REALLY BAD |
| H3-7 SEC-B-H | 1044 | -0.165 | -0.203 | -0.217 | -1.56 | -0.296 / -0.088 | 174.4 | +0.38 | 271 / +0.336 / +0.268 / 3.91 | -0.068 (-1.11) | -0.635 (-3.10) | REALLY BAD |
| H3-7 SPY-D-X **(finalist)** | 1167 | -0.053 | -0.069 | -0.075 | -1.78 | -0.095 / -0.030 | 66.5 | +0.16 | 299 / -0.014 / -0.076 / -0.22 | -0.082 (-2.27) | -0.048 (-0.88) | REALLY BAD |
| H3-7 SPY-D-H | 1167 | -0.163 | -0.207 | -0.216 | -1.39 | -0.305 / -0.084 | 194.4 | +0.33 | 299 / +0.306 / +0.197 / 2.97 | -0.088 (-2.00) | -0.599 (-2.32) | REALLY BAD |
| H3-7 SPY-B-X | 1167 | -0.078 | -0.087 | -0.093 | -2.91 | -0.126 / -0.051 | 93.5 | +0.17 | 299 / -0.024 / -0.054 / -0.51 | -0.085 (-2.36) | -0.110 (-2.20) | REALLY BAD |
| H3-7 SPY-B-H | 1167 | -0.224 | -0.263 | -0.278 | -1.63 | -0.381 / -0.137 | 268.0 | +0.33 | 299 / +0.342 / +0.276 / 4.66 | -0.066 (-1.27) | -0.831 (-2.86) | REALLY BAD |
| H3-7 SECF-D-X | 1163 | -0.065 | -0.078 | -0.082 | -2.59 | -0.105 / -0.042 | 78.4 | +0.17 | 297 / -0.024 / -0.075 / -0.43 | -0.092 (-2.53) | -0.064 (-1.74) | REALLY BAD |
| A1-ORB-7 SEC-D-X | 865 | -0.100 | -0.105 | -0.110 | -4.16 | -0.083 / -0.110 | 90.1 | -0.02 | 182 / -0.149 / -0.163 / -3.14 | -0.120 (-2.73) | -0.054 (-1.68) | REALLY BAD |
| A1-ORB-7 SEC-D-H | 861 | -0.109 | -0.122 | -0.135 | -1.81 | -0.130 / -0.097 | 99.3 | +0.44 | 180 / +0.319 / +0.268 / 3.68 | -0.012 (-0.19) | -0.432 (-5.90) | REALLY BAD |
| A1-ORB-7 SEC-B-X | 865 | -0.102 | -0.106 | -0.111 | -4.42 | -0.083 / -0.114 | 92.4 | +0.02 | 182 / -0.140 / -0.153 / -2.99 | -0.119 (-2.75) | -0.066 (-2.20) | REALLY BAD |
| A1-ORB-7 SEC-B-H | 861 | -0.126 | -0.139 | -0.152 | -1.79 | -0.140 / -0.118 | 113.3 | +0.47 | 180 / +0.377 / +0.321 / 3.74 | -0.025 (-0.40) | -0.492 (-5.32) | REALLY BAD |
| A1-ORB-7 SPY-D-X **(finalist)** | 962 | -0.083 | -0.087 | -0.092 | -2.71 | -0.039 / -0.106 | 88.8 | -0.06 | 199 / -0.142 / -0.157 / -2.78 | -0.106 (-2.32) | -0.026 (-0.51) | REALLY BAD |
| A1-ORB-7 SPY-D-H | 962 | -0.224 | -0.232 | -0.240 | -2.00 | -0.353 / -0.153 | 219.8 | +0.31 | 199 / +0.255 / +0.229 / 3.59 | -0.079 (-1.69) | -0.630 (-3.06) | REALLY BAD |
| A1-ORB-7 SPY-B-X | 962 | -0.094 | -0.098 | -0.102 | -3.27 | -0.054 / -0.116 | 95.8 | +0.02 | 199 / -0.117 / -0.131 / -2.29 | -0.112 (-2.41) | -0.063 (-1.35) | REALLY BAD |
| A1-ORB-7 SPY-B-H | 962 | -0.283 | -0.300 | -0.311 | -1.92 | -0.435 / -0.201 | 278.6 | +0.32 | 199 / +0.352 / +0.303 / 4.29 | -0.046 (-0.84) | -0.871 (-3.38) | REALLY BAD |
| A1-ORB-7 SECF-D-X **(finalist)** | 960 | -0.092 | -0.097 | -0.101 | -3.91 | -0.080 / -0.099 | 92.6 | -0.01 | 198 / -0.131 / -0.144 / -2.80 | -0.115 (-2.75) | -0.048 (-1.47) | REALLY BAD |
| A3-5 SEC-D-X | 1227 | -0.089 | -0.093 | -0.097 | -4.33 | -0.110 / -0.079 | 111.8 | +0.05 | 299 / -0.123 / -0.141 / -2.93 | -0.081 (-2.52) | -0.075 (-2.11) | REALLY BAD |
| A3-5 SEC-D-H | 1222 | -0.141 | -0.152 | -0.158 | -2.56 | -0.214 / -0.102 | 173.8 | +0.40 | 297 / +0.178 / +0.157 / 3.32 | -0.058 (-1.03) | -0.502 (-4.39) | REALLY BAD |
| A3-5 SEC-B-X **(finalist)** | 1227 | -0.094 | -0.098 | -0.101 | -4.49 | -0.110 / -0.086 | 118.3 | +0.08 | 299 / -0.115 / -0.131 / -2.78 | -0.082 (-2.52) | -0.095 (-2.57) | REALLY BAD |
| A3-5 SEC-B-H | 1222 | -0.160 | -0.173 | -0.179 | -2.62 | -0.246 / -0.116 | 198.0 | +0.37 | 297 / +0.178 / +0.167 / 3.53 | -0.055 (-0.98) | -0.569 (-4.30) | REALLY BAD |
| A3-5 SPY-D-X **(finalist)** | 1231 | -0.067 | -0.072 | -0.075 | -3.15 | -0.075 / -0.062 | 84.3 | +0.04 | 301 / -0.102 / -0.125 / -2.26 | -0.053 (-1.79) | -0.058 (-1.46) | REALLY BAD |
| A3-5 SPY-D-H | 1231 | -0.144 | -0.155 | -0.163 | -2.26 | -0.227 / -0.101 | 182.5 | +0.36 | 301 / +0.189 / +0.169 / 4.08 | -0.054 (-1.24) | -0.533 (-3.49) | REALLY BAD |
| A3-5 SPY-B-X | 1231 | -0.080 | -0.085 | -0.088 | -3.74 | -0.086 / -0.077 | 101.4 | +0.10 | 301 / -0.084 / -0.106 / -1.94 | -0.057 (-1.89) | -0.109 (-2.72) | REALLY BAD |
| A3-5 SPY-B-H | 1231 | -0.176 | -0.191 | -0.199 | -2.22 | -0.254 / -0.136 | 222.6 | +0.38 | 301 / +0.257 / +0.238 / 5.25 | -0.038 (-0.78) | -0.711 (-3.90) | REALLY BAD |
| H3-7 UNHEDGED (ref) | 1167 | -0.038 | -0.055 | -0.061 | -1.11 | -0.119 / +0.006 | 67.7 | +0.02 | 299 / -0.093 / -0.120 / -1.64 | -0.063 (-1.56) | +0.031 (0.39) | reference |
| A1-ORB-7 UNHEDGED (ref) | 962 | -0.029 | -0.060 | -0.068 | -0.66 | +0.043 / -0.068 | 65.8 | -0.23 | 199 / -0.193 / -0.210 / -3.50 | -0.084 (-1.65) | +0.117 (1.55) | reference |
| A3-5 UNHEDGED (ref) | 1231 | -0.029 | -0.034 | -0.040 | -1.17 | -0.037 / -0.025 | 45.2 | -0.09 | 301 / -0.151 / -0.178 / -2.92 | -0.020 (-0.58) | +0.053 (1.10) | reference |

Where the R goes (per pair, averages; "cost ÷ short excess" = hedge cost ÷ the short leg's excess over a random short):

| config | short leg avg | hedge gross | hedge cost | cost ÷ short excess | median ratio | short notional % eq | pair gross % eq |
|---|---|---|---|---|---|---|---|
| H3-7 SEC-D-X | -0.046 | +0.028 | 0.053 | 1.15x | 1.00 | 8.9% | 17.9% |
| H3-7 SEC-D-H | -0.046 | -0.037 | 0.053 | 1.16x | 1.00 | 8.9% | 17.9% |
| H3-7 SEC-B-X | -0.046 | +0.021 | 0.056 | 1.22x | 1.06 | 8.9% | 19.0% |
| H3-7 SEC-B-H | -0.046 | -0.062 | 0.056 | 1.24x | 1.06 | 8.9% | 19.0% |
| H3-7 SPY-D-X | -0.038 | +0.020 | 0.034 | 0.69x | 1.00 | 8.7% | 17.5% |
| H3-7 SPY-D-H | -0.038 | -0.090 | 0.034 | 0.69x | 1.00 | 8.7% | 17.5% |
| H3-7 SPY-B-X | -0.038 | +0.003 | 0.042 | 0.85x | 1.26 | 8.7% | 20.1% |
| H3-7 SPY-B-H | -0.038 | -0.144 | 0.042 | 0.85x | 1.26 | 8.7% | 20.1% |
| H3-7 SECF-D-X | -0.038 | +0.023 | 0.050 | 1.00x | 1.00 | 8.7% | 17.5% |
| A1-ORB-7 SEC-D-X | -0.035 | -0.013 | 0.052 | 1.83x | 1.00 | 8.7% | 17.5% |
| A1-ORB-7 SEC-D-H | -0.036 | -0.021 | 0.052 | 1.90x | 1.00 | 8.7% | 17.5% |
| A1-ORB-7 SEC-B-X | -0.035 | -0.011 | 0.056 | 1.98x | 1.06 | 8.7% | 18.5% |
| A1-ORB-7 SEC-B-H | -0.036 | -0.034 | 0.056 | 2.05x | 1.06 | 8.7% | 18.5% |
| A1-ORB-7 SPY-D-X | -0.029 | -0.019 | 0.035 | 1.01x | 1.00 | 8.5% | 16.9% |
| A1-ORB-7 SPY-D-H | -0.029 | -0.160 | 0.035 | 1.01x | 1.00 | 8.5% | 16.9% |
| A1-ORB-7 SPY-B-X | -0.029 | -0.021 | 0.044 | 1.28x | 1.30 | 8.5% | 19.9% |
| A1-ORB-7 SPY-B-H | -0.029 | -0.211 | 0.044 | 1.28x | 1.30 | 8.5% | 19.9% |
| A1-ORB-7 SECF-D-X | -0.029 | -0.013 | 0.050 | 1.48x | 1.00 | 8.5% | 17.0% |
| A3-5 SEC-D-X | -0.029 | -0.003 | 0.057 | 1.10x | 1.00 | 9.9% | 19.7% |
| A3-5 SEC-D-H | -0.028 | -0.055 | 0.057 | 1.09x | 1.00 | 9.9% | 19.8% |
| A3-5 SEC-B-X | -0.029 | -0.005 | 0.060 | 1.15x | 1.05 | 9.9% | 20.3% |
| A3-5 SEC-B-H | -0.028 | -0.072 | 0.060 | 1.14x | 1.05 | 9.9% | 20.2% |
| A3-5 SPY-D-X | -0.029 | +0.001 | 0.038 | 0.74x | 1.00 | 9.9% | 19.7% |
| A3-5 SPY-D-H | -0.029 | -0.076 | 0.038 | 0.74x | 1.00 | 9.9% | 19.7% |
| A3-5 SPY-B-X | -0.029 | -0.005 | 0.046 | 0.88x | 1.25 | 9.9% | 21.9% |
| A3-5 SPY-B-H | -0.029 | -0.101 | 0.046 | 0.88x | 1.25 | 9.9% | 21.9% |

### Finalists, side by side (exit-together versions; the hold versions are all worse overall)

| idea → finalist | n | pair avg | w/o best day | day t | FIT / CHECK | SPY-up / flat / down | SPY corr | hedge cost | verdict |
|---|---|---|---|---|---|---|---|---|---|
| P2 sector, H3-7 → SEC-D-X | 1,048 | −0.070 | −0.085 | −2.72 | −0.095 / −0.056 | −0.025 / −0.090 / −0.083 | +0.19 | 0.053 | REALLY BAD |
| P3 SPY, H3-7 → SPY-D-X | 1,167 | **−0.053** | −0.069 | −1.78 | −0.095 / −0.030 | **−0.014** / −0.082 / −0.048 | +0.16 | 0.034 | REALLY BAD |
| P2 sector, A1-ORB-7 → SECF-D-X | 960 | −0.092 | −0.097 | −3.91 | −0.080 / −0.099 | −0.131 / −0.115 / −0.048 | −0.02 | 0.050 | REALLY BAD |
| P3 SPY, A1-ORB-7 → SPY-D-X | 962 | −0.083 | −0.087 | −2.71 | −0.039 / −0.106 | −0.142 / −0.106 / −0.026 | −0.06 | 0.035 | REALLY BAD |
| P2 sector, A3-5 → SEC-B-X | 1,227 | −0.094 | −0.098 | −4.49 | −0.110 / −0.086 | −0.115 / −0.082 / −0.095 | +0.08 | 0.060 | REALLY BAD |
| P3 SPY, A3-5 → SPY-D-X | 1,231 | −0.067 | −0.072 | −3.15 | −0.075 / −0.062 | −0.102 / −0.054 / −0.058 | +0.04 | 0.039 | REALLY BAD |
| (ref) H3-7 unhedged | 1,167 | −0.038 | −0.055 | −1.11 | −0.119 / +0.006 | −0.093 / −0.063 / +0.031 | +0.02 | — | — |
| (ref) A3-5 unhedged | 1,231 | −0.029 | −0.034 | −1.17 | −0.037 / −0.025 | −0.151 / −0.020 / +0.053 | −0.09 | — | — |

Pass-bar items met (PREREG): no config has avg pair R > 0 overall or on CHECK (item 1), none is positive on SPY-up
days with exit-together (item 2; the hold versions are positive on up days but fail items 1, 3, 4 and 5). **0 PROMISING,
0 NEAR-MISS, 26 REALLY BAD.** Remedy effects on live setups: not applicable (no live setup was changed or tested).

## What it means, in plain words
- **The hedge works, but it is small and expensive.** On SPY-up days the ETF long gives back about +0.03..+0.08R per
  pair (H3-7: short −0.10, hedge +0.08, pair −0.025). On down days it costs about the same back (−0.08..−0.17R). Over
  all days the hedge's raw P/L is only −0.02..+0.03R per pair.
- **Why so small:** the median pair is open just 20–35 minutes (the 0.5R target is hit fast or the stop is), so the
  market barely moves while it is on. The up-day hole a short starts in is mostly the STOCK bouncing (gapped-down
  names get bought back), not SPY's drift — and a sector ETF can't hedge that.
- **Why the costs kill it:** an ETF leg the size of the short is large next to the short's risk (the short's notional
  is ~70–80x its 1R risk in dollars, because 1R is only a quarter of a day's range). A round trip of ~5–7 bp on that
  notional is 0.034R (SPY) to 0.06R (sector ETFs, lower prices so the 1c parts weigh more). The short leg's whole edge
  over random is +0.034..+0.052R, so the hedge eats 70–200% of it. On top of that the short leg already pays ~0.045–
  0.049R of its own costs.
- **What if costs were lower?** Before ANY costs on either leg, the exit-together finalists and D versions make only −0.000..+0.028R
  (H3-7 SEC +0.028, H3-7 SPY +0.026, A3-5 SPY +0.021, A3-5 SEC +0.017, A1 ≈ 0). With a free hedge (short-leg costs kept)
  the exit-together pairs would still sit at −0.02..−0.05R. There is no cost assumption
  under which these clear the bar.
- **Holding the hedge to 15:55 is not a hedge.** After the short exits (usually within 35 minutes) the ETF long is
  naked, so those configs become a bet on the afternoon: up days +0.18..+0.38R (t 3–5), down days −0.43..−0.87R,
  SPY corr 0.31–0.47, overall −0.11..−0.28R. That is a market-direction bet, which the goal rules out.
- **SPY correlation was already near 0 without a hedge** (unhedged daily corr −0.23..+0.02) because the trades are
  short-lived; the exit-together hedge moves it to −0.06..+0.20. Neutralising a quick-exit short is not where the
  money was.
- **Beta weighting changed little** (median beta ~1.05 to the sector ETF) and was slightly worse each time (more
  notional = more cost). With exit together, SPY hedges beat sector hedges every time on net R, only because SPY is cheaper to trade.

## Capital, slots and the live engine (read-only look at mcf/execution)
- **Size:** under 1R = 0.125% of equity, the lone short's notional is a median **8.5–9.9% of equity**; the pair's gross
  is **17–22%** (2x, or 2.0–2.3x with beta). Arena slots are equity x 2.0 / 400 = **0.5% of equity**, so the slot cap
  binds on every one of these (as the account configs already note): a lone short takes 1 slot; a pair takes **2 slots,
  2 lots, twice the buying power**, and a beta > 1 hedge would be cut by the slot cap (under-hedged) unless the short
  is shrunk.
- **Two-leg orders: not supported today.** The runner places one bracket per signal (`broker.submit_bracket`,
  mcf/execution/runner.py ~1876); there is no pair, hedge or linked-leg code in mcf/execution (grep "hedge" / "pair":
  nothing). A pair would need an engine change: a second unbracketed (or wide-bracket) ETF order sized off the short,
  exit-together logic, and journal / R accounting that books both legs under one 1R. That is an after-hours PR.
- **Caps a pair would hit:** `max_lots_per_symbol: 3` and the opposite-side check (mcf/execution/risk.py) — up to 10
  same-day pairs wanted the SAME ETF (A3-5 SEC: 29 days with > 3 pairs on one ETF), and any arena setup that shorts
  SPY / XLK etc. would block (or be blocked by) the hedge longs ("opposite side held"). Per-setup caps
  (`max_positions_per_strategy`), the −2R per-setup latch and the −20R halt would have to count the pair as one unit.
  The burst brake counts entries, so a pair would count twice unless changed.
- **Leveraged / inverse ETFs and twins:** the twin rule (`block_twin_same_symbol`, `twin_key`) is per symbol; a hedge
  long in SMH / XLK sits on the same underlying as leveraged names other setups trade (SOXL / SOXS / TECL / TQQQ / SQQQ),
  so it would stack same-direction exposure (or offset an inverse-ETF short) without the twin rule seeing it. The
  universe filter `min_atr_pct: 1.0` would also drop SPY as a tradable symbol on ~37% of these days (SPY's ATR was
  < 1% of price); the sector ETFs pass it > 99% of the time.

## Counts and deflation
- Configs this round: **26** (per short leg: {SEC, SPY} x {D, B} x {X, H} = 8, plus SECF-D-X for H3-7 and A1-ORB-7).
  Cumulative over the 3 rounds of this hunt: **64** (18 + 20 + 26). Every config is in results.csv; every finalist is
  named above.
- Deflation: with 26 configs a Bonferroni-style bar is t ≈ 2.9 (64 cumulative: ≈ 3.2), information only — no config
  has a positive mean to deflate. The best day-clustered t among exit-together pairs is −1.78.

## Where this leaves the goal
- Round 3 closes the "capture the news-drop excess with a hedge" route: the excess is real (+0.03..+0.05R over a random
  short, t up to 2.5) but smaller than what it costs to trade a second leg, and the market part it would hedge is small
  for 20–35-minute trades.
- What is left from rounds 1–2 is unchanged: (b) let the live short setups that are positive on up days keep
  collecting reps; and data this container lacks (an earnings calendar as a cleaner news proxy, the 1-minute bench10
  engine for Tier A).
- A hedge could only matter for a LONGER-held short (hours, not minutes) with a bigger per-trade edge; none exists in
  the tested set.

## Admission, files
- **No DECISION**, nothing added to decisions.json or the owner inbox. One parked backlog line:
  `bdi-1222r3-upshort-hedge-pair` (26 configs). Testing-suggestion route not used (nothing passed; it would also need
  the engine change above and an after-hours PR).
- Files: PREREG.md, score.py (extract / fetch / score) → results.csv, results.json, engine_check.txt. Trade, path and
  15:00–15:55 bar copies lived in the scratchpad and were deleted.
