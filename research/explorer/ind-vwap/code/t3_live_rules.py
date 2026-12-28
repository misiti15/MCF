"""I1 / T3 Live, step 1: which Live setups USE the stock's own VWAP in an entry condition that is really evaluated. No R is loaded here.
Two readings of every rule: (a) static = the conditions the module evaluates (GEN: CONDS; ST family: TRIGGER + FILTERS; others: read by hand, listed in HAND);
(b) dynamic = the module's mask() on real 5-min frames (200 names, 2-year backtest bars) before and after the VWAP columns are shuffled: mask changes -> it reads VWAP.
usage: t3_live_rules.py JOURNALS BARS1 OUT_CSV     Educational only - not financial advice."""
import ast, glob, json, re, sqlite3, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd, yaml
sys.path.insert(0, "/home/user/MCF"); warnings.simplefilter("ignore")
from mcf.data.bars import resample
from mcf.research.heat import heat_frame, COMPONENTS
from mcf.research.setup_lab import extra_features
from mcf.strategies.setups import LabStrategy
R = Path("/home/user/MCF"); J, B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OWN = {"vwap_atr", "vwapDistPct", "vwap_cross_n", "vwap_side_bars", "vwapReclaim", "vwapHeat"}; MKT = {"breadth", "breadth_vwap", "qqq_vwap", "spy_vwap"}
# rules without a module, read by hand in mcf/strategies/*.py (class and the line that decides)
CLS = {"beg_gap_and_go": ("own", "bar armed only when the prior close is above session VWAP"), "beg_orb15": ("none", "OR15 side + RVOL rank; no VWAP"), "index_dip_bounce": ("none", "trigger 'recovery' of the index; VWAP trigger not configured"),
       "sr_r10f": ("own", "VWAP distance is one of 4 score parts, all four must agree"), "sr_r9d": ("own", "VWAP side is one of 6 votes, >= 5 needed"), "sr_r9f": ("own", "VWAP side is one of 6 votes, all needed"),
       "orb20": ("own", "vwap_filter default True: 09:49 close on the trade side of VWAP"), "intraday_momentum": ("none", "sign of the 10:00 return; no VWAP")}
# the shuffle could not exercise these two (random market context / no numba here); read by hand before any R was loaded
HAND = {"CWT14-failbrk-pdl-p05-R2A-short": ("none", "pdl1a_lib: failed break of the prior-day low + cost + SPY prior-range regime; no VWAP"), "GEN-POD1022-03-wt-bull-flag-bailout-S-long": ("own", "every flag bar must close above session VWAP")}
STOWN = {"vwap", "band05", "band10", "volspike"}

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
def static(k, v, src):
    """(kind, conditions) where it can be read mechanically; None = needs the dynamic answer"""
    L = lits(src)
    if L.get("CONDS") and "for nm, op, v in CONDS" in src:
        c = [a[0] for a in L["CONDS"]]; return ("own" if OWN & set(c) else "market" if MKT & set(c) else "none"), "; ".join(f"{a[0]} {a[1]} {a[2]}" for a in L["CONDS"])
    if "TRIGGER" in L and "FILTERS" in L:
        f = [x[0] for x in L["FILTERS"]]; own = L["TRIGGER"][0] in STOWN or any(x.startswith("vwap_") or x == "stretch_small" for x in f)
        return ("own" if own else "market" if "qqq_vwap_below" in f else "none"), f"trigger {L['TRIGGER']}; filters {L['FILTERS']}"
    return None, "; ".join(L.get("LAYERS", []))
def frames(n=45):
    """5-min lab frames of the 200 names, 25+ sessions, context columns filled with random draws in a plausible range so that market gates open"""
    out = []
    for p in sorted(B1.glob("*.parquet")):
        b = pd.read_parquet(p, filters=[("t", ">=", pd.Timestamp("2026-02-01", tz="America/New_York")), ("t", "<", pd.Timestamp("2026-04-15", tz="America/New_York"))])
        if len(b) < 9000: continue
        d5 = resample(b, "5min"); f = heat_frame(d5); f = f.join(extra_features(d5, f)); f["volume"] = d5.volume.to_numpy(float); f["open"] = d5.open; f["symbol"] = p.stem; f["date"] = f.index.date; ds = sorted(set(f.date))[16:]
        out.append(f[f.date.isin(ds)])
    x = pd.concat(out).reset_index(drop=True); g = np.random.default_rng(0); q = x.groupby(["date", "tod"], sort=False).ngroup().to_numpy(); m = q.max() + 1
    for c, a in (("spy_fo", .8), ("qqq_fo", 1.0), ("qqq_vwap", .5)): x[c] = g.normal(0, a, m)[q]
    for c in ("breadth", "breadth_open"): x[c] = g.uniform(.1, .9, m)[q]
    x["spy_prng"] = 1.0; x["disp_prev"] = 3.0; return x
