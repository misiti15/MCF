"""A11 T3, step 1. Per session: (1) every gated lab setup's market gate on ALL 17 sessions (seated or not), bar by bar; (2) for silent days of
class 3 / 4, which single condition alone stood between a name-bar and a trigger. Offline trigger recompute; no R, no P/L. usage: measure.py DAY..."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "t1_classes"))
from lib import *; import instr, time; sys.path.insert(0, str(S)); from pop import d as POP
GM = {tuple(k.split("||")): v for k, v in json.load(open(Path(instr.__file__).parent / "gate_map.json")).items()}
CL = pd.read_parquet(S / "classes.parquet").set_index(["date", "account", "setup"]).cls.to_dict(); L = POP[POP.type == "lab"].copy(); L["module"] = L.module.str.split("/").str[-1]
def run(d):
    t0 = time.time(); f = frame(d); sy = f.symbol.to_numpy(); tod = f.tod.to_numpy(); code, names = pd.factorize(sy); idx = (sy == "SPY") | (sy == "QQQ"); grid = np.unique(tod[idx]); G, O = [], []; trad = {}
    for (s, mod), x in L.groupby(["setup", "module"], sort=False):
        K = GM[(s, mod)]; mk = [i for i, k in enumerate(K) if k[1] == "market"]; now = x[x.date == d]; need = [r for r in now.itertuples() if CL.get((d, r.account, s), "")[:1] in ("3", "4")]
        if not mk and not need: continue
        r = now.iloc[0] if len(now) else x.assign(z=(pd.to_datetime(x.date) - pd.Timestamp(d)).abs()).sort_values("z").iloc[0]      # not seated today: its nearest seated day's block and account
        st, _ = strategy(s, r.b, snap(r.account, r.date))
        if st is None: G.append(dict(date=d, setup=s, module=mod, seated=len(now) > 0, bars=-1)); continue
        g = with_context(f, list(st.context), r.account, d, mod); v, C = instr.conds(st.instr, g); assert [c[0] for c in C] == [k[0] for k in K], s
        lo, hi = window(st); clock = (tod >= lo) & (tod <= hi)
        for (_, b), k in zip(C, K):
            if k[1] == "clock": clock &= b
        tg = np.array(sorted(set(tod[clock]) & set(grid.tolist())))
        if mk:
            on = np.unique(tod[clock & np.logical_and.reduce([C[i][1] for i in mk])]); on = np.intersect1d(on, tg); o = dict(date=d, setup=s, module=mod, account=r.account, seated=len(now) > 0, bars=len(tg), bars_on=len(on), t0=int(tg.min()) if len(tg) else 0, t1=int(tg.max()) if len(tg) else 0, first_on=int(on.min()) if len(on) else 0)
            each = [np.intersect1d(np.unique(tod[clock & C[i][1]]), tg).size for i in mk]; o["each_on"] = json.dumps(each)
            z = g[idx & clock & (sy == "SPY")]
            for c in st.context:
                if len(z): u = z[c].to_numpy(float); o[c + "_min"], o[c + "_max"] = np.nanmin(u), np.nanmax(u)
            G.append(o)
        for r in need:
            if r.account not in trad: trad[r.account] = tradable(r.account, d, snap(r.account, d))
            adv = trad[r.account]; ok = adv.index[adv >= st.min_adv]; ok = ok if st.symbols is None else [q for q in ok if q in st.symbols]
            if list(st.context) : g = with_context(f, list(st.context), r.account, d, mod); v, C = instr.conds(st.instr, g)
            T = pd.Index(names).isin(list(ok))[code]; pf = st.prefilter
            if pf: q = float(pf.split(":")[1]); gp = f.gap.to_numpy(); T &= (gp <= q) if pf.startswith("gap_le") else (gp >= q)
            iw = np.flatnonzero(T & clock); A = [(i, C[i][1][iw]) for i, k in enumerate(K) if k[1] in ("market", "stock")]; F = np.sum([~b for _, b in A], axis=0) if len(iw) else np.zeros(0); cn = code[iw]; base = dict(date=d, account=r.account, setup=s, module=mod, cls=CL[(d, r.account, s)][:1])
            O.append(dict(base, cond=-1, kind="any", label="", names=len(np.unique(cn[F == 1])), bars=int((F == 1).sum()), n_cond=len(A), min_short=int(F.min()) if len(F) else -1, names_tested=len(np.unique(cn)), thin=any(k[1] == "thin" for k in K)))
            for i, b in A:
                h = ~b & (F == 1)
                if h.any(): O.append(dict(base, cond=i, kind=K[i][1], label=K[i][0], cols="+".join(K[i][2]), names=len(np.unique(cn[h])), bars=int(h.sum()), n_cond=len(A)))
    pd.DataFrame(G).to_parquet(S / f"t3/gate_{d}.parquet", index=False); pd.DataFrame(O).to_parquet(S / f"t3/loo_{d}.parquet", index=False); print(d, len(G), len(O), round(time.time() - t0), "s", flush=True)
for d in sys.argv[1:]: run(d)
