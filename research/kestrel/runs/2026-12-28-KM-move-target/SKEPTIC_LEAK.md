Educational only — not financial advice

# KM-01 skeptic 1 — leak and label-construction lens (2026-12-28)

Source for every number: **Live** lots (paper fills, LR8 R after costs) + cached Alpaca SIP 5-minute bars.
OOS = 36 sessions 2026-11-04..12-24, 34,811 lots, 8 folds. No session after 2026-12-24, locked block never read.
Rule-change context: ARENA from session 2026-12-02 sits inside the OOS window; LR8 basis on every row.
Only the registered M2 was re-fitted for the audit. Everything else here is **post-hoc, not pre-registered, and
decides nothing** (3 extra walk-forward fits + 30 shuffled-label fits, listed at the end).
Code: `skeptic_leak.py` (stages fit / a / bars / posthoc), `skeptic_leak_analysis.py`; numbers in
`results/skeptic_leak.json`. Nothing committed, no v0 file touched.

## Bottom line
- **The FAIL verdict stands.** I found no leak, and nothing that would turn P1 into a pass. My own re-fit of M2
  matches analyst A's scores exactly (max abs difference 0.0): P1 = +0.0275, day t 1.24, needs 2.22.
- **The small positive that is there is partly mechanical and is fragile.** The label starts at the paper fill, and
  the fill sits 0.010 ATR worse than the price the signal saw. The model partly forecasts that entry cost from the
  spread. Measured from the first bar open after entry, P1 is +0.023 (t 1.02).
- **One descriptive claim is weakened:** "the average lot moves against its side after entry" (−0.019 ATR, day t
  −2.67). About half of it (−0.010 ATR, day t −18.8) happens between the fill and the next 5-minute bar open and is
  the mirror image of the entry slip. From the next bar open the 60-minute move is −0.009 ATR, day t −0.54.

## 1. (a) Permutation importance — does one feature carry it, and is it known before entry?
P1 after permuting within session on OOS rows, 5 seeds each, fold models unchanged (base +0.0275).

| permuted | P1 drop (mean of 5) | range |
|---|---|---|
| `spy_vs_open` (largest single feature) | +0.010 | +0.006..+0.016 |
| `setup_shrunk_prior` | +0.005 | +0.003..+0.007 |
| `fam_n_prior`, `setup_avg_prior`, `gap_atr`, `fam_avg_prior` | +0.003..+0.004 each | |
| every other single feature | below +0.003 | |
| `from_open_atr` | −0.006 (P1 rises) | |
| `fam_code` | −0.013 (P1 rises) | −0.014..−0.010 |
| group: 6 setup-form features together | +0.017 | +0.012..+0.022 |
| group: 2 SPY-state features | +0.006 | |
| group: 5 fill-price features (`dist_vwap_atr`, `stop_pct`, `stop_atr`, `log_price`, `tgt_r`) | +0.005 | |
| group: `spread_bps` + `stop_cost_r` (signals.info) | +0.002 | |
| group: 6 intraday bar features | −0.008 (P1 rises) | |

- No feature and no group removes more than 0.03. Nothing carries the score; there is no leak signature. This agrees
  with analyst A (largest drop 0.009, same feature).
- In-sample the last fold's model ranks its own training rows at +0.375 per session; out of sample +0.027. The fit is
  almost all memorised noise, which is the opposite of a leak (a leak shows up out of sample too).
- **Re-derivation, 20 random OOS lots, plain loops from raw bars and `signals.info`:** `from_open_atr`,
  `dist_vwap_atr`, `range_pos`, `spy_vs_open`, `spy_vs_0950`, `atr_pct_prior`, `gap_pct`, `spread_bps`,
  `stop_cost_r` and the label `move60_atr` all match the dataset (max abs difference 5.5e-06, float32 bars). In all 20
  the signal row is stamped before the fill and the last feature bar ends at or before the fill.
- Setup-form features, 20 random OOS lots, brute force "same setup, exit_time < this entry_time": n, average and
  last-10 match exactly (difference 0.0).

## 2. (b) Missingness vs target (OOS, within-session mean, missing minus present)
| feature | missing | move60_atr | LR8 R |
|---|---|---|---|
| `tgt_r` | 10,220 (29.4%) | +0.003, t 0.27 | +0.066, t 1.20 |
| `stop_cost_r` | 16,914 (48.6%) | +0.004, t 0.71 | −0.034, t −1.01 |
| `setup_avg_prior` / `setup_last10_prior` | 642 (1.8%) | +0.018, t 0.98 (24 sessions) | +0.031, t 0.36 |
| `fam_avg_prior` | 46 (0.1%) | +0.082, t 1.05 (4 sessions) | +0.129, t 0.51 |
| `or_pos` | 5 | too few | too few |

