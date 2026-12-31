"""KQ-10 setup tags from DEFINITIONS ONLY (setup id, config block fields type/class/module/context/symbols/gen.spec,
module source text). Never reads a journal R, a ledger verdict, or the retired/archived/tags notes in the config.
Educational only - not financial advice.
usage (from the repo root of the CODE checkout, so module paths resolve):
    python <run>/code/tags.py <setups.txt: one setup id per line> <out setup_tags.csv>
"""
import glob, json, os, re, sys
import pandas as pd, yaml
from mcf.research.shadow_calib import family_of

DEF_KEYS = ("type", "class", "module", "formula", "context", "symbols", "signal_symbol", "pin_symbols", "gen", "window", "sides")
# feature vocabulary -> information class (mcf/research/arena/indicators.py, mcf/research/generator/spec.py,
# mcf/strategies/lab_context.py). Anything not listed = own-price indicator ("price").
FLOW = {"flow3", "flow_shift", "flow9prev", "buyPressure"}                       # signed-volume share from 1-min bars
VOL = {"volumeRatio", "volumeSurge", "vol_climax", "rvol_day", "volumeHeat", "rvol", "rank_rvol20"}
GAP = {"gap", "from_pc_atr", "dist_pdh_atr", "dist_pdl_atr", "day_vs_prev_range", "prev_close", "gap_pct"}
LEVEL = {"vwapDistPct", "vwapReclaim", "vwap_cross_n", "vwap_atr", "vwap_side_bars", "or_high_dist_atr", "or_low_dist_atr",
         "orb_fail_up", "orb_fail_dn", "new_lod", "new_hod", "dist_hod_atr", "dist_lod_atr", "bars_since_lod",
         "bars_since_hod", "vwapHeat", "day_pos", "pricePosition", "vwap"}
MKT = {"spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap", "spy_prng", "disp_prev"}
PRICE = {"rsi", "rsi2", "rsi5", "rsi7", "fromOpen", "fromOpen_atr", "sma50_dist_pct", "sma20_dist_pct", "sma20_slope_pct",
         "emaDiff", "emaDiff_chg3", "macdPct", "macd_hist", "ret1", "ret3", "ret3_atr", "ret_since950_atr", "rsiSlope",
         "atr_d_pct", "bar_range_atr", "upper_wick", "lower_wick", "slope6_atr", "adx7", "bb_pctb12", "z12", "eff6",
         "compress6_atr", "bear_div", "bull_div", "range_exp", "heat", "atrPct", "rsiHeat", "priceActionHeat", "momentumHeat"}
VOCAB = FLOW | VOL | GAP | LEVEL | MKT | PRICE
# hand classes without a lab module: features read, from the class docstrings (mcf/strategies/*.py), not from results
CLASS_FEATS = {
    "index_dip_bounce": {"spy_fo"},                           # dip of the index signal symbol, then recovery
    "beg_gap_and_go": {"gap", "rvol"},                        # gap >= 3% and RVOL >= 3
    "beg_orb15": {"rank_rvol20", "rvol", "or_high_dist_atr"}, # top RVOL rank + 15-min opening range break
    "sr_r10f": {"gap", "vwap", "or_high_dist_atr", "spy_fo"}, # top |gap| names; ranks of RS vs SPY/sector, VWAP, OR
    "sr_r9d": {"gap", "vwap", "or_high_dist_atr", "spy_fo"},
    "sr_r9f": {"gap", "vwap", "or_high_dist_atr", "spy_fo", "emaDiff"},
    "orb20": {"or_high_dist_atr", "or_low_dist_atr", "rvol"},
}
NAME_FEATS = {"intraday_momentum": {"spy_fo"}}                # index half-hour momentum (no block fields)
# CWT / LIQ modules call a signal library (cwt_live_lib), so no feature name appears in the module: the inputs are
# taken from the id tokens, as the module's one-line rule describes them (definition text, not results)
ID_TOKEN_FEATS = {"orl": {"or_low_dist_atr"}, "orh": {"or_high_dist_atr"}, "pdh": {"dist_pdh_atr"}, "pdl": {"dist_pdl_atr"},
                  "lowvol": {"volumeRatio"}, "flush": {"volumeRatio", "new_lod"}, "coil": {"new_hod"},
                  "flag": {"new_hod", "vwapDistPct"}, "lh": {"fromOpen"}, "vwaptest": {"vwapDistPct"},
                  "vwapstretch": {"vwapDistPct", "new_lod"}, "vwaploss": {"vwapDistPct"}, "bounce": {"vwapDistPct"}}


