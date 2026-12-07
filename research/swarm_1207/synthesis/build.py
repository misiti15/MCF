"""SWARM_1207 synthesis: merge lane libraries + skeptic verdicts into LIBRARY.json and charts.json.
Reads only research/swarm_1207/*/library.jsonl, */summary.json and skeptic/verdicts.json (no market data).
Educational only - not financial advice."""
import json, os, collections
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DISC = "Educational only - not financial advice."
LANES = ["A_intraday", "B_swing", "C_earnings", "D_context", "F_signal", "layers"]
TRIED = {"A_intraday": 1732, "B_swing": 816, "C_earnings": 740, "D_context": 1180, "F_signal": 1671, "layers": 313}
DEFL = {"A_intraday": 3.86, "B_swing": 3.66, "C_earnings": 3.64, "D_context": 3.76, "F_signal": 3.85, "layers": 3.39}

def lib(lane):
    return [json.loads(l) for l in open(os.path.join(B, lane, "library.jsonl"))]
L = {ln: lib(ln) for ln in LANES}
IDX = {(ln, r["pattern_id"]): r for ln in LANES for r in L[ln]}
SK = json.load(open(os.path.join(B, "skeptic", "verdicts.json")))
SKV = {e["id"]: e for e in SK["verdicts"]}
r3 = lambda x: None if x is None else round(float(x), 4)

