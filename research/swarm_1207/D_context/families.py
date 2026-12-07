"""Lane D families: trigger definitions (exactly what is scored). Educational only - not financial advice.
Each trigger: (family, pid, desc, tod, mode, fn(P) -> bool mask). tod 1600 = daily-close panel.
mode: 'xs'  = cross-sectional stock trigger, harness day-matched z (same date + slot base);
      'idx' = market-level trigger scored on SPY / QQQ / IWM rows, z = day-clustered t of (hit - slot base)
              (day-matching is degenerate when every name on the day shares the trigger);
      'stk' = market-level trigger scored on all single stocks (ETFs removed), z as in 'idx'."""
import numpy as np

# thresholds frozen BEFORE scoring (fixed numbers; the T3-quantile ones were read off T3 1000-slot rows only)
DISP_HI, DISP_LO = 0.395, 0.252          # T3 per-day q85 / q15 of the 10:00 cross-sectional sd of r_open_atr
SPYRNG_HI, SPYRNG_LO = 0.386, 0.268      # T3 per-day terciles of SPY 10:00 range in ATR
VOL_LO, VOL_HI = 0.009, 0.016            # SPY ATR14 % of price through yesterday (VIX proxy)

FAM = {
 "D00_size_control": "POSITIVE CONTROL (range, not direction): a busy first 30 min (wide range / heavy volume) means a wider rest of day; quiet means narrower - volatility clusters.",
 "D01_spy_first30": "SPY's 09:30-10:00 drive (decision 10:00, after the 09:50 anchor) shows overnight/early institutional flow that may persist (momentum) or exhaust (reversal) for the index and the average stock.",
 "D02_qqq_spy_div": "Tech leading/lagging the broad index signals risk appetite; the laggard index may catch up or the leader may fade.",
 "D03_breadth_extreme": "When >= 80% (<= 20%) of names are above their open/VWAP, the tape is one-sided; one-sided tapes trend (institutional programs) or mean-revert (exhaustion).",
 "D04_breadth_divergence": "Index up on narrow breadth (few names participating) is fragile; index down with broad strength underneath is a hidden bid.",
 "D05_sector_laggard": "Sector flows move members together; a member lagging (leading) its sector ETF tends to catch up (give back) as arbitrage/basket flow reaches it.",
 "D06_semis_lead": "Semis are the market's high-beta risk barometer; SMH outperforming SPY early signals risk-on flow that spreads; semis members lagging SMH catch up.",
 "D07_rates_tlt": "Big bond moves (TLT) reprice rate-sensitive sectors (utilities/REITs with bonds, banks against) and equity duration; the repricing may continue through the day.",
 "D08_oil_energy": "Large oil moves (XLE as oil proxy; USO is missing from the 2021-24 caches) push energy members and the index; follow-through is the hypothesis.",
 "D09_gold_riskoff": "Gold up while stocks fall is a risk-off signature (flight to safety) that tends to persist intraday; the reverse is risk-on.",
 "D10_beta_x_market": "On up (down) tapes, high-beta names should keep outperforming (underperforming) low-beta ones; a high-beta name lagging an up tape may catch up.",
 "D11_day_of_week": "Calendar flows (Monday weakness, Friday positioning, weekly fund flows) create small day-of-week drifts.",
 "D12_turn_of_month": "Pension/401k inflows and rebalancing concentrate at the turn of the month (last 2 / first 3 sessions), lifting stocks.",
 "D13_opex": "Option-expiry dealer hedging pins prices into opex and unpins after (post-opex Monday / week after), shifting drift and range.",
 "D14_holidays": "Pre-holiday sessions show a well-known positive drift (light volume, short covering); post-holiday sessions are mixed.",
 "D15_prior_trend_gap": "A big prior day or 5-day move followed by a gap the other way tests whether the trend resumes (gap fill) or the gap wins.",
 "D16_vol_regime": "In high-volatility regimes morning moves overshoot and reverse; in calm regimes they trend (VIX proxy = SPY ATR %).",
 "D17_index_extreme": "SPY closing at a 20-day high (low) or after a 3% 5-day move: short-term index mean reversion vs breakout momentum.",
 "D18_dispersion": "High cross-sectional dispersion with a flat index = correlation breakdown (stock-specific news days): stock moves persist; low dispersion = macro days where stock moves revert to the index.",
 "D19_monday_after_big_friday": "A big Friday move carries weekend risk; Monday either continues (news digestion) or reverses (weekend de-risking unwinds).",
 "D20_rs_vs_tape": "A stock green on a red tape (red on a green tape) shows real buyers (sellers); relative strength persists into the close.",
 "D21_late_index_state": "A strong index trend by 13:00/15:00 continues into the close (trend-day / MOC imbalance) and possibly overnight.",
 "D22_layers": "Stacking: the strongest T3 single conditions combined with market alignment, breadth alignment or a high-vol regime should sharpen the edge if the parts are real.",
}


