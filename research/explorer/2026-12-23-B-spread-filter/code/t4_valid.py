"""B3 Task 4b: score the frozen finalists and placebos once on VALID, FIT beside it (ADDENDUM 1, POST HOC). 2-year screen.
Educational only - not financial advice.   t4_valid.py <score dir> <results dir>
Day type (after the fact, reporting only) = SPY 09:49 1-min close to last regular-hours close, up > +0.3%, down < -0.3%.
ETB stocks = data/universe.csv easy_to_borrow == True and name not matching the ETF pattern of B1's sk_meaning.py (snapshot 2026-10-05, not point in time)."""
import sys, json
from t4_common import *
warn = np.seterr(all="ignore"); import warnings; warnings.filterwarnings("ignore")
OUT = Path(sys.argv[2]); T = pd.read_csv(OUT / "finalists_frozen.csv"); z, o, days, specs = load(sys.argv[1]); P = Panel()
MCF = Path(os.environ["MCF_ROOT"]); assert all(specs[i][2] == k for i, k in zip(T.spec, T.key))
N, S, C = (z[k][T.spec.to_numpy()][:, o].astype(float) for k in "NSC"); X = S - C
E = lambda d: pd.Timestamp(d, tz="America/New_York")
spy = pd.read_parquet(MCF / "data/cache_hist/1Min/SPY.parquet", columns=["close"], filters=[[("__index_level_0__", "<", E("2024-11-01"))], [("__index_level_0__", ">=", E("2025-03-01"))]])
spy = spy.between_time("09:30", "15:59"); g = spy.close.groupby(spy.index.strftime("%Y-%m-%d")); a = spy.between_time("09:49", "09:49"); a.index = a.index.strftime("%Y-%m-%d")
mv = (g.last() / a.close - 1).reindex(days) * 100; assert mv.notna().all(); dt = np.where(mv > .3, "up", np.where(mv < -.3, "down", "flat"))
B = {"FIT": days <= "2025-12-31", "VALID": days > "2025-12-31", "LATE": days >= "2026-10-01"}
print({b: pd.Series(dt[m]).value_counts().to_dict() for b, m in B.items()})
def cuts():
    for b, m in B.items():
        yield b, "all", m
        if b != "LATE":
            for q in ("up", "flat", "down"): yield b, q, m & (dt == q)
    v = np.flatnonzero(B["VALID"]); h = np.zeros(len(days), bool); h[v[:len(v) // 2]] = True; yield "VALID_H1", "all", h; yield "VALID_H2", "all", B["VALID"] & ~h
def table(ids, N, S, X, uni):
    L = []
    for b, q, m in cuts():
        r, x = day_stats(N[:, m], S[:, m]), day_stats(N[:, m], X[:, m])
        L.append(pd.DataFrame({"id": ids, "universe": uni, "block": b, "daytype": q, **{c: r[c] for c in r}, "ex": x.avg, "ex_t": x.t, "ex_wo1": x.wo1, "ex_eq": x["eq"]}))
    return pd.concat(L)
L = [table(T.id.to_numpy(), N, S, X, "all names")]
# shorts on easy-to-borrow common stocks
U = pd.read_csv(MCF / "data/universe.csv", dtype=str, keep_default_na=False).drop_duplicates("symbol").set_index("symbol")
nm = pd.Series(P.sym_names).map(U["name"]).fillna(""); RX = r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|\b2X|\b3X|Daily|Leverage|T-Rex|GraniteShares|ETN"
etf = nm.str.contains(RX, case=False, regex=True).to_numpy() | ((nm == "").to_numpy() & np.isin(P.sym_names, ["SPY", "QQQ"]))
etb = (pd.Series(P.sym_names).map(U.easy_to_borrow) == "True").to_numpy(); stk = etb & ~etf
print("panel names", len(nm), "ETF-pattern", etf.sum(), "ETB", etb.sum(), "ETB stocks", stk.sum(), "no name", (nm == "").sum())
pos = np.full(P.n_days, -1); pos[o] = np.arange(len(o)); allc = {}; tr = []
for k, t in T.iterrows():
    s = spec(json.loads(t.canon)); ix = trades(P, s, P.keep); r = P.r(s.side, s.geom, ix).astype(float); d = pos[P.day[ix]]
    assert np.array_equal(np.bincount(d, minlength=len(o)), N[k]) and np.allclose(np.bincount(d, r, minlength=len(o)), S[k], atol=1e-3)
    if s.side == "short":
        key = (s.geom, s.min_adv)
        if key not in allc:
            rr = P.r("short", s.geom); w = np.isfinite(rr) & (np.asarray(P.a["adv20"]) >= s.min_adv); sl = np.asarray(P.day[w], np.int64) * 63 + P.bar()[w]
            allc[key] = np.bincount(sl, rr[w].astype(float), minlength=P.n_days * 63) / np.bincount(sl, minlength=P.n_days * 63)
        c = allc[key][np.asarray(P.day[ix], np.int64) * 63 + P.bar(ix)]; assert np.allclose(np.bincount(d, c, minlength=len(o)), C[k], atol=1e-2)
        q = stk[P.sym_codes[ix]]; f = lambda v: np.bincount(d[q], v[q], minlength=len(o))[None]
        L.append(table([t.id], np.bincount(d[q], minlength=len(o))[None], f(r), f(r - c), "ETB stocks"))
    tr.append(pd.DataFrame(dict(id=t.id, row=ix, symbol=P.sym_names[P.sym_codes[ix]], date=days[d], tod=np.asarray(P.a["tod"][ix]), r=r, etb_stock=stk[P.sym_codes[ix]])))
pd.concat(tr).to_pickle(Path(sys.argv[1]).parent / "t4/trades.pkl")
L = pd.concat(L).sort_values(["id", "universe", "block", "daytype"], kind="stable"); L.round(4).to_csv(OUT / "finalists_scored.csv", index=False)
V = L[(L.block == "VALID") & (L.daytype == "all")]
ok = pd.DataFrame({"id": V.id, "universe": V.universe, "avg>0": V.avg > 0, "day_t>=2.81": V.t >= 2.81, "eq_t>=2.81": V.eq_t >= 2.81, "eff>=20": V.eff >= 20, "wo_best>0": V.wo1 > 0, "share<50%": V.share < .5, "eq_avg>0": V["eq"] > 0, "excess>0": V.ex > 0})
ok["PASS_numeric"] = ok.iloc[:, 2:].all(axis=1); ok.to_csv(OUT / "finalists_pass.csv", index=False)
# group means, days resampled jointly in 5-day blocks (descriptive)
m = np.flatnonzero(B["VALID"]); rng = np.random.default_rng(20261223); nd = len(m); ix = (rng.integers(0, nd, (4000, -(-nd // 5)))[:, :, None] + np.arange(5)).reshape(4000, -1)[:, :nd] % nd
W = np.zeros((4000, nd)); np.add.at(W, (np.arange(4000)[:, None], ix), 1); out = {}; F = T.id.str.startswith("F").to_numpy()
for lab, M in (("R", S), ("excess", X)):
    b = np.where((q := W @ N[:, m].T) > 0, W @ M[:, m].T / q, np.nan); v = M[:, m].sum(1) / N[:, m].sum(1)
    for n, p, d in (("finalists", v[F].mean(), np.nanmean(b[:, F], 1)), ("placebo", v[~F].mean(), np.nanmean(b[:, ~F], 1)), ("difference", v[F].mean() - v[~F].mean(), np.nanmean(b[:, F], 1) - np.nanmean(b[:, ~F], 1))):
        out[f"{n}_{lab}"] = dict(v=round(p, 4), se=round(d.std(), 4), ci=np.percentile(d, [2.5, 97.5]).round(4).tolist(), p2=round(2 * min((d <= 0).mean(), (d >= 0).mean()), 4))
out["positive_valid"] = {"finalists": int((V[V.universe == "all names"].avg.to_numpy()[F] > 0).sum()), "placebo": int((V[V.universe == "all names"].avg.to_numpy()[~F] > 0).sum())}
out["finalists_minus_placebo_FIT_eq_t"] = (T.eq_t[F].to_numpy() - T.eq_t[~F].to_numpy()).round(2).tolist()
json.dump(out, open(OUT / "finalists_group.json", "w"), indent=1)
pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 500)
for b in ("FIT", "VALID", "LATE", "VALID_H1", "VALID_H2"): print(b); print(L[(L.block == b) & (L.daytype == "all")].drop(columns=["block", "daytype"]).round(3).to_string(index=False))
print(L[L.daytype != "all"].pivot_table(index=["id", "universe"], columns=["block", "daytype"], values=["avg", "n", "days"]).round(3).to_string()); print(ok.to_string()); print(json.dumps(out, indent=1))
