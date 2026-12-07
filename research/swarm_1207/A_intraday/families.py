"""SWARM_1207 lane A (intraday price-path) - pre-registered trigger families. Educational only - not financial advice.
Every trigger uses point-in-time snapshot columns only (known at decision time t). Derived columns are built in add_cols.
Each trigger is scored for side +1 and -1 on 4 outcome configs: (rod,dir) (60,dir) (d1,dir) (rod,touch05)  -> 8 configs.
Family F22 (layers) adds 4 standard layers on each family's best T3 config (same side / horizon / outcome) -> 1 config each."""
import numpy as np

ETFS = {"SPY", "QQQ", "IWM", "DIA", "XLF", "XLE", "XLK", "TQQQ", "SQQQ", "SMH", "GLD", "TLT", "XLV", "XLI", "XLY",
        "XLP", "XLU", "XLB", "ARKK", "SOXL", "UVXY", "KRE", "XBI", "IYR", "GDX", "EEM", "HYG", "EFA", "EWZ", "FXI",
        "SLV", "USO", "XOP", "SPXL", "SPXS", "TNA", "TZA", "UPRO", "SDS", "SH", "SSO", "QLD", "PSQ", "SOXS", "LABU",
        "LABD", "VXX", "IEF", "LQD", "TSLL", "NVDL", "MDY", "VTI", "VOO", "IVV", "XRT", "XHB", "ITB", "JETS", "OIH",
        "KWEB", "FAS", "FAZ", "TECL", "FNGU", "BITO", "IBIT", "UNG", "SVXY"}

OUTCOMES = [("rod", "dir"), ("60", "dir"), ("d1", "dir"), ("rod", "touch05")]
SIDES = [1, -1]


def add_cols(P):
    P = P.copy()
    a = P.atr / P.px
    P["r60_pct"] = P.r60_atr * a
    P["r30_pct"] = P.r30_atr * a
    P["rs_spy"] = P.r_pc_pct - P.spy_r_pc_pct
    # prior-day high / low from prior close, range and close position (all known at the open)
    pdh = P.pc + (1 - P.pd_clpos) * P.pd_range_atr * P.atr
    pdl = P.pc - P.pd_clpos * P.pd_range_atr * P.atr
    P["px_pdh_atr"] = (P.px - pdh) / P.atr
    P["px_pdl_atr"] = (P.px - pdl) / P.atr
    P["hi_pdh_atr"] = P.px_pdh_atr + P.hod_atr   # today's high vs prior-day high
    P["lo_pdl_atr"] = P.px_pdl_atr - P.lod_atr   # today's low vs prior-day low
    P["hi_orh_atr"] = P.orh_atr + P.hod_atr      # today's high vs 09:30-10:00 high
    P["lo_orl_atr"] = P.orl_atr - P.lod_atr      # today's low vs 09:30-10:00 low
    for k in (10, 50, 100):
        lvl = np.round(P.px / k) * k
        P[f"rd{k}_atr"] = (P.px - lvl) / P.atr   # signed distance to the nearest $k level
    P["is_etf"] = P.symbol.astype(str).isin(ETFS)
    return P


def _rng(col, lo, hi):
    return lambda P: (P[col] >= lo) & (P[col] < hi)