def T(f, pid, desc, tod, mode, fn):
    return dict(family=f, pid=pid, desc=desc, tod=tod, mode=mode, fn=fn)


def spy(P, k="r_open_atr"):
    return P[f"x_SPY_{k}"]


def triggers():
    L = []
    f = "D01_spy_first30"
    for lo, hi, nm in [(0.4, 9, "SPY up >= 0.4 ATR from open"), (0.15, 0.4, "SPY up 0.15-0.4 ATR"),
                       (-0.4, -0.15, "SPY down 0.15-0.4 ATR"), (-9, -0.4, "SPY down >= 0.4 ATR")]:
        for m in ("idx", "stk"):
            L.append(T(f, f"D01_{lo}_{hi}_{m}", f"10:00: {nm}", 1000, m, lambda P, lo=lo, hi=hi: spy(P).between(lo, hi)))
    for m in ("idx", "stk"):
        L.append(T(f, f"D01_upbelowvwap_{m}", "10:00: SPY above open but below VWAP (fading drive)", 1000, m,
                   lambda P: (spy(P) > 0.1) & (spy(P, "vwap_atr") < 0)))
        L.append(T(f, f"D01_dnabovevwap_{m}", "10:00: SPY below open but above VWAP (recovering)", 1000, m,
                   lambda P: (spy(P) < -0.1) & (spy(P, "vwap_atr") > 0)))
    f = "D02_qqq_spy_div"
    for tod in (1000, 1100):
        L.append(T(f, f"D02_qqqlead_{tod}", f"{tod}: QQQ leads SPY by >= 0.25 ATR from the open", tod, "idx",
                   lambda P: P.x_QQQ_r_open_atr - spy(P) >= 0.25))
        L.append(T(f, f"D02_qqqlag_{tod}", f"{tod}: QQQ lags SPY by >= 0.25 ATR", tod, "idx",
                   lambda P: P.x_QQQ_r_open_atr - spy(P) <= -0.25))
    f = "D03_breadth_extreme"
    for tod in (1000, 1100, 1300):
        for col in ("br_open", "br_vwap"):
            L.append(T(f, f"D03_{col}_hi_{tod}", f"{tod}: >= 80% of names above their {col[3:]}", tod, "idx",
                       lambda P, c=col: P[c] >= 0.8))
            L.append(T(f, f"D03_{col}_lo_{tod}", f"{tod}: <= 20% of names above their {col[3:]}", tod, "idx",
                       lambda P, c=col: P[c] <= 0.2))
    f = "D04_breadth_divergence"
    for tod in (1000, 1300):
        L.append(T(f, f"D04_narrowrally_{tod}", f"{tod}: SPY up >= 0.2 ATR but <= 45% of names above open", tod, "idx",
                   lambda P: (spy(P) >= 0.2) & (P.br_open <= 0.45)))
        L.append(T(f, f"D04_hiddenbid_{tod}", f"{tod}: SPY down >= 0.2 ATR but >= 55% of names above open", tod, "idx",
                   lambda P: (spy(P) <= -0.2) & (P.br_open >= 0.55)))
    f = "D05_sector_laggard"
    for tod in (1000, 1100, 1300):
        L.append(T(f, f"D05_secup_laggard_{tod}", f"{tod}: sector ETF up >= 0.5 ATR, member at/below its open", tod, "xs",
                   lambda P: (P.sec_r_open_atr >= 0.5) & (P.r_open_atr <= 0)))
        L.append(T(f, f"D05_secdn_leader_{tod}", f"{tod}: sector ETF down >= 0.5 ATR, member at/above its open", tod, "xs",
                   lambda P: (P.sec_r_open_atr <= -0.5) & (P.r_open_atr >= 0)))
        L.append(T(f, f"D05_resid_lo_{tod}", f"{tod}: member trails its sector ETF by >= 0.75 ATR", tod, "xs",
                   lambda P: (P.r_open_atr - P.sec_r_open_atr) <= -0.75))
        L.append(T(f, f"D05_resid_hi_{tod}", f"{tod}: member beats its sector ETF by >= 0.75 ATR", tod, "xs",
                   lambda P: (P.r_open_atr - P.sec_r_open_atr) >= 0.75))
    f = "D06_semis_lead"
    for tod in (1000, 1100):
        L.append(T(f, f"D06_smhlead_{tod}", f"{tod}: SMH beats SPY by >= 0.4 ATR from the open", tod, "idx",
                   lambda P: P.x_SMH_r_open_atr - spy(P) >= 0.4))
        L.append(T(f, f"D06_smhlag_{tod}", f"{tod}: SMH trails SPY by >= 0.4 ATR", tod, "idx",
                   lambda P: P.x_SMH_r_open_atr - spy(P) <= -0.4))
        L.append(T(f, f"D06_memlag_{tod}", f"{tod}: semis member trails SMH by >= 0.5 ATR", tod, "xs",
                   lambda P: (P.sector == "SMH") & (P.r_open_atr - P.x_SMH_r_open_atr <= -0.5)))
        L.append(T(f, f"D06_memlead_{tod}", f"{tod}: semis member beats SMH by >= 0.5 ATR", tod, "xs",
                   lambda P: (P.sector == "SMH") & (P.r_open_atr - P.x_SMH_r_open_atr >= 0.5)))
    f = "D07_rates_tlt"
    for tod in (1000, 1300):
        for sgn, nm in ((1, "TLT up >= 0.8% (yields down)"), (-1, "TLT down >= 0.8% (yields up)")):
            cond = (lambda P, s=sgn: P.x_TLT_r_pc_pct * s >= 0.008)
            L.append(T(f, f"D07_tlt{sgn:+d}_ratesens_{tod}", f"{tod}: {nm}; utilities / REIT members", tod, "xs",
                       lambda P, c=cond: c(P) & P.sector.isin(["XLU", "XLRE"])))
            L.append(T(f, f"D07_tlt{sgn:+d}_banks_{tod}", f"{tod}: {nm}; financials members", tod, "xs",
                       lambda P, c=cond: c(P) & (P.sector == "XLF")))
            L.append(T(f, f"D07_tlt{sgn:+d}_idx_{tod}", f"{tod}: {nm}; index", tod, "idx", cond))
    f = "D08_oil_energy"
    for tod in (1000, 1300):
        for sgn, nm in ((1, "XLE up >= 1.5% vs prior close"), (-1, "XLE down >= 1.5%")):
            cond = (lambda P, s=sgn: P.x_XLE_r_pc_pct * s >= 0.015)
            L.append(T(f, f"D08_xle{sgn:+d}_members_{tod}", f"{tod}: {nm}; energy members", tod, "xs",
                       lambda P, c=cond: c(P) & (P.sector == "XLE")))
            L.append(T(f, f"D08_xle{sgn:+d}_idx_{tod}", f"{tod}: {nm}; index", tod, "idx", cond))
    f = "D09_gold_riskoff"
    for tod in (1000, 1300):
        L.append(T(f, f"D09_riskoff_{tod}", f"{tod}: GLD up >= 1% while SPY down >= 0.5% vs prior close", tod, "idx",
                   lambda P: (P.x_GLD_r_pc_pct >= 0.01) & (spy(P, "r_pc_pct") <= -0.005)))
        L.append(T(f, f"D09_riskon_{tod}", f"{tod}: GLD down >= 1% while SPY up >= 0.5%", tod, "idx",
                   lambda P: (P.x_GLD_r_pc_pct <= -0.01) & (spy(P, "r_pc_pct") >= 0.005)))
    f = "D10_beta_x_market"
    for tod in (1000, 1300):
        for ms, mn in ((1, "SPY up >= 0.3 ATR"), (-1, "SPY down >= 0.3 ATR")):
            mc = (lambda P, s=ms: spy(P) * s >= 0.3)
            L.append(T(f, f"D10_m{ms:+d}_hibeta_{tod}", f"{tod}: {mn}; beta60 >= 1.5 names", tod, "xs",
                       lambda P, c=mc: c(P) & (P.beta60 >= 1.5)))
            L.append(T(f, f"D10_m{ms:+d}_lobeta_{tod}", f"{tod}: {mn}; beta60 <= 0.7 names", tod, "xs",
                       lambda P, c=mc: c(P) & (P.beta60 <= 0.7)))
            L.append(T(f, f"D10_m{ms:+d}_hibeta_lagging_{tod}", f"{tod}: {mn}; beta60 >= 1.5 name moving the other way >= 0.3 ATR", tod, "xs",
                       lambda P, c=mc, s=ms: c(P) & (P.beta60 >= 1.5) & (P.r_open_atr * s <= -0.3)))
    f = "D11_day_of_week"
    names = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    for k in range(5):
        for m in ("idx", "stk"):
            L.append(T(f, f"D11_{names[k]}_{m}", f"10:00 on a {names[k]}", 1000, m, lambda P, k=k: P.dow == k))
        L.append(T(f, f"D11_close_to_{names[k]}", f"close of the session before a {names[k]}", 1600, "idx",
                   lambda P, k=k: P.next_dow == k))
    f = "D12_turn_of_month"
    for m in ("idx", "stk"):
        L.append(T(f, f"D12_first3_{m}", "10:00 in the first 3 sessions of the month", 1000, m, lambda P: P.tom_rank <= 3))
        L.append(T(f, f"D12_last2_{m}", "10:00 in the last 2 sessions of the month", 1000, m, lambda P: P.tom_rrank <= 2))
        L.append(T(f, f"D12_mid_{m}", "10:00 in sessions 9-13 of the month", 1000, m, lambda P: P.tom_rank.between(9, 13)))
    L.append(T(f, "D12_close_tom", "close of the last 2 sessions of the month", 1600, "idx", lambda P: P.tom_rrank <= 2))
    L.append(T(f, "D12_close_first", "close of the 1st session of the month", 1600, "idx", lambda P: P.tom_rank == 1))
    L.append(T(f, "D12_close_mid", "close of sessions 9-13", 1600, "idx", lambda P: P.tom_rank.between(9, 13)))
    f = "D13_opex"
    for m in ("idx", "stk"):
        L.append(T(f, f"D13_opex_{m}", "10:00 on monthly opex Friday", 1000, m, lambda P: P.opex))
        L.append(T(f, f"D13_triple_{m}", "10:00 on triple-witching Friday", 1000, m, lambda P: P.triple))
        L.append(T(f, f"D13_opexweek_{m}", "10:00 Mon-Thu of opex week", 1000, m, lambda P: P.opex_week & ~P.opex))
        L.append(T(f, f"D13_postopexmon_{m}", "10:00 on the Monday after opex", 1000, m, lambda P: P.post_opex_mon))
    L.append(T(f, "D13_close_pre_opex", "close of the session before opex", 1600, "idx", lambda P: P.next_opex.fillna(False).astype(bool)))
    L.append(T(f, "D13_close_opex", "close of opex Friday", 1600, "idx", lambda P: P.opex))
    f = "D14_holidays"
    for m in ("idx", "stk"):
        L.append(T(f, f"D14_prehol_{m}", "10:00 on a pre-holiday session", 1000, m, lambda P: P.pre_hol))
        L.append(T(f, f"D14_posthol_{m}", "10:00 on a post-holiday session", 1000, m, lambda P: P.post_hol))
    L.append(T(f, "D14_close_before_prehol", "close of the session before a pre-holiday session", 1600, "idx",
               lambda P: P.next_pre_hol.fillna(False).astype(bool)))
    L.append(T(f, "D14_close_prehol", "close of a pre-holiday session (into the holiday)", 1600, "idx", lambda P: P.pre_hol))
    f = "D15_prior_trend_gap"
    combos = [("pdup_gapup", "SPY prior day >= +1%, gap up >= 0.3%", lambda P: (P.spyp_ret_pct >= 0.01) & (P.x_SPY_gap_pct >= 0.003)),
              ("pdup_gapdn", "SPY prior day >= +1%, gap down >= 0.3%", lambda P: (P.spyp_ret_pct >= 0.01) & (P.x_SPY_gap_pct <= -0.003)),
              ("pddn_gapup", "SPY prior day <= -1%, gap up >= 0.3%", lambda P: (P.spyp_ret_pct <= -0.01) & (P.x_SPY_gap_pct >= 0.003)),
              ("pddn_gapdn", "SPY prior day <= -1%, gap down >= 0.3%", lambda P: (P.spyp_ret_pct <= -0.01) & (P.x_SPY_gap_pct <= -0.003)),
              ("r5up_gapdn", "SPY 5-day >= +3%, gap down >= 0.3%", lambda P: (P.spyp_r5_pct >= 0.03) & (P.x_SPY_gap_pct <= -0.003)),
              ("r5dn_gapup", "SPY 5-day <= -3%, gap up >= 0.3%", lambda P: (P.spyp_r5_pct <= -0.03) & (P.x_SPY_gap_pct >= 0.003))]
    for nm, d, fn in combos:
        for m in ("idx", "stk"):
            L.append(T(f, f"D15_{nm}_{m}", f"10:00: {d}", 1000, m, fn))
    f = "D16_vol_regime"
    for rg, rn, rc in (("lo", f"calm regime (SPY ATR <= {VOL_LO:.1%})", lambda P: P.spyp_atr_pct <= VOL_LO),
                       ("hi", f"volatile regime (SPY ATR >= {VOL_HI:.1%})", lambda P: P.spyp_atr_pct >= VOL_HI)):
        L.append(T(f, f"D16_{rg}_spyup", f"10:00: {rn}, SPY up >= 0.25 ATR", 1000, "idx", lambda P, c=rc: c(P) & (spy(P) >= 0.25)))
        L.append(T(f, f"D16_{rg}_spydn", f"10:00: {rn}, SPY down >= 0.25 ATR", 1000, "idx", lambda P, c=rc: c(P) & (spy(P) <= -0.25)))
        L.append(T(f, f"D16_{rg}_stkup", f"10:00: {rn}, stock up >= 1 ATR from open", 1000, "xs", lambda P, c=rc: c(P) & (P.r_open_atr >= 1)))
        L.append(T(f, f"D16_{rg}_stkdn", f"10:00: {rn}, stock down >= 1 ATR from open", 1000, "xs", lambda P, c=rc: c(P) & (P.r_open_atr <= -1)))
    f = "D17_index_extreme"
    L.append(T(f, "D17_close_hi20", "SPY closes at a 20-day high", 1600, "idx", lambda P: P.spyd_hi20_atr >= -0.05))
    L.append(T(f, "D17_close_lo20", "SPY closes at a 20-day low", 1600, "idx", lambda P: P.spyd_lo20_atr <= 0.05))
    L.append(T(f, "D17_close_r5up", "SPY 5-day return >= +3% at the close", 1600, "idx", lambda P: P.spyd_r5_pct >= 0.03))
    L.append(T(f, "D17_close_r5dn", "SPY 5-day return <= -3% at the close", 1600, "idx", lambda P: P.spyd_r5_pct <= -0.03))
    for m in ("idx", "stk"):
        L.append(T(f, f"D17_hi20_next_{m}", "10:00 the day after SPY closed at a 20-day high", 1000, m, lambda P: P.spyp_hi20_atr >= -0.05))
        L.append(T(f, f"D17_lo20_next_{m}", "10:00 the day after SPY closed at a 20-day low", 1000, m, lambda P: P.spyp_lo20_atr <= 0.05))
    f = "D18_dispersion"
    for tod in (1000, 1300):
        L.append(T(f, f"D18_hidisp_flat_{tod}", f"{tod}: high dispersion, SPY flat (|r_open| <= 0.15 ATR)", tod, "idx",
                   lambda P: (P.disp >= DISP_HI) & (spy(P).abs() <= 0.15)))
        for dn, dc in (("hi", lambda P: P.disp >= DISP_HI), ("lo", lambda P: P.disp <= DISP_LO)):
            L.append(T(f, f"D18_{dn}disp_stkup_{tod}", f"{tod}: {dn} dispersion, stock up >= 1 ATR from open", tod, "xs",
                       lambda P, c=dc: c(P) & (P.r_open_atr >= 1)))
            L.append(T(f, f"D18_{dn}disp_stkdn_{tod}", f"{tod}: {dn} dispersion, stock down >= 1 ATR", tod, "xs",
                       lambda P, c=dc: c(P) & (P.r_open_atr <= -1)))
    f = "D19_monday_after_big_friday"
    for m in ("idx", "stk"):
        L.append(T(f, f"D19_mon_after_bigup_{m}", "10:00 Monday after SPY Friday >= +1%", 1000, m, lambda P: (P.dow == 0) & (P.spyp_ret_pct >= 0.01)))
        L.append(T(f, f"D19_mon_after_bigdn_{m}", "10:00 Monday after SPY Friday <= -1%", 1000, m, lambda P: (P.dow == 0) & (P.spyp_ret_pct <= -0.01)))
    L.append(T(f, "D19_close_bigup_fri", "close of a Friday with SPY >= +1%", 1600, "idx", lambda P: (P.dow == 4) & (P.spyd_ret_pct >= 0.01)))
    L.append(T(f, "D19_close_bigdn_fri", "close of a Friday with SPY <= -1%", 1600, "idx", lambda P: (P.dow == 4) & (P.spyd_ret_pct <= -0.01)))
    f = "D20_rs_vs_tape"
    for tod in (1000, 1100, 1300):
        L.append(T(f, f"D20_green_on_red_{tod}", f"{tod}: SPY down >= 0.3 ATR, stock up >= 0.5 ATR from open", tod, "xs",
                   lambda P: (spy(P) <= -0.3) & (P.r_open_atr >= 0.5)))
        L.append(T(f, f"D20_red_on_green_{tod}", f"{tod}: SPY up >= 0.3 ATR, stock down >= 0.5 ATR from open", tod, "xs",
                   lambda P: (spy(P) >= 0.3) & (P.r_open_atr <= -0.5)))
    f = "D21_late_index_state"
    for tod in (1300, 1500):
        L.append(T(f, f"D21_spyup_{tod}", f"{tod}: SPY up >= 0.6 ATR from open", tod, "idx", lambda P: spy(P) >= 0.6))
        L.append(T(f, f"D21_spydn_{tod}", f"{tod}: SPY down >= 0.6 ATR from open", tod, "idx", lambda P: spy(P) <= -0.6))
    L.append(T(f, "D21_vwapup_1500", "15:00: SPY >= 0.3 ATR above VWAP", 1500, "idx", lambda P: spy(P, "vwap_atr") >= 0.3))
    L.append(T(f, "D21_vwapdn_1500", "15:00: SPY >= 0.3 ATR below VWAP", 1500, "idx", lambda P: spy(P, "vwap_atr") <= -0.3))
    return L


