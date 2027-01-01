"""I11 / T3 Live, step 1 (BLIND): which Live setups USE MARKET CONTEXT = an entry condition that really runs reads an index's direction or state TODAY
(spy_fo, qqq_fo, qqq_vwap, the index-dip trigger of index_dip_bounce, or a Compass / GATE state if any rule had one). PREREG.md "T3. In setups".
Written BEFORE any trade R is looked at: the SQL below reads setup ids and trade COUNTS only (never R, never prices).

Start = I5's rule file (../../ind-rs/results/t3_live_rules.csv, 313 setups, itself written before any R), re-read for the setups it lacks. How each rule is decided (not a word search):
  1. Generator modules (CONDS evaluated by `for nm, op, v in CONDS`) and hand-added Workbench layers (`m &= (_wb_ind(df, "<col>") <op> <v>)`): the conditions are parsed again
     from the module in the code checkout; the market columns among them decide the class. Checked against I5's `market_cols_read`.
  2. A lab module without `context:` and without a market column in the module or its local libs cannot read the market -> NOT (I5's "no market column").
  3. Every other module / class: read by hand (HAND below, one line each, from I5's hand reading of the deciding line; the I11 class is decided here).
Groups (PREREG):
  USES     sub INDEX_DIRECTION  a condition on SPY / QQQ direction or state today (from the open, since 09:50, vs VWAP, a dip / turn, a recent SPY change)
  NOT      sub BREADTH_ONLY     market read through breadth / breadth_open only (I17's question; described subgroup, nothing is built on it)
           sub PREOPEN_ONLY     pre-open regime only (spy_prng, disp_prev)
           sub RS_DIFF_ONLY     stock-minus-index difference with no index condition of its own (I5's question)
           sub NONE             no market reading in an entry condition
  unknown  could not be read (left out, counted)
No rule reads the Compass, GATE1 or W60 (grep of mcf/strategies and the modules: none).
usage: MCF_ROOT=/home/user/mcf-code python t3_live_rules.py JOURNALS I5_RULES_CSV OUT_CSV      Educational only - not financial advice."""
import ast, glob, os, re, sqlite3, sys
from pathlib import Path
import pandas as pd, yaml
R = Path(os.environ.get("MCF_ROOT", "/home/user/mcf-code")); J, I5, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
IDXC, BRC, PREC = {"spy_fo", "qqq_fo", "qqq_vwap"}, {"breadth", "breadth_open"}, {"spy_prng", "disp_prev"}; MKT = IDXC | BRC | PREC
U, B, P, D, N = ("USES", "INDEX_DIRECTION"), ("NOT", "BREADTH_ONLY"), ("NOT", "PREOPEN_ONLY"), ("NOT", "RS_DIFF_ONLY"), ("NOT", "NONE")
S950 = "SPY % change since its 09:50 close is an entry gate"
# hand-read rules (I5 read the deciding line before any R; the I11 class is decided here, before any R)
HAND = {
 "BEG-GNG-gap-and-go-long": (*N, "own gap + own VWAP"), "BEG-ORB-orb15-inplay-stopOR": (*N, "own OR15 side + RVOL rank"),
 "CWT14-failbrk-orl-p10-long-WB5": (*U, S950 + " (>= floor)"),
 "CWT14-failbrk-pdl-p05-R2A-long": (*P, "long only on days SPY's PRIOR-day range / ATR (spy_prng) is above the cut: pre-open regime, not today's direction"),
 "CWT14-failbrk-pdl-p05-R2A-short": (*P, "short only on days SPY's PRIOR-day range / ATR (spy_prng) is below the cut: pre-open regime, not today's direction"),
 "ETFDISP-late-dip-hidisp-long": (*U, "prior-day dispersion floor AND skip while SPY is -0.30..-0.75% from its open and falling: the second part reads SPY's state today"),
 "GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long": (*B, "breadth thrust + (fromOpen - spy_fo) >= 0: breadth, and a stock-minus-SPY difference with no SPY condition of its own"),
 "GEN-POD1022-02-breadth-thrust-index-etf-holdtr-long": (*U, "breadth thrust + qqq_vwap > 0 + spy_fo off its day low; trades SPY / QQQ / IWM / DIA"),
 "LD1-ns1-breadthup-t05s1-long": (*B, "breadth rising (>= two bars earlier + 0.05)"), "LD5-st2-breadthup-t05s1-long": (*B, "breadth rising (>= two bars earlier + 0.05)"),
 "LD2-qqq-dip015-breadthturn-tqqq-t05s1-long": (*U, "QQQ dip from its open, then breadth turn and QQQ up-bar"),
 "LD6-spy-dip020atr-breadthturn-spxl-holdtr-long": (*U, "SPY dip from its open, then breadth turn and SPY up-bar"), "LD8-spy-dip030-breadthturn-spxl-holdtr-long": (*U, "SPY dip from its open, then breadth turn and SPY up-bar"),
 "LD3-st2-idxturn-t05s1-long": (*U, "SPY running low since 09:35 <= -0.15% and SPY >= that low + 0.10 (dip then turn)"), "LD7-ns1-idxturn-holdtr-long": (*U, "SPY running low since 09:35 <= -0.15% and SPY >= that low + 0.10 (dip then turn)"),
 "MF3-open-flowsell-rsi5hi-WB2": (*U, "Workbench layer: spy_fo <= 0"), "NM-MF3-qqqdn-gapdn-FD": (*U, "qqq_fo < 0 is a gate"),
 "NM-RWN3-ns3-spyup-early-short": (*U, "(fo < -2) & (spy > 0): SPY above its open is a condition"), "NM-RWN4-ns2-spyup05-notfri-short": (*U, "(fo > 2) & (spy > 0.5): SPY is a gate"),
 "NM-RWN5-ns3-mon-weakrs-short": (*D, "(fo - spy < 0): stock minus SPY from the open; no SPY condition of its own"), "NM-RWN5-ns3-mon-weakrs-short-WB3": (*D, "(fo - spy < 0) & (vr >= 0.45): stock minus SPY; no SPY condition of its own"),
 "NM-RWR1-exh150-gapdn-spyup-pm-short": (*U, "(gap < -1) & (spy_fo > 0.5): SPY is a gate"), "NM-RWR3-ns3-qqqup-early-short": (*U, "(fromOpen < -2) & (qqq_fo > 0): QQQ above its open is a condition"),
 "NM-RWR4-ns2-up3-qqqup-slopedn-short": (*U, "(fromOpen > 3) & (qqq_fo > 0): QQQ is a gate"),
 "RW1-gapdn-bounce-flowsell-short-FD-WB3": (*U, S950 + " (<= cap)"), "RW3-gapdn-rsi5pop-flowsell-short-FD-WB4": (*U, S950 + " (no entries after 09:50 while SPY is up more than the cap)"),
 "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4": (*U, S950 + " (<= cap)"), "RW7-gapdn-bounce-early-short-FD-WB3": (*U, S950 + " (<= cap) and SPY's last 30 min <= cap"),
 "ST7-rsi50dn-long-pm-t1s1-FD-WB1": (*U, S950 + " (<= cap)"), "ST7Q-rsi50dn-qqqbelowvwap-long-t1s1-FD": (*U, "filter qqq_vwap_below: QQQ at or below its session VWAP"),
 "ULT-05-withgap-cont-long": (*U, "(sgn * spy_since_0950 >= -0.10): SPY not against the trade since 09:50"), "ULT-05-withgap-cont-short": (*U, "(sgn * spy_since_0950 >= -0.10): SPY not against the trade since 09:50"),
 "ULT-07-pm-volatile-dip-long": (*U, "SPY 30-minute return > floor"), "ULT-09-failed-vwap-reclaim-short": (*U, "SPY % since the 09:50 close <= cap"),
 "ULT-13-st7-sharp-long": (*U, "skip while SPY is -0.30..-0.75% from its open and falling over 30 min"), "ULT-14-snap-long": (*U, "SPY 15-min change > floor"), "ULT-14-snap-short": (*U, "SPY since the 09:50 close <= cap"),
 "ULT-22-wb4-wide-etf-long": (*U, "skip while SPY is -0.30..-0.75% from its open and falling over 30 min"), "ULT-HV2-shock-snap-etf-long-K": (*U, "leg K (long): skip while SPY is -0.30..-0.75% from its open and falling"),
 "ULT-HV1-etf-late-pop-fade-short-X": (*N, "leg X (short): spy_fo only has to be present (fail safe); no SPY direction condition runs for this leg"),
 "SR-R10F-inplay-momentum-1100": (*D, "score from the stock's return minus its sector ETF's (SPY when no sector) + own parts; no index condition of its own"),
 "SR-R9D-inplay-sectorstrength-1130": (*D, "stock minus sector-ETF / SPY return votes; no index condition of its own"), "SR-R9F-inplay-momentum-vote": (*D, "stock minus SPY / sector return votes; no index condition of its own"),
 "intraday_momentum": (*U, "trades SPY / QQQ / IWM / DIA on the sign of that index ETF's own return to 10:00: the rule reads an index's direction today (I5 had NOT for relative strength)"),
 "orb20_a": (*N, "own opening range + own VWAP side"), "orb20_a-WB3": (*N, "own opening range + own VWAP side"),
}
TYPE = {"index_dip_bounce": (*U, "the index-dip trigger: SPY / QQQ dip from the open, then recovery; trades the index / leveraged tracker"), "heat": (*N, "re-weighted heat score of the stock's own components; no market column")}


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
def conds(m):
    """(generator CONDS + Workbench layers) of a module, or None when it is not a plain generator module"""
    src = (R / m).read_text(); L = lits(src)
    if not (L.get("CONDS") and "for nm, op, v in CONDS" in src): return None
    wb = [(a, b, float(c)) for a, b, c in re.findall(r"m &= \(_wb_ind\(df, \"(\w+)\"\) (<=|>=|<|>) (-?[\d.]+)\)", src)]
    if "_wb_parent_mask" in src and len(wb) != len(re.findall(r"^\s+m &= ", src[src.find("_wb_parent_mask = mask"):], re.M)): return None
    return [tuple(x) for x in L["CONDS"]] + wb