# ---------- hand-written plain English for each surviving claim (numbers filled from skeptic recompute) ----------
META = {
 "D23_spyrng_hi_stk_wider": dict(lane="D_context", lib="D23_spyrng_hi_stk_wider", t="10:00", h="rest of day (10:00 -> 15:55)",
   ifs="SPY's 09:30-10:00 range is wide (top third, >= 0.386 of SPY's ATR)",
   then="a single stock's rest-of-day range (in its own ATR) is above its normal median",
   kind="SIZE", mech="Volatility clusters at the market level: a busy index morning means more macro flow, and that flow reaches every name.",
   opt="Range only: points to direction-neutral long premium on busy-index days, not calls or puts. The effect is small (+0.07 ATR of extra range), far below the ~0.10-0.20 ATR same-day break-even of a 0.50-delta option in the expiry chooser, so on its own it does not pay for an option. Use as context only.",
   pay="No direction, so no stock payoff."),
 "D23_spyrng_lo_stk_narrower": dict(lane="D_context", lib="D23_spyrng_lo_stk_narrower", t="10:00", h="rest of day",
   ifs="SPY's 09:30-10:00 range is quiet (bottom third, <= 0.268 of SPY's ATR)",
   then="a single stock's rest-of-day range is below its normal median",
   kind="SIZE", mech="Volatility clustering: quiet index mornings mean thin macro flow, and the quiet persists.",
   opt="Leans against buying same-day premium on quiet-index mornings (less travel to clear the chooser break-even). Premium selling was not modelled.",
   pay="No direction, so no stock payoff."),
 "L1_quiet|SPYRNG_LO+RNGQUIET+RVOLLO|t10": dict(lane="layers", lib="L1_quiet|SPYRNG_LO+RNGQUIET+RVOLLO|t10", t="10:00", h="rest of day",
   ifs="SPY's first 30 min are quiet AND the stock's range so far is < 0.47 ATR AND its volume is < 0.63x normal",
   then="the stock stays inside +/-1 ATR of its 10:00 price until 15:55",
   kind="SIZE (stays quiet)", mech="Quiet tapes and quiet names stay quiet (low information flow).",
   opt="Do NOT buy premium here: a rough 0.50-delta straddle from the chooser cube loses -7.0% at 2-DTE and -4.4% at 7-DTE (worse if IV is scaled up). Premium selling not modelled (no IV data).",
   pay="No direction, so no stock payoff."),
 "D23_disp_hi_stk_wider": dict(lane="D_context", lib="D23_disp_hi_stk_wider", t="10:00", h="rest of day",
   ifs="the cross-section of stocks is unusually spread out at 10:00 (dispersion of moves from the open in the T3 top 15%)",
   then="a single stock's rest-of-day range is above its normal median",
   kind="SIZE", mech="High dispersion marks a stock-specific news day. Overlaps the stock's own 'busy morning' reading; not shown to add to it.",
   opt="Range only; no option P/L computed.", pay="No direction, so no stock payoff."),
 "SIZE:F22_F03_1_9+rvol": dict(lane="A_intraday", lib="F22_F03_1_9+rvol|rod|touch05|L", t="10:00", h="rest of day",
   ifs="the stock is UP 1 to 9 ATR from the open by 10:00 on volume >= 1.5x normal",
   then="it touches +0.5 ATR or -0.5 ATR from its 10:00 price before 15:55 (either way; direction is ~50/50)",
   kind="SIZE", mech="Volatility clustering. Post-hoc reading (lane A pre-registered direction only).",
   opt="No call/put edge. Rough straddle +17.9% of premium at 2-DTE if IV does not reprice, +2.6% at 1.5x IV, -3.8% at 2x IV: do not quote as a trade.",
   pay="Stock payoff about 0 (no direction)."),
 "SIZE:F02_1100_-9_-1": dict(lane="A_intraday", lib="F02_1100_-9_-1|rod|touch05|S", t="11:00", h="rest of day",
   ifs="the stock fell 1 ATR or more between 10:00 and 11:00",
   then="it touches +/-0.5 ATR from its 11:00 price before 15:55 (direction a coin flip)",
   kind="SIZE", mech="Volatility clustering after a shock hour. Under the fresh yardstick (0.5 x max(ATR, today's range)) the lift is NEGATIVE.",
   opt="Rough straddle positive only if IV does not reprice; not a trade.", pay="Stock payoff about 0."),
 "SIZE:F20_1100_ext_dn": dict(lane="A_intraday", lib="F20_1100_ext_dn|rod|touch05|S", t="11:00", h="rest of day",
   ifs="the stock is 2 ATR or more below the prior close at 11:00",
   then="it touches +/-0.5 ATR from its 11:00 price before 15:55 (direction not predictable)",
   kind="SIZE", mech="Volatility clustering; decays inside 2024-26 (86% -> 76% -> 76% by sub-window).",
   opt="Rough straddle positive only if IV does not reprice; not a trade.", pay="Stock payoff about 0."),
 "SIZE:F12_1030_rv3_up": dict(lane="A_intraday", lib="F12_1030_rv3_up|rod|touch05|L", t="10:30", h="rest of day",
   ifs="volume by 10:30 is >= 3x normal and the stock is up from the open",
   then="it touches +/-0.5 ATR from its 10:30 price before 15:55 (up-first 0.42 vs down-first 0.37: size, not direction)",
   kind="SIZE", mech="Heavy early participation = news or flow that keeps the name active all day.",
   opt="Rough straddle positive only if IV does not reprice; no directional edge.", pay="Stock payoff about 0 (+0.002R long, LR8)."),
 "L1_busy|count=4+|t05": dict(lane="layers", lib="L1_busy|count=4+|t05", t="10:00", h="rest of day",
   ifs="4 or more of 6 'busy' readings are true at 10:00 (>= 1 ATR from open, volume >= 1.5x, gap >= 0.84 ATR, range >= 1.5 ATR, busy SPY morning, high dispersion)",
   then="it touches +/-0.5 ATR from its 10:00 price before 15:55 (either way)",
   kind="SIZE", mech="Volatility clustering at stock and market level; mostly the single 'range so far >= 1.5 ATR' reading (92.8% alone).",
   opt="Rough straddle +18.9% at 2-DTE / +6.7% at 7-DTE with no IV repricing; about 0-9% at 1.5x IV, ~0 or negative at 2x. Needs real option quotes.",
   pay="No direction, so no stock payoff."),
 "L1_busy|GAPBIG+RNGWIDE+SPYRNG_HI|t05": dict(lane="layers", lib="L1_busy|GAPBIG+RNGWIDE+SPYRNG_HI|t05", t="10:00", h="rest of day",
   ifs="gap >= 0.84 ATR AND range so far >= 1.5 ATR AND a busy SPY first 30 min",
   then="it touches +/-0.5 ATR from its 10:00 price before 15:55 (either way)",
   kind="SIZE", mech="Volatility clustering from three partly independent sources; adds <= 4.5 pts over 'range >= 1.5 ATR' alone.",
   opt="Best triple keeps about +9% of premium at 1.5x IV (rough straddle, chooser cube); +29% claimed at unchanged IV is optimistic.",
   pay="No direction."),
 "L1_busy|RVOL15+GAPBIG+RNGWIDE|t05": dict(lane="layers", lib="L1_busy|RVOL15+GAPBIG+RNGWIDE|t05", t="10:00", h="rest of day",
   ifs="volume >= 1.5x normal AND gap >= 0.84 ATR AND range so far >= 1.5 ATR",
   then="it touches +/-0.5 ATR from its 10:00 price before 15:55 (either way)",
   kind="SIZE", mech="Volatility clustering (flow + news gap + range already expanding).",
   opt="Rough straddle positive at 1x-1.5x IV, about 0 at 2x IV. Needs real quotes.", pay="No direction."),
 "L1b_busy11|SHOCKHR+EXT+RVOL15|t05": dict(lane="layers", lib="L1b_busy11|SHOCKHR+EXT+RVOL15|t05", t="11:00", h="rest of day",
   ifs="at 11:00 the stock moved >= 1 ATR in the last hour AND is >= 2 ATR from the prior close AND volume >= 1.5x",
   then="it touches +/-0.5 ATR from its 11:00 price before 15:55 (either way)",
   kind="SIZE", mech="Entirely the stale-ATR effect: against a fresh yardstick it is BELOW base (27.2% vs 30.9%).",
   opt="Not a trade.", pay="No direction."),
 "L1_logit|top10|t05": dict(lane="layers", lib="L1_logit|top10|t05", t="10:00", h="rest of day",
   ifs="the T3-fit logistic SIZE score is in its top 10%",
   then="it touches +/-0.5 ATR from its 10:00 price before 15:55 (either way)",
   kind="SIZE score", mech="Combines the volatility readings; ranks out of sample but its top decile (75%) is below the single range reading (92.8%).",
   opt="Range only.", pay="No direction."),
 "all|rng_atr|D1|hit1R": dict(lane="F_signal", lib="all|rng_atr|D1|hit1R", t="at MCF signal", h="signal -> 15:55",
   ifs="an MCF signal fires on a quiet day (range so far < 0.47 ATR)",
   then="the trade reaches +1R before -1R LESS often (most touch neither side)",
   kind="SIGNAL TRAVEL (less)", mech="Mechanical: quiet names travel less in what is left of the day.",
   opt="Options lose (2/3/7-DTE about -8/-4/-5% of premium).", pay="Final R about 0 / negative; not a filter (STOP2)."),
 "all|rvol|D1|hit1R": dict(lane="F_signal", lib="all|rvol|D1|hit1R", t="at MCF signal", h="signal -> 15:55",
   ifs="an MCF signal fires with volume so far < 0.63x normal",
   then="the trade reaches +1R first LESS often", kind="SIGNAL TRAVEL (less)", mech="Sleepy names do not travel.",
   opt="Options lose (-7.8/-3.6/-4.4%).", pay="Final R about 0 / negative; not a filter (STOP2)."),
 "L1|all|k|240+&all|rng_atr|Q1|hit1R": dict(lane="F_signal", lib="L1|all|k|240+&all|rng_atr|Q1|hit1R", t="at MCF signal", h="signal -> 15:55",
   ifs="an MCF signal fires after 13:30 on a quiet day",
   then="the trade very rarely reaches 1R either way (74% neither on 2024-26)", kind="SIGNAL TRAVEL (less)", mech="Mechanical: little time and little range left.",
   opt="Options lose (-11.8/-6.0/-5.9%).", pay="Final R negative; not a filter (STOP2)."),
 "all|atrp|D10|hit1R": dict(lane="F_signal", lib="all|atrp|D10|hit1R", t="at MCF signal", h="signal -> 15:55",
   ifs="an MCF signal fires on a very high-ATR name (ATR >= 10% of price)",
   then="the trade reaches +1R first LESS often; the claimed 'better final R everywhere' did NOT hold (T2 19 setups better / 22 worse)",
   kind="SIGNAL TRAVEL (less)", mech="Setup stops are small vs a huge ATR, so 1R is rarely reached either way.",
   opt="Options lose.", pay="Absolute R negative on T3 / T2 / LIVE; the T2 tail just outside the universe averages about -0.42R."),
}

