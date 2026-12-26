"""Verifier T3 (c): leave-one-out by REWRITING the module once per condition (that condition set to always-true) and re-running the plain mask; no condition recorder as in T1/T3.
Also own GATE/STOCK classes for every CONDS module on all sessions (own evaluator). usage: loo.py sample | loo.py gen DAY...   Educational only."""
from gates import *; import types, importlib.util, inspect; sys.path.insert(0, str(M)); os.environ["MCF_REPLAY_PACKS"] = "0"
SKIPFN = {"_lag", "_lag1", "_shift", "_prev", "prev", "ffill", "was_above_vwap", "spy_r30", "spy_r60", "_spy_lag", "_spy_since_0950", "_keys", "_day", "up_", "_thin", "_dow", "features", "groups", "br_chg"}
def priors(d):
    f = W / f"pri-{d}.pkl"
    if f.exists(): return pd.read_pickle(f)
    q = daily(d).groupby("symbol").tail(30).copy(); q = q[q.groupby("symbol").close.transform("size") >= 15]; pc = q.groupby("symbol").close.shift(); tr = np.fmax(q.high - q.low, np.fmax((q.high - pc).abs(), (q.low - pc).abs())); g = q.symbol
    p = pd.DataFrame({"pc": q.groupby(g).close.last(), "atr": tr.groupby(g).apply(lambda x: x.tail(14).mean()), "adv": (q.close * q.volume).groupby(g).apply(lambda x: x.tail(20).mean())}); p.to_pickle(f); return p
def tradable(a, d):
    s = snap(a, d); u = s["universe"]; pins = set()
    for v in s["strategies"].values():
        if v.get("enabled"):
            if v.get("type") != "lab" or (v.get("pin_symbols") and isinstance(v.get("symbols"), list)): pins |= set(v["symbols"] if isinstance(v.get("symbols"), list) else [])
            pins |= set(v.get("trade_candidates") or []) | ({v["signal_symbol"]} if v.get("signal_symbol") else set())
    p = priors(d); orv = pd.read_parquet(S / f"pri/{d}.parquet").orv.astype(float).reindex(p.index); ok = (p.pc >= 5) & (p.atr / p.pc * 100 >= u["min_atr_pct"]) & ((p.adv >= u["min_avg_dollar_volume"]) | ((p.adv >= u["extended_min_avg_dollar_volume"]) & (orv >= u["extended_min_rvol"])))
    U = (uni(a, d) | pins) - earn(a, d); return p.adv[(ok | p.index.isin(list(pins))) & p.index.isin(list(U))]
_fr = {}
def frame(d):
    if d not in _fr:
        _fr.clear(); f = pd.read_parquet(S / f"frames/{d}.parquet"); f = f[f.tod <= 1250] if d.endswith("24") else f; f["symbol"] = f.symbol.astype(object); f = f.sort_values(["symbol", "ts"]).reset_index(drop=True); f["date"] = d; f["date"] = f.date.astype(object); f.index = pd.DatetimeIndex(f.pop("ts")); _fr[d] = f
    return _fr[d]
def with_ctx(f, a, d):
    t = market(d, None)[a]; g = f.copy(deep=False)
    for c in t.columns: g[c] = t[c].reindex(f.tod.to_numpy()).to_numpy(float)
    return g
class Var(ast.NodeTransformer):
    """number the AND-ed leaves inside mask / helper functions; in variant k replace leaf k by all-true"""
    def __init__(self, k): self.k, self.n, self.txt, self.fn = k, 0, [], None
    def leaf(self, n):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitAnd): n.left = self.leaf(n.left); n.right = self.leaf(n.right); return n
        self.txt.append(ast.unparse(n)); i = self.n; self.n += 1
        return ast.Call(ast.Name("__true", ast.Load()), [n], []) if i == self.k else n
    def visit_FunctionDef(self, n):
        if n.name in SKIPFN or n.decorator_list: return n
        o = self.fn; self.fn = n.name; self.generic_visit(n); self.fn = o; return n
    def visit_If(self, n):
        if any(isinstance(b, ast.Return) for b in n.body) and "any(" in ast.unparse(n.test): return ast.Pass()
        self.generic_visit(n); return n
    def visit_BinOp(self, n): return self.leaf(n) if self.fn and isinstance(n.op, ast.BitAnd) else self.generic_visit(n) or n
    def visit_AugAssign(self, n):
        if self.fn and isinstance(n.op, ast.BitAnd): n.value = self.leaf(n.value)
        return n
    def visit_Assign(self, n):
        # start of an AND chain that is not itself an AND: m = pattern(...)
        if self.fn == "mask" and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("m", "base", "out") and isinstance(n.value, ast.Call) and not isinstance(n.value.func, ast.Attribute): pass
        self.generic_visit(n); return n
def true(x): return np.ones_like(np.asarray(x), bool)
def load(path, name, k, drop=None):
    s = open(path).read(); t = ast.parse(s); v = Var(k); t = ast.fix_missing_locations(v.visit(t)); m = types.ModuleType(name); m.__file__ = str(path); m.__spec__ = importlib.util.spec_from_file_location(name, path); m.__dict__["__true"] = true; sys.path.insert(0, str(Path(path).parent)); exec(compile(t, str(path), "exec"), m.__dict__)
    for q in ("THIN",):
        if hasattr(m, q): setattr(m, q, False)
    if drop is not None: m.CONDS = [c for i, c in enumerate(m.CONDS) if i != drop]
    return m, v.txt
