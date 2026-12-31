"""I9 / T3 Live, step 1: which Live setups USE THE STOCK'S OWN SLOPE / TREND in an entry condition that really runs (PREREG.md "T3. In setups"), and the list of rule / config
changes inside the Live window. Written BEFORE any trade R is looked at: this script reads only setup ids and trade COUNTS from the journals (never R, never prices).

usage: t3_live_rules.py rules JOURNALS BARS1 OUT_CSV          -> results/t3_live_rules.csv    (BARS1 = 1-min bars, one parquet per symbol, code/fetch.py layout; "none" = no shuffle test)
       t3_live_rules.py changes PREV_CSV OUT_CSV [END]        -> results/t3_live_rule_changes.csv (PREV_CSV = ../ind-rs/results/t3_live_rule_changes.csv; END = last Live session)
       env MCF_ROOT (default /home/user/MCF), I5_RULES (default ../../ind-rs/results/t3_live_rules.csv next to this file: its setup list is the start, PREREG), LAST (sessions of BARS1 used, default 16)

USES SLOPE / TREND = an entry condition that is really evaluated reads the stock's own emaDiff, emaDiff_chg3, ema9_slope_atr, sma20_slope_pct, slope6_atr, fromOpen, fromOpen_atr, momentum,
sma20_dist_pct or sma50_dist_pct, or a hand-written rule of the same kind (EMA cross / stack, price above / below a moving average, rising / falling average, move from the open or from 09:50;
the generator's `ret_since950_atr` is "the move from 09:50" and counts). kind: ema | ma_slope | lr | from_open | ma_dist | momentum (PREREG names five kinds; `momentum` is on its list of
columns but fits none of the five, so it gets its own label). direction: with (the rule wants the slope on the trade's side) | against (a fade) | band (both or unclear).
NOT = everything else, including rules that use only ADX / DI / efficiency (I18), MACD (I15), streak / higher-high counts (I12), rsiSlope (I2), VWAP slope (I1), relative strength (I5),
the gap (I7), short bar-to-bar returns (ret1 / ret3 / ret3_atr / ret6 / ret12: not on the PREREG list) or the move from the PRIOR CLOSE (from_pc, from_pc_atr: gap + move, I7's side),
a market-only trend (flag market_trend) or a slope part inside a weighted score (flag slope_in_score). Exits and the account cost filter do not count. Not readable -> "unknown", left out.

Two readings of every rule (as I1's t3_live_rules.py):
  static   the conditions the module evaluates. GEN: CONDS (+ Workbench `_wb_ind` layers); ST family: TRIGGER + FILTERS; classes (CLS) and every other module (HAND): read by hand, with the
           line that decides. A module that is not GEN / ST and not in HAND is "NEEDS A HAND READ" (unknown).
  dynamic  the module's mask() on real 5-min lab frames before and after the slope columns are shuffled, one kind at a time: the six frame columns are permuted in the frame, and the
           indicator library's compute() is wrapped so that the slope indicators it derives come back permuted while every other indicator is computed from the untouched frame.
           `mask_changed_by` lists the kinds whose shuffle changes the mask. It cannot see a slope a module computes itself from `close`, and a module that only rebuilds the day's OPEN
           PRICE from fromOpen (for an opening-range or gap level) also changes: so the shuffle is evidence next to the static read, and a disagreement is printed, never auto-resolved.
Classed by TODAY's rule, not the rule on the trade date. Educational only - not financial advice."""
import ast, glob, json, os, re, sqlite3, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd, yaml
R = Path(os.environ.get("MCF_ROOT", "/home/user/MCF")); sys.path.insert(0, str(R)); warnings.simplefilter("ignore"); HERE = Path(__file__).resolve().parent
KIND = {"emaDiff": "ema", "emaDiff_chg3": "ema", "ema9_slope_atr": "ma_slope", "sma20_slope_pct": "ma_slope", "slope6_atr": "lr", "fromOpen": "from_open", "fromOpen_atr": "from_open", "ret_since950_atr": "from_open",
        "momentum": "momentum", "sma20_dist_pct": "ma_dist", "sma50_dist_pct": "ma_dist"}
