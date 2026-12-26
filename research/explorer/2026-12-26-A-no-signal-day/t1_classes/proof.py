"""Gate map and stacked-equals-per-name proof, one row per setup block (A11 amendments 7, 8). usage: proof.py DAY part/of [setup text]. No hit counts are printed."""
import sys; from lib import *; import lib, instr, re, copy
d, part, of = sys.argv[1], *map(int, sys.argv[2].split("/")); sys.path.insert(0, str(S)); from pop import d as POP
L = POP[POP.type == "lab"]; L = L.assign(k=[json.dumps({x: b.get(x) for x in ("module", "context", "symbols", "geom")}, sort_keys=True) for b in L.b]).drop_duplicates(["setup", "k"], keep="last")
f = frame(d); sy = f.symbol.to_numpy(); brk = np.r_[0, np.flatnonzero(sy[1:] != sy[:-1]) + 1, len(sy)]; pos = {sy[a]: (a, b) for a, b in zip(brk, brk[1:])}
P = pri(d); rng = np.random.default_rng(7); big = [s for s in P.index[P.adv >= 95e6] if s in pos]; thin = [s for s in P.index[(P.adv < 95e6)] if s in pos]; out = []
base = ["SPY", "QQQ", "TQQQ", "SPXL"] + list(rng.choice(big, 60, False)) + list(rng.choice(thin, 60, False))
CTX = {"spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap", "disp_prev"}
def kind(lbl, dep):
    if "dow" in lbl: return "market"
    if instr.is_member(lbl): return "names"
    if not dep: return "clock"
    return "market" if dep <= CTX else "stock"
only = sys.argv[3] if len(sys.argv) > 3 else ""
for r in [r for r in L.itertuples() if only in r.setup][part::of]:
    sn = snap(r.account, r.date); st, fail = strategy(r.setup, r.b, sn); o = dict(setup=r.setup, module=r.module.split("/")[-1], day=d, account=r.account); out.append(o)
    if st is None: o["error"] = str(fail); continue
    try:
        ctx = list(st.context); g = with_context(f, ctx, r.account, d, r.module); lo, hi = window(st); tod = f.tod.to_numpy(); m = np.asarray(st.mod.mask(g), bool); v, C = instr.conds(st.instr, g); A = np.logical_and.reduce([x for _, x in C])
        o.update(rows=len(f), split_equal=bool((v == m).all()), and_equal=bool((A == m).all()), n_conds=len(C), hits_rows=int(m.sum()))
        # per name, live-shaped: no symbol / date column, own rows only; and the frame cut at the decision bar
        names = list(st.symbols) if st.symbols is not None else []; names = [s for s in names if s in pos][:40]; hit = list(dict.fromkeys(sy[m & (tod >= lo) & (tod <= hi)])); part_true = []
        for _, x in C: part_true += list(dict.fromkeys(sy[x & (tod >= lo) & (tod <= hi)]))[:3]
        test = list(dict.fromkeys([s for s in base + names + hit[:60] + part_true if s in pos])); mem = [k for k, (lb, _) in enumerate(C) if instr.is_member(lb)]; bad = badc = cut = badcut = nown = 0; drop = [c for c in ("symbol", "date")]
        for j, s in enumerate(test):
            a, b = pos[s]; h = g.iloc[a:b].drop(columns=drop); h.attrs = {}; mm = np.asarray(st.mod.mask(h), bool); own = st.symbols is None or s in st.symbols; bad += int((mm != m[a:b]).sum()) if own else 0; nown += own; vv, CC = instr.conds(st.instr, h); CC = [y for lb, y in CC if not instr.is_member(lb) and lb != 'THIN']
            ref = [y for lb, y in C if not instr.is_member(lb) and lb != 'THIN']; badc += sum(int((np.asarray(x) != y[a:b]).sum()) for x, y in zip(CC, ref)) if len(CC) == len(ref) else 10**6
            idx = np.flatnonzero(mm) if s in hit[:40] else []; idx = list(idx[:2]) + ([int(rng.integers(3, b - a))] if j < 64 and b - a > 4 else [])
            for i in idx: cut += 1; hh = h.iloc[:i + 1]; badcut += int(bool(np.asarray(st.mod.mask(hh), bool)[-1]) != bool(mm[i]))
        o.update(names_tested=len(test), names_in_list=nown, names_with_hit=len(hit[:60]), bad_rows=bad, bad_cond_rows=badc, cut_tested=cut, cut_changed=badcut)
        # which columns does each condition read: swap one column's values between names (and push it far up / down) and see what changes
        q = np.concatenate([np.arange(*pos[s]) for s in test[:90]]); h = g.iloc[q].copy(); h.attrs = {}; _, C0 = instr.conds(st.instr, h); dep = [set() for _ in C0]; src = open(st.mod.__file__).read(); cols = [c for c in h.columns if c not in ("symbol", "date", "tod")]
        for c in cols:
            x = h[c].to_numpy(float); fin = x[np.isfinite(x)]; sp = (np.ptp(fin) if len(fin) else 1) + abs(fin).max() + 1 if len(fin) else 1.0
            for y in (rng.permutation(x), -x * 1.7 + .013, x + 3 * sp, x - 3 * sp, np.where(np.arange(len(x)) % 2, x, np.nan)):
                z = h.copy(); z[c] = y; _, C1 = instr.conds(st.instr, z)
                if len(C1) != len(C0): continue
                for k in range(len(C0)):
                    if (C0[k][1] != C1[k][1]).any(): dep[k].add(c)
        o["conds"] = [dict(label=lb, kind="thin" if lb == "THIN" else kind(lb, dp), cols=sorted(dp)) for (lb, _), dp in zip(C0, dep)]
    except Exception as e: import traceback; o["error"] = f"{type(e).__name__}: {e}"; o["tb"] = traceback.format_exc()[-600:]
json.dump(out, open(S / f"t1/proof_{d}_{part}.json", "w"), default=str); print(d, part, "blocks", len(out), "errors", sum("error" in o for o in out), flush=True)