def sample():
    s = pd.read_pickle(W / "sample.pkl"); L = pd.read_pickle(W / "blocks.pkl"); out = []
    for r in s.itertuples():
        b, mod = L[(r.date, r.account, r.setup)]; f = with_ctx(frame(r.date), r.account, r.date); path = M / mod; nm = "lab_" + r.setup; comp = {"m", "base", "_st2(df, key)", "_st4(df, key)", "_ns1(df, key)", "intake(df)", "filt(name, p)"}
        if "ETFDISP" in mod: path, nm = path.parent / "ULT-32.py", "lab_ult32_for_etfdisp-E"
        adv = tradable(r.account, r.date); ok = set(adv.index[adv >= float(b.get("min_adv") or 0)]); base, tx = load(path, nm, -1); sy = b.get("symbols"); sy = getattr(base, "SYMBOLS", None) if sy == "module" else sy
        if sy is not None: ok &= set(sy)
        f = f[f.symbol.isin(ok)]; lo, hi = win(b, mod); tod = f.tod.to_numpy(); w = (tod >= lo) & (tod <= hi); pf = b.get("prefilter")
        if pf and pf.startswith("gap_"): x = float(pf.split(":")[1]); gp = f.gap.to_numpy(); w &= (gp <= x) if pf.startswith("gap_le") else (gp >= x)
        m0 = np.asarray(base.mask(f), bool) & w; un = np.zeros(len(f), bool); per = {}; C = getattr(base, "CONDS", None)
        jobs = [("C", i) for i in range(len(C))] if C else []; jobs += [("L", k) for k in range(len(tx)) if tx[k] not in comp and not re.search(r"\btod\b|WINDOW|isin|pk == key|mins|k\[|key\[", tx[k]) and not (C and tx[k].startswith("a "))]
        jobs += [("F", i) for i in range(len(getattr(base, "FILTERS", [])))]
        for kind, k in jobs:
            try:
                mk, _ = load(path, nm, k if kind == "L" else -1, k if kind == "C" else None)
                if kind == "F": mk.FILTERS = [x for i, x in enumerate(mk.FILTERS) if i != k]
                h = np.asarray(mk.mask(f), bool) & w
            except Exception as e: per[kind + str(k)] = repr(e)[:60]; continue
            if (m0 & ~h).any(): continue
            n = f.symbol[h].nunique(); un |= h
            if n: per[(str(C[k]) if kind == "C" else tx[k] if kind == "L" else str(base.FILTERS[k]))[:60]] = n
        out.append(dict(date=r.date, account=r.account, setup=r.setup, t3_names=r.names, t3_bars=r.bars, n_cond=r.n_cond, my_names=int(f.symbol[un].nunique()), my_bars=int(un.sum()), base_hits=int(m0.sum()), names_tested=f.symbol[w].nunique(), leaves=len(jobs), per=json.dumps(per))); print(out[-1], flush=True)
    pd.DataFrame(out).to_csv(Path(__file__).parent / "loo_sample40.csv", index=False)
def gen(d):
    """class of every seated CONDS setup-day by my own evaluator"""
    from mcf.research.arena.indicators import compute
    from pop import d as P
    L = P[(P.type == "lab") & (P.date == d)]; J = [r for r in L.itertuples() if "CONDS" in src(r.module)[0]]; f = frame(d); nm = sorted({c[0] for r in J for c in src(r.module)[0]["CONDS"]} - CTX); X = compute(f, names=nm, context=False); X = {c: X[c].to_numpy(np.float32) for c in nm}; tod = f.tod.to_numpy(); sy, nmz = pd.factorize(f.symbol); nmz = pd.Index(nmz); tr = {}; out = []; G = {}
    for r in J:
        c, s = src(r.module); lo, hi = win(r.b, r.module); a = r.account
        if a not in tr: tr[a] = tradable(a, d)
        ok = tr[a].index[tr[a] >= float(r.b.get("min_adv") or 0)]; sm = r.b.get("symbols"); sm = getattr(load(M / r.module, "lab_" + r.setup, -1)[0], "SYMBOLS", None) if sm == "module" else sm; ok = set(ok) & set(sm) if sm is not None else ok; pf = r.b.get("prefilter"); w = (tod >= lo) & (tod <= hi) & ~((tod == hi) & (hi < 1500) & ("tod < WINDOW[1]" in s)) & nmz.isin(list(ok))[sy]
        if pf and pf.startswith("gap_"): gx = float(pf.split(":")[1]); gp = f.gap.to_numpy(); w &= (gp <= gx) if pf.startswith("gap_le") else (gp >= gx)
        st = w.copy(); F = []
        for q, o, v in c["CONDS"]:
            if q not in CTX: y = OPS[o](X[q], np.float32(v)); st &= y; F.append(~y)
        t = market(d, None)[a]; g = gate(r.setup, r.module, t, d); on = np.ones(len(f), bool) if g is None else pd.Series(g[0], index=t.index).reindex(tod).fillna(False).to_numpy(bool)
        if g is not None: F.append(~on)
        n = np.sum(F, axis=0); hit = st & on; tt = t.index[(t.index >= lo) & (t.index <= hi)]; go = g is None or bool(on[(tod >= lo) & (tod <= hi)].any())
        cl = "0" if not len(tt) else "1" if hit.any() else "2" if not go else "3" if g is not None and st.any() else "4"
        out.append(dict(date=d, account=a, setup=r.setup, nosig=bool(r.nosig), cls=cl, stock_names=len(set(sy[st])), one_short_names=len(set(sy[w & (n == 1)])), extra="_wb" in s or "def br_chg" in s, module=r.module))
    pd.DataFrame(out).to_pickle(W / f"gen-{d}.pkl"); print(d, len(out), flush=True)
if __name__ == "__main__":
    if sys.argv[1] == "sample": sample()
    else: [gen(d) for d in sys.argv[2:]]