FRAME = ["emaDiff", "sma20_slope_pct", "fromOpen", "momentum", "sma20_dist_pct", "sma50_dist_pct"]; KINDS = ["ema", "ma_slope", "lr", "from_open", "ma_dist", "momentum"]
MKT = {"spy_fo", "qqq_fo", "breadth_open"}                                                       # the market's own move from its open (market-only trend, NOT)
BOUND = {"adx7": "I18", "di_diff7": "I18", "eff6": "I18", "macdPct": "I15", "macd_hist": "I15", "hh_count6": "I12", "ll_count6": "I12", "rsiSlope": "I2", "ret1": "short return", "ret3": "short return",
         "ret3_atr": "short return", "ret6": "short return", "ret12": "short return", "from_pc": "from prior close", "from_pc_atr": "from prior close", "gap": "I7", "gap_atr": "I7", "heat": "score"}
# ---- rules without a module (mcf/strategies/*.py classes), read by hand: group, kinds, direction, flags, deciding line, file
CLS = {
 "beg_gap_and_go": ("NOT", "", "", "", "gap up >= min_gap, then the first pullback bar that holds above session VWAP and closes green; no average, no slope, no move-from-open test", "mcf/strategies/beginner_setups.py"),
 "beg_orb15": ("NOT", "", "", "", "break of the 15-min opening range on names ranked by relative volume; an opening-range level, not a move-from-open threshold", "mcf/strategies/beginner_setups.py"),
 "index_dip_bounce": ("NOT", "", "", "market_trend", "the signal is the INDEX's own dip from its open and recovery (SPY / QQQ), traded through the index / leveraged tracker: a market-only trend by the PREREG rule", "mcf/strategies/index_dip.py"),
 "sr_r10f": ("NOT", "", "", "slope_in_score", "score S = mean cross-sectional rank of 4 parts (stock return from the open is inside z_ret and z_rs); a slope part inside a score", "mcf/strategies/steady_research.py"),
 "sr_r9d": ("NOT", "", "", "slope_in_score", "6-vote sum (gap, vwap, orb, rs_spy, rs_sec, ema): the EMA vote and the from-open legs are parts of a vote count, >= 5 needed; a slope part inside a score", "mcf/strategies/steady_research.py"),
 "sr_r9f": ("USES", "ema", "with", "", "6-vote sum, ALL six needed: the EMA vote (fast above slow EMA on the trade's side) is therefore a hard condition, not a weighted part", "mcf/strategies/steady_research.py"),
 "orb20": ("NOT", "", "", "", "break of the 20-min opening range with the 09:49 close on the trade side of VWAP; a range level, no average / slope / move-from-open threshold", "mcf/strategies/research_setups.py"),
 "intraday_momentum": ("USES", "from_open", "with", "", "side = sign of the ETF's own return from the open to 10:00 (the move from the open, traded with it)", "mcf/strategies/research_setups.py"),
}
HAND = {}       # filled from t3_live_rules_hand.json (same folder): setup or module-family -> [group, kinds, direction, flags, deciding line]. Written by hand before any R was loaded.
HF = HERE / "t3_live_rules_hand.json"
if HF.exists(): HAND = json.loads(HF.read_text())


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
def way(op, v):
    """+1 = the condition wants the reading above zero, -1 below zero, 0 = a band / a threshold on the other side of zero"""
    return 1 if op in (">", ">=") and v >= 0 else -1 if op in ("<", "<=") and v <= 0 else 0
def direction(ws):
    """ws = list of (sign wanted x trade side): all +1 -> with, all -1 -> against, anything else -> band"""
    return "" if not ws else "with" if all(w > 0 for w in ws) else "against" if all(w < 0 for w in ws) else "band"
