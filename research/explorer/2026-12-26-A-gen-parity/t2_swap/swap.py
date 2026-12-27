"""A13 B2 account swap: every GEN setup-day recomputed with each of the 9 accounts' inputs of the same session (universe file, pins, earnings list, breadth population, exits and
lab_ live defaults, floors); the setup's own block is kept. Offline recompute. usage: swap.py DAY... -> SCRATCH/a13_t2/swap_DAY.parquet, ctl_DAY.parquet, inputs_DAY.json. No prices after the bar, no R. Educational only — not financial advice."""
import sys, os, hashlib, time
sys.path[:0] = ["/home/user/mcf-research/research/explorer/2026-12-26-A-gen-parity/build/t1_classes", "/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"]
from lib import *; import lib; from lib import _above; from pop import d as POP
from collections import defaultdict
ACC = ["gen", "primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf"]; O = S / "a13_t2"; O.mkdir(exist_ok=True)
drop10 = lambda s: int(hashlib.sha256(("A13|" + s).encode()).hexdigest(), 16) % 10 == 0
def uni(a, d): return set(pd.read_csv(S / f"uni/{a}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol)
def polled(a, d, sn): return (uni(a, d) | pinned_symbols({"strategies": sn["strategies"]})) - earn(a, d)
def ctx_ext(names, d):
    """lib.context() with breadth over the account's OWN universe file (plus pins, minus its earnings list) - the build's context() ignores the file."""
    b, u, o = _above(d); P = pri(d); pol = (names & set(P.index)) | {"SPY", "QQQ"}; m = b.symbol.isin(pol).to_numpy()
    t = pd.DataFrame({"breadth": u[m], "breadth_open": o[m]}).groupby(b.ts[m].to_numpy()).mean(); t.index = pd.DatetimeIndex(t.index).tz_localize("UTC").tz_convert("America/New_York") if pd.DatetimeIndex(t.index).tz is None else t.index
    for c, s, fn in (("spy_fo", "SPY", LC._index_fo), ("qqq_fo", "QQQ", LC._index_fo), ("qqq_vwap", "QQQ", LC._index_vwap)):
        x = b[b.symbol == s].set_index("ts")[["open", "high", "low", "close", "volume"]]; t[c] = fn(x).reindex(t.index)
    Q = P.loc[[s for s in P.index if s in pol]]; return t, LC.cross_dispersion(Q.prev_ret, Q.adv), len(pol)
def run(d):
    t0 = time.time(); f = frame(d); sy = f.symbol.to_numpy(); tod = f.tod.to_numpy(); code, names = pd.factorize(sy); first = np.r_[True, sy[1:] != sy[:-1]]; st0 = np.flatnonzero(first); start = {n: i for n, i in zip(sy[first], st0)}; pos = np.arange(len(f)) - np.maximum.accumulate(np.where(first, np.arange(len(f)), 0))
    sn = {a: snap(a, d) for a in ACC}; pol = {a: polled(a, d, sn[a]) for a in ACC}; trad = {a: tradable(a, d, sn[a]) for a in ACC}; ctx = {a: ctx_ext(pol[a], d) for a in ACC}; A11ctx = {a: context(a, d) for a in ACC}
    x = "gen~drop10"; keep = {s for s in pol["gen"] if not drop10(s)}; ctx[x] = ctx_ext(keep, d); trad[x] = trad["gen"][[not drop10(s) for s in trad["gen"].index]]; sn[x] = sn["gen"]
    info = {a: dict(names=len(uni(a, d)), earnings=len(earn(a, d)), polled=len(pol[a]), tradable=len(trad[a]), pins=sorted(pinned_symbols({"strategies": sn[a]["strategies"]})), poll_only_here=sorted(pol[a] - pol["gen"]), gen_only=sorted(pol["gen"] - pol[a]), trad_only_here=sorted(set(trad[a].index) - set(trad["gen"].index)), trad_gen_only=sorted(set(trad["gen"].index) - set(trad[a].index)),
        earn_diff=len(earn(a, d) ^ earn("gen", d)), breadth_max_diff=float((ctx[a][0].breadth - ctx["gen"][0].breadth).abs().max()), breadth_open_max_diff=float((ctx[a][0].breadth_open - ctx["gen"][0].breadth_open).abs().max()), disp_diff=float(abs(ctx[a][1] - ctx["gen"][1])),
        same_universe_block=sn[a]["universe"] == sn["gen"]["universe"], same_exits=(sn[a].get("exits") or {}) == (sn["gen"].get("exits") or {}), lab_live={k: v for k, v in (sn[a].get("live") or {}).items() if k.startswith("lab_")}) for a in ACC}
    json.dump(info, open(O / f"inputs_{d}.json", "w"), indent=1)
    L = POP[(POP.type == "lab") & POP.gen & (POP.date == d)]; R = []; nmask = 0; sig = {}
    for r in L.itertuples():
        MC, HC = {}, {}; mod = r.module.split("/")[-1]
        def one(k, mode="ext"):
            nonlocal nmask
            st, fail = strategy(r.setup, r.b, sn[k])
            if st is None: return dict(td=None, why=str(fail))
            lo, hi = window(st); cols = list(st.context); t, disp, _ = (ctx if mode == "ext" else A11ctx)[k]
            cs = tuple(disp if c == "disp_prev" else t[c].to_numpy(float).tobytes() for c in cols); mk = (id(st), cs)
            if mk not in MC:
                g = f
                if cols:
                    if "BRvwgt0p5-t05s1-long-WB5" in mod: g = f.assign(date=f.symbol + "|" + f.date); g.attrs["tok"] = (d, len(g))
                    h = g.copy(deep=False)
                    for c in cols: h[c] = disp if c == "disp_prev" else t[c].reindex(f.index).to_numpy(float)
                    h.attrs["tok"] = g.attrs["tok"]; g = h
                MC[mk] = (g, np.asarray(st.mod.mask(g), bool)); nmask += 1
            g, m = MC[mk]; adv = trad[k]; ok = adv.index[adv >= st.min_adv]; ok = ok if st.symbols is None else [s for s in ok if s in st.symbols]; ns = frozenset(ok); hk = (mk, ns)
            if hk not in HC:
                T = pd.Index(names).isin(list(ok))[code]; pf = st.prefilter
                if pf: x = float(pf.split(":")[1]); gp = f.gap.to_numpy(); T &= (gp <= x) if pf.startswith("gap_le") else (gp >= x)
                hit = np.flatnonzero(T & (tod >= lo) & (tod <= hi) & m); geom = {}
                if st.structural:
                    for s in np.unique(sy[hit]):
                        a = start[s]; b = a + int((code[a:a + 100] == code[a]).sum()); h = g.iloc[a:b].drop(columns=["symbol", "date"]); h.attrs = {}; st.mod.mask(h)
                        for i in hit[(hit >= a) & (hit < b)]:
                            px = float(h.close.iloc[i - a]); sp = float(st.mod.stop_price(h, i - a)); good = np.isfinite(sp) and st.side * (px - sp) > 0
                            if good and hasattr(st.mod, "target_price"): tp = float(st.mod.target_price(h, i - a, sp)); good = np.isfinite(tp) and st.side * (tp - px) > 0
                            geom[i] = good
                by = defaultdict(list)
                for i in hit: by[sy[i]].append(i)
                E = set()
                for s, ii in by.items():
                    p = [int(pos[i]) for i in ii]; base = ii[0] - p[0]
                    em = set(ST.refire_select(p, st.refire_cooldown, valid=lambda q: geom.get(base + q, True))) if st.refire else ({p[0]} if geom.get(ii[0], True) else set())
                    E |= {(s, int(tod[i])) for i, q in zip(ii, p) if q in em}
                HC[hk] = E
            wn = t.loc[(t.index.hour * 100 + t.index.minute >= 930) & (t.index.hour * 100 + t.index.minute <= hi)]       # breadth values that could be read up to the window's end
            return dict(td=bool(HC[hk]), E=HC[hk], ns=ns, ctx=tuple(disp if c == "disp_prev" else wn[c].to_numpy(float).tobytes() for c in cols), min_adv=float(st.min_adv), cols=",".join(cols), refire=bool(st.refire), sid=id(st))
        H = one(r.account); B = one(r.account, "a11")
        base = dict(date=d, home=r.account, setup=r.setup, wb=bool(r.wb), live_sd=not bool(r.nosig), a11_td=B["td"], a11_same_hits=B.get("E") == H.get("E"))
        for k in ACC + ["gen~drop10"]:
            if k == "gen~drop10" and r.account != "gen": continue
            X = one(k)
            if X["td"] is None or H["td"] is None: R.append(dict(base, k=k, td=X["td"], home_td=H["td"])); continue
            dn = X["ns"] ^ H["ns"]; R.append(dict(base, k=k, td=X["td"], home_td=H["td"], n_emit=len(X["E"]), home_emit=len(H["E"]), emit_lost=len(H["E"] - X["E"]), emit_new=len(X["E"] - H["E"]), names=len(X["ns"]), names_changed=len(dn), ctx_changed=X["ctx"] != H["ctx"], strat_obj_same=X["sid"] == H["sid"], earn_changed=len(earn(k.split("~")[0], d) ^ earn(r.account, d)), min_adv=X["min_adv"], cols=X["cols"], refire=X["refire"]))
        if len(L) and nmask % 50 == 0: print(d, nmask, round(time.time() - t0), flush=True)
    pd.DataFrame(R).to_parquet(O / f"swap_{d}.parquet", index=False); print(d, "setup-days", len(L), "masks", nmask, round(time.time() - t0), "s", flush=True)
for d in sys.argv[1:]:
    run(d); lib._st.clear()