def fam():
    """list of (family, mechanism, [(trig_id, desc, tod, fn(P)->mask, universe 'all'|'etf')])"""
    F = []
    # F01 owner shape: % move over the last 60 min
    bins = [(-0.02, -0.01, "fell 1-2%"), (-0.01, -0.005, "fell 0.5-1%"), (-0.005, -0.0025, "fell 0.25-0.5%"),
            (0.0025, 0.005, "rose 0.25-0.5%"), (0.005, 0.01, "rose 0.5-1%"), (0.01, 0.02, "rose 1-2%")]
    T = []
    for tod, lab in ((1100, "10:00-11:00"), (1200, "11:00-12:00"), (1400, "13:00-14:00")):
        for lo, hi, d in bins:
            T.append((f"F01_{tod}_{int(lo*1e4)}_{int(hi*1e4)}", f"{d} between {lab}", tod, _rng("r60_pct", lo, hi), "all"))
    F.append(("F01_move_pct_60m", "Hourly % moves either keep going (order-flow momentum) or snap back (liquidity-driven overshoot); owner's own shape.", T))
    T = []
    for tod in (1100, 1300, 1500):
        for lo, hi in ((-9, -1), (-1, -0.5), (0.5, 1), (1, 9)):
            T.append((f"F02_{tod}_{lo}_{hi}", f"last-60-min move {lo}..{hi} ATR at {tod}", tod, _rng("r60_atr", lo, hi), "all"))
    F.append(("F02_move_atr_60m", "Volatility-scaled hourly moves: large moves relative to a name's own range carry information (momentum) or exhaustion.", T))
    T = []
    for lo, hi in ((-9, -1), (-1, -0.5), (-0.5, -0.25), (0.25, 0.5), (0.5, 1), (1, 9)):
        T.append((f"F03_{lo}_{hi}", f"09:30-10:00 move {lo}..{hi} ATR from the open", 1000, _rng("r_open_atr", lo, hi), "all"))
    F.append(("F03_open_drive", "The first 30 min shows where institutional demand is; strong open drives persist, weak ones fade.", T))
    T = []
    for tod in (1030, 1100):
        T += [(f"F04_{tod}_brkup", "above 10:00 OR high by 0-0.25 ATR", tod, lambda P: (P.orh_atr > 0) & (P.orh_atr < 0.25), "all"),
              (f"F04_{tod}_brkup_strong", "above 10:00 OR high by >= 0.25 ATR", tod, lambda P: (P.orh_atr >= 0.25) & np.isfinite(P.orh_atr), "all"),
              (f"F04_{tod}_brkdn", "below 10:00 OR low by 0-0.25 ATR", tod, lambda P: (P.orl_atr < 0) & (P.orl_atr > -0.25), "all"),
              (f"F04_{tod}_brkdn_strong", "below 10:00 OR low by >= 0.25 ATR", tod, lambda P: (P.orl_atr <= -0.25) & np.isfinite(P.orl_atr), "all"),
              (f"F04_{tod}_failup", "broke OR high by >= 0.1 ATR, now back below it", tod, lambda P: (P.hi_orh_atr >= 0.1) & (P.orh_atr < 0), "all"),
              (f"F04_{tod}_faildn", "broke OR low by >= 0.1 ATR, now back above it", tod, lambda P: (P.lo_orl_atr <= -0.1) & (P.orl_atr > 0), "all")]
    F.append(("F04_opening_range", "Opening-range breaks mark a shift in who controls the auction; failed breaks trap breakout traders who then exit.", T))
    T = []
    for tod in (1030, 1200, 1400):
        T += [(f"F05_{tod}_ext_up", "> +0.5 ATR above VWAP", tod, lambda P: P.vwap_atr > 0.5, "all"),
              (f"F05_{tod}_ext_dn", "< -0.5 ATR below VWAP", tod, lambda P: P.vwap_atr < -0.5, "all"),
              (f"F05_{tod}_reclaim", "gapped down >= 0.3 ATR, now above open and VWAP", tod, lambda P: (P.gap_atr <= -0.3) & (P.r_open_atr > 0) & (P.vwap_atr > 0), "all"),
              (f"F05_{tod}_loss", "gapped up >= 0.3 ATR, now below open and VWAP", tod, lambda P: (P.gap_atr >= 0.3) & (P.r_open_atr < 0) & (P.vwap_atr < 0), "all")]
    F.append(("F05_vwap", "VWAP is the day's average institutional price; holding / reclaiming it shows buyers absorbing, losing it shows distribution.", T))
    T = []
    for tod in (1030, 1100):
        T += [(f"F06_{tod}_newhigh", "high of day made in the last 5 min, range >= 0.5 ATR", tod, lambda P: (P.min_hod <= 5) & (P.rng_atr >= 0.5), "all"),
              (f"F06_{tod}_newlow", "low of day made in the last 5 min, range >= 0.5 ATR", tod, lambda P: (P.min_lod <= 5) & (P.rng_atr >= 0.5), "all"),
              (f"F06_{tod}_earlytop", "high of day set >= 45 min ago, price in lower half of range", tod, lambda P: (P.min_hod >= 45) & (P.pos < 0.5) & (P.rng_atr >= 0.5), "all"),
              (f"F06_{tod}_earlybot", "low of day set >= 45 min ago, price in upper half of range", tod, lambda P: (P.min_lod >= 45) & (P.pos > 0.5) & (P.rng_atr >= 0.5), "all")]
    F.append(("F06_hod_lod_timing", "An early extreme that holds for 45+ minutes often marks the day's high/low (reversal days); fresh extremes show momentum.", T))
    T = []
    for tod in (1200, 1300, 1400):
        T += [(f"F07_{tod}_trendup", "near the high (pos > 0.85) on a wide range (>= 1 ATR)", tod, lambda P: (P.pos > 0.85) & (P.rng_atr >= 1), "all"),
              (f"F07_{tod}_trenddn", "near the low (pos < 0.15) on a wide range (>= 1 ATR)", tod, lambda P: (P.pos < 0.15) & (P.rng_atr >= 1), "all")]
    F.append(("F07_trend_day", "Trend days close near their extreme: a stock pinned at its high/low on a wide range by midday tends to finish there.", T))
    T = []
    for tod in (1000, 1030):
        T += [(f"F08_{tod}_gu_extend", "gap up >= 1%, still above the open", tod, lambda P: (P.gap_pct >= 0.01) & (P.r_open_pct > 0), "all"),
              (f"F08_{tod}_gu_half", "gap up >= 1%, 40-90% of the gap filled", tod, lambda P: (P.gap_pct >= 0.01) & (-P.r_open_pct / P.gap_pct >= 0.4) & (-P.r_open_pct / P.gap_pct < 0.9), "all"),
              (f"F08_{tod}_gu_filled", "gap up >= 1%, gap fully filled (below prior close)", tod, lambda P: (P.gap_pct >= 0.01) & (P.r_pc_pct < 0), "all"),
              (f"F08_{tod}_gd_extend", "gap down >= 1%, still below the open", tod, lambda P: (P.gap_pct <= -0.01) & (P.r_open_pct < 0), "all"),
              (f"F08_{tod}_gd_half", "gap down >= 1%, 40-90% of the gap filled", tod, lambda P: (P.gap_pct <= -0.01) & (-P.r_open_pct / P.gap_pct >= 0.4) & (-P.r_open_pct / P.gap_pct < 0.9), "all"),
              (f"F08_{tod}_gd_filled", "gap down >= 1%, gap fully filled (above prior close)", tod, lambda P: (P.gap_pct <= -0.01) & (P.r_pc_pct > 0), "all")]
    F.append(("F08_gap_fill", "Gaps that start filling early tend to keep filling (overnight overreaction); gaps that extend are information-driven.", T))
    T = []
    for tod in (1300, 1400):
        T += [(f"F09_{tod}_up_pullback", "up >= 0.5 ATR from open, last hour down >= 0.3 ATR", tod, lambda P: (P.r_open_atr >= 0.5) & (P.r60_atr <= -0.3), "all"),
              (f"F09_{tod}_up_pullback_big", "up >= 1 ATR from open, last hour down >= 0.5 ATR", tod, lambda P: (P.r_open_atr >= 1) & (P.r60_atr <= -0.5), "all"),
              (f"F09_{tod}_dn_bounce", "down >= 0.5 ATR from open, last hour up >= 0.3 ATR", tod, lambda P: (P.r_open_atr <= -0.5) & (P.r60_atr >= 0.3), "all"),
              (f"F09_{tod}_dn_bounce_big", "down >= 1 ATR from open, last hour up >= 0.5 ATR", tod, lambda P: (P.r_open_atr <= -1) & (P.r60_atr >= 0.5), "all")]
    F.append(("F09_midday_reversal", "Midday counter-moves after a morning trend are either profit-taking (trend resumes) or a real turn (lunch reversal).", T))
    T = [(f"F10_1500_{n}", d, 1500, f, "all") for n, d, f in (
        ("up03", "14:00-15:00 up 0.3-0.6 ATR", lambda P: (P.r60_atr >= 0.3) & (P.r60_atr < 0.6)),
        ("up06", "14:00-15:00 up >= 0.6 ATR", lambda P: P.r60_atr >= 0.6),
        ("dn03", "14:00-15:00 down 0.3-0.6 ATR", lambda P: (P.r60_atr <= -0.3) & (P.r60_atr > -0.6)),
        ("dn06", "14:00-15:00 down >= 0.6 ATR", lambda P: P.r60_atr <= -0.6),
        ("up_day_up", "up >= 0.5 ATR on the day and 14:00-15:00 up >= 0.3 ATR", lambda P: (P.r_open_atr >= 0.5) & (P.r60_atr >= 0.3)),
        ("dn_day_dn", "down >= 0.5 ATR on the day and 14:00-15:00 down >= 0.3 ATR", lambda P: (P.r_open_atr <= -0.5) & (P.r60_atr <= -0.3)),
        ("up_day_dn", "up >= 0.5 ATR on the day, 14:00-15:00 down >= 0.3 ATR", lambda P: (P.r_open_atr >= 0.5) & (P.r60_atr <= -0.3)),
        ("dn_day_up", "down >= 0.5 ATR on the day, 14:00-15:00 up >= 0.3 ATR", lambda P: (P.r_open_atr <= -0.5) & (P.r60_atr >= 0.3)))]
    F.append(("F10_late_momentum", "Late-day flows (index rebalancing, MOC imbalances, short covering) extend the afternoon move into the close.", T))
    T = []
    for tod in (1030, 1200):
        T += [(f"F11_{tod}_rs_p2", "outperforming SPY by >= 2% since prior close", tod, lambda P: P.rs_spy >= 0.02, "all"),
              (f"F11_{tod}_rs_p1", "outperforming SPY by 1-2%", tod, lambda P: (P.rs_spy >= 0.01) & (P.rs_spy < 0.02), "all"),
              (f"F11_{tod}_rs_m1", "underperforming SPY by 1-2%", tod, lambda P: (P.rs_spy <= -0.01) & (P.rs_spy > -0.02), "all"),
              (f"F11_{tod}_rs_m2", "underperforming SPY by >= 2%", tod, lambda P: P.rs_spy <= -0.02, "all"),
              (f"F11_{tod}_strong_weak_tape", "SPY down >= 0.5%, stock up and >= 1% better than SPY", tod, lambda P: (P.spy_r_pc_pct <= -0.005) & (P.r_pc_pct > 0) & (P.rs_spy >= 0.01), "all"),
              (f"F11_{tod}_weak_strong_tape", "SPY up >= 0.5%, stock down and >= 1% worse than SPY", tod, lambda P: (P.spy_r_pc_pct >= 0.005) & (P.r_pc_pct < 0) & (P.rs_spy <= -0.01), "all")]
    F.append(("F11_rel_strength", "Relative strength vs the market reveals stock-specific demand that persists (institutional accumulation over the day).", T))
    T = []
    for tod in (1000, 1030):
        T += [(f"F12_{tod}_rv3_up", "volume >= 3x normal so far, up from open", tod, lambda P: (P.rvol_t >= 3) & (P.r_open_atr > 0), "all"),
              (f"F12_{tod}_rv3_dn", "volume >= 3x normal so far, down from open", tod, lambda P: (P.rvol_t >= 3) & (P.r_open_atr < 0), "all"),
              (f"F12_{tod}_rv2_up", "volume 2-3x normal, up >= 0.25 ATR from open", tod, lambda P: (P.rvol_t >= 2) & (P.rvol_t < 3) & (P.r_open_atr >= 0.25), "all"),
              (f"F12_{tod}_rv2_dn", "volume 2-3x normal, down >= 0.25 ATR from open", tod, lambda P: (P.rvol_t >= 2) & (P.rvol_t < 3) & (P.r_open_atr <= -0.25), "all"),
              (f"F12_{tod}_rvlo_up", "volume < 0.6x normal, up >= 0.25 ATR from open", tod, lambda P: (P.rvol_t < 0.6) & (P.r_open_atr >= 0.25), "all"),
              (f"F12_{tod}_rvlo_dn", "volume < 0.6x normal, down >= 0.25 ATR from open", tod, lambda P: (P.rvol_t < 0.6) & (P.r_open_atr <= -0.25), "all")]
    F.append(("F12_volume_surge", "Moves on heavy early volume reflect real information/flow and persist; moves on thin volume are noise and fade.", T))
    T = []
    for tod in (1000, 1030):
        T += [(f"F13_{tod}_nr7_up", "yesterday NR7, now above prior-day high", tod, lambda P: (P.nr7 == 1) & (P.px_pdh_atr > 0), "all"),
              (f"F13_{tod}_nr7_dn", "yesterday NR7, now below prior-day low", tod, lambda P: (P.nr7 == 1) & (P.px_pdl_atr < 0), "all"),
              (f"F13_{tod}_tiny_up", "prior range < 0.6 ATR, now above prior-day high", tod, lambda P: (P.pd_range_atr < 0.6) & (P.px_pdh_atr > 0), "all"),
              (f"F13_{tod}_tiny_dn", "prior range < 0.6 ATR, now below prior-day low", tod, lambda P: (P.pd_range_atr < 0.6) & (P.px_pdl_atr < 0), "all")]
    F.append(("F13_nr7_breakout", "Volatility contraction precedes expansion; the first break of a narrow day shows the direction of the expansion.", T))
    T = []
    for tod in (1030, 1100, 1200):
        T += [(f"F14_{tod}_pdh_fail", "traded above prior-day high by >= 0.1 ATR, now back below it", tod, lambda P: (P.hi_pdh_atr >= 0.1) & (P.px_pdh_atr < 0), "all"),
              (f"F14_{tod}_pdh_hold", ">= 0.25 ATR above prior-day high", tod, lambda P: P.px_pdh_atr >= 0.25, "all"),
              (f"F14_{tod}_pdl_fail", "traded below prior-day low by >= 0.1 ATR, now back above it", tod, lambda P: (P.lo_pdl_atr <= -0.1) & (P.px_pdl_atr > 0), "all"),
              (f"F14_{tod}_pdl_hold", ">= 0.25 ATR below prior-day low", tod, lambda P: P.px_pdl_atr <= -0.25, "all")]
    F.append(("F14_prior_day_levels", "Prior-day high/low are widely watched levels; failed breaks trap traders (reversal), clean breaks attract follow-through.", T))
    T = []
    for tod in (1100, 1300):
        T += [(f"F15_{tod}_above10", "0-0.15 ATR above a $10 level (price >= $20)", tod, lambda P: (P.rd10_atr >= 0) & (P.rd10_atr < 0.15) & (P.px >= 20), "all"),
              (f"F15_{tod}_below10", "0-0.15 ATR below a $10 level (price >= $20)", tod, lambda P: (P.rd10_atr < 0) & (P.rd10_atr > -0.15) & (P.px >= 20), "all"),
              (f"F15_{tod}_above100", "0-0.3 ATR above a $50/$100 level (price >= $40)", tod, lambda P: (((P.rd50_atr >= 0) & (P.rd50_atr < 0.3)) | ((P.rd100_atr >= 0) & (P.rd100_atr < 0.3))) & (P.px >= 40), "all"),
              (f"F15_{tod}_below100", "0-0.3 ATR below a $50/$100 level (price >= $40)", tod, lambda P: (((P.rd50_atr < 0) & (P.rd50_atr > -0.3)) | ((P.rd100_atr < 0) & (P.rd100_atr > -0.3))) & (P.px >= 40), "all")]
    F.append(("F15_round_numbers", "Resting orders cluster at round prices, acting as support just above and resistance just below.", T))
    T = []
    for tod in (1100, 1400):
        T += [(f"F16_{tod}_push_up", "persistent push up: last 30 and 60 min up (>= 0.2 / 0.3 ATR) and at the high", tod, lambda P: (P.r30_atr >= 0.2) & (P.r60_atr >= 0.3) & (P.hod_atr <= 0.05), "all"),
              (f"F16_{tod}_push_dn", "persistent push down: last 30 and 60 min down and at the low", tod, lambda P: (P.r30_atr <= -0.2) & (P.r60_atr <= -0.3) & (P.lod_atr <= 0.05), "all"),
              (f"F16_{tod}_stall_up", "up >= 0.3 ATR over 60 min but flat/down last 30 (stall)", tod, lambda P: (P.r60_atr >= 0.3) & (P.r30_atr <= 0), "all"),
              (f"F16_{tod}_stall_dn", "down >= 0.3 ATR over 60 min but flat/up last 30 (stall)", tod, lambda P: (P.r60_atr <= -0.3) & (P.r30_atr >= 0), "all")]
    F.append(("F16_persistence_proxy", "Steady one-way pressure (proxy for consecutive same-direction bars) signals a patient buyer/seller still working; a stall signals they are done.", T))
    T = []
    for tod in (1030, 1200):
        T += [(f"F17_{tod}_losestreak_up", ">= 3 down closes in a row, today up >= 0.3 ATR from open", tod, lambda P: (P.streak <= -3) & (P.r_open_atr >= 0.3), "all"),
              (f"F17_{tod}_winstreak_dn", ">= 3 up closes in a row, today down >= 0.3 ATR from open", tod, lambda P: (P.streak >= 3) & (P.r_open_atr <= -0.3), "all"),
              (f"F17_{tod}_r5dn_up", "down >= 8% over 5 days, today up >= 0.3 ATR from open", tod, lambda P: (P.r5_pct <= -0.08) & (P.r_open_atr >= 0.3), "all"),
              (f"F17_{tod}_r20up_dn", "up >= 20% over 20 days, today down >= 0.3 ATR from open", tod, lambda P: (P.r20_pct >= 0.20) & (P.r_open_atr <= -0.3), "all")]
    F.append(("F17_multiday_turn", "Intraday turns against a multi-day run show the run's exhaustion (short-term mean reversion over days).", T))
    T = []
    for tod in (1030, 1200):
        T += [(f"F18_{tod}_laggard_strong", "breadth above VWAP >= 70%, stock below VWAP by >= 0.2 ATR", tod, lambda P: (P.br_vwap >= 0.7) & (P.vwap_atr <= -0.2), "all"),
              (f"F18_{tod}_leader_weak", "breadth above VWAP <= 30%, stock above VWAP by >= 0.2 ATR", tod, lambda P: (P.br_vwap <= 0.3) & (P.vwap_atr >= 0.2), "all"),
              (f"F18_{tod}_spy_up_stock_up", "SPY and stock both >= 0.3 ATR above VWAP", tod, lambda P: (P.spy_vwap_atr >= 0.3) & (P.vwap_atr >= 0.3), "all"),
              (f"F18_{tod}_spy_dn_stock_dn", "SPY and stock both >= 0.3 ATR below VWAP", tod, lambda P: (P.spy_vwap_atr <= -0.3) & (P.vwap_atr <= -0.3), "all")]
    F.append(("F18_breadth_divergence", "A stock fighting the whole market's direction either has a strong private reason (persists) or catches up later.", T))
    T = [(f"F19_{n}", d, tod, f, "etf") for n, d, tod, f in (
        ("1000_up", "ETF up >= 0.5 ATR 09:30-10:00", 1000, lambda P: P.r_open_atr >= 0.5),
        ("1000_dn", "ETF down >= 0.5 ATR 09:30-10:00", 1000, lambda P: P.r_open_atr <= -0.5),
        ("1100_up", "ETF up >= 0.4 ATR 10:00-11:00", 1100, lambda P: P.r60_atr >= 0.4),
        ("1100_dn", "ETF down >= 0.4 ATR 10:00-11:00", 1100, lambda P: P.r60_atr <= -0.4),
        ("1400_up", "ETF up >= 0.3 ATR 13:00-14:00", 1400, lambda P: P.r60_atr >= 0.3),
        ("1400_dn", "ETF down >= 0.3 ATR 13:00-14:00", 1400, lambda P: P.r60_atr <= -0.3),
        ("1030_gd_reclaim", "ETF gapped down >= 0.3 ATR, back above open and VWAP at 10:30", 1030, lambda P: (P.gap_atr <= -0.3) & (P.r_open_atr > 0) & (P.vwap_atr > 0)),
        ("1030_gu_loss", "ETF gapped up >= 0.3 ATR, below open and VWAP at 10:30", 1030, lambda P: (P.gap_atr >= 0.3) & (P.r_open_atr < 0) & (P.vwap_atr < 0)))]
    F.append(("F19_index_etf", "Index/sector ETFs move on macro flows; dealer hedging and rebalancing create intraday continuation or reversion in them.", T))
    T = []
    for tod in (1100, 1300):
        T += [(f"F20_{tod}_wide_top", "range >= 1.5 ATR already, price in top 10%", tod, lambda P: (P.rng_atr >= 1.5) & (P.pos >= 0.9), "all"),
              (f"F20_{tod}_wide_bot", "range >= 1.5 ATR already, price in bottom 10%", tod, lambda P: (P.rng_atr >= 1.5) & (P.pos <= 0.1), "all"),
              (f"F20_{tod}_ext_up", ">= 2 ATR above prior close", tod, lambda P: P.r_pc_atr >= 2, "all"),
              (f"F20_{tod}_ext_dn", ">= 2 ATR below prior close", tod, lambda P: P.r_pc_atr <= -2, "all")]
    F.append(("F20_exhaustion", "Moves already far beyond a normal day's range exhaust the available liquidity and tend to stall or revert.", T))
    T = []
    for lo, hi, d in ((-0.01, -0.005, "0.5-1%"), (-0.02, -0.01, "1-2%")):
        base = _rng("r60_pct", lo, hi)
        for n, dd, g in (("plain", "", lambda P: P.px > 0), ("abvvwap", ", still above VWAP", lambda P: P.vwap_atr > 0),
                         ("spydn", ", SPY below its open", lambda P: P.spy_r_open_atr < 0),
                         ("spyup", ", SPY above its open", lambda P: P.spy_r_open_atr > 0),
                         ("hivol", ", heavy volume (rvol >= 1.5)", lambda P: P.rvol_t >= 1.5),
                         ("uptrend", ", up >= 5% over 20 days", lambda P: P.r20_pct >= 0.05)):
            T.append((f"F21_{int(-lo*1e3)}_{n}", f"fell {d} between 10:00 and 11:00{dd}", 1100, (lambda b, g: lambda P: b(P) & g(P))(base, g), "all"))
    F.append(("F21_owner_fall_10_11", "Owner's example: a 10:00-11:00 drop in a stock that is otherwise strong (above VWAP, up-trend, market up) is a liquidity dip that tends to recover by the close.", T))
    return F


LAYERS = [
    ("mkt", "market aligned: SPY on the side's side of VWAP", lambda P, s: s * P.spy_vwap_atr > 0),
    ("rvol", "heavy volume so far (rvol >= 1.5)", lambda P, s: P.rvol_t >= 1.5),
    ("vwap", "stock on the side's side of VWAP", lambda P, s: s * P.vwap_atr > 0),
    ("trend", "20-day trend aligned with the side", lambda P, s: s * P.r20_pct > 0),
]