def gen(conds, side):
    """generator conditions (+ Workbench layers) -> group, kinds, direction, flags, boundary, rule text"""
    sl = [(c, op, float(v)) for c, op, v in conds if c in KIND]; k = sorted({KIND[c] for c, _, _ in sl}); fl = "market_trend" if any(c in MKT for c, _, _ in conds) else ""
    b = sorted({f"{c} ({BOUND[c]})" for c, _, _ in conds if c in BOUND}); txt = "; ".join(f"{c} {o} {float(v):g}" for c, o, v in conds)
    return ("USES" if sl else "NOT"), "+".join(k), direction([way(o, v) * side for _, o, v in sl]), fl, ", ".join(b), ("SLOPE: " + "; ".join(f"{c} {o} {v:g}" for c, o, v in sl) + " || all: " if sl else "") + txt
STK = {"ema": "ema", "sma50": "ma_dist", "sma20": "ma_dist", "fo3": "from_open", "slope20": "ma_slope"}                          # ST triggers that are slope / trend rules (a zero cross, or fromOpen through +-3)
STF = {"ema_with": ("ema", 1), "ema_against": ("ema", -1), "sma50_with": ("ma_dist", 1), "sma50_against": ("ma_dist", -1), "slope20_with": ("ma_slope", 1), "slope20_against": ("ma_slope", -1),
       "fo_with": ("from_open", 1), "fo_against": ("from_open", -1)}                                                             # ST filters: side x column > 0 (with) or < 0 (against)
def st(L, side):
    """ST family (TRIGGER + FILTERS; research/bdi/stack1009): trigger `fam, up|dn, p`; filters by name"""
    fam, d, _ = L["TRIGGER"]; k, ws, parts = [], [], []
    if fam in STK: k.append(STK[fam]); ws.append((1 if d == "up" else -1) * side); parts.append(f"trigger {fam} crosses {d}")
    for nm, p in L["FILTERS"]:
        if nm in STF: k.append(STF[nm][0]); ws.append(STF[nm][1]); parts.append(f"filter {nm} {p if p is not None else ''}".strip())
    fl = "market_trend" if any(nm.startswith(("spy_", "qqq_")) and "vwap" not in nm for nm, _ in L["FILTERS"]) else ""
    b = sorted({x for x in ([fam] + [nm for nm, _ in L["FILTERS"]]) if x.startswith(("macd", "rsi", "gap"))})
    return ("USES" if k else "NOT"), "+".join(sorted(set(k))), direction(ws), fl, ", ".join(b), ("SLOPE: " + "; ".join(parts) + " || all: " if k else "") + f"trigger {L['TRIGGER']}; filters {L['FILTERS']}"


# ------------------------------------------------------------------------------------------------ dynamic: shuffle test
_SH = {"kind": None}
def patch_compute():
    """wrap mcf.research.arena.indicators.compute BEFORE any module is imported: with a kind switched on, the slope indicators of that kind come back row-permuted; the frame it
    computes from is restored first (columns _o_<name>), so every other indicator is the untouched one"""
    import mcf.research.arena.indicators as I
    if getattr(I.compute, "_i9", False): return
    orig = I.compute
    def compute(df, names=None, context=True):
        k = _SH["kind"]
        if k is None: return orig(df, names, context)
        st_ = [c for c in FRAME if "_o_" + c in df.columns]; d0 = df.assign(**{c: df["_o_" + c].to_numpy() for c in st_}) if st_ else df; out = orig(d0, names, context); o = np.random.default_rng(7).permutation(len(out))
        for c in out.columns:
            if KIND.get(c) == k: out[c] = out[c].to_numpy()[o]
        return out
    compute._i9 = True; I.compute = compute
