Educational only — not financial advice

# TABLE — A21 cost of size: the per-event table (`_scratch/table.parquet`)

Built by `python3 research/explorer/2026-12-31-A-cost-of-size/build/build_table.py` (from the repo root; no network, no keys).
Source: Live (Alpaca paper, run 1) lots vs the SIP tape. Entry and stop legs only; flatten / time exits are not priced; targets are
limit orders whose fill chance at size is not priced. Rule changes in the window: 12-02 ARENA (1R = 0.125% of equity), 12-03 halt
scale; 12-24 was a half day. Formulas are AMENDMENTS.md items 3, 4, 7 and 9 (they override PREREG.md).

- **One row per sampled event** (3,426 rows = 2,833 entries + 593 stop exits), sorted by `order`, whether or not it has been pulled yet.
  Rows not pulled yet have `pulled = False`, `usable = False` and empty tape columns. Re-run the script when the pull is complete.
- **The script computes no pooled, mean or weighted number.** It prints row counts only.
- **File format.** `table.parquet` is written when pandas has a parquet engine (pyarrow or fastparquet). This machine has none and
  installing one needs the network, so the script then writes the same table as `_scratch/table.pkl` (read with `pd.read_pickle`) and
  `_scratch/table.csv`. Column order is fixed: the identity columns below first, every other column in name order.
- **Deterministic.** Same input files give byte-identical output. Options: `--ev PATH`, `--out PATH`.
- Every cost column is in R per trade: dollars per share divided by `risk_ps`. Positive = worse for us.
- Prices and risk are taken from the journal at full precision (`_scratch/live.pkl`); `sample.csv` keeps 10 digits and is only cross-checked.

## Identity and weights
| column | meaning |
|---|---|
| order | position in the seeded pull order; the key to `sample.csv` and `ev.jsonl` |
| acct, account, id | data branch, account letter (A-H, Gen), journal id. (acct, id, leg) is unique |
| setup, symbol, side, date | journal values; side +1 long, -1 short. `half_day` = 1 on 2026-12-24 |
| leg, o | `entry` or `stop`; o = order direction (entry: side; stop exit: -side) |
| q, agg_shares | Live shares of this lot; Live shares of ALL lots in the 9 accounts with the same symbol, order direction and clock minute (this lot included) |
| entry, stop, exit, risk_ps | journal prices; risk_ps = abs(entry - stop), dollars per share, the same at any k |
| exit_reason, stop_tight | journal exit reason; 1 = meta carries `stop_tight` (stop leg goes to case c) |
| signal_time, entry_time, exit_time | UTC |
| N, n | the setup's population and sampled count for this leg (from `population.csv`, checked against `sample.csv`) |
| weight_sampled | N / n. **Not the final weight**: at analysis time use N / (number of usable sampled events of that setup and leg); a setup with none usable is dropped and counted |
| carry_list | 1 = the setup has >= 20 sampled entries |
| pulled | the event has a line in `ev.jsonl` |
| usable, usable_reason | usable = pulled, no pull error, and a valid NBBO was found (so S can be computed). Reasons: `ok`, `not pulled yet`, `pull error`, `no valid quote in 10 min` |
| pull_err | the pull's error text, if any |

