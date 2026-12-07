# SWARM_1207 pattern library format

Educational only - not financial advice. One JSON object per line in `research/swarm_1207/<lane>/library.jsonl`,
written by `swarmlib.write_result(rec)` (NaN -> null). Every pattern the lane scored gets a line (NOISE included),
so the counts of configs tried can be audited against PREREG.md.

```
{
  "lane": str,                 # lane folder name
  "pattern_id": str,           # unique inside the lane
  "family": str,               # pre-registered family (PREREG.md)
  "desc": str,                 # plain-English trigger, e.g. "gap down 1-2%, back above open by 10:00"
  "side": 1 | -1,              # direction the outcome is scored in
  "horizon": "rod"|"60"|"d1"|"d2"|"d3",
  "outcome": "dir"|"move:<atr>"|"pct:<frac>"|"touch05"|"touch10"|"mfe:<atr>",
  "tods": [int],               # decision times HHMM (1600 = daily close panel)
  "n_tried_lane": int,         # configs the lane tried in total (deflation N)
  "mechanism": str,            # why it should work (required for RELIABLE)
  "windows": {
    "T3"|"T2"|"X": {
      "n": int, "days": int,
      "base": float, "hit": float, "lift": float,        # slot base rate, conditional hit, hit - base
      "lift_dm": float, "z_dm": float,                    # day-matched lift and day-clustered z
      "mean_atr": float, "median_atr": float, "mean_pct": float, "median_pct": float,   # side-signed, % in percent
      "avg_win_atr": float, "avg_loss_atr": float,        # what a hit / a miss is worth (side-signed)
      "stock_r": {"avg", "total", "day_t", "avg_wo_best_day", "avg_wo_top2_days",
                  "best_day_share", "stopped_share", "basis"},
      "options": {"2dte"|"3dte"|"7dte": {"breakeven_atr", "share_clear_be", "est_ret_mean_pct",
                                         "est_ret_median_pct", "pays"}, "note"},
      "x_sub_hit": {"X_FIT"|"X_CHECK"|"X_LIVE": float}    # X only
    }
  },
  "verdict": "RELIABLE"|"PROMISING"|"NOISE",
  "deflated_bar": float, "t3_pass": bool, "t2_check": bool, "x_check": bool,
  "high_confidence": bool,     # X hit >= 0.80, n >= 100, |X - T2| <= 0.05
  "headline_hit_X": float,     # THE hit rate to quote (never the mined T3 one)
  "note": str, "ts": "YYYY-MM-DDTHH:MMZ", "disclaimer": str
}
```

Lanes may add keys (e.g. "layers": [...] for stacked conditions, "params": {...}); they must not rename these.

## Panels (parquet, zstd) under SWARM_PANEL (default scratchpad/swarm/panel)

`snap_<WIN>.parquet` - one row per (symbol, date, tod) at tod in 1000 1030 1100 1200 1300 1400 1500, sorted by
tod, date, symbol (filter `tod` cheaply). Point-in-time columns (known at t):
symbol date tod px o pc atr adv20 atr_pct gap_pct gap_atr r_open_pct r_open_atr r_pc_pct r_pc_atr r30_atr r60_atr
hod_atr lod_atr rng_atr pos vwap_atr orh_atr orl_atr or_atr cumdv rvol_t pd_ret_atr pd_range_atr pd_clpos pd_rvol
r5_pct r20_pct nr7 streak min_hod min_lod br_open br_vwap spy_r_open_atr spy_r_pc_pct spy_vwap_atr spy_rng_atr
qqq_r_open_atr qqq_r_pc_pct qqq_vwap_atr qqq_rng_atr
Forward (NEVER use as triggers): f_rod_pct f_rod_atr mfe_rod_atr mae_rod_atr f_60_pct f_60_atr mfe_60_atr mae_60_atr
ft05 ft10 f_d1_pct f_d1_atr mfe_d1_atr mae_d1_atr f_d2_* f_d3_*

`daily_<WIN>.parquet` - one row per (symbol, date), decision at the close (tod = 1600). Known at the close:
symbol date tod o h l c v dv pc atr atr_c adv20 atr_pct gap_pct gap_atr ret_pct ret_atr oc_atr range_atr clpos rvol
r5_pct r20_pct r60_pct hi20_atr lo20_atr nr7 streak pd_ret_atr br_up spy_ret_pct spy_ret_atr spy_oc_atr spy_gap_pct
qqq_*
Forward: f_d1/2/3_pct, f_d1/2/3_atr, mfe_d1/2/3_atr, mae_d1/2/3_atr (from the close, in atr_c), f_gap1_atr (next
open vs close), f_o1_atr (next open -> next close).

Column meanings: *_atr = distance / ATR14; r_open = px vs today's open; r_pc = px vs prior close; r30/r60 = px vs 30 /
60 min ago (the open when earlier); hod_atr / lod_atr = distance below the high / above the low so far; pos = place
in today's range (0 low, 1 high); vwap_atr = px vs session VWAP; orh/orl = px vs the 09:30-10:00 range high / low
(at 10:00 that range is the whole day so far); rvol_t = volume so far / the 20-day mean of volume by the same time;
min_hod / min_lod = minutes since the high / low of day; br_open / br_vwap = share of the window's names above
their open / VWAP at that time; streak = consecutive up (+) / down (-) closes through yesterday.