def frames(B1, last=16):
    """5-min lab frames of the names in BARS1 (heat_frame + extra_features, as the live LabStrategy frame), the last `last` sessions on disk after >= 16 warm-up sessions;
    market context columns are random draws in a plausible range so that market gates open (they are never shuffled)"""
    from mcf.data.bars import resample
    from mcf.research.heat import heat_frame
    from mcf.research.setup_lab import extra_features
    out = []
    for p in sorted(Path(B1).glob("*.parquet")):
        b = pd.read_parquet(p); ds = sorted(set(b.index.date))
        if len(ds) < 20: continue
        keep = ds[max(16, len(ds) - last):]; b = b[b.index.date >= ds[max(0, len(ds) - last - 30)]]; assert str(b.index.date.min()) > "2025-02-28", "locked block"
        d5 = resample(b, "5min"); f = heat_frame(d5); f = f.join(extra_features(d5, f)); f["volume"] = d5.volume.to_numpy(float); f["open"] = d5.open; f["symbol"] = p.stem; f["date"] = f.index.date; out.append(f[f.date.isin(keep)])
    x = pd.concat(out).reset_index(drop=True); g = np.random.default_rng(0); q = x.groupby(["date", "tod"], sort=False).ngroup().to_numpy(); m = q.max() + 1
    for c, a in (("spy_fo", .8), ("qqq_fo", 1.0), ("qqq_vwap", .5)): x[c] = g.normal(0, a, m)[q]
    for c in ("breadth", "breadth_open"): x[c] = g.uniform(.1, .9, m)[q]
    x["spy_prng"] = 1.0; x["disp_prev"] = 3.0; return x
def shuffled(x, kind):
    y = x.copy(); o = np.random.default_rng(1).permutation(len(x))
    for c in FRAME:
        y["_o_" + c] = x[c].to_numpy()
        if KIND[c] == kind: y[c] = x[c].to_numpy()[o]
    return y
def dyn(md, x, Y):
    """-> fires, {kind: rows changed}"""
    _SH["kind"] = None; a = np.asarray(md.mask(x.copy()), bool); ch = {}
    for k in KINDS:
        _SH["kind"] = k
        try: b = np.asarray(md.mask(Y[k].copy()), bool); ch[k] = int((a != b).sum())
        finally: _SH["kind"] = None
    return int(a.sum()), ch