def fmt_rate(h, n):
    return f"{round(h*100,1)}% ({round(h*n):,} of {n:,})" if h is not None and n else None

def fromlib(lr):
    out = {}
    for w, k in (("X", "X_2426"), ("T2", "T2"), ("T3", "T3"), ("LIVE", "LIVE")):
        x = lr["windows"].get(w)
        if not x: continue
        sr = x.get("stock_r") or {}; ft = x.get("first_touch") or {}
        out[k] = dict(n=x.get("n"), days=x.get("days"), hit=x.get("hit"), base=x.get("base"), z_daymatched=x.get("z_dm"),
                      lose=ft.get("minus1R_first"), R=sr.get("avg"), R_wo_best=sr.get("avg_wo_best_day"), sub=x.get("x_sub_hit"))
    out["X"] = out.get("X_2426")
    return out

def size_entry(cid):
    m = META[cid]; v = SKV[cid]; lr = IDX.get((m["lane"], m["lib"])); rc = v["recomputed"] or fromlib(lr)
    X = rc.get("X_2426") or rc.get("X"); T2 = rc["T2"]
    lx = (lr or {}).get("windows", {}).get("X", {})
    n, h, b = X["n"], X["hit"], X["base"]
    e = dict(id=cid, lane=m["lane"], kind=m["kind"], skeptic_verdict=v["verdict"],
        plain=(f"If {m['ifs']}, then {m['then']} {round(h*n):,} of {n:,} times in 2024-26 ({h*100:.1f}%), "
               f"vs a normal rate of {round(b*n):,} of {n:,} ({b*100:.1f}%)." ),
        decision_time=m["t"], horizon=m["h"], n_2426=n, days_2426=X.get("days"),
        hit_2426=r3(h), base_2426=r3(b), lift_2426=r3(h-b) if h is not None else None,
        hit_t2=r3(T2["hit"]), base_t2=r3(T2["base"]), n_t2=T2["n"], days_t2=T2.get("days"),
        z_2426=X.get("z_day_vs_slotbase") if X.get("z_day_vs_slotbase") is not None else X.get("z_daymatched"),
        fresh_yardstick=({"hit_2426": X.get("t05_fresh_hit"), "base_2426": X.get("t05_fresh_base"),
                          "note": "touch threshold 0.5 x max(ATR14, today's range so far) (skeptic)"} if X.get("t05_fresh_hit") is not None else None),
        mean_move_atr_2426=r3(lx.get("mean_atr")), mean_move_pct_2426=r3(lx.get("mean_pct")),
        mean_move_note=("lane library X window: mean |rest-of-day move| for size stacks; extra range vs median for D23; side-signed for lane A (direction ~0)"),
        stock_payoff_after_costs=m["pay"], options_view=m["opt"],
        straddle_iv_scaled=({k: X.get(k) for k in ("straddle_2dte_k1", "straddle_2dte_k1.5", "straddle_2dte_k2", "straddle_7dte_k1", "straddle_7dte_k1.5")}
                            if X.get("straddle_2dte_k1") is not None else None),
        x_sub_windows=X.get("sub"), mechanism=m["mech"], skeptic_reasons=v["reasons"], numbers_from=("skeptic recompute" if v["recomputed"] else "lane library (skeptic did not recompute)"),
        lane_harness_verdict=(lr or {}).get("verdict"), source="2-year-backtest-type history (Session replay / 2-year backtest panels), never Live")
    if "D23_spyrng" in cid or "D23_disp" in cid:
        e["extra_range_atr_2426"] = {"mean_rodrng_atr": r3(X.get("mean_rodrng_atr")), "base": r3(X.get("base_rodrng_atr"))}
    return e

