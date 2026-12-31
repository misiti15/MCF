Educational only — not financial advice

# I7 gap readings: exact definitions (committed with PREREG.md, before any outcome was read)

For the build script (`build_gap.py`, to be adapted from `../../ind-rs/code/build_rs.py`; the Hunch inputs stay as they are, through the live code `mcf.hunch.data` / `mcf.hunch.v2`).
Every reading at bar b's close uses 1-min bars that closed at or before bar b's close, the same day's opens of the other names, and prior sessions. Nothing here reads a later bar.
Grids: float16 (sessions, 121 bars b = 6..126, 200 names), as I1 / I5. Rows before a name's first trade of the day carry no reading (NaN), as I5.

## Inputs (per name s, session d, bar b = 0..129; guessed bars b = 6..126)

| Symbol | Definition |
|---|---|
| `C[b]` | Hunch's 3-min close as the panel stores it (float32; carried flat on a bar without a trade) |
| `h[b]`, `l[b]` | Hunch's 3-min high / low (= C on a bar without a trade) |
| `O` | Hunch's session open: `o` of the day's bar 0 as the panel stores it (`sopen` in `mcf/hunch/data.py`). The same price v2's `gap` and `fo` use |
| `PC` | prior close: Hunch's `pclose` = the last 3-min close of the name's previous session = the prior session's last regular-session 1-min close, split-adjusted. **Valid only if that session is the market session just before d**; otherwise every `g_*` of the name-day is NaN (count printed; v2's `gap` is left as Hunch computes it) |
| `G` | `O - PC` (dollars), `sg = sign(G)` |
| `gap_raw` | `100 x (O / PC - 1)`, not clipped |
| `datr` | daily ATR: mean true range (max of high - low, abs(high - prior close), abs(low - prior close), regular-session values from the same bars) of the previous 14 sessions, at least 10, shifted one session (I1's `v_datr` denominator, unchanged) |
| `gd` | `G / datr` |
| `GAPDAY` | `abs(gd) >= 0.25` (fixed; the only gap-size cut in this study). False if `gd` is NaN |
| `H[b]`, `L[b]` | running session high / low: max of `h[0..b]`, min of `l[0..b]` (bars with a trade only) |
| `bf` | first-fill bar: the first bar t in 0..b with `l[t] <= PC` (up gap) or `h[t] >= PC` (down gap); a touch counts; can be before bar 6; none = not filled yet |
| `FILLED[b]` | `GAPDAY` and `bf` exists (`bf <= b`) |
| `sig[b]` | v2's bar sigma `sig_bp` at b (bp, floor 1; built from within-session returns only, so it holds no overnight move) |
| `P950` | I5's anchor: the last 1-min close of the minutes 09:45..09:49, rounded like C; none = no since-09:50 reading that day |
| `EARLY` | the set of names whose first regular-session trade of day d is in bars 0..5 (by the bar closing 09:48) and whose `PC` is valid. Fixed for the day at bar 6, so the cross-section is the same for every guessed bar |

Prices are compared in the pack's own float32 precision, so an unchanged price is exactly equal (I5's fix).

## The 15 readings (T1 Holm family, T4)

| # | Name | Formula | Clip | Type | Once a day? | NaN when |
|---|---|---|---|---|---|---|
| 1 | `gap` | v2's own input (`mcf.hunch.data`: `gap_raw` clipped) | +-30 | numeric, % | yes | as Hunch |
| 2 | `g_datr` | `gd` | +-20 | numeric, daily ATRs | yes | `PC` or `datr` missing |
| 3 | `g_sig` | `10000 x ln(O / PC) / sig[b]` | +-50 | numeric, bar sigmas | no (sigma moves) | `PC` or `sig` missing |
| 4 | `g_abs` | `abs(gap_raw)` | 0..30 | numeric, % | yes | `PC` missing |
| 5 | `g_cat` | -2 if `gd <= -1`; -1 if `-1 < gd <= -0.25`; 0 if `abs(gd) < 0.25`; +1 if `0.25 <= gd < 1`; +2 if `gd >= 1` | | category (5) | yes | `gd` missing |
| 6 | `g_fill` | up gap: `(O - L[b]) / G`; down gap: `(H[b] - O) / (-G)` | 0..2 | numeric, share of the gap | no | not `GAPDAY` |
| 7 | `g_fillc` | `(O - C[b]) / G` | +-3 | numeric, share of the gap | no | not `GAPDAY` |
| 8 | `g_filled` | not `GAPDAY`: 0; up gap: +1 not filled, +2 `FILLED`; down gap: -1 not filled, -2 `FILLED` | | category (5) | no | `gd` missing |
| 9 | `g_since` | `sg x (b - bf + 1)` | +-127 | numeric, bars | no | not `FILLED` |
| 10 | `g_reopen` | `FILLED` up gap: +1 if `C[b] > PC` (re-opened), +2 if `C[b] <= PC`; `FILLED` down gap: -1 if `C[b] < PC` (re-opened), -2 if `C[b] >= PC`; else 0 | | category (5) | no | `gd` missing |
| 11 | `g_pc_datr` | `(C[b] - PC) / datr` | +-20 | numeric, daily ATRs | no | `PC` or `datr` missing |
| 12 | `g_state950` | `GAPDAY` up gap: +2 if `C[b] > P950` (go), +1 if `C[b] < P950` (fade); `GAPDAY` down gap: -2 if `C[b] < P950` (go), -1 if `C[b] > P950` (fade); not `GAPDAY` or `C[b] == P950`: 0 | | category (5) | no | `gd` or `P950` missing |
| 13 | `g_rank` | rank of `gap_raw` among `EARLY`, `(rank - 0.5) / n`, average rank on ties | 0..1 | numeric | yes | name not in `EARLY`, or n < 100 |
| 14 | `g_spy` | SPY's `g_datr`, the same value for every name (SPY's own row included) | +-20 | numeric, daily ATRs | yes (one a day) | SPY's `g_datr` missing |
| 15 | `g_breadth` | share of `EARLY` names with `gap_raw > 0` (exactly 0 counts as not up) | 0..1 | numeric | yes (one a day) | n < 100 |