## Clock, quote and tape facts
| column | meaning |
|---|---|
| t0 | the event clock (UTC). Entry: signal_time + 0.25 s. Stop: trigger + 0.25 s (case a / b) or paper exit + 0.25 s (case c) |
| t0_et_min | minutes after midnight New York time at t0 (for rows not pulled: from the sample clock + 0.25 s) |
| W | seconds from t0 to the close, capped at 300 |
| stop_case | stop legs: a = trigger at or before the paper exit; b = trigger after it; c = no trigger, `stop_tight`, or the paper exit beat the stop by > 0.02R |
| trig_time, trig_px, trig_lead_s, trig_from_start_s | first eligible round-lot print at / through the journal stop: time, price, paper exit minus trigger (s), seconds from the start of the look-back |
| exit_beats_stop_r, win_s | side x (exit - stop) / risk; length of the look-back window (s) |
| quote_time, bid, ask, bid_size, ask_size, bid_exch, ask_exch | NBBO prevailing at t0 (sizes in shares) |
| quote_age_s | seconds between the quote and t0 |
| spread | max(ask - bid, 0.01) |
| mid | (bid + ask) / 2 |
| disp | displayed shares on the side we take: ask size if o = +1, bid size if o = -1 |
| spread_pct | (ask - bid) / mid |
| wide, stale, wide_or_stale | spread_pct > 5%; quote_age_s > 30; either. For the one [added] line only: the headline is never trimmed |
| spread_risk | spread / risk_ps |
| dvol_60 | dollars of eligible prints in (t0, t0 + 60 s]. Measured AFTER our order time |
| dvol_floor | True = the pulled prints cover less than 60 s after t0 (`covered_s` < 60), so dvol_60 is a floor |
| dvol_w_lt60 | True = fewer than 60 s were left to the close |
| covered_s, trunc, pages, n_raw, n_dropped, nreq | from the pull: seconds of prints covered (300 = all), more pages existed, pages read, prints returned, prints dropped as not eligible, requests used |
| cut | True = the prints stop before t0 + W and before the 25x order is done: no P reading |
| n_prints_300 | eligible prints kept in (t0, t0 + 300 s] |
| n_prints_W, vol_W, n_odd_W, vol_odd_W | eligible prints and shares in (t0, t0 + W]; the odd-lot part of them (only where P readings exist) |