if __name__ == "__main__":
    n, acc = {}, {}
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard/*.db"))):          # counts only: no R, no prices
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        for s, k in c.execute("select t.strategy, count(*) from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null group by 1"): n[s] = n.get(s, 0) + k; acc.setdefault(s, []).append(Path(f).stem.replace("mcf-data-", "").replace("mcf-data", "primary"))
    P5 = pd.read_csv(I5).set_index("setup"); n.update({s: n.get(s, 0) for s in P5.index}); cf = configs(); rows = []
    for s in sorted(n):
        v = cf.get(s, (0, {}))[1]; m = v.get("module"); p5 = P5.loc[s] if s in P5.index else None; ty = v.get("type") or v.get("class") or ""
        r = dict(setup=s, group="unknown", subgroup="", index_cols="", rule="", by="", source_file=m or "", live_trades=n[s], accounts=",".join(sorted(acc.get(s, []))), type=ty, i5_class=p5["class"] if p5 is not None else "", new_since_I5=p5 is None)
        if not m and not v.get("class") and not v.get("formula"):
            h = sorted(glob.glob(str(R / f"research/**/{s}.py"), recursive=True)); m = str(Path(h[0]).relative_to(R)) if h else None; r["source_file"] = m or ""
        c = conds(m) if m else None
        if s in HAND: a, b, rule = HAND[s]; r.update(group=a, subgroup=b, rule=rule, by="read by hand")
        elif ty in TYPE or (v.get("class") or "") in TYPE: a, b, rule = TYPE[ty if ty in TYPE else v["class"]]; r.update(group=a, subgroup=b, rule=rule, by="read by hand (class)")
        elif c is not None:
            mk = sorted({x[0] for x in c if x[0] in MKT}); i5 = set() if p5 is None or pd.isna(p5.market_cols_read) else set(p5.market_cols_read.split(","))
            a, b = U if IDXC & set(mk) else B if BRC & set(mk) else P if PREC & set(mk) else N
            r.update(group=a, subgroup=b, index_cols=",".join(mk), rule="; ".join(f"{x[0]} {x[1]} {x[2]:g}" for x in c), by="conditions" + ("" if p5 is None or i5 == set(mk) else " / DIFFERS FROM I5"))
        elif p5 is not None and p5.by == "no market column": r.update(group="NOT", subgroup="NONE", rule="no `context:` in the YAML and no market column in the module or its local libs (I5's reading): the frame holds the stock's own columns only", by="no market column")
        elif m: r["by"] = "NEEDS A HAND READ"
        if r["group"] == "unknown" and not r["rule"]: r["rule"] = "no module / class / formula for this id in the current code (an 'enabled: false' stub); left out of both groups"
        rows.append(r)
    d = pd.DataFrame(rows); d.to_csv(OUT, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 140)
    print(len(d), "setups with Live trades (or on I5's list)"); print(d.groupby(["group", "subgroup"]).live_trades.agg(["size", "sum"]).rename(columns={"size": "setups", "sum": "closed_live_trades_all_dates"})); print(d.groupby(["group", "by"]).size())
    print(d[d.by.str.contains("DIFFERS|NEEDS") | (d.group == "unknown") | d.new_since_I5][["setup", "group", "subgroup", "index_cols", "by", "live_trades", "rule"]].to_string())
    print("I5 class x I11 group:"); print(pd.crosstab(d.i5_class, [d.group, d.subgroup]))
