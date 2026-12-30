"""I5 / T3 Live, step 1: which Live setups compare the STOCK'S OWN MOVE with SPY's / QQQ's move or with the universe
(relative strength) in an entry condition that really runs. Written BEFORE any trade R is looked at: this script reads
only setup ids and trade COUNTS from the journals (never R, never prices).

How each rule is read (not a word search):
  1. What the runner gives the module: a lab module's frame holds the stock's own columns only, plus the market columns
     named in the setup's YAML `context:` (mcf/strategies/lab_context.py: spy_fo, qqq_fo, breadth, breadth_open, qqq_vwap,
     spy_prng, disp_prev). No `context:` and no market column / peers read in the module or its local libs -> the rule
     CANNOT compare the stock with the market -> NOT.  (rs_spy / rs_spy3 / rs_univ of mcf/research/arena/indicators.py
     are research-only columns, `live=False`; every live module calls compute(..., context=False).)
  2. Generator modules (CONDS evaluated by `for nm, op, v in CONDS`) and their hand-added Workbench layers
     (`m &= (_wb_ind(df, "<col>") <op> <v>)`): conditions parsed from the code, classified by the pair rule below.
  3. Every other module with a market column: read by hand (HAND), with the line that decides.
  4. Rules without a module (mcf/strategies/*.py classes): read by hand (CLS).
Classes:
  USES_RS      rs_kind "explicit"    = the rule computes stock move minus index / sector move (a difference) and tests it
               rs_kind "conjunction" = no difference is computed, but the same rule needs the stock's move today and the
                                       market's move today to point in OPPOSITE directions, each on its own side of zero
                                       (e.g. fromOpen < -2 AND spy_fo > 0, which forces fromOpen - spy_fo < -2).
                                       Strict pairs only: stock {fromOpen, fromOpen_atr, ret_since950_atr} against
                                       {spy_fo, qqq_fo, breadth_open}; stock {vwap_atr, vwapDistPct} against {breadth}.
  MARKET_ONLY  reads SPY / QQQ direction, breadth or a market regime, not the stock relative to it (counted as NOT)
  NOT          no market reading in an entry condition
  UNKNOWN      could not be read
`loose_divergence` (information only, never changes the class): a market gate together with an own-stock condition of the
opposite direction that is not a strict pair (new high / low of day, day position, gap, VWAP cross, or a past index dip).
No shuffle test this time: the 200-name 1-min bar set the VWAP run used for it is not on disk in this phase (no bulk pulls
before 16:05 ET). Step 1 above replaces it for the NOT group; steps 2-4 are read from the code.
usage: t3_live_rules.py JOURNALS OUT_CSV [PREV_RULES_CSV]      Educational only - not financial advice."""
import ast, glob, re, sqlite3, sys
from pathlib import Path
import pandas as pd, yaml
R = Path("/home/user/MCF"); J, OUT = Path(sys.argv[1]), Path(sys.argv[2]); PREV = sys.argv[3] if len(sys.argv) > 3 else None
MKT = ("spy_fo", "qqq_fo", "breadth_open", "breadth", "qqq_vwap", "spy_prng", "disp_prev"); MRE = re.compile(r"[\"'](spy_fo|qqq_fo|breadth_open|breadth|qqq_vwap|spy_prng|disp_prev)[\"']|\bpeers\b|index_priors")
TODAY, VW = {"fromOpen", "fromOpen_atr", "ret_since950_atr"}, {"vwap_atr", "vwapDistPct"}
E, C, M, N = ("USES_RS", "explicit"), ("USES_RS", "conjunction"), ("MARKET_ONLY", ""), ("NOT", "")
# rules without a module, read by hand in mcf/strategies/ (class -> class, kind, deciding line, file, composite)
CLS = {"sr_r10f": (*E, "score S = mean cross-sectional rank of z_rs (stock return from open minus its sector ETF's; SPY when no sector), z_ret, vwap, orb; |S| >= 0.7", "mcf/strategies/steady_research.py", True),
       "sr_r9d": (*E, "picks the 5 largest |z_rs| (stock minus sector-ETF return from the open); side = its sign; 6-vote sum v6 (2 votes = sign of rs_spy, rs_sec) must agree >= 5", "mcf/strategies/steady_research.py", False),
       "sr_r9f": (*E, "6-vote sum v6 (gap, vwap, orb, sign(rs_spy = ret from open - SPY's), sign(rs_sec), ema), all needed", "mcf/strategies/steady_research.py", True),
       "index_dip_bounce": (*M, "signal read on the index ETF itself (SPY / QQQ dip from the open, then recovery); trades the index / leveraged tracker; no stock-vs-index comparison", "mcf/strategies/index_dip.py", False),
       "beg_gap_and_go": (*N, "own gap + own VWAP; no market reading", "mcf/strategies/beginner_setups.py", False),
       "beg_orb15": (*N, "own OR15 side + RVOL rank (a volume rank across names, not a price move vs the market)", "mcf/strategies/beginner_setups.py", False),
       "orb20": (*N, "own opening range + own VWAP side", "mcf/strategies/research_setups.py", False),
       "intraday_momentum": (*N, "sign of the traded ETF's own 10:00 return", "mcf/strategies/research_setups.py", False)}
