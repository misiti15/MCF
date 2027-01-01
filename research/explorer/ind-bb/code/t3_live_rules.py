"""I14 / T3 Live, step 1 (BLIND): which Live setups USE A BOLLINGER BAND / Z-SCORE OF PRICE = an entry condition that really runs reads how far the close sits from its own rolling
average in standard deviations (`z12`, `bb_pctb12` of mcf/research/arena/indicators.py: 12 five-minute closes, population sd; %B = (z12 + 2) / 4) or an equivalent (PREREG.md "T3").
Written BEFORE any trade R is looked at: the SQL below reads setup ids and trade COUNTS only (never R, never prices).

Adapted from ../../ind-micro/code/t3_live_rules.py (I12; same setup list, same parsers). How each rule is decided (not a word search):
  1. Generator modules (CONDS evaluated by `for nm, op, v in CONDS`) and hand-added Workbench layers (`m &= (_wb_ind(df, "<col>") <op> <v>)`): the conditions are parsed from the
     module in the code checkout. A condition on `z12` or `bb_pctb12` = USES. The indicator registry was read in full (2027-01-01): no other registered indicator divides a
     distance from a rolling average by a rolling standard deviation. Relatives that are NOT a band / z-score of price are listed in `rel_cols` for the reader only:
     `sma20_dist_pct`, `sma50_dist_pct` (% from a moving average, no sd), `pricePosition`, `day_pos` (position in a high-low range), `vwap_atr`, `vwapDistPct` (VWAP: I1), `rv12`.
  2. Every other module / class: the code (docstrings, comments and strings stripped) of each hand-read module on I12's list, of the local libs (cwt_live_lib, liq_live_lib,
     pdl1a_lib, heat_lib, H5V), of mcf/strategies/*.py and of mcf/research/setup_lab.py was searched for any standard deviation, rolling window, band, sigma or z-score
     (`.std(`, `np.std`, `nanstd`, `rolling`, `z12`, `bb_`, `boll`, `zscore`, `sigma`, `kelt`, `sd`, `band`, `var(`) and EVERY hit was opened and read (2027-01-01):
       - RW6G1-ns2-up3-vwap2sd-short (+ -FD, -FD-WB3): `vwap_band_block` = no short while the close has been above VWAP + 2 volume-weighted sd of the typical price since the last
         close at or below VWAP. A band, but around the session VWAP with a cumulative volume-weighted sd (I1's "VWAP std bands"), not around a rolling average of closes.
         -> NOT, sub VWAP_BAND (the nearest relative, shown apart).
       - ST stack (`fam in ("band05", "band10")`): a VWAP +- 0.5 / 1.0 ATR cross family of the shared trigger function; no Live ST setup uses that family, and it has no sd. NOT.
       - CWT13 vwapstretch "z05 / z075": distance from VWAP >= z x ATR (not an sd). NOT.
       - ULT-13 / H5V `UNIV_BAND`: a from-open range for the universe. POD modules: rolling minima of breadth. setup_lab: rolling SMA / volume / 20-bar high-low. heat_lib: rolling
         sums / range position. mcf/strategies/setups.py `VWAPReversion` (vwap_std) and `NoiseBandMomentum`: classes that no Live setup id uses. All NOT.
     A safety check below refuses a hand-read module whose code contains a standard deviation unless it is on the VWAP_BAND list.
Groups (PREREG):
  USES     sub Z12        `z12` condition (<= low: stretched below its 12-bar average; >= high: stretched above)
           sub BB_PCTB12  `bb_pctb12` condition (the same information as z12)
  NOT      sub VWAP_BAND  VWAP +- 2 sd guard (I1's reading, not a Bollinger band of closes)
           sub NONE       no band / z-score of price in an entry condition
  unknown  could not be read (left out, counted)
`bb_side` = what the condition asks of the stock: "low" (<=: close under its average / lower band) or "high" (>=). `bb_vs_trade` = that sign times the trade side:
"with" = the setup enters stretched in its own direction (long on high z / short on low z), "against" = a fade (long on low z / short on high z).
usage: MCF_ROOT=/home/user/MCF python t3_live_rules.py JOURNALS I12_RULES_CSV OUT_CSV      Educational only - not financial advice."""
import ast, glob, os, re, sqlite3, sys
from pathlib import Path
import pandas as pd, yaml
R = Path(os.environ.get("MCF_ROOT", "/home/user/MCF"))
BBC = {"z12": "Z12", "bb_pctb12": "BB_PCTB12"}; REL = {"sma20_dist_pct", "sma50_dist_pct", "pricePosition", "day_pos", "vwap_atr", "vwapDistPct", "rv12"}
VB = "vwap_band_block: no short while the close has been above VWAP + 2 volume-weighted sd since the last close at or below VWAP (a VWAP band: I1's reading, not a rolling-average band of closes)"
HAND = {"RW6G1-ns2-up3-vwap2sd-short": ("NOT", "VWAP_BAND", VB), "RW6G1-ns2-up3-vwap2sd-short-FD": ("NOT", "VWAP_BAND", VB), "RW6G1-ns2-up3-vwap2sd-short-FD-WB3": ("NOT", "VWAP_BAND", VB)}
NOBB = "read by hand: the mask tests frame columns / levels only (no standard deviation of closes, no rolling-average band, no z-score of price)"
TYPE_RULE = {"heat": "re-weighted heat score of the stock's own components (20-bar range position, RSI, volume, trend); no sd band", "index_dip_bounce": "index dip from the open, then recovery off the running low; read on the index ETF",
             "beg_gap_and_go": "gap + RVOL + prior close above VWAP, buy-stop the 09:30-09:49 high", "beg_orb15": "side from the 09:30-09:44 candle, stop-entry at the range extreme", "orb20": "side from the 09:30 open -> 09:49 close + VWAP agreement; stop-entry at the range extreme",
             "sr_r10f": "vote score (gap, return from open, VWAP, OR side, EMA, sector)", "sr_r9d": "vote score (gap, return from open, VWAP, OR side, EMA, sector)", "sr_r9f": "vote score (gap, return from open, VWAP, OR side, EMA, sector)", "intraday_momentum": "sign of the index ETF's return to 10:00"}
