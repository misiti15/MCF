"""I16 / T3 2-year screen, step 0 (BLIND): which Live setups USE A PRIOR-DAY LEVEL OR A ROUND-NUMBER DISTANCE = an entry condition that really runs reads the traded stock's prior-day
high / low (`dist_pdh_atr`, `dist_pdl_atr`, or the level rebuilt from them) or `dist_round_atr` (PREREG.md "T3"). Written BEFORE any screen R exists: this script reads setup ids,
module code and config only (never R, never prices). It is the screen analyst's own list, used only if the Live analyst's results/t3_live_rules.csv does not exist when the signals are built.
Setup list = the 316 Live setups of I14's list (../../ind-bb/results/t3_live_rules.csv: ids, module paths, closed-trade counts; its band groups are NOT read).
Adapted from ../../ind-bb/code/t3_live_rules.py (same parsers `configs`, `lits`, `conds`, `code_only`). How each rule is decided (not a word search):
  1. Generator modules (CONDS) and hand-added Workbench layers (`_wb_ind`): a condition on `dist_pdh_atr` / `dist_pdl_atr` = USES (sub PD); on `dist_round_atr` = USES (sub ROUND).
     The indicator registry (mcf/research/arena/indicators.py) was read in full (2027-01-02): the only other columns built from the prior-day levels are `prev_range_atr` and
     `day_vs_prev_range` (the WIDTH of yesterday's range, = dist_pdh_atr + dist_pdl_atr: no position against a level) -> NOT, sub PD_RANGE (nearest relative, shown apart).
     `gap`, `from_pc*` read the prior CLOSE (not a prior-day high / low): NOT, listed in rel_cols for the reader only.
  2. Hand-read modules: the code (strings stripped) of every one was searched for pdh / pdl / prev_high / prev_low / dist_pd / dist_round / round / prng / prior / yest / prev_ and
     every hit and every imported local lib was opened and read (2027-01-02):
       - CWT14-failbrk-pdh-* / -pdl-* (cwt_live_lib.b3 with level='PD'): failed break of the prior-day high / low. USES, sub PD_LEVEL. CWT14-failbrk-orl-* use the opening range: NOT.
       - CWT14-failbrk-pdl-p05-R2A-long / -short (pdl1a_lib = the same PD signal + a SPY prior-day-range day switch `spy_prng`): USES, sub PD_LEVEL (the stock's own level; the SPY part is market-only).
       - LIQ-pdl-sweep-* (liq_live_lib.sweep with level="PD"): sweep of the prior-day low. USES, sub PD_LEVEL. LIQ-orl-sweep-*: opening range, NOT.
       - ST stack (shared trigger function): TRIGGER family `pdbrk` / `pdfail` or a FILTER `pd_inside` / `pd_out_with` = USES, sub PD_LEVEL. Other ST setups carry the same function
         text but never run those branches: NOT.
       - every other hand-read module and the class types (heat, ORB, gap-and-go, index dip, SR vote, intraday momentum): no prior-day high / low and no round-number distance
         (prior close / gap only). NOT. A safety check below refuses a hand-read NOT module whose code contains a prior-day token unless it is an ST module.
  3. Market-only use: a setup whose config asks for the context column `spy_prng` (SPY's prior-day range) and does not read the stock's own level = NOT, flagged market_only.
Groups: USES (sub PD, ROUND, PD_LEVEL) / NOT (sub PD_RANGE, NONE) / unknown (could not be read; left out, counted).
`pd_col` says which level; `pd_vs_trade` (generator conditions only): "room_small" = the condition asks the level AHEAD of the trade to be near / passed (long + dist_pdh <=, short + dist_pdl <=),
"room_large" = far from it (>=), "behind_*" = the condition is on the level behind the trade.
usage: MCF_ROOT=/home/user/mcf-code python t3_screen_rules.py I14_RULES_CSV OUT_CSV      Educational only - not financial advice."""
import ast, glob, os, re, sys
from pathlib import Path
import pandas as pd, yaml
R = Path(os.environ.get("MCF_ROOT", "/home/user/mcf-code"))
PDC = {"dist_pdh_atr": "PD", "dist_pdl_atr": "PD", "dist_round_atr": "ROUND"}; RNG = {"prev_range_atr", "day_vs_prev_range"}; REL = {"gap", "gap_atr", "from_pc", "from_pc_atr", "dist_hod_atr", "dist_lod_atr", "day_pos", "pricePosition"}
TOK = re.compile(r"pdh|pdl|prev_high|prev_low|dist_pd|dist_round|prng|yest", re.I)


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
    P = pd.read_csv(sys.argv[1])[["setup", "source_file", "live_trades", "accounts", "type", "by"]]; cf = configs(); rows = []
    for s, m, n, acc, ty, by0 in P.itertuples(index=False):
        m = m if isinstance(m, str) and m else None; v = cf.get(s, (0, {}))[1]; ctx = v.get("context") or []
        r = dict(setup=s, group="unknown", subgroup="", pd_cols="", pd_col="", trade_side="", pd_vs_trade="", rel_cols="", market_only="spy_prng" in ctx, rule="", by="", source_file=m or "", live_trades=n, accounts=acc, type=ty if isinstance(ty, str) else "")
        c = conds(m) if m else None
        if c is not None:
            c, side = c; cols = {x[0] for x in c}; w = sorted(cols & set(PDC)); r.update(rule="; ".join(f"{x[0]} {x[1]} {x[2]:g}" for x in c), by="conditions", rel_cols=",".join(sorted(cols & (REL | RNG))), trade_side=side or "")
            if w:
                ah = "dist_pdh_atr" if side == "long" else "dist_pdl_atr"; vs = sorted({("room" if x[0] == ah else "behind") + ("_small" if x[1] in ("<=", "<") else "_large") for x in c if x[0] in ("dist_pdh_atr", "dist_pdl_atr")})
                r.update(group="USES", subgroup="+".join(sorted({PDC[x] for x in w})), pd_cols=",".join(w), pd_col=",".join(x.split("_")[1] for x in w), pd_vs_trade=",".join(vs))
            else: r.update(group="NOT", subgroup="PD_RANGE" if cols & RNG else "NONE")
        elif m:
            src = (R / m).read_text(); k = code_only(m); L = lits(src); why = None
            if "TRIGGER" in L and "FILTERS" in L and "def trig(fam, d, p)" in src:
                fam = L["TRIGGER"][0]; fl = [f[0] for f in L["FILTERS"]]; hit = ([f"trigger {fam}"] if fam in ("pdbrk", "pdfail") else []) + [f"filter {f}" for f in fl if f.startswith("pd_")]
                if hit: why = "ST stack: " + ", ".join(hit) + " (close against the prior-day high / low)"; r["pd_col"] = "pdh,pdl"
                else: r.update(group="NOT", subgroup="NONE", rule=f"ST stack: trigger {fam}, filters {fl}: no prior-day branch runs", by="read by hand (ST trigger / filters)")
            elif re.search(r"L\.b3\(df, level='PD'", src): why = "cwt_live_lib.b3 level='PD': failed break of the prior-day " + ("high" if "-pdh-" in s else "low"); r["pd_col"] = "pdh" if "-pdh-" in s else "pdl"
            elif "import pdl1a_lib" in src: why = "pdl1a_lib: CWT14 failed break of the prior-day low (level='PD') + SPY prior-day-range day switch (market-only part)"; r["pd_col"] = "pdl"; r["market_only"] = True
            elif re.search(r"L\.sweep\(df, level=\"PD\"", src): why = "liq_live_lib.sweep level='PD': sweep of the prior-day low, then reclaim"; r["pd_col"] = "pdl"
            if why: r.update(group="USES", subgroup="PD_LEVEL", rule=why, by="read by hand", trade_side=L.get("SIDE", ""))
            elif r["group"] == "unknown":
                assert not TOK.search(k), (s, m, TOK.search(k).group(0)); r.update(group="NOT", subgroup="NONE", rule="read by hand: no prior-day high / low and no round-number distance in the module", by="read by hand (no level)")
        elif r["type"] and r["type"] != "lab": r.update(group="NOT", subgroup="NONE", rule=f"class {r['type']}: no prior-day high / low, no round-number distance (prior close / gap, opening range or index only)", by="read by hand (class)")
        else: r["rule"] = "no module / class / formula for this id in the current code; left out of both groups"
        if r["market_only"] and r["group"] == "NOT": r["rule"] += " | market-only: context spy_prng (SPY's prior-day range), counted as NOT"
        rows.append(r)
    d = pd.DataFrame(rows); d.to_csv(sys.argv[2], index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 110); pd.set_option("display.max_rows", 200)
    print(len(d), "Live setups"); print(d.groupby(["group", "subgroup"]).live_trades.agg(["size", "sum"]).rename(columns={"size": "setups", "sum": "closed_live_trades_all_dates"})); print(d.groupby(["group", "by"]).size())
    print(d[(d.group != "NOT") | (d.subgroup != "NONE") | d.market_only][["setup", "group", "subgroup", "pd_col", "trade_side", "pd_vs_trade", "market_only", "by", "live_trades", "rule"]].to_string())
