"""Calibration of the offline recompute on Live's journaled signals (a, b, c + strata + reverse). usage: calibrate.py -> t1/calib.json, t1/reverse.parquet. Educational only."""
import sys, gzip, glob; from lib import *; sys.path.insert(0, str(S)); from pop import d as POP
H = pd.concat([pd.read_parquet(S / f"t1/hits_{d}.parquet") for d in DAYS], ignore_index=True); Q = pd.concat([pd.read_parquet(S / f"t1/stats_{d}.parquet") for d in DAYS], ignore_index=True)
A = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz", keep_default_na=False); A = A[A.date >= DAYS[0]]; K = ["date", "account", "setup"]
lab = Q[["date", "account", "setup", "context", "refire", "nosig", "module"]]; A = A.merge(lab, on=K); n0 = len(A)
hm = pd.to_datetime(A.ts); A["mins"] = hm.dt.hour * 60 + hm.dt.minute + hm.dt.second / 60
cl = lambda t: t // 100 * 60 + t % 100
H["cm"] = cl(H.tod); G = H.groupby(K + ["symbol"]).cm.apply(lambda x: np.sort(x.to_numpy())).rename("hm").reset_index()
B = A.groupby(K + ["symbol"], as_index=False).agg(first=("mins", "min"), rows=("ts", "size"), side=("side", "first"), submitted=("status", lambda x: (x == "submitted").any()), context=("context", "first"), refire=("refire", "first"), module=("module", "first")).merge(G, on=K + ["symbol"], how="left"); B["ok"] = B.hm.notna()
B["same_bar"] = [bool(o and any(-0.5 <= f - x < 6 for x in h)) for o, h, f in zip(B.ok, B.hm, B["first"])]; B["gen"] = B.setup.str.startswith("GEN-"); B["ctx"] = B.context.replace("", "none")
hk = set(map(tuple, H[K].drop_duplicates().to_numpy())); D = B.groupby(K, as_index=False).agg(names=("symbol", "size"), found=("ok", "sum"), ctx=("ctx", "first"), refire=("refire", "first"), gen=("gen", "first")); D["a"] = [tuple(x) in hk for x in D[K].to_numpy()]; D["a_same_name"] = D.found > 0; one = D[D.names == 1]
def boot(x, col, n=4000, seed=1):
    g = x.groupby("date")[col].agg(["sum", "size"]).reindex(DAYS).dropna().to_numpy(float); r = np.random.default_rng(seed); i = r.integers(0, len(g), (n, len(g))); s = g[i].sum(1); return [round(float(v), 4) for v in np.percentile(s[:, 0] / s[:, 1], [2.5, 97.5])]
def rec(D, B, one): return dict(a=[int(D.a.sum()), len(D), round(D.a.mean(), 4)] if len(D) else [0, 0, None], a_same_name=[int(D.a_same_name.sum()), len(D), round(D.a_same_name.mean(), 4)] if len(D) else [0, 0, None], b=[int(B.ok.sum()), len(B), round(B.ok.mean(), 4)] if len(B) else [0, 0, None], c=[int(one.a_same_name.sum()), len(one), round(one.a_same_name.mean(), 4)] if len(one) else [0, 0, None])
out = dict(journal_rows=n0, all=rec(D, B, one), same_bar=round(B.same_bar.mean(), 4), ci=dict(a=boot(D, "a"), b=boot(B, "ok"), c=boot(one, "a_same_name")), strata={})
for c in ("ctx", "refire", "gen", "account", "date"):
    out["strata"][c] = {str(v): rec(D[D[c] == v], B[B[c] == v], one[one[c] == v]) for v in sorted(D[c].unique(), key=str)}
u = B[~B.ok]; tr = {}
def why(r):
    k = (r.account, r.date)
    if k not in tr: tr[k] = set(tradable(r.account, r.date, snap(r.account, r.date)).index)
    return "name not in the rebuilt tradable list" if r.symbol not in tr[k] else "trigger false in the rebuild"
u = u.assign(why=[why(r) for r in u.itertuples()]); out["unfound"] = u.why.value_counts().to_dict(); out["unfound_by_setup"] = u.setup.value_counts().head(15).to_dict(); u.drop(columns="hm").to_csv(S / "t1/unfound.csv", index=False)
# reverse: recomputed names on days Live was active, never journaled
def polls(a, d):
    r = []
    for f in sorted(glob.glob(str(S / f"polls/{a}/polls/{d}/*.gz"))):
        for l in gzip.open(f, "rt"):
            try: j = json.loads(l)
            except Exception: continue
            t = lambda s: int(s[:2]) * 60 + int(s[-2:]); r.append((t(j["t"][:5]), t(j["lm"]), {s: t(k) for k, v in j["late"].items() for s in v}, bool(j["stale"])))
    return sorted(r, key=lambda x: x[0])