## Cells (cut points fixed before any cost number was seen)
| column | meaning |
|---|---|
| price_cell | journal entry price: `<10`, `10-25`, `25-50`, `50-100`, `100+` (A5's cells) |
| tod_cell | New York time of t0: `before 10:00`, `10:00-10:30`, `10:30-12:00`, `12:00-14:00`, `after 14:00` (A5's cells) |
| spread_risk_cell | spread / stop distance: `<2%`, `2-5%`, `5-10%`, `10-20%`, `20%+` (A5's cells) |
| dvol_cell | dvol_60: `<$100k`, `$100k-1M`, `$1M-10M`, `$10M+` (builder's choice, decades; the analysis may use its own cuts on `dvol_60`) |

## S, the one-level sweep reading (needs `usable`)
Q = k x q. x_k = max(0, Q - disp) / Q. S_k = x_k x spread / risk_ps.
| column | meaning |
|---|---|
| s_x_1, s_x_5, s_x_10, s_x_25, s_x_50 | x_k: the share of the order beyond the displayed size |
| s_1 ... s_50 | S_k. `s_1` is the C2 check input |
| s_extra_1 ... s_extra_50 | S_k - S_1 (`s_extra_1` is 0 by construction). 50x is the one line that lines up with A5 |
| s2_1, s2_10, s2_extra_10 | "two extra spreads": the excess pays 2 x spread, so s2_k = 2 x S_k; extra = s2_10 - s2_1 |
| sagg_x_1, sagg_1, sagg_x_10, sagg_10, sagg_extra_10 | same symbol, direction and minute, all accounts: Q = k x agg_shares, cost per own share; extra = sagg_10 - sagg_1 |

## P, the patient-order reading (needs `p_ok`)
Eligible prints with time in (t0, t0 + W], in time order. Each child fill = min(rate x print size, shares left), fractions allowed.
Shares left at the end are priced at the last eligible print in the window + o x spread (mid + o x spread if there was no print).
V = share-weighted price of all Q. D = o x (V - mid) / risk_ps. Extra = D_k - D_1 of the same line. No impact of our own; off-exchange
prints count as volume we could join (kind to us); the half-spread per child of PREREG is dropped (AMENDMENTS 3).
| column | meaning |
|---|---|
| w_lt30 | True = W < 30 s: no P reading for the event (S kept) |
| p_ok, p_reason | p_ok = usable and W >= 30 s and not cut. Reasons: `ok`, `W < 30 s`, `cut`, `not usable` |
| p_short | True = at least one P reading of this row is empty because that order was not done AND the pulled prints stop before t0 + W. The pull rule should make this impossible for the planned lines; count it, treat those readings like `cut` |
| p10_d_1, _5, _10, _25 | D_k at 10% of every print, Q = k x q. `p10_d_1` is the D_1 "do our orders chase" reading |
| p10_extra_1, _5, _10, _25 | D_k - D_1 (`p10_extra_1` is 0 by construction) |
| p10_nd_1, _5, _10, _25 | share of the Q shares not done inside W (0 = finished) |
| p10_secs_1, _5, _10, _25 | seconds after t0 of the print that completes the order; empty if not done |
| p25_d_1, p25_d_10, p25_extra_10, p25_nd_*, p25_secs_* | the same at 25% of every print, 1x and 10x (extra = p25_d_10 - p25_d_1) |
| p100_d_1, p100_d_10, p100_extra_10, p100_nd_*, p100_secs_* | the same joining every print in full |
| p10no_d_1, p10no_d_10, p10no_extra_10, p10no_nd_*, p10no_secs_* | 10%, odd-lot prints dropped (also for the 1x line and for "last print") |
| p10agg_d_1, p10agg_d_10, p10agg_extra_10, p10agg_nd_*, p10agg_secs_* | 10%, same symbol / direction / minute: Q = k x agg_shares, cost per own share (extra = 10 x agg minus 1 x agg) |

(`*_extra_1` columns of the secondary lines exist and are 0 by construction.)

## M, the model reading (information only; needs `m_ok`, not the tape)
Extra M(k) = m_sigma x m_price x (sqrt(k x q / m_adv) - sqrt(q / m_adv)) / risk_ps. So M(5) = 0.572 x M(10), M(25) = 1.850 x M(10).
ATR reads about 1.3-1.6x the usual daily volatility (high); the 20 days overlap the window; the rule was fitted on far larger orders.
| column | meaning |
|---|---|
| m_ok | True = the symbol has a row in `_scratch/daily.csv` with positive inputs. False: M columns are empty (7 symbols, 12 sampled events) |
| m_sigma, m_adv, m_src | atr_pct / 100; avg_volume (shares, 20-day mean); the data branch the row came from |
| m_price | journal entry price (entry leg) or exit price (stop leg) |
| m_extra_5, m_extra_10, m_extra_25 | the model's extra cost. Computed for every sampled row with inputs, pulled or not: filter on `usable` if the same events are wanted |

## Check inputs
| column | meaning |
|---|---|
| c1 | entries only: side x (far side of the NBBO at t0 - paper entry price) / risk_ps; far side = ask for a long, bid for a short. The C1 check is the weighted mean of this |
| s_1 | C2 input |
| p10_d_1 | D_1 (entry and stop), reported with its range; not a pass / fail check |

## Choices made where AMENDMENTS left room (see also the builder's hand-back note)
1. Leftover with no print in the window: priced at mid + o x spread (the harsher reading). It moves D_1 only; every extra is 0 there either way.
2. "S with two extra spreads" and the same-minute lines subtract their own k = 1 value (same rule at 1x), not the headline S_1 / D_1.
   The pieces are stored, so the other reading can be formed: e.g. `s2_10 - s_1`, `sagg_10 - s_1`, `p10agg_d_10 - p10_d_1`.
3. "Odd lots dropped" drops them from the 1x line too and from "last print".
4. `usable` means "has a valid quote"; P needs `p_ok` on top. The final weight for a P line can be N / (usable n) with the not-priced
   events counted, or N / (p_ok n): the analysis must say which it uses.
5. Wide = (ask - bid) / mid > 5% (raw spread, before the 1-cent floor).
6. "Done" allows a relative float tolerance of 1e-9 on the summed child fills.
