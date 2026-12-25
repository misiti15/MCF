"""B8 skeptic 3: attack on T3. `extract` caches trade-level frames; `run` tests the variants. POST HOC throughout. Sources: Live; 2-year screen (panel, 2026-10-06..12-23).
Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
from lib import *
OUT = Path(__file__).parents[1] / "results"; CA = Path(os.environ.get("SK3_CACHE", "/tmp")) ; HERE = Path(__file__).parents
def extract():
    P = Panel(); TOP = json.load(open(HERE[4] / "docs/live/c20.json"))["top_c20"]
    t = pd.read_csv(HERE[2] / "2026-12-24-A-seat-use/data/trades.csv.gz"); t = t[t.date <= "2026-12-23"]; t["k"] = t.setup + "|" + t.symbol + "|" + t.entry_time.str[:16]; t = t.drop_duplicates("k")
    e = pd.to_datetime(t.entry_time); m = e.dt.hour * 60 + e.dt.minute; t["bar"] = (m // 5 * 5 - 590) // 5; t["lag"] = (m % 5) * 60 + e.dt.second
    dk = {d: i for i, d in enumerate(P.days)}; sk = {s: i for i, s in enumerate(P.syms)}; lk = np.array([d >= "2026-10-06" for d in P.days])[P.day]; ix = np.flatnonzero(lk)
    code = P.sym[ix].astype(np.int64) * 10**6 + P.slot[ix]; o = np.argsort(code); code, ix = code[o], ix[o]; L, B = [], []
    def feats(r, idx, D, sg, f):
        c = P.ctrl(r)[P.slot[idx]]; g = np.asarray(P.a[f"g_{r.side}_{r.geom}"][idx], float); g[~np.isfinite(g)] = np.nan
        return f.assign(dose=sg * P.val(D, idx), atr=np.asarray(P.a["atr_d_pct"][idx], float), tod=P.tod[idx], adv=P.adv[idx], c=c, g=g, cost=g - P.net(r, idx), date=P.days[P.day[idx]], symbol=P.syms[P.sym[idx]], full=np.asarray(P.a["m_full"][idx]))
    for rank, key, fam, K, (D, sg), *_ in SU.S:
        x = t[t.setup == TOP[rank - 1]].sort_values("entry_time").reset_index(drop=True); x["first"] = ~x.duplicated(["date", "symbol"]); base = x[["r", "date", "symbol", "entry_time", "lag", "first", "exit_reason"]].assign(rank=rank)
        if rank in SU.NOT_TESTABLE: L.append(base.assign(hit=False)); continue
        r, full = P.trades(rank, key); ma = np.asarray(P.a["m_" + (key if key in HAND else str(rank))][ix]); s = x.symbol.map(sk); d = x.date.map(dk); f = base
        def look(off): 
            q = (s * 10**6 + d * 63 + x.bar + off).fillna(-1).astype(np.int64).to_numpy(); j = np.clip(np.searchsorted(code, q), 0, len(code) - 1); return j, (code[j] == q) & (x.bar + off >= 0).to_numpy()
        for off in (-2, -1, 0, 1): j, h = look(off); f[f"fires{off}"] = h & ma[j]
        j, h = look(0); k = P.keep[P.day[ix[j]]]; sd = set(np.unique(code // 10**6 * 10**4 + code % 10**6 // 63)) if not L else sd; pres = [(a * 10**4 + b) in sd for a, b in zip(s, d)]; f["hit"] = h; f["ok"] = h & k; f["lost"] = np.where(~h, np.where(pres, "stock-day in panel, bar missing", "stock-day not in panel"), np.where(k, "", "excluded date"))
        h = f.hit.to_numpy(); q = feats(r, ix[j[h]], D, sg, f[h].reset_index(drop=True)); L += [q, f[~h]]
        # dose at the panel's own firing bar (0, else -1)
        l = full[P.days[P.day[full]] <= "2026-12-23"]; B.append(feats(r, l, D, sg, pd.DataFrame(dict(rank=np.full(len(l), rank)))))
    pd.concat(L, ignore_index=True).to_pickle(CA / "sk3_live.pkl"); pd.concat(B, ignore_index=True).to_pickle(CA / "sk3_screen.pkl")
if sys.argv[1] == "extract": extract(); sys.exit()

def fit(f, y, controls_="all", within=False, need=15):
    """one setup: slope of y on rank(dose); returns b, per-date influence (Series), null-imposed scores / Q, n, days"""
    f = f.assign(y=y); f = f[np.isfinite(f.y) & np.isfinite(f.dose) & np.isfinite(f.c)]; z = rk(f.dose); y = f.y.to_numpy(float)
    if within:
        q = pd.DataFrame(dict(y=y, z=z, d=f.date.to_numpy())); n = q.groupby("d").y.transform("size").to_numpy(); m = q.groupby("d")[["y", "z"]].transform("mean"); y, z = y - m.y.to_numpy(), z - m.z.to_numpy(); X = np.ones((len(y), 1)); f = f[n > 1]; y, z, X = y[n > 1], z[n > 1], X[n > 1]
    else:
        X = [np.ones(len(f))]
        if controls_ != "none": X += [v for k, v in (("atr", rk(f.atr)), ("tod", rk(f.tod)), ("adv", rk(f.adv)))]
        if controls_ == "all": X += [f.c.to_numpy(), rk(f.atr) * f.c.to_numpy()]
        X = np.column_stack(X)
    if len(f) < need or z.std() == 0: return None
    zt = z - X @ np.linalg.lstsq(X, z, rcond=None)[0]; e0 = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]; Q = (zt**2).sum()
    if Q < 1e-6: return None
    b = (zt * e0).sum() / Q; g = f.date.to_numpy(); return dict(b=b, inf=pd.Series(zt * (e0 - b * zt)).groupby(g).sum() / Q, nul=pd.Series(zt * e0).groupby(g).sum() / Q, n=len(f), G=f.date.nunique())
RNG = np.random.default_rng(3)
def pool(fr, yf, w="eq", keep=None, mn=(30, 10), **k):
    """pooled slope over setups; se clustered by date across setups (influence), wild-bootstrap two-sided p with the null imposed"""
    R = {}
    for r, f in fr.groupby("rank"):
        if keep is not None and r not in keep: continue
        q = fit(f, yf(f), **k)
        if q and (keep is not None or (q["n"] >= mn[0] and q["G"] >= mn[1])): R[r] = q
    rs = list(R); b = np.array([R[r]["b"] for r in rs]); I = pd.DataFrame({r: R[r]["inf"] for r in rs}).fillna(0.); N = pd.DataFrame({r: R[r]["nul"] for r in rs}).fillna(0.)
    se = np.sqrt((I**2).sum() * np.array([R[r]["G"] / max(R[r]["G"] - 1, 1) for r in rs])).to_numpy()
    W = np.ones(len(rs)) if w == "eq" else np.array([R[r]["n"] for r in rs], float) if w == "n" else 1 / (se**2 + .15**2); W = W / W.sum()
    G = len(I); p = W @ b; s = np.sqrt(((I @ W)**2).sum() * G / (G - 1)); B = RNG.choice([-1., 1.], (5000, G)) @ (N @ W).to_numpy()
    return dict(setups=len(rs), right=int((b > 0).sum()), slope=p, se=s, t=p / s, p2=(1 + (abs(B) >= abs(p)).sum()) / 5001, median=np.median(b), n=sum(R[r]["n"] for r in rs), dates=G), dict(zip(rs, b)), dict(zip(rs, se))
cl = lambda f: np.clip(f.r + f.cost, -3, 3) - f.c
def run():
    L, A = pd.read_pickle(CA / "sk3_live.pkl"), pd.read_pickle(CA / "sk3_screen.pkl"); A["net"] = A.g - A.cost
    print("matching:", L[L["rank"] != 21].lost.value_counts().to_dict()); H = L[L.hit.eq(True)]; O = H[H.ok.eq(True)]; S = A[A.date >= "2026-10-06"]; M = A[A.date <= MAIN_END]; T1 = pd.read_csv(OUT / "t1_dose.csv").set_index("rank")
    sc = lambda f: np.clip(f.g, -3, 3) - f.c; T, det = [], {}
    def add(name, src, *a, **k): q, b, se = pool(*a, **k); T.append(dict(variant=name, source=src, **q)); det[name] = (b, se); return b
    K = list(add("0 as filed", "Live", O, cl)); add("1 first trade per symbol-day", "Live", O[O["first"].astype(bool)], cl); add("2 no controls", "Live", O, cl, controls_="none"); add("3 ATR/minute/liquidity ranks only", "Live", O, cl, controls_="three")
    add("4 within day (no controls)", "Live", O, cl, keep=K, within=True); add("5 inverse variance (+0.15R floor)", "Live", O, cl, w="iv"); add("6 weighted by trades", "Live", O, cl, w="n"); add("7 not clipped", "Live", O, lambda f: f.r + f.cost - f.c)
    add("8 cost not added back", "Live", O, lambda f: np.clip(f.r, -3, 3) - f.c); add("9 market not subtracted", "Live", O, lambda f: np.clip(f.r + f.cost, -3, 3)); add("10 only where the panel rule fires on that bar", "Live", O[O.fires0.eq(True)], cl, keep=K); add("11 entry within 90 s of the bar", "Live", O[O.lag <= 90], cl, keep=K)
    add("12 excluded dates put back", "Live", H, cl); add("13 every setup with >= 15 trades", "Live", O, cl, mn=(15, 2)); add("14 every setup >= 15, inverse variance", "Live", O, cl, mn=(15, 2), w="iv"); add("15 every setup >= 15, within day", "Live", O, cl, mn=(15, 2), within=True); add("16 >= 100 trades and >= 10 days", "Live", O, cl, mn=(100, 10))
    add("17 before 12-02", "Live", O[O.date < "2026-12-02"], cl, mn=(20, 5)); add("18 from 12-02", "Live", O[O.date >= "2026-12-02"], cl, mn=(20, 5)); add("19 the panel's own R on the same Live signals", "Live signals, screen R", O, sc, keep=K)
    add("20 screen, same dates, the 15", "2-year screen", S, sc, keep=K); add("21 screen, same dates, all 29", "2-year screen", S, sc, mn=(15, 2)); add("22 screen, same dates, all 29, no controls", "2-year screen", S, sc, mn=(15, 2), controls_="none"); add("23 screen, same dates, all 29, within day", "2-year screen", S, sc, mn=(15, 2), within=True); add("24 screen, same dates, all 29, inverse variance", "2-year screen", S, sc, mn=(15, 2), w="iv")
    k = set(zip(H["rank"], H.date, H.symbol)); u = np.array([(a, b, c) not in k for a, b, c in zip(S["rank"], S.date, S.symbol)]); add("25 screen signals Live never traded", "2-year screen", S[u], sc, mn=(15, 2))
    add("26 the 15, main window", "2-year screen", M, sc, keep=K); add("27 all 29, main window", "2-year screen", M, sc, mn=(15, 2))
    T = pd.DataFrame(T); T["lo95"], T["hi95"] = T.slope - 2.01 * T.se, T.slope + 2.01 * T.se; T.to_csv(OUT / "sk3_variants.csv", index=False); print(T.round(3).to_string())
    print("\nper setup, reading set:"); print(pd.DataFrame({"T1": T1.b[K], **{n.split()[0]: pd.Series(det[n][0]) for n in det if n.split()[0] in ("0", "2", "4", "7", "19", "20")}, "se0": pd.Series(det["0 as filed"][1])}).round(2).to_string())
    f = lambda d: pool(d, cl, keep=K)[0]["slope"]; J = pd.Series({d: f(O[O.date != d]) for d in sorted(O[O["rank"].isin(K)].date.unique())}); p0 = T.slope[0]; G = len(J); print("leave one date out: min %.3f (%s) max %.3f (%s); jackknife se %.3f t %.2f" % (J.min(), J.idxmin(), J.max(), J.idxmax(), np.sqrt((G - 1) / G * ((J - J.mean())**2).sum()), p0 / np.sqrt((G - 1) / G * ((J - J.mean())**2).sum())))
    b = pd.Series(det["0 as filed"][0]); s = pd.Series(det["0 as filed"][1]); D = {k: pool(O, cl, keep=[i for i in K if i != k])[0] for k in K}; print("leave one setup out:", {k: (round(v["slope"], 3), round(v["t"], 2)) for k, v in D.items()}); q = pool(O, cl, keep=[i for i in K if i not in (1, 3, 6)])[0]; print("without ranks 1, 3, 6:", q)
    w = 1 / s**2; print("Cochran Q", round((w * (b - (w * b).sum() / w.sum())**2).sum(), 1), "df", len(b) - 1, "| sign test 5/15 two-sided p 0.30 | corr T1 slope vs Live", round(np.corrcoef(T1.b[K], b)[0, 1], 2), "vs screen after", round(np.corrcoef(T1.b.dropna(), pd.Series(det["21 screen, same dates, all 29"][0]).reindex(T1.b.dropna().index).fillna(0))[0, 1], 2))
    # permute the dose inside setup-day: exact null for the within-day slope
    base = pool(O, cl, keep=K, within=True)[0]["slope"]; Z = O[O["rank"].isin(K)].reset_index(drop=True); Z["y_"] = cl(Z); Z["z"] = Z.groupby("rank").dose.transform(lambda v: rk(v)); Z = Z.dropna(subset=["z", "y_"]); g = [Z["rank"], Z.date]; Z = Z[Z.groupby(g).y_.transform("size") > 1]; g = [Z["rank"], Z.date]; Z["y_"] -= Z.groupby(g).y_.transform("mean"); gi = Z.groupby(["rank", "date"]).ngroup().to_numpy(); o = np.argsort(gi, kind="stable"); Z = Z.iloc[o]; gi = gi[o]; zc = (Z.z - Z.groupby(gi).z.transform("mean")).to_numpy(); y = Z.y_.to_numpy(); ri = pd.factorize(Z["rank"])[0]
    Qd = np.bincount(ri, zc**2); st = lambda z: (np.bincount(ri, z * y) / Qd).mean(); ob = st(zc); pm = np.array([st(zc[np.lexsort((RNG.random(len(zc)), gi))]) for _ in range(3000)]); print("within-day permutation: slope %.3f null sd %.3f two-sided p %.3f" % (ob, pm.std(), np.mean(abs(pm) >= abs(ob))))
    # how unusual is a ~50-session stretch like this one: consecutive blocks of the screen
    ds = sorted(A[A.date <= "2026-12-23"].date.unique()); a = ds.index(min(d for d in ds if d >= "2026-10-06")); L_ = len(ds) - a; R = []
    for e in range(a, 0, -L_):
        q = ds[max(e - L_, 0):e]; 
        if len(q) == L_: v = pool(A[A.date.isin(q)], sc, mn=(15, 2)); R.append(dict(start=q[0], end=q[-1], **{k: v[0][k] for k in ("setups", "right", "slope", "se", "t")}, slope15=pool(A[A.date.isin(q)], sc, keep=K)[0]["slope"]))
    v = pool(A[A.date.isin(ds[a:])], sc, mn=(15, 2)); R.append(dict(start=ds[a], end=ds[-1], **{k: v[0][k] for k in ("setups", "right", "slope", "se", "t")}, slope15=pool(A[A.date.isin(ds[a:])], sc, keep=K)[0]["slope"])); R = pd.DataFrame(R).sort_values("start"); R.to_csv(OUT / "sk3_blocks.csv", index=False); print("\n%d-session blocks, 2-year screen" % L_); print(R.round(3).to_string(index=False))
    # Live record split at the ARENA change, after costs, nothing dropped
    rows = []
    for r, f in L.groupby("rank"):
        x = dict(rank=r); 
        for n, q in (("all", f), ("pre", f[f.date < "2026-12-02"]), ("post", f[f.date >= "2026-12-02"])): o = oneday(q.r, q.date) if len(q) > 1 else dict(n=len(q), days=q.date.nunique(), avg=q.r.mean(), wo_best=np.nan, best_share=np.nan, day_t=np.nan); x.update({f"{n}_R": q.r.sum(), **{f"{n}_{k}": o[k] for k in ("n", "days", "avg", "wo_best", "best_share", "day_t")}})
        rows.append(x)
    F = pd.DataFrame(rows).set_index("rank"); F.to_csv(OUT / "sk3_live_split.csv"); print(F.drop(columns=["pre_best_share", "post_best_share"]).round(2).to_string())
    for n, q in (("all", L), ("pre 12-02", L[L.date < "2026-12-02"]), ("from 12-02", L[L.date >= "2026-12-02"])): print(n, "total R %.1f" % q.r.sum(), {k: round(float(v), 3) for k, v in oneday(q.r, q.date).items()})
    for n in ("all", "pre", "post"): d = F[F[f"{n}_n"] > 0]; print(n, "setups traded", len(d), "avg>0", int((d[f"{n}_avg"] > 0).sum()), "w/o best day > 0:", int((d[f"{n}_wo_best"] > 0).sum()), "of", int(((d[f"{n}_days"] > 1)).sum()), "day t >= 2:", int((d[f"{n}_day_t"] >= 2).sum()))
def more():
    """follow-ups: late polls, the other setups, more days, and a placebo (a random panel indicator with a random sign as each setup's 'story')"""
    L, A = pd.read_pickle(CA / "sk3_live.pkl"), pd.read_pickle(CA / "sk3_screen.pkl"); O = L[L.ok.eq(True)].reset_index(drop=True); sc = lambda f: np.clip(f.g, -3, 3) - f.c; K = list(pool(O, cl)[1]); T = []
    def add(n, src, *a, **k): q, b, _ = pool(*a, **k); T.append(dict(variant=n, source=src, **q)); return b
    add("28 entry within 90 s, screen R on the same signals", "Live signals, screen R", O[O.lag <= 90], sc, keep=K); add("29 entry later than 90 s", "Live", O[O.lag > 90], cl, keep=K); add("30 entry later than 90 s, screen R", "Live signals, screen R", O[O.lag > 90], sc, keep=K)
    add("31 more than 12 days only", "Live", O, cl, mn=(30, 13)); oth = [i for i in range(1, 31) if i not in K + [21]]; add("32 the 13 without a reading", "Live", O, cl, keep=oth); M = A[A.date <= MAIN_END]; add("33 the other 14, main window", "2-year screen", M, sc, keep=oth); add("34 the other 14, same dates as Live", "2-year screen", A[A.date >= "2026-10-06"], sc, keep=oth)
    T = pd.DataFrame(T); print(T.round(3).to_string()); V = pd.read_csv(OUT / "sk3_variants.csv"); V = V[~V.variant.isin(T.variant)]; T["lo95"], T["hi95"] = T.slope - 2.01 * T.se, T.slope + 2.01 * T.se; pd.concat([V, T]).to_csv(OUT / "sk3_variants.csv", index=False)
    P = Panel(); lk = np.array([d >= "2026-10-06" for d in P.days])[P.day]; ix = np.flatnonzero(lk); cd = P.sym[ix].astype(np.int64) * 10**6 + P.slot[ix]; o = np.argsort(cd); cd, ix = cd[o], ix[o]; dk = {d: i for i, d in enumerate(P.days)}; sk = {s: i for i, s in enumerate(P.syms)}
    O = O[O["rank"].isin(K)].reset_index(drop=True); bar = O.tod // 100 * 60 + O.tod % 100 - 590; q = (O.symbol.map(sk) * 10**6 + O.date.map(dk) * 63 + bar // 5).astype(np.int64).to_numpy(); idx = ix[np.searchsorted(cd, q)]; assert (cd[np.searchsorted(cd, q)] == q).all()
    D = {r: [] for r in K}
    for k in INDICATOR_NAMES:
        v = P.val(k, idx)
        for r in K:
            m = (O["rank"] == r).to_numpy(); w = v[m]
            if np.isfinite(w).mean() < .8 or len(np.unique(w[np.isfinite(w)])) < 5: continue
            f = O[m].assign(dose=w); z = fit(f, cl(f)); 
            if z: D[r].append(z["b"])
    rg = np.random.default_rng(5); R = np.mean([rg.choice(D[r], 20000) * rg.choice([-1., 1.], 20000) for r in K], 0); W = np.mean([rg.choice([-1., 1.], 20000) for r in K], 0); b0 = T_ = pool(O, cl, keep=K)[0]["slope"]
    print("placebo stories: per-setup indicators", {r: len(D[r]) for r in K}, "\npooled sd %.3f, share as low as %.3f: %.3f, two-sided %.3f" % (R.std(), b0, np.mean(R <= b0), np.mean(abs(R) >= abs(b0))))
more() if sys.argv[1] == "more" else run()