# modules with a market column that are not plain generator modules: read by hand before any R was loaded
SPY950 = "SPY % change since its 09:50 close (from spy_fo) is a gate on its own; no stock-vs-SPY comparison"
HAND = {
 "NM-RWN5-ns3-mon-weakrs-short": (*E, "mask: ... & (fo < -2) & (dow == 0) & (fo - spy < 0): stock fromOpen minus SPY fromOpen < 0", False),
 "NM-RWN5-ns3-mon-weakrs-short-WB3": (*E, "mask: ... & (fo < -2) & (dow == 0) & (fo - spy < 0) & (vr >= 0.45)", False),
 "GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long": (*E, "CFG = 'C': T &= (fromOpen - spy_fo) >= 0 at the breadth-thrust bar (stock at least as strong as SPY from the open)", False),
 "NM-RWN3-ns3-spyup-early-short": (*C, "mask: ... & (fo < -2) & (spy > 0): stock down > 2% from the open while SPY is above its open", False),
 "NM-RWR3-ns3-qqqup-early-short": (*C, "mask: ... & (fromOpen < -2) & ... & (qqq_fo > 0): stock down > 2% from the open while QQQ is above its open", False),
 "NM-RWN4-ns2-spyup05-notfri-short": (*M, "(fo > 2) & (spy > 0.5): stock and SPY both up, SPY is a gate", False),
 "NM-RWR4-ns2-up3-qqqup-slopedn-short": (*M, "(fromOpen > 3) & (qqq_fo > 0): stock and QQQ both up, QQQ is a gate", False),
 "NM-RWR1-exh150-gapdn-spyup-pm-short": (*M, "(gap < -1) & (spy_fo > 0.5): SPY gate next to an overnight gap, not the same move", True),
 "NM-MF3-qqqdn-gapdn-FD": (*M, "(qqq_fo < 0) & (gap <= 0): QQQ below its open is a gate", False),
 "MF3-open-flowsell-rsi5hi-WB2": (*M, "Workbench layer: spy_fo <= 0 (SPY from open on the trade's side)", False),
 "CWT14-failbrk-orl-p10-long-WB5": (*M, SPY950 + " (>= floor)", False),
 "CWT14-failbrk-pdl-p05-R2A-long": (*M, "pdl1a_lib: long only on days SPY's prior-day range / ATR (spy_prng) is above the cut", False),
 "CWT14-failbrk-pdl-p05-R2A-short": (*M, "pdl1a_lib: short only on days SPY's prior-day range / ATR (spy_prng) is below the cut", False),
 "ETFDISP-late-dip-hidisp-long": (*M, "prior-day market dispersion (disp_prev) floor + skip while SPY is -0.30..-0.75% from its open and falling", False),
 "GEN-POD1022-02-breadth-thrust-index-etf-holdtr-long": (*M, "breadth thrust + qqq_vwap > 0 + spy_fo off its day low; trades SPY / QQQ / IWM / DIA themselves", False),
 "LD1-ns1-breadthup-t05s1-long": (*M, "breadth >= breadth two bars earlier + 0.05 (breadth is rising); own rule separate", False),
 "LD5-st2-breadthup-t05s1-long": (*M, "breadth >= breadth two bars earlier + 0.05 (breadth is rising); own rule separate", False),
 "LD2-qqq-dip015-breadthturn-tqqq-t05s1-long": (*M, "QQQ dip from its open, then breadth turn and QQQ up-bar; trades TQQQ", False),
 "LD6-spy-dip020atr-breadthturn-spxl-holdtr-long": (*M, "SPY dip from its open, then breadth turn and SPY up-bar; trades SPXL", False),
 "LD8-spy-dip030-breadthturn-spxl-holdtr-long": (*M, "SPY dip from its open, then breadth turn and SPY up-bar; trades SPXL", False),
 "LD3-st2-idxturn-t05s1-long": (*M, "SPY running low since 09:35 <= -0.15% and SPY >= that low + 0.10 (dip then turn); stock > 3% below its open is a separate own condition, same direction as the dip", False),
 "LD7-ns1-idxturn-holdtr-long": (*M, "SPY running low since 09:35 <= -0.15% and SPY >= that low + 0.10; SPY's level now is not required to be below zero (stock > 2% above its open is a separate own condition)", True),
 "RW1-gapdn-bounce-flowsell-short-FD-WB3": (*M, SPY950 + " (<= cap)", False), "RW3-gapdn-rsi5pop-flowsell-short-FD-WB4": (*M, SPY950 + " (no entries after 09:50 while SPY is up more than the cap)", False),
 "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4": (*M, SPY950 + " (<= cap)", False), "RW7-gapdn-bounce-early-short-FD-WB3": (*M, SPY950 + " (<= cap) and SPY's last 30 min <= cap", False),
 "ST7-rsi50dn-long-pm-t1s1-FD-WB1": (*M, SPY950 + " (<= cap)", False),
 "ST7Q-rsi50dn-qqqbelowvwap-long-t1s1-FD": (*M, "filter qqq_vwap_below: QQQ at or below its own session VWAP; own filters separate (long, stock down from its open: same direction)", False),
 "ULT-05-withgap-cont-long": (*M, "(sgn * spy_since_0950 >= -0.10): SPY not against the trade since 09:50; own gap / VWAP rule on the same side", False),
 "ULT-05-withgap-cont-short": (*M, "(sgn * spy_since_0950 >= -0.10): SPY not against the trade since 09:50; own gap / VWAP rule on the same side", False),
 "ULT-07-pm-volatile-dip-long": (*M, "SPY 30-minute return (from spy_fo) > floor; gate only", False),
 "ULT-09-failed-vwap-reclaim-short": (*M, "SPY % since the 09:50 close <= SPY_T; gate only", False),
 "ULT-13-st7-sharp-long": (*M, "skip while SPY is -0.30..-0.75% from its open and falling over 30 min (+ guard on spy_fo); gate only", False),
 "ULT-14-snap-long": (*M, "SPY 15-min change > floor; gate only", False), "ULT-14-snap-short": (*M, "SPY since the 09:50 close <= cap; gate only", False),
 "ULT-22-wb4-wide-etf-long": (*M, "skip while SPY is -0.30..-0.75% from its open and falling over 30 min; gate only", False),
 "ULT-HV2-shock-snap-etf-long-K": (*M, "H5V leg K (long): base &= univ_ok = skip while SPY is -0.30..-0.75% from its open and falling; the leg itself is the ETF's own one-bar drop", False),
 "ULT-HV1-etf-late-pop-fade-short-X": (*N, "H5V leg X (short): spy_fo is only required to be present (fail safe); the SPY filter applies to long legs only. The file's `fromOpen - spy_fo` line is leg Q, which is not this setup", False),
}