def rules(J, B1, OUT):
    n, acc = {}, {}
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard/*.db"))):          # counts only: no R, no prices
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        for s, k in c.execute("select t.strategy, count(*) from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null group by 1"): n[s] = n.get(s, 0) + k; acc.setdefault(s, []).append(Path(f).stem.replace("mcf-data-", "").replace("mcf-data", "primary"))
        c.close()
    PREV = Path(os.environ.get("I5_RULES", HERE.parent.parent / "ind-rs/results/t3_live_rules.csv")); prev = set(pd.read_csv(PREV).setup) if PREV.exists() else set()
    for s in prev: n.setdefault(s, 0)                                                              # start from I5's setup file (PREREG), even if a setup has no trade in these files
    cf = configs(); x = Y = None
    if B1 != "none":
        patch_compute(); x = frames(B1, int(os.environ.get("LAST", "16"))); Y = {k: shuffled(x, k) for k in KINDS}; print("shuffle frame", x.shape, "sessions", x.date.nunique(), "names", x.symbol.nunique(), flush=True)
        from mcf.strategies.setups import LabStrategy
    rows = []
    for s in sorted(n):
        v = cf.get(s, (0, {}))[1]; m = v.get("module")
        r = dict(setup=s, group="unknown", kind="", direction="", flags="", boundary="", by="", rule="", side="", mask_fires=np.nan, mask_changed_by="", source_file=m or "", live_trades=n[s], accounts=",".join(sorted(acc.get(s, []))), type=v.get("type") or v.get("class") or "", new_since_I5=s not in prev)
        if not m and not v.get("class") and not v.get("formula"):           # `enabled: false` stubs: the module of the same name in research/
            h = sorted(glob.glob(str(R / f"research/**/{s}.py"), recursive=True)); m = str(Path(h[0]).relative_to(R)) if h else None; r["source_file"] = m or ""
        k = v.get("class") or v.get("type") or s
        if v.get("type") == "heat": r.update(group="NOT", flags="slope_in_score", by="formula", source_file="config (type heat) + mcf/research/heat.py", rule="re-weighted heat score (config formula) of the stock's components; momentumHeat (= 8 x momentum) and trendHeat (= 5 x emaDiff) are parts of the score, never a condition of their own")
        elif k in CLS or s in CLS:
            a = CLS[k if k in CLS else s]; r.update(group=a[0], kind=a[1], direction=a[2], flags=a[3], rule=a[4], source_file=a[5], by="read by hand")
        elif m:
            src = (R / m).read_text(); L = lits(src); side = 1 if L.get("SIDE") == "long" else -1; r["side"] = L.get("SIDE", "")
            wb = [(a, b, float(c)) for a, b, c in re.findall(r"m &= \(_wb_ind\(df, \"(\w+)\"\) (<=|>=|<|>) (-?[\d.]+)\)", src)]
            other = "_wb_parent_mask" in src and len(wb) != len(re.findall(r"^\s+m &= ", src[src.find("_wb_parent_mask = mask"):], re.M))                # a Workbench layer that is not a plain `_wb_ind` condition
            if s in HAND: a = HAND[s]; r.update(group=a[0], kind=a[1], direction=a[2], flags=a[3], rule=a[4], by="read by hand")
            elif L.get("CONDS") and "for nm, op, v in CONDS" in src and not other:
                a = gen([tuple(c) for c in L["CONDS"]] + wb, side); r.update(group=a[0], kind=a[1], direction=a[2], flags=a[3], boundary=a[4], rule=a[5], by="conditions" + (" + Workbench layer" if wb else ""))
            elif "TRIGGER" in L and "FILTERS" in L and "_wb_parent_mask" not in src and "def trig(" in src:
                a = st(L, side); r.update(group=a[0], kind=a[1], direction=a[2], flags=a[3], boundary=a[4], rule=a[5], by="conditions (ST)")
            else: r["by"] = "NEEDS A HAND READ"
            if x is not None:
                try:
                    fires, ch = dyn(LabStrategy(s, m, window=v.get("window")).mod, x, Y); r["mask_fires"] = fires; hit = [k for k in KINDS if ch[k]]; r["mask_changed_by"] = "+".join(hit) if fires or hit else "(mask never fires on this frame)"
                    if (fires or hit) and r["group"] != "unknown":
                        if r["by"].startswith("conditions"):
                            K = set(filter(None, r["kind"].split("+"))); r["by"] += " + shuffle agrees" if set(hit) == K else " + shuffle agrees in part (a rare mask shows only some of its kinds)" if set(hit) < K and (hit or not fires) else " / SHUFFLE DISAGREES"
                        else: r["by"] += " + shuffle: " + ("changed by " + r["mask_changed_by"] if hit else "no change")
                except Exception as e: r["mask_changed_by"] = f"[mask error {type(e).__name__}: {e}]"[:120]
        elif s in HAND: a = HAND[s]; r.update(group=a[0], kind=a[1], direction=a[2], flags=a[3], rule=a[4], by="read by hand")
        if r["group"] == "unknown" and not r["rule"]: r["rule"] = "no module / class / formula for this id in the current code (an 'enabled: false' stub); left out of both groups" if not m else "not read yet"
        r["kind"] = "+".join(sorted(filter(None, r["kind"].split("+")))); rows.append(r)
    d = pd.DataFrame(rows); d.to_csv(OUT, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 140); pd.set_option("display.max_rows", 500)
    print(len(d), "setups (closed Live trades, run kind paper, Graveyard included as its own account; counts only, no R was read)")
    print(d.groupby(["group", "kind", "direction"], dropna=False).live_trades.agg(["size", "sum"]).rename(columns={"size": "setups", "sum": "closed_live_trades"})); print(d.groupby(["group", "flags"]).live_trades.agg(["size", "sum"])); print(d.groupby(["group", "by"]).size())
    bad = d[d.by.str.contains("DISAGREES|NEEDS") | (d.group == "unknown") | d.mask_changed_by.str.contains("error", na=False)]; print("TO CHECK BY HAND (disagreements, unread, unknown, mask errors):", len(bad)); print(bad[["setup", "group", "kind", "live_trades", "by", "mask_fires", "mask_changed_by", "rule"]].to_string())
    print("new since the I5 list:", sorted(d[d.new_since_I5].setup)); print("CONFIGS scored by this command: 0 (no R is read here)")