def controls():
    """D00 positive controls (range outcome): side +1 = rest-of-day range above the T3 slot median, side -1 = below."""
    return [
        T("D00_size_control", "D00_spyrng_hi", f"10:00: SPY first-30-min range >= {SPYRNG_HI} ATR -> wider SPY/QQQ/IWM rest of day", 1000, "idx",
          lambda P: spy(P, "rng_atr") >= SPYRNG_HI) | {"side": 1},
        T("D00_size_control", "D00_spyrng_lo", f"10:00: SPY first-30-min range <= {SPYRNG_LO} ATR -> narrower rest of day", 1000, "idx",
          lambda P: spy(P, "rng_atr") <= SPYRNG_LO) | {"side": -1},
        T("D00_size_control", "D00_stkrng_hi", "10:00: stock first-30-min range in its T3 top 20% (>= 0.655 ATR) -> wider rest of day than other names", 1000, "xs",
          lambda P: P.rng_atr >= 0.655) | {"side": 1},
        T("D00_size_control", "D00_stkrng_lo", "10:00: stock range <= 0.336 ATR (T3 bottom 20%) -> narrower rest of day", 1000, "xs",
          lambda P: P.rng_atr <= 0.336) | {"side": -1},
        T("D00_size_control", "D00_rvol_hi", "10:00: relative volume >= 2 -> wider rest of day", 1000, "xs", lambda P: P.rvol_t >= 2) | {"side": 1},
        T("D00_size_control", "D00_rvol_lo", "10:00: relative volume <= 0.7 -> narrower rest of day", 1000, "xs", lambda P: P.rvol_t <= 0.7) | {"side": -1},
    ]