def configs():
    cf = {}
    for f in sorted(glob.glob(str(R / "config/*.yaml"))):
        for k, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
            if not isinstance(v, dict): continue
            full = bool(v.get("module") or v.get("class") or v.get("formula")); o = cf.get(k)
            if o is None or (full, bool(v.get("enabled"))) > (o[0], bool(o[1].get("enabled"))): cf[k] = (full, v)
    return cf
def lits(src):
    o = {}
    for n in ast.parse(src).body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
            try: o[n.targets[0].id] = ast.literal_eval(n.value)
            except Exception: pass
    return o
def reads(m):
    """market columns named as string literals in the module and in the local libs it imports (same folder)"""
    src = (R / m).read_text(); out = {x.group(1) or x.group(0) for x in MRE.finditer(src)}
    for lib in re.findall(r"^\s*(?:from|import)\s+(\w+)", src, re.M):
        p = (R / m).parent / f"{lib}.py"
        if p.exists(): out |= {x.group(1) or x.group(0) for x in MRE.finditer(p.read_text())}
    return out
def way(c, op, v, z=0.0):
    if op in (">", ">=") and v >= z: return 1
    if op in ("<", "<=") and v <= z: return -1
    return 0
def pairs(conds):
    """generator conditions -> (class, kind, strict pairs, loose pairs)"""
    mk = [(c, op, v, way(c, op, v, .5 if c.startswith("breadth") else 0)) for c, op, v in conds if c in MKT]; strict, loose = [], []
    for c, op, v in conds:
        if c in MKT: continue
        w = way(c, op, v) if c in TODAY | VW | {"gap", "gap_atr"} else (1 if c == "new_hod" and v == 1 else -1 if c == "new_lod" and v == 1 else way(c, op, v, .5) if c == "day_pos" else int(v) if c == "vwapReclaim" and op == "==" else 0)
        for mc, mo, mv, mw in mk:
            if not w or not mw or w == mw: continue
            ok = (c in TODAY and mc in ("spy_fo", "qqq_fo", "breadth_open")) or (c in VW and mc == "breadth"); (strict if ok else loose).append(f"{c} {op} {v:g} with {mc} {mo} {mv:g}")
    return ("USES_RS", "conjunction") if strict else ("MARKET_ONLY", "") if mk else ("NOT", ""), strict, loose