def root(s):
    return re.sub(r"(-(WB\d+|RQ[a-z0-9]+(-\d+)?|FD))+$", "", str(s))


def fam_group(fam):
    m = re.fullmatch(r"([A-Za-z]+?)(\d+[A-Z]?\d*)", fam)
    g = m.group(1) if m and fam not in ("L3", "orb20") else fam
    return {"heat_fade_long": "heat_fade", "heat_fade_short": "heat_fade", "orb20_a": "orb20"}.get(g, g)


def load_blocks(ids):
    B = {}
    for p in sorted(glob.glob("config/account_*.yaml")) + ["config/default.yaml"]:
        y = yaml.safe_load(open(p)) or {}
        for k, v in (y.get("strategies") or {}).items():
            if k in ids and isinstance(v, dict):
                B.setdefault(k, []).append({kk: v[kk] for kk in DEF_KEYS if kk in v})     # definition keys ONLY
    best = {}
    for s in ids:
        vs = sorted(B.get(s, [{}]), key=lambda v: -len(v))
        best[s] = vs[0]
    return best


def module_feats(path):
    t = open(path).read()
    code = "\n".join(l.split("#")[0] for l in t.split("\n"))
    code = re.sub(r'"""(.|\n)*?"""', "", code)                # drop docstrings
    return {x for x in re.findall(r"""['"]([A-Za-z_0-9]+)['"]""", code) if x in VOCAB}, t


def side_of(s, blk, text):
    sp = ((blk.get("gen") or {}).get("spec") or {}).get("side")
    if sp in ("long", "short"):
        return sp, "gen.spec.side"
    if blk.get("sides") in ("long", "short"):
        return blk["sides"], "config sides"
    toks = root(s).lower().replace("_", "-").split("-")       # id token before the module constant: ULT modules are
    if "short" in toks:                                       # shared by a long and a short id (SIDE is a default)
        return "short", "id token"
    if "long" in toks:
        return "long", "id token"
    m = re.search(r"^SIDE\s*=\s*['\"](long|short)['\"]", text or "", re.M)
    if m:
        return m.group(1), "module SIDE"
    return "", "unknown"


SIDE_MANUAL = {  # ids with no side token/module constant: from the class / research docstrings (definition, not results)
    "IDX": "long", "BEG-GNG": "long", "BEG-ORB": "both", "SR": "both", "orb20": "both", "intraday_momentum": "both",
    "MF": "short", "L3": "short", "ULT": "", "ST": "", "NM": "", "ETFDISP": "long",
}

OSC = {"rsi", "rsi2", "rsi5", "rsi7", "ret1", "ret3", "ret3_atr", "ret_since950_atr", "bb_pctb12", "z12", "fromOpen",
       "fromOpen_atr", "sma20_dist_pct", "sma50_dist_pct", "vwap_atr", "emaDiff", "macd_hist", "slope6_atr",
       "sma20_slope_pct", "day_pos", "rsiSlope", "emaDiff_chg3"}