SD = re.compile(r"\.std\(|np\.std|nanstd|z12|bb_pctb|boll|zscore|z_score|kelt|np\.sqrt\(np\.clip\(var")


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
    """(generator CONDS + Workbench layers, SIDE) of a module, or None when it is not a plain generator module"""
    src = (R / m).read_text(); L = lits(src)
    if not (L.get("CONDS") and "for nm, op, v in CONDS" in src): return None
    wb = [(a, b, float(c)) for a, b, c in re.findall(r"m &= \(_wb_ind\(df, \"(\w+)\"\) (<=|>=|<|>) (-?[\d.]+)\)", src)]
    if "_wb_parent_mask" in src and len(wb) != len(re.findall(r"^\s+m &= ", src[src.find("_wb_parent_mask = mask"):], re.M)): return None
    return [tuple(x) for x in L["CONDS"]] + wb, L.get("SIDE")
def code_only(m):
    t = ast.parse((R / m).read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and not re.fullmatch(r"\w+", n.value): n.value = ""
    return ast.unparse(t)


if __name__ == "__main__":
    J, I12, OUT = (Path(a) for a in sys.argv[1:4]); n, acc = {}, {}
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard/*.db"))):          # counts only: no R, no prices
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        for s, k in c.execute("select t.strategy, count(*) from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null group by 1"): n[s] = n.get(s, 0) + k; acc.setdefault(s, []).append(Path(f).stem.replace("mcf-data-", "").replace("mcf-data", "primary"))
    P = pd.read_csv(I12).set_index("setup"); cf = configs(); rows = []; READ = set(P.source_file.dropna())
    for s in sorted(n):
        v = cf.get(s, (0, {}))[1]; m = v.get("module"); ty = v.get("type") or v.get("class") or ""
        r = dict(setup=s, group="unknown", subgroup="", bb_cols="", bb_side="", trade_side="", bb_vs_trade="", rel_cols="", rule="", by="", source_file=m or "", live_trades=n[s], accounts=",".join(sorted(acc.get(s, []))), type=ty, on_I12_list=s in P.index)
        if not m and not v.get("class") and not v.get("formula"):
            h = sorted(glob.glob(str(R / f"research/**/{s}.py"), recursive=True)); m = str(Path(h[0]).relative_to(R)) if h else None; r["source_file"] = m or ""
        c = conds(m) if m else None
        if s in HAND: a, b, rule = HAND[s]; assert "vwap_band_block" in code_only(m); r.update(group=a, subgroup=b, rule=rule, by="read by hand")
        elif c is not None:
            c, side = c; cols = {x[0] for x in c}; w = sorted(cols & set(BBC)); r.update(rule="; ".join(f"{x[0]} {x[1]} {x[2]:g}" for x in c), by="conditions", rel_cols=",".join(sorted(cols & REL)), trade_side=side or "")
            if w:
                sg = {("low" if x[1] in ("<=", "<") else "high") for x in c if x[0] in BBC}; assert len(sg) == 1 and side in ("long", "short"), (s, c, side); sg = sg.pop()
                r.update(group="USES", subgroup="+".join(BBC[x] for x in w), bb_cols=",".join(w), bb_side=sg, bb_vs_trade="with" if (sg == "high") == (side == "long") else "against")
            else: r.update(group="NOT", subgroup="NONE")
        elif m and m in READ:
            k = code_only(m); assert not SD.search(k), (s, m, SD.search(k).group(0))
            r.update(group="NOT", subgroup="NONE", rule=NOBB, by="read by hand (no band / z-score)")
        elif ty in TYPE_RULE or s in TYPE_RULE: r.update(group="NOT", subgroup="NONE", rule=TYPE_RULE.get(ty) or TYPE_RULE[s], by="read by hand (class)")
        elif m: r["by"] = "NEEDS A HAND READ"
        if r["group"] == "unknown" and not r["rule"]: r["rule"] = "no module / class / formula for this id in the current code (an 'enabled: false' stub); left out of both groups"
        rows.append(r)
    d = pd.DataFrame(rows); d.to_csv(OUT, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 130)
    print(len(d), "setups with closed Live trades"); print(d.groupby(["group", "subgroup"]).live_trades.agg(["size", "sum"]).rename(columns={"size": "setups", "sum": "closed_live_trades_all_dates_all_accounts"})); print(d.groupby(["group", "by"]).size())
    print(d[(d.group == "USES") | (d.subgroup == "VWAP_BAND") | (d.group == "unknown") | d.by.str.contains("NEEDS")][["setup", "group", "subgroup", "bb_side", "trade_side", "bb_vs_trade", "by", "live_trades", "accounts", "rule"]].to_string())
    print("setups with >= 20 closed trades (all accounts, all dates) per group:"); print(d[d.live_trades >= 20].groupby(["group", "subgroup"]).size()); print("not on I12's list:", list(d[~d.on_I12_list].setup))
    print("NOT setups with a relative (rel_cols):", int(((d.group == "NOT") & (d.rel_cols != "")).sum()), d[(d.group == "NOT") & (d.rel_cols != "")].rel_cols.str.split(",").explode().value_counts().to_dict())
