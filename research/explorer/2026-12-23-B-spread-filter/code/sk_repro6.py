"""SKEPTIC sk_repro6: finalist trades from the panel (overlap, borrowable-stock cut), pool picks against F1-F6, Live setups' FIT side. Own code.
2-year screen. Educational only - not financial advice."""
import os, types, itertools; from sk_repro2 import *
sys.path.insert(0, os.environ["MCF_ROOT"]); from mcf.research.generator import screen as G; from mcf.research.generator.spec import Spec
PD = os.environ["B3_PANEL"]; Lo = lambda f: np.load(f"{PD}/{f}.npy", mmap_mode="r")
class A(dict):
    def __missing__(s, k): s[k] = Lo("a_" + k); return s[k]
P = types.SimpleNamespace(a=A(), sd=Lo("sd")); day = np.asarray(Lo("day")); D0 = z["days"]; pos = np.full(len(D0), -1); pos[o] = range(len(o)); sy = pd.read_csv(PD + "/syms.csv", keep_default_na=False).symbol.to_numpy(); sc = np.asarray(Lo("sym_codes"))
def tr(c):
    s = Spec(c["side"], c["window"], c["geom"], c["min_adv"], [tuple(x) for x in c["conds"]]); ix = G.first_rows(P.sd, G.spec_mask_idx(P, s)); r = np.asarray(P.a[f"r_{s.side}_{s.geom}"][ix]).astype(float); m = np.isfinite(r) & (pos[day[ix]] >= 0); ix, r = ix[m], r[m]
    st_ = np.ones(len(r), bool) if s.geom == "holdtr" else r <= -(.5 if s.geom.endswith("s05") else 1); return s, ix, r - ((1.4 if s.side == "short" else .2) + 3 * st_) / (25 * np.asarray(P.a["atr_d_pct"][ix]).astype(float))
def row(ix, r, m): d = pos[day[ix]]; return st(np.bincount(d, minlength=len(o))[None, m].astype(float), np.bincount(d, r, minlength=len(o))[None, m]).iloc[0]
T = pd.read_csv(RES + "/finalists_frozen.csv"); U = pd.read_csv(os.environ["MCF_ROOT"] + "/data/universe.csv", dtype=str, keep_default_na=False).drop_duplicates("symbol").set_index("symbol")
nm = U.name.reindex(sy).fillna("") if "name" in U else None; etf = nm.str.contains(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|\b2X|\b3X|Daily|Leverage|T-Rex|GraniteShares|ETN", case=False).to_numpy(); ok = (U.easy_to_borrow.reindex(sy) == "True").to_numpy() & ~etf
sets = {}
for _, t in T[T.id.str[0] == "F"].iterrows():
    s, ix, r = tr(json.loads(t.canon)); sets[t.id] = np.asarray(P.sd[ix[fi[pos[day[ix]]]]])
    if s.side == "short": m = ok[sc[ix]]; print(t.id, "ETB stocks VALID", row(ix[m], r[m], va)[["n", "avg", "t", "wo1", "share"]].round(3).to_dict())
print("max FIT overlap", max((len(np.intersect1d(a, b)) / min(len(a), len(b)), i, j) for (i, a), (j, b) in itertools.combinations(sets.items(), 2)))
Q = pd.read_csv(sys.argv[3]); R = pd.DataFrame([row(*tr(json.loads(q))[1:], fi) for q in Q.spec_json]); f = dict(F1=R.share < .5, F2=R.share < .2, F3=R.wo2 > 0, F4=R["eq"] > 0, F5=R.eff >= 60); f["F6"] = f["F2"] & f["F4"] & f["F5"]; b = elig(R, fi.sum()) & (R.avg > 0); print("pool", len(R), {k: int(v.sum()) for k, v in f.items()}, "eligible & avg>0", b.sum(), "of those share>=.5", int((R.share[b] >= .5).sum()), "eligible", elig(R, fi.sum()).sum())