def sig_entry(cid):
    m = META[cid]; v = SKV[cid]; rc = v["recomputed"] or fromlib(IDX[(m["lane"], m["lib"])]); X = rc["X"]; T2 = rc["T2"]; LV = rc.get("LIVE", {})
    n, h, b = X["n"], X["hit"], X["base"]
    return dict(id=cid, lane=m["lane"], kind=m["kind"], skeptic_verdict=v["verdict"],
        plain=f"If {m['ifs']}, then {m['then']}: +1R first {round(h*n):,} of {n:,} times in 2024-26 ({h*100:.1f}%), vs the setup-matched normal {round(b*n):,} of {n:,} ({b*100:.1f}%).",
        decision_time=m["t"], horizon=m["h"], n_2426=n, hit_2426=r3(h), base_2426=r3(b), lift_2426=r3(h-b),
        hit_t2=r3(T2["hit"]), base_t2=r3(T2["base"]), n_t2=T2["n"],
        minus1R_first_2426=r3(X.get("lose")), minus1R_base_2426=r3(X.get("lbase")),
        stock_payoff_after_costs={"R_2426": X.get("R"), "R_2426_wo_best_day": X.get("R_wo_best"), "R_T3": rc["T3"].get("R"),
                                  "R_T2": T2.get("R"), "R_LIVE": LV.get("R"), "n_LIVE": LV.get("n"), "note": m["pay"], "basis": "setup's own exits, LR8"},
        options_view=m["opt"], mechanism=m["mech"], skeptic_reasons=v["reasons"], numbers_from=("skeptic recompute" if v["recomputed"] else "lane library (skeptic did not recompute)"),
        source="bench signal replay T3/T2/2024-26 + LIVE paper (separate column, never mixed)")

