"""I12 / T3 Live, step 1 (BLIND): which Live setups USE BAR SHAPE = an entry condition that really runs reads the wick, body or close location of a bar, a count of bars in a row,
or an inside / outside / engulfing bar (PREREG.md "T3. In setups"). Written BEFORE any trade R is looked at: the SQL below reads setup ids and trade COUNTS only (never R, never prices).

Start = I5's rule file (../../ind-rs/results/t3_live_rules.csv, itself written before any R), re-read for the setups it lacks. How each rule is decided (not a word search):
  1. Generator modules (CONDS evaluated by `for nm, op, v in CONDS`) and hand-added Workbench layers (`m &= (_wb_ind(df, "<col>") <op> <v>)`): the conditions are parsed from the module
     in the code checkout. A condition on `upper_wick` / `lower_wick` (wick share of the 5-minute decision bar, mcf/research/setup_lab.py) = USES / WICK. No other registered
     indicator is a bar-shape reading (mcf/research/arena/indicators.py read in full: hh_count6 / ll_count6 are counts among 6 bars, not in a row, and no Live CONDS uses them).
  2. Every other module / class was read by hand (2027-01-01, the mask and its local libs: cwt_live_lib.py, liq_live_lib.py, pdl1a_lib.py, H5V.py, the ST stack, the POD modules,
     mcf/strategies/*.py). HAND below holds every setup whose rule compares a bar's open / high / low / close with each other or with the previous bar; every other hand-read module
     tests frame columns only (RSI, VWAP, SMA, gap, fromOpen, heat, buyPressure / flow, level breaks) and is NOT / NONE. A safety check refuses a module outside the list that was read.
Groups (PREREG):
  USES     sub WICK            `upper_wick` / `lower_wick` condition on the 5-min decision bar (Setup Generator trigger)
           sub CLOSE_LOCATION  a bar's close location inside its own range is tested (CWT09 "closes in the lower half of its range")
           sub BAR_RUN         a fixed count of bars in a row must each pass a bar test (CWT12 coil: the last 4 / 6 bars each narrow and closing just under the high of day).
                               This is a run of NARROW bars, not a run of up / down closes: it is in USES by the plan's wording ("a count of bars in a row") and is shown apart.
  NOT      sub CANDLE_COLOUR   only the colour of the opening candle (09:30 open -> 09:44 / 09:49 close) sets the side (PREREG: a described subgroup under NOT)
           sub PREV_BAR        this bar against the previous bar's high / low only (close above the prior high, lower high, higher low): not a wick, body, close location,
                               streak or inside / outside / engulfing test, so NOT; listed apart because it is the nearest relative
           sub NONE            no bar-shape reading in an entry condition (buyPressure / flow readers included: I6's question; `flow_cols` lists them for generator modules)
  unknown  could not be read (left out, counted)
usage: MCF_ROOT=/home/user/mcf-code python t3_live_rules.py JOURNALS I5_RULES_CSV I11_RULES_CSV OUT_CSV      Educational only - not financial advice."""
import ast, glob, os, re, sqlite3, sys
from pathlib import Path
import pandas as pd, yaml
R = Path(os.environ.get("MCF_ROOT", "/home/user/mcf-code"))
WICK, FLOW = {"upper_wick", "lower_wick"}, {"buyPressure", "flow3", "flow9prev", "flow_shift", "obv6"}; SHAPE_LIKE = {"hh_count6", "ll_count6"}
UW, UC, UR, NC, NP, NN = ("USES", "WICK"), ("USES", "CLOSE_LOCATION"), ("USES", "BAR_RUN"), ("NOT", "CANDLE_COLOUR"), ("NOT", "PREV_BAR"), ("NOT", "NONE")
LH = "cwt_live_lib.a7 trig 2: a bounce bar reaching VWAP (or the 09:30-10:00 high) that closes in the LOWER HALF of its own range: (close - low) < 0.5 x (high - low)"
COIL = "cwt_live_lib.b4a: the last {n} bars EACH narrower than half the mean range of earlier bars and each closing within 0.25 ATR under the high of day (a run of narrow bars)"
FL = "cwt_live_lib.b5: after a panic flush, the first bar that closes above the PREVIOUS bar's high"
VS = "cwt_live_lib.b2: stretched from VWAP at the session extreme, then this bar makes a {w} than the previous bar"
HAND = {
 "CWT09-gapdn-bounce-g10-lowerhalf-short": (*UC, LH), "CWT09-gapdn-bounce-g5-lowerhalf-short": (*UC, LH),
 "CWT12-coil-k4-long": (*UR, COIL.format(n=4)), "CWT12-coil-k6-long": (*UR, COIL.format(n=6)),
 "CWT05-flush-m05-v3-long": (*NP, FL), "CWT05-flush-m05-v5-long": (*NP, FL), "CWT05-flush-m075-v3-long": (*NP, FL), "CWT05-flush-m075-v5-long": (*NP, FL),
 "CWT13-vwapstretch-z05-long": (*NP, VS.format(w="higher low")), "CWT13-vwapstretch-z075-long": (*NP, VS.format(w="higher low")),
 "CWT13-vwapstretch-z05-short": (*NP, VS.format(w="lower high")), "CWT13-vwapstretch-z075-short": (*NP, VS.format(w="lower high")),
 "CWT04-backside-lh-a15-short": (*NP, "cwt_live_lib.b1 trig 2: the bounce retraces 38-62% of the drop and the bar closes below the PREVIOUS bar's low"),
 "CWT04-backside-lh-a25-short": (*NP, "cwt_live_lib.b1 trig 2: the bounce retraces 38-62% of the drop and the bar closes below the PREVIOUS bar's low"),
 "BEG-ORB-orb15-inplay-stopOR": (*NC, "side from the 09:30-09:44 candle: up candle (09:44 close > 09:30 open) -> buy-stop the range high, down candle -> sell-stop the low, doji -> none"),
 "orb20_a": (*NC, "side from the 09:30 open -> 09:49 close (c > o long, c < o short) + VWAP agreement; stop-entry at the range extreme"),
 "orb20_a-WB3": (*NC, "side from the 09:30 open -> 09:49 close (c > o long, c < o short) + VWAP agreement; stop-entry at the range extreme"),
 "ULT-HV1-etf-late-pop-fade-short-X": (*NN, "H5V.py leg X: ret3, di_diff7, ret12, atr_d_pct only. (`lower_wick >= 0.3` belongs to leg V, which is not this setup)"),
 "ULT-HV2-shock-snap-etf-long-K": (*NN, "H5V.py leg K: one-bar return <= -k x ATR% and vol_climax >= 2. (`lower_wick >= 0.3` belongs to leg V, which is not this setup)"),
}
NOSHAPE = "read by hand: the mask tests frame columns / levels only (no open-high-low-close shape of a bar, no run of bars, no inside / outside / engulfing test)"
TYPE_RULE = {"heat": "re-weighted heat score of the stock's own components (20-bar range position, RSI, volume, trend); no bar-shape column", "index_dip_bounce": "index dip from the open, then recovery off the running low; read on the index ETF",
             "beg_gap_and_go": "gap + RVOL + prior close above VWAP, buy-stop the 09:30-09:49 high", "sr_r10f": "vote score (gap, return from open, VWAP, OR side, EMA, sector)", "sr_r9d": "vote score (gap, return from open, VWAP, OR side, EMA, sector)",
             "sr_r9f": "vote score (gap, return from open, VWAP, OR side, EMA, sector)", "intraday_momentum": "sign of the index ETF's return to 10:00"}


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
def code_only(m):
    """the module's code with docstrings, comments and string constants removed (for the safety check only)"""
    t = ast.parse((R / m).read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and not re.fullmatch(r"\w+", n.value): n.value = ""
    return ast.unparse(t)


if __name__ == "__main__":
    J, I5, I11, OUT = (Path(a) for a in sys.argv[1:5]); n, acc = {}, {}
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard/*.db"))):          # counts only: no R, no prices
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        for s, k in c.execute("select t.strategy, count(*) from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null group by 1"): n[s] = n.get(s, 0) + k; acc.setdefault(s, []).append(Path(f).stem.replace("mcf-data-", "").replace("mcf-data", "primary"))
    P5 = pd.read_csv(I5).set_index("setup"); n.update({s: n.get(s, 0) for s in P5.index}); cf = configs(); rows = []
    READ = set(pd.read_csv(I11).source_file.dropna())          # the module files that were opened and read for this file (the triage list of 2027-01-01)
    for s in sorted(n):
        v = cf.get(s, (0, {}))[1]; m = v.get("module"); ty = v.get("type") or v.get("class") or ""
        r = dict(setup=s, group="unknown", subgroup="", shape_cols="", flow_cols="", rule="", by="", source_file=m or "", live_trades=n[s], accounts=",".join(sorted(acc.get(s, []))), type=ty, new_since_I5=s not in P5.index)
        if not m and not v.get("class") and not v.get("formula"):
            h = sorted(glob.glob(str(R / f"research/**/{s}.py"), recursive=True)); m = str(Path(h[0]).relative_to(R)) if h else None; r["source_file"] = m or ""
        c = conds(m) if m else None
        if s in HAND: a, b, rule = HAND[s]; r.update(group=a, subgroup=b, rule=rule, by="read by hand")
        elif c is not None:
            cols = {x[0] for x in c}; w = sorted(cols & WICK); assert not cols & SHAPE_LIKE, (s, cols)
            a, b = UW if w else NN; r.update(group=a, subgroup=b, shape_cols=",".join(w), flow_cols=",".join(sorted(cols & FLOW)), rule="; ".join(f"{x[0]} {x[1]} {x[2]:g}" for x in c), by="conditions")
        elif m and m in READ:
            k = code_only(m); assert "wick" not in k.lower() or "H5V" in m, (s, m)
            r.update(group="NOT", subgroup="NONE", rule=NOSHAPE, by="read by hand (no bar-shape test)", flow_cols=",".join(sorted(x for x in FLOW if x in k)))
        elif ty in TYPE_RULE or s in TYPE_RULE: r.update(group="NOT", subgroup="NONE", rule=TYPE_RULE.get(ty) or TYPE_RULE[s], by="read by hand (class)")
        elif m: r["by"] = "NEEDS A HAND READ"
        if r["group"] == "unknown" and not r["rule"]: r["rule"] = "no module / class / formula for this id in the current code (an 'enabled: false' stub); left out of both groups"
        rows.append(r)
    d = pd.DataFrame(rows); d.to_csv(OUT, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 150)
    print(len(d), "setups with Live trades (or on I5's list)"); print(d.groupby(["group", "subgroup"]).live_trades.agg(["size", "sum"]).rename(columns={"size": "setups", "sum": "closed_live_trades_all_dates_all_accounts"})); print(d.groupby(["group", "by"]).size())
    print(d[(d.group == "USES") | d.subgroup.isin(["CANDLE_COLOUR", "PREV_BAR"]) | (d.group == "unknown") | d.by.str.contains("NEEDS")][["setup", "group", "subgroup", "shape_cols", "by", "live_trades", "accounts", "rule"]].to_string())
    print("setups with >= 20 closed trades (all accounts, all dates) per group:"); print(d[d.live_trades >= 20].groupby(["group", "subgroup"]).size())
