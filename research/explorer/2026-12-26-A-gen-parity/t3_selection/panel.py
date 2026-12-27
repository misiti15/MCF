"""A13 T3 same-days panel: A11 recompute.py, but every GEN setup seated 12-02..12-24 is run on EVERY session with ONE account's inputs (argv 1) and the block of its first seat. usage: panel.py ACCOUNT DAY.. -> S/t3/. Changes to A11's code are only the setup list, the pins and the output path.
Original header: Offline trigger recompute of one session: every seated lab setup-day's own mask() on every name that account could trade, its hits, and its class if Live
journaled nothing. usage: recompute.py DAY  -> SCRATCH/t1/hits_DAY.parquet, stats_DAY.parquet. No prices after the bar, no R, no P/L. Educational only."""
import sys, os; B='/home/user/mcf-research/research/explorer/2026-12-26-A-gen-parity/build/t1_classes'; sys.path.insert(0, B); from lib import *; import instr, time; sys.path.insert(0, str(S)); from pop import d as POP
from collections import defaultdict
ACC = sys.argv[1]; HERE = Path(B); OUT = S / 't3'
PANEL = POP[POP.gen].sort_values('date', kind='stable').drop_duplicates('setup')      # first seat in the window
GM = {tuple(k.split("||")): v for k, v in json.load(open(HERE / "gate_map.json")).items()}     # (setup, module) -> [[label, kind, cols]...], saved before any class was counted
def run(d, unknown=False):
    t0 = time.time(); f = frame(d, unknown); sy = f.symbol.to_numpy(); tod = f.tod.to_numpy(); raw = [c for c in f.columns if c not in ("symbol", "date", "tod")]; nan = {c: ~np.isfinite(f[c].to_numpy(float)) for c in raw}; nan = {c: v for c, v in nan.items() if v.any()}
    idx = (sy == "SPY") | (sy == "QQQ"); grid = np.unique(tod[idx]); code, names = pd.factorize(sy); first = np.r_[True, sy[1:] != sy[:-1]]; pos = np.arange(len(f)) - np.maximum.accumulate(np.where(first, np.arange(len(f)), 0)); start = {n: i for n, i in zip(sy[first], np.flatnonzero(first))}
    H, R = [], []; trad = {}; L = PANEL.assign(account=ACC, date=d)
    if unknown: L = L[[float(b.get("min_adv") or 0) < 5e6 for b in L.b]]
    for r in L.itertuples():
        sn = snap(r.account, d); st, fail = strategy(r.setup, r.b, sn); o = dict(date=d, account=r.account, setup=r.setup, module=r.module.split("/")[-1], nosig=bool(r.nosig), context=",".join(st.context) if st else "", refire=bool(getattr(st, "refire", False)), geom=getattr(st, "geom", "")); R.append(o)
        if st is None: o["cls"] = "NOT TESTED"; o["why"] = str(fail); continue
        tk = r.setup if r.b.get('symbols') else ''      # a setup with its own symbols brings its own pins
        if tk not in trad: trad[tk] = tradable(r.account, d, {**sn, 'strategies': {**sn['strategies'], tk: r.b}} if tk else sn, unknown)
        adv = trad[tk]; ok = adv.index[adv >= st.min_adv]; ok = ok if st.symbols is None else [s for s in ok if s in st.symbols]
        lo, hi = window(st); o.update(lo=lo, hi=hi, names=len(ok)); g = with_context(f, list(st.context), r.account, d, o["module"]); m = np.asarray(st.mod.mask(g), bool); v, C = instr.conds(st.instr, g); K = GM[(r.setup, o["module"])]
        if len(K) != len(C) or [k[0] for k in K] != [c[0] for c in C]: o["cls"] = "NOT TESTED"; o["why"] = "conditions differ from gate map"; continue
        o["exact"] = bool((np.logical_and.reduce([x for _, x in C]) == m).all() and (v == m).all())
        T = pd.Index(names).isin(list(ok))[code]; pf = st.prefilter
        if pf:
            x = float(pf.split(":")[1]); gp = f.gap.to_numpy(); T &= (gp <= x) if pf.startswith("gap_le") else (gp >= x)
        clock = (tod >= lo) & (tod <= hi)
        for (lb, x), k in zip(C, K):
            if k[1] == "clock": clock &= x
        for (lb, x), k in zip(C, K):
            if k[1] == "names" and not x[T].all(): o["member_gap"] = lb
        W = T & clock; hit = np.flatnonzero(W & m); o["n_hits"] = len(hit); o["hit_names"] = len(np.unique(code[hit]))
        if len(hit):
            geom = {}
            if st.structural:
                for s in np.unique(sy[hit]):
                    a = start[s]; b = a + int((code[a:a + 100] == code[a]).sum()); h = g.iloc[a:b].drop(columns=["symbol", "date"]); h.attrs = {}; st.mod.mask(h)
                    for i in hit[(hit >= a) & (hit < b)]:
                        px = float(h.close.iloc[i - a]); sp = float(st.mod.stop_price(h, i - a)); good = np.isfinite(sp) and st.side * (px - sp) > 0
                        if good and hasattr(st.mod, "target_price"): tp = float(st.mod.target_price(h, i - a, sp)); good = np.isfinite(tp) and st.side * (tp - px) > 0
                        geom[i] = good
            by = defaultdict(list)
            for i in hit: by[sy[i]].append(i)
            for s, ii in by.items():
                p = [int(pos[i]) for i in ii]; base = ii[0] - p[0]
                em = set(ST.refire_select(p, st.refire_cooldown, valid=lambda q: geom.get(base + q, True))) if st.refire else ({p[0]} if geom.get(ii[0], True) else set())
                for i, q in zip(ii, p): H.append((d, r.account, r.setup, s, int(tod[i]), q in em, geom.get(i, True), st.side, bool(r.nosig)))
        # parts: market conditions per clock time (any row of the frame), stock conditions per tradable name and bar
        mk = [x for (_, x), k in zip(C, K) if k[1] == "market"]; sk = [x for (_, x), k in zip(C, K) if k[1] == "stock"]; tg = sorted(set(tod[clock]) & set(grid.tolist()))
        gate = np.logical_and.reduce(mk) if mk else np.ones(len(f), bool); on = set(np.unique(tod[clock & gate]).tolist()); stock = np.logical_and.reduce(sk) if sk else np.ones(len(f), bool)
        cc = [c for c in st.context]; o.update(bars=len(tg), bars_gate_on=len([t for t in tg if t in on]) if mk else -1, gate_cols="+".join(sorted({c for k in K if k[1] == "market" for c in (k[2] or ["date"])})), gate_conds=" & ".join(k[0] for k in K if k[1] == "market")[:200], n_market=len(mk), n_stock=len(sk))
        gc = sorted({c for k in K if k[1] == "market" for c in k[2]}); I = np.flatnonzero(clock & idx); o["gate_nan_bars"] = int(np.unique(tod[I][np.logical_or.reduce([~np.isfinite(g[c].to_numpy(float)[I]) for c in gc])]).size) if gc and len(I) else 0
        ws = W & stock; o["stock_names"] = len(np.unique(code[ws])); o["stock_bars"] = int(ws.sum()); iw = np.flatnonzero(W); o["name_bars"] = len(iw)
        if len(iw):
            a = np.sum([x[iw] for x in sk], axis=0) if sk else np.zeros(len(iw)); b = np.sum([x[iw] for x in mk], axis=0) if mk else 0; o["best_stock"] = int(a.max()); o["best_all"] = int((a + b).max())
            allc = [(k, x[iw]) for (_, x), k in zip(C, K) if k[1] in ("market", "stock")]; fails = np.sum([~x for _, x in allc], axis=0); o["one_short"] = json.dumps({k[0][:60]: int((~x & (fails == 1)).sum()) for k, x in allc if (~x & (fails == 1)).any()})
            # a raw input missing on a bar where nothing else rules the trigger out
            un = np.zeros(len(iw), bool)
            for k, x in allc:
                bad = np.logical_or.reduce([nan[c][iw] for c in k[2] if c in nan]) if any(c in nan for c in k[2]) else None
                if bad is not None: un |= bad & ~x
            if un.any():
                rest = np.ones(len(iw), bool)
                for k, x in allc:
                    bad = np.logical_or.reduce([nan[c][iw] for c in k[2] if c in nan]) if any(c in nan for c in k[2]) else np.zeros(len(iw), bool)
                    rest &= x | bad
                o["nan_open"] = int((rest & un).sum())
            else: o["nan_open"] = 0
        thin = any(k[1] == "thin" for k in K); o["thin_only"] = bool(thin and not len(hit) and (ws & gate).any())
        if not tg: c = "0 WINDOW NEVER OPEN"
        elif len(hit): c = "1 MISSED"
        elif o.get("gate_nan_bars", 0): c = "5 NOT TESTED"; o["why"] = "market input missing"
        elif mk and not on & set(tg): c = "2 GATE OFF"
        elif len(sk) == 0 and mk: c = "2 GATE OFF"; o["why"] = "gate true, no tradable name bar"
        elif mk and ws.any(): c = "3 NEVER TOGETHER"
        else: c = "4 PATTERN ABSENT"
        o["cls"] = c
    x = "unk" if unknown else ""
    pd.DataFrame(H, columns=["date", "account", "setup", "symbol", "tod", "emit", "geom_ok", "side", "nosig"]).to_parquet(OUT / f"hits{x}_{ACC}_{d}.parquet", index=False); pd.DataFrame(R).to_parquet(OUT / f"stats{x}_{ACC}_{d}.parquet", index=False); print(d, "setup-days", len(R), "hits", len(H), round(time.time() - t0), "s", flush=True)
for d in sys.argv[2:]: run(d); run(d, True)