N_LAYERS = 30   # D22: top-10 T3 configs (by |z|, n >= 100) x 3 layers


def layers(tod):
    if tod == 1600:
        return [("mkt_aligned", "SPY's day was in the side's direction (>= +0.3% signed)", lambda P, s: P.spyd_ret_pct * s >= 0.003),
                ("breadth_aligned", "breadth (share of names up) on the side's side by >= 10 pts", lambda P, s: (P.br_up - 0.5) * s >= 0.1),
                ("hi_vol", "volatile regime (SPY ATR >= 1.6%)", lambda P, s: P.spyd_atr_pct >= VOL_HI)]
    return [("mkt_aligned", "SPY >= 0.15 ATR from open in the side's direction", lambda P, s: P.x_SPY_r_open_atr * s >= 0.15),
            ("breadth_aligned", "share of names above VWAP on the side's side by >= 10 pts", lambda P, s: (P.br_vwap - 0.5) * s >= 0.1),
            ("hi_vol", "volatile regime (SPY ATR >= 1.6%)", lambda P, s: P.spyp_atr_pct >= VOL_HI)]


def n_configs():
    tr = triggers()
    return len(tr) * 3 * 2 + len(controls()) + N_LAYERS, len(tr)


# ---------------------------------------------------------------- ROUND 2 addendum (registered after round 1, before scoring it)
FAM["D23_context_to_range"] = ("Market-wide volatility clusters: a busy SPY morning, a volatile regime, big gaps / prior days and "
                               "dispersion should widen every name's rest-of-day range (in its own ATR); calendar quiet days "
                               "(pre-holiday, Fridays in summer etc.) should narrow it. SIZE, not direction.")


