# SMALLCAP_1205 addendum COST — frozen spread table (2026-12-05 ~09:55 ET, before any config is scored)

Educational only — not financial advice.
Calibration per PREREG section 4 (cost_calib.py): prevailing SIP NBBO at 10:00 / 12:00 / 14:30 ET on 40 random selected
in-play name-days per cell per window (T3, T2; seed 1205); quotes with ask <= bid or spread > 20% of mid dropped
(14 of 3,600 samples had no valid quote within 15 minutes). The MEAN relative spread per cell is used (pessimistic vs
the median). Frozen: SC cost = LIVE-L + mean_bps x (1 + 0.5 if stop exit) / width_bps.
No outcome or config result was looked at; quotes were sampled at fixed clock times, not at trade times.

| cell (price | ADV20) | mean bps (USED) | median | p75 | n quotes | T3 mean | T2 mean |
|---|---|---|---|---|---|---|
| 1-2|2-5M | 67.7 | 63.1 | 75.5 | 240 | 69.9 | 65.6 |
| 1-2|5-20M | 58.7 | 55.7 | 70.1 | 240 | 56.3 | 61.1 |
| 1-2|20M+ | 51.4 | 53.9 | 61.2 | 240 | 43.2 | 59.6 |
| 2-5|2-5M | 42.0 | 32.3 | 43.1 | 240 | 43.5 | 40.5 |
| 2-5|5-20M | 32.8 | 26.7 | 35.7 | 240 | 30.1 | 35.6 |
| 2-5|20M+ | 30.6 | 26.7 | 33.2 | 240 | 33.1 | 28.1 |
| 5-10|2-5M | 43.4 | 29.8 | 51.0 | 236 | 46.0 | 40.8 |
| 5-10|5-20M | 28.7 | 16.7 | 25.4 | 235 | 29.7 | 27.7 |
| 5-10|20M+ | 18.0 | 14.1 | 18.3 | 240 | 18.1 | 17.8 |
| 10-20|2-5M | 49.1 | 31.6 | 62.1 | 235 | 48.5 | 49.8 |
| 10-20|5-20M | 23.0 | 15.0 | 28.4 | 240 | 24.2 | 21.8 |
| 10-20|20M+ | 13.1 | 7.9 | 14.1 | 240 | 15.2 | 11.0 |
| 20-50|2-5M | 58.1 | 45.3 | 69.4 | 240 | 68.7 | 47.5 |
| 20-50|5-20M | 33.7 | 25.0 | 45.5 | 240 | 33.9 | 33.4 |
| 20-50|20M+ | 13.7 | 8.9 | 17.6 | 240 | 15.0 | 12.3 |

For scale: a $1–2 name with R = 2% of price (200 bps) pays ~0.3R of spread alone on a market round trip; the
arena 0.15R cost filter will remove most such trades (counted and shown).