ORDER_C = [k for k, v in SKV.items() if v["verdict"] == "CONFIRMED"]
ORDER_W = [k for k, v in SKV.items() if v["verdict"] == "WEAKENED"]
lib_out = []
for cid in ORDER_C + ORDER_W:
    lib_out.append(sig_entry(cid) if META[cid]["lane"] == "F_signal" else size_entry(cid))

refuted = [{"id": k, "lane": v["lane"], "why": v["reasons"][0][:300]} for k, v in SKV.items() if v["verdict"] == "REFUTED"]

promising = [
 {"id": "D23_disp_lo_stk_narrower", "lane": "D_context", "plain": "If stock moves from the open are tightly bunched at 10:00 (dispersion in the T3 bottom 15%), the rest of the day is narrower than normal: 80% vs 55% (2024-26, 37 days); T2 75% vs 50% but only 27 days.", "why_not_reliable": "T2 below the 30-day gate; SIZE only; not skeptic-checked."},
 {"id": "short|m_against|D10|hit1R", "lane": "F_signal", "plain": "Short MCF signals where the day's high is >= ~4.5 h old: final R +0.036 (2024-26) and +0.041 LIVE (n 1,049), but -0.057 T3 and -0.051 T2.", "why_not_reliable": "T2 check failed; report only (STOP2: no live per-setup filters from short samples)."},
 {"id": "C15_up3_hi52_d1", "lane": "C_earnings", "plain": "Earnings jump >= 3 ATR that closes at a 52-week high -> up next day 61.7% / 60.9% / 54.3% (T3 / T2 / 2024-26) vs ~50-52% bases.", "why_not_reliable": "Watch item: fails the T3 bar (z 1.7), 2024-26 R only +0.03 with one day = 48% of it. Formally NOISE."},
 {"id": "B_F11_rankdrop_short_d3", "lane": "B_swing", "plain": "20-day return rank drops 0.4-0.6+ in 5 sessions -> short 3 days: T3 z 5.4, T2 z 2.7-3.3 but lift only 2.5-4.3 pts; 2024-26 z 1.3, hit 50-51% vs 47.7%.", "why_not_reliable": "Lift below 5 pts and 2024-26 fails; after-cost R flat/negative; 7-DTE puts lose. Formally NOISE."},
 {"id": "C_post_earnings_drop_drift", "lane": "C_earnings", "plain": "After a post-report drop the stock tends to keep LAGGING ~2 days (13 patterns z <= -1 in all windows vs ~2.4 by chance) - the opposite of the bounce thesis.", "why_not_reliable": "Only 2-4 hit-rate points, none reaches the bar. Formally NOISE."},
 {"id": "C20_x5_L3+lowvol_d3", "lane": "C_earnings", "plain": "Owner's scanner (drop >= 5% within 3 sessions of a beat, >= 3 of 4 prior beats, up over 1 year) PLUS a calm reaction day (volume < 2x normal), held 3 days: higher 66.4% (89 of 134) in 2024-26 vs 52.2%, R +0.29; but T3 52.7% (n 165) and T2 58.9% (n 73).", "why_not_reliable": "Watch item only: fails the T3 bar, T2 has < 100 events, and it is the best of 32 stacked versions (selection luck likely). Formally NOISE. Worth a forward check, not a trade."},
 {"id": "L4_DISPLO_hit1R", "lane": "layers", "plain": "MCF signals on low-dispersion mornings reach 1R less often (2024-26 24.7% vs 35.8%).", "why_not_reliable": "T2 too few low-dispersion days; final R unchanged."},
]

