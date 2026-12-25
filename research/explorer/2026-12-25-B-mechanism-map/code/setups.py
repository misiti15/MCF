"""B8: the 30 setups, their plain-English mechanism, the active ingredient (K) and the dose prediction (D). Frozen with PREREG.md.
conds come from the GEN module files; K = the condition(s) knocked out; dose = (indicator, sign): sign*indicator higher -> the trade should do better.
Educational only - not financial advice."""
F = {"BOUNCE": "short a pop while the market is weak", "TRAPPED": "short a failed recovery of a beaten stock", "SELLOFF": "short a stock that is still being sold",
     "SPIKE": "short an exhausted new high", "DIP": "buy a pullback while the market is strong", "FLUSH": "buy a washed-out stock"}
S = [  # rank, id prefix, family, K, dose, mechanism, why the dose
 (1, "GEN-261023-06", "BOUNCE", "ret3", ("emaDiff/atr", 1), "A stock that was trending up cracks in a weak market; holders use the first bounce to sell.", "a longer run-up leaves more holders with profit to protect"),
 (2, "GEN-261205-07", "DIP", "rsiSlope", ("fromOpen_atr", 1), "In a strongly rising market a sudden early dip is profit-taking; dip buyers come back.", "stocks still up on the day have the buyers"),
 (3, "GEN-261020-10", "BOUNCE", "orb_fail_dn", ("volumeRatio", -1), "The stock broke its opening low and climbed back in a weak market; that is short covering, not new buying (it can only fire 10:45-11:00).", "a bounce on thin volume has no real buyers"),
 (4, "GEN-261028-06", "SELLOFF", "rsi5", ("day_vs_prev_range", -1), "A quiet stock starts to fall with a weak market and has most of its normal daily range still to go.", "the smaller the range used, the more room is left"),
 (5, "GEN-261021-04", "SPIKE", "new_hod", ("dist_pdh_atr", -1), "A stock spikes to new highs alone while the market falls; buyers run out.", "the further above yesterday's high, the more stretched"),
 (6, "GEN-261026-03", "SELLOFF", "flow3", ("buyPressure", -1), "A large holder is selling one stock in a healthy market and is not finished.", "net selling over the last 19 bars shows the seller has been at it for a while"),
 (7, "GEN-261023-07", "DIP", "vwap_cross_n", ("bar_range_atr", 1), "After hours of back and forth around the average price, a sudden push in a broad market rise carries it on.", "a wider breakout bar shows more conviction"),
 (8, "GEN-261205-20", "DIP", "eff6", ("or_high_dist_atr", 1), "A gapped-down stock tried to break out, then went sideways instead of falling; sellers are used up.", "holding closer to the breakout level means sellers are weaker"),
 (9, "GEN-261205-23", "SPIKE", "rsi5", ("day_vs_prev_range", 1), "A violent squeeze in a weak market on a day whose range is already spent.", "the more of the range is spent, the less fuel is left"),
 (10, "GEN-261205-16", "FLUSH", "vwapReclaim", ("sma50_dist_pct/atr", -1), "A late flush through the average price overshoots and snaps back into the close.", "the deeper the stretch, the bigger the snap"),
 (11, "RWN3", "TRAPPED", "vwap_cross1", ("fromOpen_atr", -1), "A stock down 2% while SPY is up climbs back to its average price; trapped buyers sell to get out even.", "a bigger loss since the open traps more people"),
 (12, "RWR4", "TRAPPED", "sma50_cross", ("fromOpen_atr", 1), "A falling stock recovers 3%+ from its open back to its old average price; earlier holders sell.", "a bigger rebound has more to give back"),
 (13, "GEN-261020-09", "DIP", "z12", ("vwap_atr", 1), "A stock that is holding up, or whose fall is easing, dips while the market falls.", "above its average price the buyers are in control"),
 (14, "RWN5", "TRAPPED", "vwap_cross1", ("fromOpen_atr", -1), "Same trapped-buyer idea as 11, said to work on Mondays.", "a bigger loss since the open traps more people"),
 (15, "GEN-261205-04", "SELLOFF", "volumeRatio", ("ret1", -1), "A stock whose volume has faded since the open gets a burst of volume in a falling market: late sellers arrive.", "if it is selling, the volume bar itself should be a down bar"),
 (16, "GEN-261021-01", "SPIKE", "bear_div", ("rvol_day", -1), "A new high on fading momentum and drying-up volume in a weak market has nobody behind it.", "the more volume has dried up since the open, the fewer buyers are behind it"),
 (17, "GEN-261029-06", "BOUNCE", "emaDiff_chg3", ("ret3_atr", 1), "A late relief pop in a weak market fades into the close.", "a bigger pop has more to give back"),
 (18, "HV1X", "BOUNCE", "ret3", ("adx7", -1), "A volatile (mostly leveraged) ETF pops late with no trend behind it and gives part of it back.", "the less trend behind the pop, the purer the overshoot"),
 (19, "GEN-261019-10", "SPIKE", "flow_shift", ("sma50_dist_pct/atr", 1), "A sudden buying burst in an already stretched stock in a weak market is late chasing.", "the more stretched, the later the chase"),
 (20, "GEN-261026-07", "BOUNCE", "flow3", ("adx7", -1), "One-way buying without a trend in a weak market is short covering, which ends abruptly.", "less trend means more covering and less real demand"),
 (21, "CWT09", "TRAPPED", "vwap_side", ("or_high_dist_atr", -1), "Dip buyers in a stock gapped down 10%+ are trapped once it falls back under its average price.", "the further below the morning high, the deeper under water they are"),
 (22, "ST3", "TRAPPED", "rsi5_cross", ("gap/atr", 1), "A gap-up that failed traps the overnight buyers; they sell the first bounce.", "a bigger gap traps more of them"),
 (23, "GEN-261202-02", "FLUSH", "bar_range_atr", ("lower_wick", 1), "A wide bar soon after the low in a weak market marks the climax.", "a long lower wick shows buyers stepping in"),
 (24, "GEN-261022-05", "BOUNCE", "upper_wick", ("bar_range_atr", 1), "A bounce is rejected inside the bar in a weak market.", "a rejection on a wide bar means more sellers"),
 (25, "GEN-261022-02", "DIP", "emaDiff_chg3", ("or_high_dist_atr", 1), "A late one-way drop after a failed morning breakout gets bought back in a broad rise.", "a shallow pullback means strong holders"),
 (26, "GEN-261125-05", "FLUSH", "rsi2", ("dist_pdl_atr", -1), "A beaten-down stock turns up while the market is strong and shorts cover.", "further under yesterday's low there are more shorts to cover"),
 (27, "GEN-261023-02", "DIP", "emaDiff_chg3", ("ret3_atr", -1), "A small dip in a very volatile stock on a broadly green afternoon is bought.", "a deeper dip leaves more to recover"),
 (28, "GEN-261029-07", "BOUNCE", "upper_wick", ("day_vs_prev_range", -1), "A quiet stock is rejected late in a falling market and catches up with it.", "the quieter it was, the more catching up is left"),
 (29, "GEN-261022-10", "BOUNCE", "emaDiff_chg3", ("or_low_dist_atr", 1), "A sharp rebound in a weak market returns towards where it started.", "a taller rebound has more to give back"),
 (30, "RW5", "TRAPPED", "rsi5_pop", ("gap/atr", -1), "A gapped-down stock with net selling pops; trapped holders sell into it.", "a bigger gap down traps more holders"),
]
TRUNC = {1, 4, 5, 9, 10, 11, 12, 14, 16, 19, 20, 22, 26, 27, 28, 29, 30, 7}   # the dose is itself a condition of the rule: T1b drops that cut
NOT_TESTABLE = {21: "its stop (09:30-10:30 high) and its 09:35-09:45 trigger bars are not in the panel"}