Lists for `meta.json` (no script types them again):
- `gp` (the 15) = the table above in this order. `gp_new` (the 14 added to PLUS) = readings 2-15. `gp_own` = [`gap`].
- `gp_cat` = [`g_cat`, `g_filled`, `g_reopen`, `g_state950`, `g_state_open`] (`Bin1(cat=True)`; in the logistic parts the numeric code is used, as I1 / I5).

## Reference rows (counted, outside Holm) and controls

| Name | Formula | Use |
|---|---|---|
| `g_state_open` | `g_state950` with `O` in place of `P950` (exists from bar 6 on every gap day) | reference row: the from-open form of the gap-and-go / gap-fade state |
| `g_qqq` | QQQ's `g_datr`, the same value for every name; clip +-20 | reference row |
| `ctl_fo` | `100 x (C[b] / O - 1)` (I5's control, unchanged) | control; own leg of `g_fillc`, `g_pc_datr`, `g_state_open` |
| `ctl_own950` | `100 x ln(C[b] / P950)` (I5's control, unchanged) | control; own leg of `g_state950` |

- `gp_ref` = [`g_state_open`, `g_qqq`]; `gp_ctl` = [`ctl_fo`, `ctl_own950`]; `own_leg` = {`g_fillc`: `ctl_fo`, `g_pc_datr`: `ctl_fo`, `g_state950`: `ctl_own950`, `g_state_open`: `ctl_fo`}.

## T2 versions (`meta["t2"]`)

| Version | Inputs | Trees? |
|---|---|---|
| FULL | v2's micro inputs (`meta.micro`) and context inputs (`meta.ctx`) | yes |
| NO-GAP | FULL minus `no_gap` = [`gap`] (context half) | yes |
| PLUS | FULL + `gp_new` (14) in both halves | yes |
| PLACEBO | PLUS with `gp_new` scrambled by whole sessions (I2's method; `ind-rs/code/t2.py` `order`, seed 0) | yes |
| L-FULL | the logistic parts of FULL | no |
| L-size | L-FULL + `g_datr`, `g_sig`, `g_abs`, `g_cat` | no |
| L-fill | L-FULL + `g_fill`, `g_fillc`, `g_filled`, `g_since`, `g_reopen` | no |
| L-position | L-FULL + `g_pc_datr`, `g_state950` | no |
| L-market | L-FULL + `g_rank`, `g_spy`, `g_breadth` | no |

**v2's gap inputs (the NO-GAP list): `gap` only.** It is one of the 21 v1 features (`mcf.hunch.data.FEATURES`), read by v2's context half; the micro half has no gap input (its returns are blank on the first bar of a day).
Kept in every version, not gap inputs: `fo`, `zopen`, `spy_fo`, `qqq_fo`, `sector_fo`, `ew_fo`, `peer_fo`, `resid_fo`, `xs_rank_fo`, `breadth_open` (from the open), `pdh`, `pdl` (prior-day levels).
Stated, not removed: Hunch's 3-min ATR and RSI are computed across the session boundary, so `atr_pct`, the ATR-scaled inputs, `rsi14`, `rsi5` and `roll_spread` hold a trace of the overnight move in the morning.

## Self-test the build must pass (made-up bars, no market data, no outcome)
1. `100 x (O / PC - 1)` clipped at +-30 equals the pack's `gap`; `g_datr x datr = O - PC`; `g_pc_datr x datr = (O - PC) + (C - O)`; `g_fillc = -(C - O) / G`.
2. `g_fill` never falls within a day; `g_filled` is +-2 exactly when `g_fill >= 1`; `g_since` has abs value 1 on the fill bar and grows by 1 a bar; `g_reopen` is non-zero exactly when `g_filled` is +-2.
3. A name with `abs(gd) < 0.25`: `g_fill`, `g_fillc`, `g_since` NaN and `g_cat`, `g_filled`, `g_reopen`, `g_state950` = 0. A name first trading after 09:48: `g_rank` NaN, and it is not in `g_breadth`.
4. `g_rank`, `g_spy`, `g_breadth`, `g_datr`, `g_abs`, `g_cat` are constant within a name-day. `g_spy` and `g_breadth` are constant across names.
5. No look-ahead: changing any bar after b leaves every reading at b unchanged; a name missing the previous market session has no `g_*` that day.
6. Leaving the session order as it is, the placebo path reproduces the pack bit for bit.

## Reading at entry (T3)
- `O` = open of the stock's first 1-min bar at or after 09:30 that day; `PC`, `datr` = Live: daily SIP bars (prior session's close; previous 14 true ranges, at least 10); screen: the frame's `gap` and `atr_d` columns (`PC = O / (1 + gap / 100)`).
- `x1 = side x gap_raw` (clipped at +-30); `x2 = side x gd` (clipped at +-20). Described: `g_fill` and filled yes / no from the 1-min highs and lows of the minutes ended by the signal time (gap days only); `side x g_pc_datr` with the last 1-min close ended by the signal time; `g_abs`.
- Live symbol-days whose prior close differs between raw and split-adjusted daily bars are dropped and counted.
