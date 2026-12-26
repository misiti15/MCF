"""Full-universe recompute of every lab setup-day (silent and active) through LabStrategy.generate. usage: full.py DAY..."""
import sys, time; from vlib import *; from pop import d as POP
import mcf.strategies.setups as M
OPS = {"<=": np.less_equal, "<": np.less, ">=": np.greater_equal, ">": np.greater}
ALL = {'2026-12-08'}   # active setups: every name on these sessions, else only the names Live journaled
SIG = pd.read_csv('/home/user/rs/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz')
def run(d):
    t0 = time.time(); pri = priors(d); day = daybars(d); print(d, "inputs", round(time.time() - t0), flush=True); M._LAB_FRAMES = Big(); H, C = [], []
    L = POP[(POP.date == d) & (POP.type == "lab")]
    for a, g in L.groupby("account"):
        cfg = cfg_of(a, d); st = strategies(cfg, list(g.setup)); cs, peers, watch = contexts(a, d, cfg, pri, day); sil = dict(zip(g.setup, g.nosig)); box = {}; agg = {}; lv = set(map(tuple, SIG[(SIG.date == d) & (SIG.account == a)][['setup', 'symbol']].to_numpy()))
        for n, s in st.items():
            mod = s.mod; conds = getattr(mod, "CONDS", None); ctxc = set(s.context); agg[n] = dict(names=0, gate=set(), gnan=set(), stock=0, both=0, bad=0, conds=conds is not None, bars=set())
            def wrap(f, n=n, conds=conds, mod=mod, ctxc=ctxc, s=s):
                r = np.asarray(f0[n](f), bool); tod = f["tod"].to_numpy(); lo, hi = s.window or (950, 1500); w = (tod >= max(950, lo)) & (tod <= min(1500, hi))
                if d == "2026-12-24": w &= tod <= 1250
                box["m"] = (r & w, tod); A = agg[n]; A["bars"] |= set(tod[w].tolist())
                if conds is not None and sil[n]:
                    G = np.ones(len(f), bool); K = np.ones(len(f), bool); gn = np.zeros(len(f), bool); names = [c[0] for c in conds if c[0] not in ctxc]; x = box.get("x")
                    try:
                        for nm, op, v in conds:
                            if nm in ctxc: q = f[nm].to_numpy(float); G &= OPS[op](q, v) if op in OPS else q == v; gn |= np.isnan(q)
                            else: q = np.asarray(x[nm], np.float32).astype(float); v = float(np.float32(v)); K &= OPS[op](q, v) if op in OPS else q == v
                    except Exception as e: A["bad"] += 1; A["err"] = repr(e)[:80]; return r
                    ww = w & (tod >= getattr(mod, "WINDOW", (0, 9999))[0]) & (tod <= getattr(mod, "WINDOW", (0, 9999))[1])
                    A["gate"] |= set(tod[G & ww].tolist()); A["gnan"] |= set(tod[gn & ww].tolist()); A["stock"] += int((K & ww).sum()); A["both"] += int((K & G & ww).sum()); A["bad"] += int(((K & G & ww) != (r & w)).any())
                return r
            f0 = globals().setdefault("F0", {}); f0[n] = mod.mask; mod.mask = wrap
            if hasattr(mod, "compute"):
                def cw(*A_, _c=mod.compute, **k): box["x"] = _c(*A_, **k); return box["x"]
                mod.compute = cw
        for c in cs:
            for n, s in st.items():
                if c.avg_dollar_volume < s.min_adv or (s.symbols is not None and c.symbol not in s.symbols): continue
                if d not in ALL and not sil[n] and (n, c.symbol) not in lv: continue
                if s.prefilter and s.prefilter.startswith("gap_"):
                    gp = (float(c.bars.open.iloc[0]) / c.prev_close - 1) * 100; x = float(s.prefilter.split(":")[1])
                    if not (gp <= x if s.prefilter.startswith("gap_le") else gp >= x): continue
                agg[n]["names"] += 1; box.pop("m", None); sg = s.generate(c)
                if "m" not in box: continue
                m, tod = box["m"]
                if m.any():
                    em = {c.bars.index[z.bar_index] for z in sg}; b5 = None
                    for t_ in tod[m]:
                        cl = int(t_) // 100 * 60 + int(t_) % 100; mi = c.bars.index.hour * 60 + c.bars.index.minute; k = min(int(np.searchsorted(mi, cl - 1)), len(mi) - 1)
                        H.append((d, a, n, c.symbol, int(t_), int(mi[k]), c.bars.index[k] in em, int(mi[k + 1]) if k + 1 < len(mi) else 9999))
        for n, A in agg.items(): C.append((d, a, n, bool(sil[n]), A["conds"], A["names"], len(A["bars"]), len(A["gate"]), len(A["gnan"]), A["stock"], A["both"], A["bad"], A.get("err"), len(watch)))
        print(d, a, len(st), len(g), "tradable", len(cs), "watch", len(watch), round(time.time() - t0), flush=True)
    pd.DataFrame(H, columns="date account setup symbol tod dec emit nxt".split()).to_parquet(W / f"H_{d}.parquet"); pd.DataFrame(C, columns="date account setup nosig conds names bars gate_bars gnan stock both bad err watch".split()).to_parquet(W / f"C_{d}.parquet")
for d in sys.argv[1:]: run(d)