Number of missing features per lot vs move60_atr: +0.028, t 1.56; vs R: −0.014, t −0.56. No missingness pattern
separates the target. The other 25 features have no NaN on OOS rows.

## 3. (c) Bar alignment
- Last feature bar ends at or before the fill on **47,822 of 47,822** lots; my own as-of join gives the same bar as
  the builder's `feat_bar_end` on every row. The gap from that bar's end to the fill is 0.09 s at the minimum, 75 s
  at the median.
- **Does any feature use the entry bar's close?** No. `from_open_atr` recomputed with the last CLOSED bar matches the
  dataset on 100.0% of 47,820 rows (max difference 0.0). Recomputed with the close of the bar that contains the entry
  it matches on 1.8% (rows where the two closes happen to be equal).
- **P_ref is the fill, not a later bar:** the fill lies inside the low-high of the 5-minute bar containing the entry
  time on 96.1% of lots (tolerance max(1 cent, 5 bps)); 1,862 lots (3.9%) are outside it, which is what paper fills
  at a quote beyond the traded range look like. `entry_time` is the fill time, not the decision time.
- **Decision vs fill:** `signals.ts` is before the fill on every lot that has a signal row (99.99%); lag 5 s minimum,
  56 s median, 124 s at the 90th percentile, 214 s at the 99th. On 206 lots (0.43%; 20 in OOS) a 5-minute bar closed
  between the decision and the fill, so those bar features were not known at the decision. It is still before the
  label starts, so it is not a label leak. P1 without them: +0.027, t 1.22.
- Features that use the fill price (`dist_vwap_atr`, `stop_pct`, `stop_atr`, `log_price`, `tgt_r`) are known at the
  fill but not at the decision. That matters for section 4, not as look-ahead into the label.
- Splits: no unrepaired lot is off basis (fill / last closed bar close stays within 0.971..1.045 on split_fix = 0).

## 4. (d) Mechanical correlation — fill slippage is not a forecast
The registered label is side × (P(t0+60) − fill) / ATR. I split it at the first 5-minute bar open AFTER the entry
(median 224 s after the fill; available on 47,820 of 47,820 lots):

| piece (OOS, ATR units, per lot) | mean | day t | w/o best day | w/o top 2 days |
|---|---|---|---|---|
| signal ref price → fill (positive = paid up) | +0.0103 | +16.8 | +0.0099 | +0.0097 |
| last closed bar close → fill | +0.0107 | +17.9 | +0.0103 | +0.0101 |
| **fill → first bar open after entry** | **−0.0104** | **−18.8** | −0.0104 | −0.0105 |
| first bar open after entry → P(t0+60) | −0.0089 | −0.54 | −0.0115 | −0.0130 |
| registered move60_atr (sum of the last two) | −0.0193 | −2.67 | −0.0220 | −0.0240 |
| move60 measured from the signal ref price | −0.0090 | −0.49 | −0.0121 | −0.0143 |
| move30 measured from the first bar open after entry | −0.0044 | −0.40 | −0.0055 | −0.0065 |

Best-day share is n/a on every row with a negative total. In R units (clipped at ±3R because of tiny stops): fill →
next bar open −0.040R (day t −14.7); next bar open → 60 min −0.032R (day t −0.40); registered move60_r −0.071R.
The paper fill is on average 5.3 bps worse than the signal's ref price (median 4.7 bps; median quoted spread 9.5
bps; 63% of fills are worse than the ref price). The price gives all of that back by the next bar open, on both
sides (longs +0.0109, shorts +0.0095 slip). That is entry cost, not direction.

What this does to the ranking (per-session Spearman, day t, 36 sessions):