def shuffled(x, seed):
    y = x.copy(); o = np.random.default_rng(seed).permutation(len(x))
    for c in ("vwapDistPct", "vwapReclaim"): y[c] = x[c].to_numpy()[o]
    y["vwapHeat"] = (y.vwapDistPct.fillna(0) * 12).clip(-12, 12); y["heat"] = (x.heat - x.vwapHeat + y.vwapHeat).clip(-100, 100); y["volume"] = x.volume.to_numpy()[o]; return y       # `volume` is read only by the VWAP-band code

if __name__ == "__main__":
    n, acc = {}, {}
    for f in glob.glob(str(J / "*.db")):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        for s, k in c.execute("select t.strategy, count(*) from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null group by 1"): n[s] = n.get(s, 0) + k; acc.setdefault(s, []).append(Path(f).stem.replace("mcf-data-", "").replace("mcf-data", "primary"))
    cf = configs(); x = frames(); Y = shuffled(x, 1); XV = x.copy(); XV["volume"] = Y.volume; print("frame", x.shape, x.date.nunique(), flush=True); rows = []
    for s in sorted(n):
        v = cf.get(s, (0, {}))[1]; m = v.get("module"); r = dict(setup=s, live_trades=n[s], accounts=",".join(sorted(acc[s])), type=v.get("type") or v.get("class") or "", module=m or v.get("formula") or "", reads="unknown", by="", mask_fires=np.nan, mask_changed=np.nan, rule="", composite=False)
        if not m and not v.get("class") and not v.get("formula"):           # `enabled: false` stubs: the module of the same name in research/
            h = sorted(glob.glob(str(R / f"research/**/{s}.py"), recursive=True)); m = str(Path(h[0]).relative_to(R)) if h else None; r["module"] = m or ""
        if v.get("type") == "heat": r.update(reads="own", by="formula", composite=True, rule="re-weighted heat score: rsiHeat + priceActionHeat - momentumHeat - vwapHeat")
        elif s == "intraday_momentum" or v.get("class"):
            a, b = CLS[v.get("class") or s]; r.update(reads=a, by="read by hand", rule=b)
        elif m:
            src = (R / m).read_text(); st, rule = static(s, v, src); r["rule"] = rule[:400]; dyn = None
            try:
                md = LabStrategy(s, m, window=v.get("window")).mod; a = np.asarray(md.mask(x.copy()), bool); b = np.asarray(md.mask(Y.copy()), bool); r["mask_fires"] = int(a.sum()); r["mask_changed"] = int((a != b).sum())
                if a.sum() + b.sum(): dyn = bool((a != b).any())
                if dyn and st != "own":                                      # `volume` may be read for something else (volume-only change does not count unless the module builds VWAP from it)
                    a2 = np.asarray(md.mask(XV.copy()), bool); vo = (a != a2).sum() == (a != b).sum()
                    if vo and not re.search("vwap", src, re.I): dyn = False; r["rule"] += " [volume only]"
            except Exception as e: r["rule"] += f" [mask error {type(e).__name__}: {e}]"[:120]
            if st is not None: r.update(reads=st, by="conditions" + ("" if dyn is None else " + shuffle agrees" if dyn == (st == "own") else " / SHUFFLE DISAGREES"))
            elif dyn is not None:
                mk = re.search(r"[\"'](breadth|qqq_vwap)[\"']", src); r.update(reads="own" if dyn else "market" if mk else "none", by="shuffle")
            r["composite"] = bool(re.search(r"[\"']heat[\"']", src)) and not re.search("vwapDistPct|vwapHeat|vwap_atr", src) and r["reads"] == "own"
        if r["reads"] == "unknown" and s in HAND: r.update(reads=HAND[s][0], by="read by hand", rule=HAND[s][1])
        rows.append(r)
    d = pd.DataFrame(rows); d["group"] = d.reads.map({"own": "USES", "market": "NOT", "none": "NOT", "unknown": "unknown"}); d.to_csv(OUT, index=False)
    print(d.groupby(["group", "reads", "composite"]).live_trades.agg(["size", "sum"])); print(d.by.value_counts()); print(d[d.by.str.contains("DISAGREES") | (d.by == "") | d.rule.str.contains("error|volume only")][["setup", "live_trades", "reads", "by", "mask_fires", "mask_changed", "rule"]].to_string())