if __name__ == "__main__":
    n, acc = {}, {}
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard/*.db"))):          # counts only: no R, no prices
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        for s, k in c.execute("select t.strategy, count(*) from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null group by 1"): n[s] = n.get(s, 0) + k; acc.setdefault(s, []).append(Path(f).stem.replace("mcf-data-", "").replace("mcf-data", "primary"))
    if PREV: n.update({s: n.get(s, 0) for s in pd.read_csv(PREV).setup})                                # the I1 list, even if a setup has no trade in these files
    cf = configs(); rows = []
    for s in sorted(n):
        v = cf.get(s, (0, {}))[1]; m = v.get("module"); ctx = v.get("context"); ctx = list(MKT[:5]) if ctx is True else [ctx] if isinstance(ctx, str) else list(ctx or [])
        r = dict(setup=s, **{"class": "UNKNOWN"}, rs_kind="", rule="", source_file=m or "", by="", context=",".join(ctx), market_cols_read="", loose_divergence=False, composite=False, live_trades=n[s], accounts=",".join(sorted(acc.get(s, []))), type=v.get("type") or v.get("class") or "")
        if not m and not v.get("class") and not v.get("formula"):           # `enabled: false` stubs: the module of the same name in research/
            h = sorted(glob.glob(str(R / f"research/**/{s}.py"), recursive=True)); m = str(Path(h[0]).relative_to(R)) if h else None; r["source_file"] = m or ""
        k = v.get("class") or (s if s in CLS else None)
        if v.get("type") == "heat": r.update({"class": "NOT"}, by="formula", rule="re-weighted heat score of the stock's own components (config formula); no market column", source_file="config (type heat) + mcf/research/heat.py")
        elif k in CLS or v.get("type") in CLS:
            a, b, rule, f, comp = CLS[k if k in CLS else v["type"]]; r.update({"class": a}, rs_kind=b, rule=rule, source_file=f, by="read by hand", composite=comp)
        elif m:
            src = (R / m).read_text(); L = lits(src); rd = reads(m); r["market_cols_read"] = ",".join(sorted(rd)); gen = bool(L.get("CONDS")) and "for nm, op, v in CONDS" in src
            wb = [(a, b, float(c)) for a, b, c in re.findall(r"m &= \(_wb_ind\(df, \"(\w+)\"\) (<=|>=|<|>) (-?[\d.]+)\)", src)]; other = "_wb_parent_mask" in src and len(wb) != len(re.findall(r"^\s+m &= ", src[src.find("_wb_parent_mask = mask"):], re.M))
            if s in HAND: a, b, rule, loose = HAND[s]; r.update({"class": a}, rs_kind=b, rule=rule, by="read by hand", loose_divergence=loose)
            elif gen and not other:
                conds = [tuple(x) for x in L["CONDS"]] + wb; (a, b), st, lo = pairs(conds); bad = {x for x in rd if x in MKT} != {c for c, _, _ in conds if c in MKT} or {x for x in rd if x in MKT} - set(ctx)
                r.update({"class": "UNKNOWN" if bad else a}, rs_kind=b, by="conditions" + (" + Workbench layer" if wb else "") + (" / MARKET COLUMNS DO NOT MATCH" if bad else ""), loose_divergence=bool(lo) and not st,
                         rule=("PAIR: " + " | ".join(st) + " || " if st else "") + "; ".join(f"{c} {o} {x:g}" for c, o, x in conds) + (" || loose: " + " | ".join(lo) if lo and not st else ""))
            elif not rd and not ctx: r.update({"class": "NOT"}, by="no market column", rule="no `context:` in the YAML and no market column / peers read in the module or its local libs: the frame holds the stock's own columns only" + ("; " + "; ".join(L.get("LAYERS", []))[:200] if isinstance(L.get("LAYERS"), list) else ""))
            else: r["by"] = "NEEDS A HAND READ"
        if r["class"] == "UNKNOWN" and not r["rule"]: r["rule"] = "no module / class / formula for this id in the current code (an 'enabled: false' stub); left out of both groups" + ("; its full-day twin " + s + "-FD has no market column" if (R / f"research/bdi/fullday/{s}-FD.py").exists() else "")
        rows.append(r)
    d = pd.DataFrame(rows); d.to_csv(OUT, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 150)
    print(len(d), "setups with Live trades"); print(d.groupby(["class", "rs_kind"], dropna=False).live_trades.agg(["size", "sum"]).rename(columns={"size": "setups", "sum": "closed_live_trades"})); print(d.groupby(["class", "by"]).size())
    print("loose_divergence (class unchanged):", int(d.loose_divergence.sum())); print(d[d["class"].isin(["USES_RS", "UNKNOWN"])][["setup", "class", "rs_kind", "live_trades", "accounts", "rule"]].to_string())
    if PREV: p = set(pd.read_csv(PREV).setup); print("new since the I1 list:", sorted(set(d.setup) - p))