# ------------------------------------------------------------------------------------------------ rule / config changes inside the Live window
SLOPEWORD = re.compile(r"emaDiff|EMAd|SMA20slope|SMA20d|SMA50d|slope6|Slope6|FromOpen|fromOpen|ema9_slope|Since950|slope20|sma50|L3-gap-slope|momentum", re.I)
def changes(PREVC, OUT, END):
    """tier "key" = I5's hand-kept list (sizing, stops, filters, timing fixes, moves, lineup changes from research/ledger.jsonl, effective 2026-10-06 on), refreshed to END;
    tier "ledger" = every other ledger entry effective in the window whose own `kind` is trading / move / setup / runtime / risk / rotation (or effective after the I5 list's last date,
    any kind), added mechanically with the ledger title as the text. Reporting, process, research and housekeeping entries are counted, not listed. No R, no result is read."""
    p = pd.read_csv(PREVC); p = p[~p.what.str.contains("journals were read at about", na=False)].copy(); p["tier"] = "key"; p["source"] = "I5 list (hand-kept from research/ledger.jsonl)"; seen = set(p.ledger_id); last = p[p.ledger_id != "(calendar)"].effective.max(); add = []; skipped = {}
    TRADE = ("trading", "move", "setup", "runtime", "risk", "rotation")
    for l in open(R / "research/ledger.jsonl"):
        if not l.strip(): continue
        e = json.loads(l); eff = str(e.get("effective") or e.get("date") or "")[:10]; k = str(e.get("kind") or "")
        if e.get("id") in seen or not ("2026-10-06" <= eff <= END): continue
        if not (k.startswith(TRADE) or eff > last): skipped[k or "(no kind)"] = skipped.get(k or "(no kind)", 0) + 1; continue
        add.append(dict(effective=eff, ledger_id=e["id"], kind={"move": "setup move"}.get(k, k or "rule") + " (added for I9)", what=str(e.get("title", ""))[:400], tier="key" if eff > last else "ledger", source="research/ledger.jsonl (added mechanically)"))
    if "2026-12-31" <= END: add.append(dict(effective="2026-12-31", ledger_id="(calendar)", kind="note", what="last session of the year; no session 2027-01-01", tier="key", source="calendar"))
    d = pd.concat([p, pd.DataFrame(add)], ignore_index=True).sort_values(["effective", "tier", "ledger_id"], kind="stable"); d = d[d.effective <= END]
    d["names_a_slope_setup"] = d.what.fillna("").str.contains(SLOPEWORD) | d.ledger_id.str.contains(SLOPEWORD); d.to_csv(OUT, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 150)
    print(f"rule / config changes effective 2026-10-06..{END}: {len(d)} rows -> {OUT} | tier key {int((d.tier == 'key').sum())} (I5 list to {last}: {len(p)}; newer: {int((d.tier == 'key').sum()) - len(p)}) | tier ledger {int((d.tier == 'ledger').sum())} (added mechanically)")
    print("ledger entries in the window not listed (by ledger kind):", skipped); print(d.groupby("tier").kind.apply(lambda x: x.str.replace(r" \(.*", "", regex=True).value_counts().to_dict()).to_string()); print("rows naming a slope / trend setup or column:", int(d.names_a_slope_setup.sum()))
    print("KEY DATES to quote next to every Live number: 10-13 lots per symbol; 10-23 / 10-29 setup stop; 10-30 cost filter; 11-12 LR8 costs and wider halts; 11-17 half-size lots; 11-20 stop rounding; 11-23 burst brake; 12-02 ARENA (0.125% size, -2R setup stop, 0.15R cost filter, SHOCK-V); 12-03 halt change; lineup changes through December; 12-24 half day")
    print("CONFIGS scored by this command: 0")


if __name__ == "__main__":
    if sys.argv[1] == "rules": rules(Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]))
    elif sys.argv[1] == "changes": changes(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "2026-12-30")
    else: sys.exit(__doc__)