| score or feature | vs registered move60_atr | vs move from first bar open after entry | vs the slip (ref → fill) |
|---|---|---|---|
| registered `mhat60` (scoring only) | +0.0275, t 1.24 | +0.0226, t 1.02 | −0.043, t −3.13 |
| M2 re-trained on the re-based target (post-hoc) | +0.0229, t 0.98 | +0.0228, t 1.00 | −0.010, t −0.65 |
| `spread_bps` alone | −0.036, t −2.98 | −0.001, t −0.10 | +0.186, t +19.7 |
| `stop_atr` alone | −0.026, t −2.14 | −0.016, t −1.25 | +0.718, t +39.6 |
| `log_price` alone | −0.041, t −5.13 | −0.027, t −3.45 | — |
| `dist_vwap_atr` alone | +0.004, t 0.14 | +0.009, t 0.34 | +0.137, t +9.8 |
| `from_open_atr` alone | −0.002, t −0.07 | −0.005, t −0.18 | −0.029, t −2.08 |

- The registered score is negatively related to the slip (t −3.1): it has learned that wide-spread lots start in a
  hole. `spread_bps` "ranks the move" at t −2.98 on the registered label and at t −0.10 once the label starts after
  the fill. That part of the score is a forecast of the entry cost, which LR8 already charges.
- The ranking does not survive as a pass and does not vanish either: +0.0275 → +0.0226 (scoring only) or +0.0229
  (re-trained). The top-decile gap goes from +0.018 ATR (t 1.88) to +0.015 (t 1.66).
- `from_open_atr` and `dist_vwap_atr`, the two features in the label's own units, carry nothing on either label and
  permuting them raises P1. No overlap-window artifact.
- `log_price` is the one univariate relation that stays large after re-basing (t −3.45; first lot per symbol-day-side
  −0.022, t −2.45; shorts −0.046, t −3.96; longs −0.029, t −1.93). It is 1 of 31 looked at after the fact, it is
  −0.018 (t −1.02) in the 21 sessions before the OOS window, it does not rank LR8 R (−0.015, t −1.54) and the model
  does not use it (permutation drop +0.002). Curiosity, not a finding.

## 5. (e) Duplicate and overlapping lots
- 29.5% of OOS lots share their 60-minute label bar with another lot on the same symbol and side; 34,811 lots sit on
  17,761 symbol-days (up to 26 lots in one).

| P1 variant | lots | per-session Spearman | day t |
|---|---|---|---|
| all lots (registered) | 34,811 | +0.0275 | 1.24 |
| first lot per symbol-session-30-minute bucket | 26,351 | +0.0299 | 1.41 |
| first lot per symbol-session-30-minute-side bucket | 27,034 | +0.0307 | 1.44 |
| random lot per bucket, 5 seeds | 26,351 | +0.031..+0.034 | 1.39..1.62 |
| bucket means (score and target averaged) | 27,034 | +0.0330 | 1.53 |
| first lot per symbol-day | 17,761 | +0.0304 | 1.26 |
| first lot per bucket, vs LR8 R | 26,351 | +0.0142 | 0.58 |

- Clustering (pooled slope of within-session ranks, +0.025): t 4.63 treating lots as independent, **3.62 clustered by
  symbol-day** (17,761 clusters), 3.62 by symbol, **0.94 clustered by session**. Symbol-day clustering removes little;
  the dependence is across the whole session. Anyone who scores this with lot-level or symbol-day errors will call it
  significant. The session-clustered headline is the right one.
- Duplicates neither create nor hide the result. Size ranking on de-duplicated lots: |mhat60| vs |move| +0.063,
  t 4.01 (all lots +0.068, t 4.46).

## 6. (f) Train / test contamination across the purge
- Every fold: last training session is two sessions before the first test session; the latest training label bar
  ends at 16:00 of that last training session; the earliest test feature is stamped 09:50 or later two sessions on.
  Labels never cross a session, so no label window reaches a test block.
- Setup-form features in test rows use R of lots closed earlier, including the purged session and earlier the same
  day. That is point in time and re-derives exactly (section 1).
- Purge 5 instead of 1 (post-hoc): P1 +0.016, t 0.73. Lower, on less training data; its scores correlate only 0.57
  with the registered ones, so this is model instability, not evidence of adjacent-session leakage.
- Minor look-ahead in the category definition: `prep()` picks the top-40 families by row count over the WHOLE
  dataset. Using only the first training window changes 6 families and touches 2,094 OOS rows. It cannot be helping:
  permuting `fam_code` raises P1 by 0.013.
- **Shuffled-label null, 30 seeds (post-hoc):** mean −0.004, sd 0.011, range −0.029..+0.022; day t range
  −1.90..+1.60. Analyst A's single M6 draw (−0.028) is a tail of this distribution, so the "±0.03 noise band" is too
  wide: about ±0.022 covers 29 of 30. The real model's +0.0275 is above all 30 nulls (on the re-based label +0.0226
  is above 29 of 30). This null holds the 36 sessions fixed and only measures fitting noise; it says the fit is
  probably not pure noise, not that it generalises across sessions (that is the day t of 1.24).