@functools.lru_cache(1)
def one_min(d):
    from mcf.replay import store
    p = S / f"packs_all/full-{d}.parquet"; p = p if p.exists() else S / f"packs_all/1min-{d}.parquet"; x = store.read_pack(p); x = x[x.symbol.isin(set(H.symbol[H.date == d]))]; t = x.ts.dt.tz_convert("America/New_York"); return {s: np.sort(g.to_numpy()) for s, g in pd.Series((t.dt.hour * 60 + t.dt.minute).to_numpy()).groupby(x.symbol.to_numpy())}
act = lab[~lab.nosig][K]; J = set(map(tuple, B[K + ["symbol"]].to_numpy())); V = H.merge(act, on=K); V["key"] = list(map(tuple, V[K + ["symbol"]].to_numpy())); names = V.drop_duplicates("key"); out["reverse_names"] = len(names); out["reverse_journaled"] = int(names.key.isin(J).sum())
def cause(X):
    """Would a poll have decided the bar? dm = the name's first 1-minute bar at or after the bucket's 4th minute; decided if some poll's latest bar of the name was exactly dm."""
    res = []
    for (d, a), g in X.groupby(["date", "account"], sort=True):
        P = polls(a, d); M = one_min(d); cache = {}
        for r in g.itertuples():
            q = (r.symbol, r.cm)
            if q not in cache:
                b = M.get(r.symbol, np.array([])); x = b[b >= r.cm - 1]
                if not len(x): cache[q] = "no later bar: bucket never completed"
                else:
                    dm = int(x[0]); L = [late.get(r.symbol, lm) for t, lm, late, st in P]
                    if dm in L: cache[q] = "decided"
                    elif not P or dm < P[0][1]: cache[q] = "before the first poll"
                    elif not any(lm == dm for _, lm, _, _ in P): cache[q] = "no poll on the bucket's last minute" if dm == r.cm - 1 else "no trade in the bucket's last minute, and no poll on the minute of the next bar"
                    else: cache[q] = "name's bar late at the poll"
            res.append((r.Index, cache[q]))
    return pd.Series(dict(res))
V["miss"] = ~V.key.isin(J); X = V[V.miss | V.emit].copy(); X = X[X.miss]; X["dec"] = cause(X); fr = lab.set_index(K).refire.to_dict(); rows = []
for k, g in X.sort_values("cm").groupby("key"):
    e = g[g.emit]
    if not len(e): w = "stop price unusable (GEOM S)"
    elif (e.dec == "decided").any(): w = "decided, unexplained here"
    else: w = e.dec.iloc[0]
    rows.append((*k, w, bool(fr[k[:3]]), len(g)))
R = pd.DataFrame(rows, columns=K + ["symbol", "why", "refire", "bars"]); R.to_parquet(S / "t1/reverse.parquet", index=False); out["reverse_missing"] = R.why.value_counts().to_dict(); w = names.assign(j=names.key.isin(J)); w["gen"] = w.setup.str.startswith("GEN-"); out["reverse_share"] = {c: {str(k): [int(x.j.sum()), len(x), round(x.j.mean(), 4)] for k, x in w.groupby(c)} for c in ("date", "account", "gen")}
ms = H[H.nosig].copy(); ms["dec"] = cause(ms); ms.to_parquet(S / "t1/missed_hits.parquet", index=False)       # first look at the MISSED days' bars; the trace proper is T2's
g = []
for a in sorted(lab.account.unique()):
    for d in DAYS:
        P = polls(a, d); t = [p[0] for p in P]; x = sorted({p[1] for p in P}); lo = max(590, x[0]); hi = min(x[-1], 900); g.append((a, d, hi - lo + 1, hi - lo + 1 - len([m for m in x if lo <= m <= hi]), len([c for c in range(595, hi + 1, 5) if c - 1 >= lo]), len([c for c in range(595, hi + 1, 5) if c - 1 >= lo and c - 1 not in x])))
g = pd.DataFrame(g, columns=["account", "date", "minutes", "minutes_skipped", "closes", "closes_skipped"]); out["poll_minutes"] = {a: [int(x.minutes.sum()), int(x.minutes_skipped.sum()), int(x.closes.sum()), int(x.closes_skipped.sum())] for a, x in g.groupby("account")}
json.dump(out, open(HERE / "calib.json", "w"), indent=1, default=str); print(json.dumps({k: v for k, v in out.items() if k != "strata"}, indent=1)); print(json.dumps(out["strata"]))