def range_triggers():
    f = "D23_context_to_range"
    L = []
    stk = [("spyrng_hi", f"SPY 10:00 range >= {SPYRNG_HI} ATR", lambda P: spy(P, "rng_atr") >= SPYRNG_HI),
           ("spyrng_lo", f"SPY 10:00 range <= {SPYRNG_LO} ATR", lambda P: spy(P, "rng_atr") <= SPYRNG_LO),
           ("volreg_hi", f"volatile regime (SPY ATR >= {VOL_HI:.1%})", lambda P: P.spyp_atr_pct >= VOL_HI),
           ("volreg_lo", f"calm regime (SPY ATR <= {VOL_LO:.1%})", lambda P: P.spyp_atr_pct <= VOL_LO),
           ("mon", "Monday", lambda P: P.dow == 0), ("fri", "Friday", lambda P: P.dow == 4),
           ("prehol", "pre-holiday session", lambda P: P.pre_hol), ("posthol", "post-holiday session", lambda P: P.post_hol),
           ("opex", "monthly opex Friday", lambda P: P.opex), ("postopexmon", "Monday after opex", lambda P: P.post_opex_mon),
           ("first3", "first 3 sessions of the month", lambda P: P.tom_rank <= 3),
           ("disp_hi", f"high dispersion (>= {DISP_HI})", lambda P: P.disp >= DISP_HI),
           ("disp_lo", f"low dispersion (<= {DISP_LO})", lambda P: P.disp <= DISP_LO),
           ("spygap_big", "SPY gap >= 1% either way", lambda P: P.x_SPY_gap_pct.abs() >= 0.01),
           ("spypd_big", "SPY prior day >= 1.5% either way", lambda P: P.spyp_ret_pct.abs() >= 0.015),
           ("breadth_ext", "breadth extreme (>= 80% or <= 20% of names above open)", lambda P: (P.br_open >= 0.8) | (P.br_open <= 0.2))]
    for k, d, fn in stk:
        L.append(T(f, f"D23_{k}_stk", f"10:00: {d} -> single-stock rest-of-day range", 1000, "stk", fn))
    for k, d, fn in [s for s in stk if s[0] in ("volreg_hi", "volreg_lo", "spygap_big", "spypd_big")]:
        L.append(T(f, f"D23_{k}_idx", f"10:00: {d} -> SPY/QQQ/IWM rest-of-day range", 1000, "idx", fn))
    return L


def n_configs_total():
    return n_configs()[0] + len(range_triggers()) * 2