REVERT_W = r"rsidip|oversold|overbought|flush|dip|exhaustion|bounce|heat|fade|snap|stretch|capitulation|backside|sharp|rsi5hi|rsimidhi|rsi5pop|rsi5up|rsi50dn|emadn|ordn|volspike|up3|h40"
MOM_W = r"momentum|orb|orb15|coil|flag|slope|slope20up|inplay|cont|gng|go|pdbrkup|sectorstrength|breadthup|idxturn|breadthturn"


def mech_coarse(s, side, blk, feats):
    """a4_hier_bayes order: first match of flow / fail / gap / vwap / revert / mom, else other."""
    r = root(s); low = r.lower(); toks = re.split(r"[-_]", low)
    conds = ((blk.get("gen") or {}).get("spec") or {}).get("conds") or []
    if r.startswith("GEN"):
        f = [c[0] for c in conds if c[0] not in MKT]
        if set(f) & FLOW: return "flow", "GEN cond reads a signed-volume feature"
        if set(f) & {"orb_fail_up", "orb_fail_dn"}: return "fail", "GEN cond orb_fail_*"
        if set(f) & {"gap", "from_pc_atr"}: return "gap", "GEN cond gap / from_pc_atr"
        if set(f) & {"vwapReclaim", "vwap_cross_n", "vwap_side_bars", "vwap_atr"}: return "vwap", "GEN cond vwap*"
        rev = mom = 0
        for name, op, _ in conds:
            if name in OSC:
                lo = op in ("<", "<=")
                if (side == "long") == lo: rev += 1
                else: mom += 1
        if rev > mom: return "revert", f"GEN oscillator conds against the trade side {rev} vs with {mom}"
        if mom > rev: return "mom", f"GEN oscillator conds with the trade side {mom} vs against {rev}"
        return "other", "GEN: no flow/fail/gap/vwap cond and oscillator conds tie or none"
    if re.search(r"flowsell|flowbuy|flow", low): return "flow", "id token flow*"
    if re.search(r"failbrk|failed|sweep|fail|ns3", low): return "fail", "id token fail*/sweep (ns3 = NS3 failed-vwap-reclaim derivative)"
    if re.search(r"gap|gng", low): return "gap", "id token gap*"
    if "vwap" in low: return "vwap", "id token vwap*"
    if any(re.fullmatch(REVERT_W, t) or re.match(r"dip\d|volspike|ns2|ns1|st7", t) for t in toks) or low.startswith(("heat_fade", "exhaustion", "idx")):
        return "revert", "id token (dip / oversold / overbought / fade / exhaustion ...)"
    if any(re.fullmatch(MOM_W, t) for t in toks) or low.startswith(("orb20", "intraday_momentum")):
        return "mom", "id token (momentum / orb / coil / slope / turn ...)"
    return "other", "no rule matched"


def info_source(s, blk, feats):
    """ONE level per setup by fixed priority (most specific non-price input first):
    index > flow > market > volume > gap > level > price. Flags for every class are kept beside it."""
    r = root(s)
    if blk.get("class") == "index_dip_bounce" or blk.get("signal_symbol") or (blk.get("pin_symbols") and blk.get("symbols")) \
            or r in NAME_FEATS:
        return "index", "trigger computed on an index / pinned index ETF (class index_dip_bounce, signal_symbol or pin_symbols)"
    for lvl, voc in (("flow", FLOW), ("market", MKT), ("volume", VOL), ("gap", GAP), ("level", LEVEL)):
        if feats & voc:
            return lvl, "reads " + ",".join(sorted(feats & voc))
    if feats:
        return "price", "only own-price indicators: " + ",".join(sorted(feats))[:80]
    return "unknown", "no feature found in the definition"


