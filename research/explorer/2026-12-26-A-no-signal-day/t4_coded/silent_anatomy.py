"""How far each silent non-IDX setup-day was from firing (counts only, descriptive)."""
from t4_lib import *
from mcf.strategies.steady_research import table, top_gap, _Day
R = []
def gng(b, d, end=90):
    st = b.strats[0]; n = b.counts(end); k, _, rk = b.ranks(n); kk = {b.syms[j] for j in k}; f = dict(gap3=0, rvol3=0, armed=0, broke_when_armed=0); best = []
    for s in b.gng_ok:
        if s not in kk: continue
        c = b.ctx(s, n, rk, b.peers); hh = (c.bars.index.hour * 100 + c.bars.index.minute).to_numpy(); p = st._pp()
        if not c.prev_close <= p["max_price"] or hh[0] != 930: continue
        f["gap3"] += 1; i = np.flatnonzero(hh == 949)
        if not len(i) or not c.rvol().iloc[i[0]] >= 3: continue
        f["rvol3"] += 1; h, l, cl, v = (c.bars[x].to_numpy(float) for x in ("high", "low", "close", "volume")); from mcf.strategies.beginner_setups import _vwap
        vw = _vwap(h, l, cl, v); ar = [(q, st.arm(int(q), h, l, cl, vw, hh, p)) for q in np.flatnonzero((hh >= 950) & (hh <= 1059))]; ar = [(q, a) for q, a in ar if a]
        f["armed"] += bool(ar); f["broke_when_armed"] += any(h[q] >= a["trig"] for q, a in ar)
        if ar: best.append((round(min((a["trig"] / h[q] - 1) * 100 for q, a in ar), 3), s))
    return {**f, "closest_pct_below_trigger": sorted(best)[:3]}
def r10f(b, d):
    st = b.strats[0]; n = b.counts(90); k, _, rk = b.ranks(n); peers = {s: x.iloc[:int(np.searchsorted((x.index.hour * 60 + x.index.minute) - 570, 90))] for s, x in b.peers.items() if s in ("SPY", *st.context_symbols)}
    day = _Day([b.ctx(b.syms[j], n, rk, peers) for j in k if b.syms[j] in b.sr_ok]); pk = st.picks(day, 90); T = table(day, 10, 90); T = T.assign(aS=T.S.abs()).sort_values("aS", ascending=False)
    sg = np.sign(T.S); T["agree"] = [(np.sign([r.z_rs, r.z_ret, r.vwap, r.orb]) == g).all() for r, g in zip(T.itertuples(), sg)]
    return dict(names_ranked=len(T), top10=top_gap(day, 10), max_score=round(T.aS.max(), 3), max_score_all_agree=round(T.aS[T.agree].max(), 3) if T.agree.any() else None, need=0.7, picks=pk, top=[(r.sym, round(r.S, 3), bool(r.agree)) for r in T.head(4).itertuples()])
def orb(b, d):
    st = b.strats[0]; n = b.counts(120); k, _, rk = b.ranks(n); f = dict(top_n=0, tradable=0, order=0, touched=0); near = []
    for s, r in rk.items():
        if r is None or r > st.params["top_n"]: continue
        f["top_n"] += 1; c = b.ctx(s, n, rk, b.peers)
        if not st.eligible(c): continue
        f["tradable"] += 1
        for g in st.signals(c):
            f["order"] += 1; seg = c.bars.iloc[g.bar_index + 1:]; x = seg.high.max() if g.side == 1 else seg.low.min(); q = g.side * (g.entry_price / x - 1) * 100; f["touched"] += q <= 0; near.append((round(q, 3), s, g.side))
    return {**f, "closest_pct": sorted(near)[:3]}
F = {"BEG-GNG-gap-and-go-long": gng, "SR-R10F-inplay-momentum-1100": r10f, "orb20_a-WB3": orb}
for n, ds in {"BEG-GNG-gap-and-go-long": ["2026-12-02", "2026-12-04", "2026-12-18"], "SR-R10F-inplay-momentum-1100": ["2026-12-15", "2026-12-16", "2026-12-22"], "orb20_a-WB3": ["2026-12-04", "2026-12-07", "2026-12-15", "2026-12-18", "2026-12-21"]}.items():
    a = next(a for a, L in CODED.items() if n in L)
    for d in ds: b = Book(a, d, [n]); r = dict(setup=n, date=d, **F[n](b, d)); R.append(r); print(r, flush=True)
json.dump(R, open(Path(__file__).parent / "silent_anatomy.json", "w"), indent=1, default=str)