# ---------- counts ----------
lane_counts = []
for ln in LANES:
    c = collections.Counter(r.get("verdict") for r in L[ln])
    sk = collections.Counter(v["verdict"] for v in SK["verdicts"] if v["lane"] == ln)
    lane_counts.append(dict(lane=ln, tried=TRIED[ln], deflated_bar=DEFL[ln], harness_reliable=c.get("RELIABLE", 0),
        harness_promising=c.get("PROMISING", 0), sent_to_skeptic=sum(sk.values()), skeptic_confirmed=sk.get("CONFIRMED", 0),
        skeptic_weakened=sk.get("WEAKENED", 0), skeptic_refuted=sk.get("REFUTED", 0), direction_reliable=0))
total_tried = sum(TRIED.values())

LIB = dict(title="SWARM_1207 pattern library (merged, skeptic-checked)", date="2026-12-07", disclaimer=DISC,
  total_patterns_tried=total_tried, skeptic_extra_checks="17 conditions x 2 windows + 5 F cells x 4 windows (re-checks, not new patterns)",
  windows={"T3": "2021-01-04..2022-12-30 (mined)", "T2": "2023-01-03..2024-09-13 (confirm)", "2024-26": "2024-09-30..10-31 + ~2025-03-19..2026-12-03 (headline; locked block 2024-11-01..2025-02-28 never read)"},
  headline_rule="hit_2426 is THE hit rate to quote; T3 (mined) rates are never quoted",
  bottom_line="0 direction patterns survived out of ~6,450 tried. What survives is SIZE (how far, not which way): 3 CONFIRMED, 14 WEAKENED. No surviving pattern pays as a stock trade after costs.",
  confirmed=[e for e in lib_out if e["skeptic_verdict"] == "CONFIRMED"],
  weakened=[e for e in lib_out if e["skeptic_verdict"] == "WEAKENED"],
  promising_compact=promising, refuted_compact=refuted, lane_counts=lane_counts,
  sources={ln: f"research/swarm_1207/{ln}/library.jsonl" for ln in LANES} | {"skeptic": "research/swarm_1207/skeptic/verdicts.json"})
json.dump(LIB, open(os.path.join(B, "LIBRARY.json"), "w"), indent=1)

# ---------- charts ----------
def win3(r, keys=("T3", "T2", "X")):
    return {("2024-26" if w == "X" else w): {"n": r["windows"][w].get("n"), "days": r["windows"][w].get("days"),
            "hit": r3(r["windows"][w].get("hit")), "base": r3(r["windows"][w].get("base")),
            "R": r3((r["windows"][w].get("stock_r") or {}).get("avg"))} for w in keys if w in r["windows"]}
def ladder(prefix, labels):
    out = []
    for lab in labels:
        r = IDX[("layers", prefix.format(lab))]
        out.append(dict(aligned=lab, **{("2024-26" if w == "X" else w): {"hit": r3(r["windows"][w]["hit"]), "n": r["windows"][w]["n"], "base": r3(r["windows"][w]["base"])} for w in ("T3", "T2", "X", "LIVE") if w in r["windows"]}))
    return out

scatter = []
for ln in ["A_intraday", "B_swing", "C_earnings", "F_signal"]:
    for r in L[ln]:
        x = r["windows"].get("X") or {}; sr = x.get("stock_r") or {}
        if not x.get("n") or x["n"] < 100 or sr.get("avg") is None or x.get("hit") is None: continue
        if ln == "A_intraday" and r.get("outcome") not in ("dir",): continue
        if ln == "F_signal" and r.get("outcome") != "win": continue
        scatter.append([ln[0], r["pattern_id"], round(x["hit"], 3), round(x.get("base") or 0, 3), round(sr["avg"], 3),
                        None if sr.get("avg_wo_best_day") is None else round(sr["avg_wo_best_day"], 3), r.get("verdict")])

