"""WB-TOP30-1204 parts menu (pre-registered 2026-12-04 before any scoring): single-part changes a copy may carry.
E = exit / frequency parts (target, stop, trail, time stop, refire, SPY exit) - the only family for PROVEN parents
(live avg R > 0 and avg R w/o best day > 0; C3-WB rule 1). G = threshold / gate / filter / market-state parts (other
parents; Supervisor standard). Each part is one spec delta for evalx.build. Educational only - not financial advice."""
import re


def menu(st, conds, proven, live_avg, comeback=False):
    """st: inventory row; conds: module CONDS [(name, op, value)]; returns [(pid, family, text, delta)]."""
    P = []
    g, s = st["geom"], st["side"]
    # ---------------- E: exits / frequency (only parts the live LabStrategy / runner take from YAML:
    # geom, r_atr_frac, trail_r / trail_after_r, time_stop_min / _r, spy_exit_pct, refire / refire_cooldown)
    SW = {"t1s1": ["t05s1", "t1s05", "holdtr"], "t05s1": ["t1s1", "t05s05", "holdtr"], "t1s05": ["t1s1", "t05s05"],
          "t05s05": ["t05s1", "t1s05"], "hold": ["holdtr", "t1s1"], "holdtr": ["hold", "t1s1"]}
    TXT = {"t1s1": "1R target / 1R stop", "t05s1": "0.5R target / 1R stop", "t1s05": "1R target / 0.5R stop",
           "t05s05": "0.5R target / 0.5R stop", "hold": "1R stop, no target", "holdtr": "1R stop, no target, 1R trail once +1R"}
    if g in SW:
        for ng in SW[g]:
            P.append((f"E-geom-{ng}", "E", f"exit geometry {g} -> {ng} ({TXT[ng]})", {"geom": ng}))
        P += [("E-r-wide", "E", "R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25)", {"r_frac": 0.3125}),
              ("E-r-tight", "E", "R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8)", {"r_frac": 0.20})]
        if g == "holdtr":
            P.append(("E-trail-tight", "E", "trail 1R -> 0.75R behind the best once +1R (trail_r 0.75)", {"trail": (1.0, 0.75)}))
    else:   # structural stop / target from the module (CWT, ULT X)
        P.append(("E-trail", "E", "add a 1R trail once +1R (trail_r 1, trail_after_r 1)", {"trail": (1.0, 1.0)}))
    if not st["tstop"]:
        P += [("E-ts60", "E", "time stop: out at entry + 60 min", {"tstop": 60, "tstop_r": 99.0}),
              ("E-ts30np", "E", "no-progress exit: out at entry + 30 min unless it has reached +0.5R", {"tstop": 30, "tstop_r": 0.5})]
    else:
        P += [("E-ts-long", "E", f"time stop {st['tstop']} -> {int(st['tstop']*1.5)} min", {"tstop": int(st["tstop"] * 1.5)}),
              ("E-ts-short", "E", f"time stop {st['tstop']} -> {int(st['tstop']*0.67)} min", {"tstop": int(st["tstop"] * 0.67)})]
    if st["refire"]:
        P += [("E-refire-off", "E", "refire off (first qualifying bar per symbol-day)", {"refire": False})]
    elif live_avg > 0:
        P += [("E-refire-on", "E", "refire on, 30-min cooldown (6 bars) - parent avg R > 0", {"refire": True, "cooldown": 6})]
    if not st["spy_exit"]:
        P += [("E-spyx", "E", "SPY exit: out when SPY moves 0.3% against the lot", {"spy_exit": 0.3})]
    if proven:
        return P
    # ---------------- G: gates / thresholds / market state
    lo, hi = max(950, st["w_lo"]), min(1500, st["w_hi"])
    span = (hi // 100 * 60 + hi % 100) - (lo // 100 * 60 + lo % 100)

    def hm(t):
        return (t // 60) * 100 + t % 60
    m0, m1 = lo // 100 * 60 + lo % 100, hi // 100 * 60 + hi % 100
    if span >= 60:
        P += [("G-win-late", "G", f"window starts 30 min later ({hm(m0+30)})", {"window": [hm(m0 + 30), hi]}),
              ("G-win-early", "G", f"window ends 30 min earlier ({hm(m1-30)})", {"window": [lo, hm(m1 - 30)]})]
    if span >= 180:
        P += [("G-win-late90", "G", f"window starts 90 min later ({hm(m0+90)})", {"window": [hm(m0 + 90), hi]}),
              ("G-win-early90", "G", f"window ends 90 min earlier ({hm(m1-90)})", {"window": [lo, hm(m1 - 90)]})]
    P += [("G-spy-with", "G", "SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0)", {"gates": [("spy_fo", "<=" if s < 0 else ">=", 0.0)]}),
          ("G-spy-against", "G", "SPY from open against the trade (short: SPY >= 0; long: SPY <= 0)", {"gates": [("spy_fo", ">=" if s < 0 else "<=", 0.0)]}),
          ("G-qqq-with", "G", "QQQ from open on the trade's side", {"gates": [("qqq_fo", "<=" if s < 0 else ">=", 0.0)]}),
          ("G-gapdir-with", "G", "gap on the trade's side (short: gap down; long: gap up)", {"gates": [("gap", "<=" if s < 0 else ">=", 0.0)]}),
          ("G-gapdir-against", "G", "gap against the trade (short: gap up; long: gap down)", {"gates": [("gap", ">=" if s < 0 else "<=", 0.0)]}),
          ("G-ext-fo", "G", "stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR)", {"gates": [("fromOpen_atr", ">=" if s < 0 else "<=", 0.5 * (1 if s < 0 else -1))]}),
          ("G-noext-fo", "G", "not stretched from the open (|from open| < 0.5 ATR on the entry side)", {"gates": [("fromOpen_atr", "<" if s < 0 else ">", 0.5 * (1 if s < 0 else -1))]}),
          ("G-vwap-side", "G", "entry on the far side of VWAP (short above VWAP; long below)", {"gates": [("vwap_atr", ">=" if s < 0 else "<=", 0.0)]}),
          ("G-vwap-other", "G", "entry on the trade side of VWAP (short below VWAP; long above)", {"gates": [("vwap_atr", "<" if s < 0 else ">", 0.0)]}),
          ("G-notmon", "G", "no Monday entries", {"gates": [("dow", "not_in", [0])]}),
          ("G-notfri", "G", "no Friday entries", {"gates": [("dow", "not_in", [4])]}),
          ("G-px20", "G", "price >= $20", {"gates": [("entry", ">=", 20.0)]}),
          ("G-adv2x", "G", f"liquidity floor (min_adv) -> {max(2*st['min_adv'], 5e7)/1e6:g}M", {"min_adv": max(2 * st["min_adv"], 5e7)}),
          ("G-atr-lo", "G", "daily ATR <= 4% of price (skip the wildest names)", {"gates": [("atr_d_pct", "<=", 4.0)]}),
          ("G-atr-hi", "G", "daily ATR >= 2% of price (skip the slow names)", {"gates": [("atr_d_pct", ">=", 2.0)]}),
          ("G-range-lo", "G", "day range so far <= 1.2 daily ATR", {"gates": [("day_range_atr", "<=", 1.2)]})]
    if span < 60:   # GY-REVIEW 1205 addendum (pre-registered before scoring): short windows get +/-15 min window parts
        P += [("G-win-late15", "G", f"window starts 15 min later ({hm(m0+15)})", {"window": [hm(m0 + 15), hi]}),
              ("G-win-early15", "G", f"window ends 15 min earlier ({hm(m1-15)})", {"window": [lo, hm(m1 - 15)]})]
    if comeback:   # GY-REVIEW 1204 addendum (pre-registered before scoring): market-state gates from the comeback teardown
        P += [("G-spy-strong", "G", "SPY from open on the trade's side by >= 0.3% (long: >= +0.3; short: <= -0.3)", {"gates": [("spy_fo", "<=" if s < 0 else ">=", -0.3 if s < 0 else 0.3)]}),
              ("G-spy-noadverse", "G", "skip strongly adverse tape: SPY from open not >= 0.3% against the trade", {"gates": [("spy_fo", "<" if s < 0 else ">", 0.3 if s < 0 else -0.3)]}),
              ("G-breadth-with", "G", "breadth on the trade's side (long: >= 0.5; short: <= 0.5)", {"gates": [("breadth", "<=" if s < 0 else ">=", 0.5)]})]
    for nm, op, v in conds:
        if not isinstance(v, (int, float)) or op not in ("<=", "<", ">=", ">"):
            continue
        if nm in ("breadth", "breadth_open"):
            steps = [(0.05, "0.05"), (0.10, "0.10")]
        elif nm in ("spy_fo", "qqq_fo"):
            steps = [(0.10, "0.10"), (0.20, "0.20")]
        else:
            a = abs(v) if v != 0 else 1.0
            steps = [(0.10 * a, "10%"), (0.20 * a, "20%")]
        for d, lab in steps:
            nv = v + d if op in (">=", ">") else v - d
            P.append((f"G-{nm}-{lab}", "G", f"tighten {nm} {op} {v:g} -> {nv:.4g} ({lab})", {"gates": [(nm, op, nv)]}))
    return P