def main():
    ids = [x for x in open(sys.argv[1]).read().split("\n") if x]
    blk = load_blocks(set(ids))
    # a parent with an empty block (definition lives in default.yaml history / the copy): borrow the definition of
    # the first id with the same root that has one
    byroot = {}
    for s in sorted(ids, key=len):
        if blk[s].get("module") or blk[s].get("class") or blk[s].get("formula"):
            byroot.setdefault(root(s), s)
    rows = []
    for s in sorted(ids):
        b = blk[s]; src = "own config block"
        if not (b.get("module") or b.get("class") or b.get("formula")) and root(s) in byroot:
            b = blk[byroot[root(s)]]; src = "definition borrowed from copy " + byroot[root(s)]
        feats, text = set(), ""
        m = b.get("module") or b.get("formula")
        if m and os.path.exists(m):
            feats, text = module_feats(m)
            if b.get("formula"):                              # heat formulas: weights name the heat components
                feats |= {"heat"} | ({"vwapHeat"} if "vwapHeat" in text else set())
                c = os.path.join(os.path.dirname(m), "_regime_common.py")
        feats |= {c[0] for c in ((b.get("gen") or {}).get("spec") or {}).get("conds") or []}
        feats |= set(b.get("context") or []) & MKT
        feats |= CLASS_FEATS.get(b.get("class"), set()) | NAME_FEATS.get(root(s), set())
        if fam_group(family_of(s)) in ("CWT", "LIQ", "NM1"):
            for tok in root(s).lower().split("-"):
                feats |= ID_TOKEN_FEATS.get(tok, set())
        if re.search(r"gap", root(s).lower()) and not s.startswith("GEN"): feats |= {"gap"}          # id names the input
        if re.search(r"flowsell", root(s).lower()): feats |= {"buyPressure"}
        if re.search(r"vwap", root(s).lower()) and not s.startswith("GEN"): feats |= {"vwapDistPct"}
        side, side_how = side_of(s, b, text)
        fam = family_of(s); fg = fam_group(fam)
        mc, mc_how = mech_coarse(s, side, b, feats)
        info, info_how = info_source(s, b, feats)
        is_gen = int(s.startswith("GEN-"))
        if is_gen:
            ind = sorted(c[0] + (":le" if c[1] in ("<", "<=") else ":ge") for c in (b.get("gen") or {}).get("spec", {}).get("conds", []) if c[0] not in MKT)
            mfine = f"{side}|GEN|" + "|".join(ind)
        else:
            mfine = f"{side}|" + "-".join(root(s).split("-")[:2])
        w = b.get("window") or ["", ""]
        rows.append(dict(setup=s, family=fam, family_group=fg, is_gen=is_gen, side_def=side, side_how=side_how,
                         mech=mc, mech_how=mc_how, mech_fine=mfine, info_source=info, info_how=info_how,
                         reads_flow=int(bool(feats & FLOW)), reads_market=int(bool(feats & MKT)), reads_volume=int(bool(feats & VOL)),
                         reads_gap=int(bool(feats & GAP)), reads_level=int(bool(feats & LEVEL)), reads_price=int(bool(feats & PRICE)),
                         n_feats=len(feats), feats="|".join(sorted(feats)), copy_group=root(s),
                         copy_kind=("parent" if root(s) == s else "copy:" + s[len(root(s)) + 1:]),
                         window_from=w[0], window_to=w[1], def_source=src,
                         def_ref=str(b.get("module") or b.get("formula") or ("class " + str(b.get("class")) if b.get("class") else ""))))
    T = pd.DataFrame(rows)
    T.to_csv(sys.argv[2], index=False)
    print(len(T), "setups;", T.copy_group.nunique(), "copy groups")
    for c in ("family_group", "side_def", "mech", "info_source", "is_gen", "def_source"):
        print(c, T[c].str.replace(r"borrowed from copy .*", "borrowed", regex=True).value_counts().to_dict() if T[c].dtype == object else T[c].value_counts().to_dict())
    print("unknown info:", T[T.info_source == "unknown"].setup.tolist())
    print("no side:", T[T.side_def == ""].setup.tolist())
    print("mech other non-GEN:", T[(T.mech == "other") & (T.is_gen == 0)].setup.tolist())


if __name__ == "__main__":
    main()