earn = {}
for p in ["C01_x5_first3_L0_d3", "C01_x5_first3_L1_d3", "C01_x5_first3_L2_d3", "C01_x5_first3_L3_d3", "C01_x5_first3_L4_d3",
          "C01_x5_first3_L5_d3", "C01_x5_first3_L6_d3", "C01_x3_first3_L3_d3", "C01_x8_first3_L3_d3", "C01_x12_first3_L3_d3",
          "C20_x5_L3+spy5_d3", "C20_x5_L3+lowvol_d3", "C20_x5_L3+clhalf_d3", "C20_x5_L3+all3_d3", "C19_nonearn_x5_d3", "C15_up3_hi52_d1"]:
    r = IDX.get(("C_earnings", p))
    if r: earn[p] = dict(desc=r["desc"], verdict=r["verdict"], **win3(r))
rb = IDX.get(("B_swing", "F15_bounce_k1_m5_beat_rec_up1y_d3"))
if rb: earn["B:F15_bounce_k1_m5_beat_rec_up1y_d3"] = dict(desc=rb["desc"], verdict=rb["verdict"], **win3(rb))

CH = dict(title="SWARM_1207 visual board data", date="2026-12-07", disclaimer=DISC, total_patterns_tried=total_tried,
  c1_tried_vs_reliable=dict(note="harness RELIABLE -> lane relabel -> skeptic. direction_reliable = directional patterns that survived (0 everywhere).", rows=lane_counts),
  c2_hit_vs_base=dict(note="skeptic-recomputed 2024-26 and T2; fresh = touch yardstick 0.5 x max(ATR14, range so far)",
     rows=[dict(id=e["id"], verdict=e["skeptic_verdict"], kind=e["kind"], hit_2426=e["hit_2426"], base_2426=e["base_2426"], n_2426=e["n_2426"],
                hit_t2=e["hit_t2"], base_t2=e["base_t2"], fresh_hit=(e.get("fresh_yardstick") or {}).get("hit_2426"),
                fresh_base=(e.get("fresh_yardstick") or {}).get("base_2426")) for e in lib_out]),
  c3_layering=dict(note="Does the hit rate rise as more pieces line up? SIZE: yes. Signal WIN rate: no. Single control 'range so far >= 1.5 ATR' alone = 92.8% (2024-26).",
     busy_10am_touch05=ladder("L1_busy|count={}|t05", ["0", "1", "2", "3", "4+"]),
     quiet_10am_stay_inside_05=ladder("L1_quiet|count={}|t05", ["0", "1", "2", "3+"]),
     busy_11am_touch05=ladder("L1b_busy11|count={}|t05", ["0", "1", "2", "3+"]),
     mcf_signal_reach1R=ladder("L4|count={}|hit1R", ["0", "1", "2", "3", "4+"]),
     mcf_signal_win=ladder("L4|count={}|win", ["0", "1", "2", "3", "4+"]),
     direction_stacks="0 of 48 direction stacks / votes / models passed; net-vote buckets 48-51% up on 2024-26; GBM direction model 10%->89% deciles in T3, ~49-56% out of sample",
     control_range_ge_1p5atr=SK.get("control_rng_atr_ge_1.5")),
  c4_payoff_vs_hit=dict(note="every directional pattern (lanes A dir, B, C, F win) with n >= 100 on 2024-26: [lane, id, hit, base, avg R after LR8, avg R w/o best day, harness verdict]. A high hit rate does not mean a positive R.",
     cols=["lane", "id", "hit_2426", "base_2426", "R_2426", "R_wo_best_day_2426", "verdict"], rows=scatter),
  c5_earnings_scanner=dict(note="Owner's post-earnings bounce scanner (drop after a beat, >= 3 of 4 prior beats, up over 1 year, + layers), 3-day hold unless noted. Hit = higher close; base = same-day rate. 'No major news' untestable (news only from 2026-04-29).", rows=earn),
  chooser_link="research/options_hold_1206/charts.json (break-even move after costs, 0.50 delta: same day ~0.10-0.20 ATR; 1 night ~0.23-0.33; 3 nights ~0.45-0.60)")
json.dump(CH, open(os.path.join(B, "charts.json"), "w"), indent=1)
print("tried", total_tried, "lib", len(lib_out), "scatter", len(scatter), "earn", len(earn))