- **Fragility:** setting `dist_vwap_atr` to missing on the 195 split-basis lots (0.4% of rows, where the value is
  wrong: median |value| 22 on the OOS split lots against about 0.13 elsewhere) and re-fitting gives P1 +0.0155, t 0.71. Dropping the same lots from
  scoring only leaves P1 at +0.0276. A point estimate that moves by 0.012 when 195 training values of one feature
  change is not a stable ranking.

## 7. Verdict per claim
| claim in the findings | verdict | deciding number |
|---|---|---|
| P1 fails: the signed 60-minute move is not ranked | **holds** | re-fit identical to A (max diff 0.0): +0.0275, t 1.24 vs 2.22 needed; +0.023, t 1.02 on the label re-based after the fill |
| No leak: no feature removes more than 0.03 | **holds** | largest single drop +0.010 (`spy_vs_open`), largest group +0.017 (setup form); in-sample +0.375 vs OOS +0.027 |
| Features are point in time (bars closed before entry, signals.info) | **holds** | 47,822 / 47,822 lots; `from_open_atr` matches the last closed bar on 100.0%; 20-lot re-derivation max diff 5.5e-06 |
| Missingness carries nothing | **holds** | largest |t| 1.20 (`tgt_r` on R) |
| Overlapping lots do not drive the result | **holds** | one lot per symbol-session-30-min bucket: +0.030, t 1.41 |
| Session clustering is the right error unit | **holds** | pooled rank slope t 4.63 iid, 3.62 by symbol-day, 0.94 by session |
| No train/test contamination | **holds** | 1 full session purged in all 8 folds; purge 5 gives +0.016, t 0.73 |
| Split repair does not change the verdict | **holds** | P1 without the 195 lots +0.0276, t 1.24 |
| Score ranks the size of the move (KQ-01 re-found) | **holds** | +0.068, t 4.46; de-duplicated +0.063, t 4.01 |
| Bridge to LR8 R: 0 of 5 | **holds** | `mhat60` vs R +0.013, t 0.53; re-based model vs R +0.001, t 0.06 |
| "The average lot moves against its side after entry, before stops, targets or costs" (−0.019 ATR, t −2.67) | **weakened** | −0.0104 ATR (t −18.8) is fill → next bar open, the mirror of the +0.0103 entry slip; the rest is −0.0089, day t −0.54 |
| Analyst C: about 54% of the average loss is direction | **weakened** | of move60_r −0.071R (clipped), −0.040R is the entry piece (t −14.7) and −0.032R the move after it (t −0.40) |
| Top-decile gap +0.018 ATR (t 1.88) is "the closest thing to a signal" | **weakened** | +0.015 (t 1.66) on the re-based label; +0.012 (t 1.57) re-based and de-duplicated |
| Noise band for a fitted score is at least ±0.03 and +0.027 sits inside it | **weakened** | 30 shuffled-label fits: sd 0.011, range −0.029..+0.022; the real fit is above all 30 |
| P1's point estimate is a stable read | **refuted** | +0.0155 (t 0.71) after blanking one feature on 195 lots; purge-5 scores correlate 0.57 with the registered ones |
| Paper fills behave like real fills for this label | **unverified** | 3.9% of fills lie outside the traded range of their own 5-minute bar; no real-fill sample to compare |

## 8. For NOTES.md
1. Record that the registered label starts at the paper fill and so contains the entry slip (0.010 ATR, about
   0.04R). Any follow-up that asks "do entries pick direction" should measure from the first bar open after entry or
   from the signal's ref price, and say which.
2. `spread_bps` and `stop_atr` are mechanically tied to that slip. A move model that includes them is partly a cost
   model.
3. `dist_vwap_atr` is wrong on the 195 split-basis lots in v0 and v1 alike, and the fit is sensitive to it. A v2
   builder should put that feature on the bar basis.
4. `prep()` should take the top-40 families from the training window only.
5. Use many shuffled-label seeds as the null for any future fitted score; one draw misleads.

Extra fits run for this audit (all post-hoc): M2 on the re-based label, M2 with purge 5, M2 with `dist_vwap_atr`
blanked on split lots, 30 shuffled-label M2 fits, plus the registered M2 re-fit. Report-only; no filter, gate, exit
or size change is proposed.
