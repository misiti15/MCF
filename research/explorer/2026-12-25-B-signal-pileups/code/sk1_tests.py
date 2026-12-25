"""B12 skeptic 1, second half (run through sk1_rebuild.py): compares the 13 rebuilt rules with fires_old.npz, then P1, P2, P5, finalists' trades and placebo from fires_*.npz and raw 1-minute SPY with own code, against the analysts' files. Educational only - not financial advice."""
import json
import numpy as np, pandas as pd
from scipy import stats as st
from sk1_rebuild import CTX, D0, DATA, PICK, RES, SY, TMP, cmp, rules
R = rules(); ds = lambda d: str(D0 + np.timedelta64(int(d), "D")); per = lambda d: "FIT" if d < "2023-01-01" else "CHECK" if d <= "2024-09-30" else "OCT24" if d < "2024-11-01" else "RECENT"
DROP2020 = set()      # set to the two 2020 half days to copy lib.py, which keeps them in the ATR history
BAD = {"2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}
def ctx(rg): z = np.load(TMP / f"ctx_{rg}.npz"); return {k: z[k] for k in z.files}
def gate(r, C, f32=True):
    ok = np.ones(C["breadth"].shape, bool)
    for k, op, v in r["c"]:
        if k in CTX: ok &= cmp(C[k], op, v, f32)
    return ok
def fires():
    C = ctx("old"); D = C["D"]; z = np.load(DATA / "fires_old.npz"); s, d, b, y = (z[k].astype(np.int64) for k in ("s", "day", "bar", "sym")); H = np.load(TMP / "hits_old.npz"); out = []; det = []
    T = pd.read_parquet(DATA / "bars_old.parquet"); i = np.searchsorted(D, T.day); assert (D[i] == T.day).all()
    for k in CTX: q = C[k][i, T.bar] - T[k]; print("context", k, "bars", len(q), "largest gap", np.nanmax(abs(q)), "one side missing", int((np.isnan(C[k][i, T.bar]) != T[k].isna()).sum()))
    print("names per bar differ on", int((C["n"][i, T.bar] != T.n).sum()), "bars; bars mine", int((C["n"] > 0).sum()), "theirs", len(T)); hd = []
    for q in PICK:
        h = H[str(q)]; g, g64 = gate(R[q], C), gate(R[q], C, False)
        def first(col, G): x = h[(h[:, col] == 1) & G[h[:, 1], h[:, 2]]]; x = x[np.lexsort((x[:, 2], x[:, 1], x[:, 0]))]; return x[np.unique(x[:, 0] * 10000 + x[:, 1], return_index=True)[1]]
        m, m64 = first(3, g), first(4, g64); k = s == q; A = pd.Series(m[:, 2], index=m[:, 0] * 10000 + D[m[:, 1]]); B = pd.Series(b[k], index=y[k] * 10000 + d[k]); both = A.index.intersection(B.index); same = (A[both] == B[both]).sum()
        def pc(x, day, bar): n = pd.Series(1, index=np.asarray(day) * 100 + np.asarray(bar)).groupby(level=0).sum(); return n
        pm, pt = pc(m, D[m[:, 1]], m[:, 2]), pc(0, d[k], b[k]); u = sorted(set(pm[pm >= 50].index) | set(pt[pt >= 50].index)); a, t = pm.reindex(u).fillna(0), pt.reindex(u).fillna(0); m6 = pc(0, D[m64[:, 1]], m64[:, 2]).reindex(u).fillna(0)
        out.append(dict(rule=q, id=R[q]["id"], days=len(np.unique(d[k])), mine=len(m), theirs=int(k.sum()), same_bar=int(same), other_bar=len(both) - int(same), only_mine=len(A) - len(both), only_theirs=len(B) - len(both), piles_mine=int((a >= 50).sum()), piles_theirs=int((t >= 50).sum()), piles_only_one=int(((a >= 50) != (t >= 50)).sum()), pile_days=len({x // 100 for x in u}), largest_count_gap=int(abs(a - t).max()), mine64=len(m64), piles64_only_one=int(((m6 >= 50) != (t >= 50)).sum())))
        for key in [*A.index.difference(B.index)][:400]: det.append((q, "only mine", SY[key // 10000], ds(key % 10000), A[key]))
        for key in [*B.index.difference(A.index)][:400]: det.append((q, "only theirs", SY[key // 10000], ds(key % 10000), B[key]))
        for key in both[(A[both] != B[both]).to_numpy()]: det.append((q, "other bar", SY[key // 10000], ds(key % 10000), A[key]))
    O = pd.DataFrame(out); O.to_csv(RES / "sk1_fires.csv", index=False); X = pd.DataFrame(det, columns="rule kind symbol date bar".split()); X.to_csv(RES / "sk1_fires_mismatches.csv", index=False); print(O.to_string()); print(O.sum(numeric_only=True).to_dict()); print(X.head(30).to_string())
# ---- index paths
def onemin():
    d = pd.concat([pd.read_parquet(DATA / f"1Min_{r}/SPY.parquet") for r in ("old", "new")]); d["date"] = d.ts.dt.strftime("%Y-%m-%d"); d["m"] = d.ts.dt.hour * 60 + d.ts.dt.minute; late = d.volume.where(d.m >= 785, 0).groupby(d.date).sum() / d.groupby("date").volume.sum(); seen = d[d.m >= 780].groupby("date").size(); half = {"2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"} - DROP2020; print("exchange half days", len(half), "| share of volume after 13:05: half days", late[sorted(half)].round(2).tolist(), "lowest full days", late.drop(sorted(half)).nsmallest(3).round(3).to_dict(), "| gaps after 13:00 on full days", {k: 180 - v for k, v in seen.items() if v < 180 and k not in half}); P = {}
    for x, g in d[~d.date.isin(half)].groupby("date"): a = np.full((390, 4), np.nan); a[g.m - 570] = g[["open", "high", "low", "close"]].to_numpy(float); P[x] = a
    print("SPY minutes missing", {k: int(np.isnan(v[:, 0]).sum()) for k, v in P.items() if np.isnan(v[:, 0]).any()}); return P, half
def move(P, x, m, h, side=1): a = P[x]; i = m + 2 - 570; j = min(m + 2 + h, 955) - 570; return side * 1e4 * (a[j, 0] / a[i, 0] - 1)
def last30(P, x, m): a = P[x]; return 1e4 * (a[m - 571, 3] / (a[0, 0] if m - 30 <= 570 else a[m - 601, 3]) - 1)
def stat(x): x = np.asarray(x); n = len(x); se = x.std(ddof=1) / n ** .5; return dict(mean=x.mean(), t=x.mean() / se, p=2 * st.t.sf(abs(x.mean() / se), n - 1), n=n, lo=x.mean() - st.t.ppf(.975, n - 1) * se, hi=x.mean() + st.t.ppf(.975, n - 1) * se)
def allpiles(half):
    """every rule x bar with >= 20 first signals from fires_*.npz, my context for the gate; and all bars"""
    E, B = [], []
    for rg in ("old", "new"):
        C = ctx(rg); D = C["D"]; z = np.load(DATA / f"fires_{rg}.npz"); g = pd.DataFrame({k: z[k].astype(int) for k in ("s", "day", "bar", "sym")}); e = g.groupby(["s", "day", "bar"]).sym.agg(list).reset_index(); e["n"] = e.sym.map(len); e = e[e.n >= 20]; G = {q: gate(R[q], C) for q in e.s.unique()}; i = np.searchsorted(D, e.day); kind = []
        for q, a, b in zip(e.s, i, e.bar): assert G[q][a, b]; kind.append("window" if 590 + 5 * b == R[q]["w"][0] else "fresh" if G[q][a, b - 1] else "gate")
        e["kind"] = kind; e["rg"] = rg; e["side"] = [R[q]["side"] for q in e.s]; E.append(e); a, b = np.nonzero(C["n"] > 0); B.append(pd.DataFrame(dict(day=D[a], bar=b, spy_fo=C["spy_fo"][a, b], breadth=C["breadth"][a, b])))
    E, B = pd.concat(E), pd.concat(B)
    for x in (E, B): x["date"] = x.day.map({d: ds(d) for d in x.day.unique()}); x["m"] = 590 + 5 * x.bar; x["per"] = x.date.map(per)
    ok = lambda x: x[~x.date.isin(half | BAD)].reset_index(drop=True); return ok(E), ok(B)
def events(E):
    e = E[(E.n >= 50) & (E.kind == "fresh") & (E.m <= 890)]; out = []
    for x, g in e.groupby("date"):
        g = g[g.bar == g.bar.min()]; a = g.groupby("side").n.max()
        if len(a) == 2 and a[1] == a[-1]: print("tie dropped", x); continue
        s = a.idxmax(); w = g[g.side == s]; out.append(dict(date=x, day=w.day.iloc[0], rg=w.rg.iloc[0], per=w.per.iloc[0], bar=w.bar.iloc[0], m=w.m.iloc[0], side=s, n=a.max(), syms=sorted(set(sum(w.sym, [])))))
    return pd.DataFrame(out)
def p2(V, Q, sd, P, h=60, cap=1., verbose=True):
    F = []; con = []
    for i, e in enumerate(V.itertuples()):
        q = Q[(Q.per == e.per) & (abs(Q.bar - e.bar) <= 2) & (Q.date != e.date)]; r = np.sqrt(sum(((q[k] - getattr(e, k)) / sd.loc[e.per, k]) ** 2 for k in ("l30", "spy_fo", "breadth"))); c = q.assign(r=r).sort_values("r", kind="stable").drop_duplicates("date").head(5); dist = c.r.mean()
        if dist > cap: F.append((np.nan, np.nan, dist)); continue
        y = [move(P, x, m, h, e.side) for x, m in zip(c.date, c.m)]; con += [(x, v) for x, v in zip(c.date, y)]; F.append((move(P, e.date, e.m, h, e.side), np.mean(y), dist))
    F = pd.DataFrame(F, columns=["ev", "co", "dist"]); k = F.ev.notna().to_numpy(); a = F.ev[k]; c = pd.DataFrame(con, columns=["date", "v"]); n = k.sum(); s = pd.Series(np.r_[(a - a.mean()) / n, -(c.v - c.v.mean()) / 5 / n]).groupby(np.r_[V.date[k], c.date]).sum(); D = len(s); se = ((s ** 2).sum() * D / (D - 1)) ** .5; m = a.mean() - c.v.mean(); return dict(mean=m, t=m / se, p=2 * st.t.sf(abs(m / se), D - 1), n=int(n), left_out=int((~k).sum()), lo=m - st.t.ppf(.975, D - 1) * se, hi=m + st.t.ppf(.975, D - 1) * se), F
def atr(P):
    k = sorted(P); out = {}
    for reg in ([x for x in k if x < "2025"], [x for x in k if x > "2025"]):
        t = [];
        for i, x in enumerate(reg):
            h, l = np.nanmax(P[x][:, 1]), np.nanmin(P[x][:, 2]); 
            if len(t) >= 14 + (i > len(t)): out[x] = np.mean(t[-14:])
            q = P[reg[i - 1]][:, 3] if i else np.array([np.nan]); pc = q[np.isfinite(q)][-1] if i else np.nan; t.append(np.fmax(h - l, np.fmax(abs(h - pc), abs(l - pc))))
    return out
def trade(P, A, x, m, side, delay=2):
    a = P[x]; j = m + delay - 570; j += int(np.argmax(np.isfinite(a[j:, 0]))); e = a[j, 0]; r = .25 * A[x]; stop = e - side * r; why = "time"; px = a[385, 0]
    for k in range(j, 385):
        if (a[k, 2] <= stop) if side > 0 else (a[k, 1] >= stop): px = a[k, 0] if k > j and side * (a[k, 0] - stop) < 0 else stop; why = "stop"; break
    c = e / 1e4 + (max(.02, 4 * px / 1e4) if why == "stop" else max(.01, px / 1e4)) + 20.6e-6 * (px if side > 0 else e) + .000195 + .0001; return dict(date=x, side=side, entry=e, exit=px, reason=why, dist=r, gross=side * (px - e) / r, R=(side * (px - e) - c) / r)
def tests():
    P, half = onemin(); E, B = allpiles(half); rep = []; L = pd.read_parquet(DATA / "piles20.parquet"); k = ["s", "day", "bar"]; J = E.merge(L[k + ["n", "kind"]], on=k, how="outer", suffixes=("", "_l"), indicator=True); print("piles of 20+: mine", len(E), "theirs", len(L), "unmatched", int((J._merge != "both").sum()), "count or kind differs", int(((J.n != J.n_l) | (J.kind != J.kind_l)).sum()), J[J._merge != "both"].date.value_counts().to_dict())
    V = events(E); V = V[V.per != "OCT24"].reset_index(drop=True); V["l30"] = [last30(P, x, m) for x, m in zip(V.date, V.m)]; V = V.merge(B[["date", "bar", "spy_fo", "breadth"]], on=["date", "bar"]); V["r60"] = [move(P, x, m, 60, s) for x, m, s in zip(V.date, V.m, V.side)]; print(V.groupby(["per", "side"]).size().to_dict())
    print("event n sum", V.n.sum()); T = pd.concat([pd.read_csv(RES / f"t1_events_{f}.csv") for f in ("fit_check", "recent")]); T = T[T["sample"].isin(["FIT + CHECK", "RECENT"])]; j = V.merge(T, on="date", suffixes=("", "_l")); print("t1 per-event rows (matched events only)", len(T), "found", len(j), "bar/side/size differ", int(((j.bar != j.bar_l) | (j.side != j.side_l) | (j.n != j.n_l)).sum()), "largest signed gap bp", abs(j.r60 - j.signed).max(), "l30 gap", abs(j.l30 - j.l30_l).max())
    B = B[(B.m <= 900) & (B.per != "OCT24")].reset_index(drop=True); B["l30"] = [last30(P, x, m) for x, m in zip(B.date, B.m)]; e = E[E.n >= 50]; ff = e[e.kind == "fresh"].groupby("date").bar.min(); busy = {}
    for x, g in e.groupby("date"): busy[x] = np.unique(g.bar)
    ok = [not (b >= ff.get(x, 99) or (x in busy and ((busy[x] <= b) & (busy[x] >= b - 12)).any())) for x, b in zip(B.date, B.bar)]; lim = B.m <= 890; Q = B[np.array(ok) & lim]; M = ["l30", "spy_fo", "breadth"]; sd = B[lim].groupby("per")[M].std(); sd15 = B.groupby("per")[M].std(); print("pool", Q[Q.per != "RECENT"].shape[0], "days", Q[Q.per != "RECENT"].date.nunique()); FF = {}
    for nm, pp in (("FIT + CHECK", ("FIT", "CHECK")), ("FIT", ("FIT",)), ("CHECK", ("CHECK",)), ("RECENT", ("RECENT",))):
        v = V[V.per.isin(pp)].reset_index(drop=True); rep.append(dict(test="P1", sample=nm) | stat(v.r60)); a, FF[nm] = p2(v, Q, sd, P); rep.append(dict(test="P2", sample=nm) | a)
        if nm == "FIT + CHECK": rep.append(dict(test="P2, spread over bars to 15:00", sample=nm) | p2(v, Q, sd15, P)[0])
    v = V[V.per.isin(("FIT", "CHECK"))].reset_index(drop=True); y = v.date.str[:4]; rep.append(dict(test="P1 w/o best day", sample="FIT + CHECK") | stat(v.r60.drop(v.r60.idxmax()))); f = FF["FIT + CHECK"]
    for nm, w in [("year " + a, y == a) for a in sorted(y.unique())] + [("without 2022", y != "2022"), ("SPY ran the setups' way", v.l30 * v.side > 0)]: u = v[w].reset_index(drop=True); rep += [dict(test="P1", sample=nm) | stat(u.r60), dict(test="P2", sample=nm) | p2(u, Q, sd, P)[0]]
    ex = (f.ev - f.co).dropna(); sg = v.side[ex.index]; rep += [dict(test="P2 w/o best day", sample="FIT + CHECK", mean=ex.drop(ex.idxmax()).mean(), n=len(ex) - 1), dict(test="P3 long minus short", sample="FIT + CHECK", mean=ex[sg > 0].mean() - ex[sg < 0].mean(), n=len(ex))]
    t = np.full(len(V), np.nan); t0 = t.copy(); CL = {r: np.load(TMP / f"close_{r}.npy", mmap_mode="r") for r in ("old", "new")}; C = {r: ctx(r) for r in CL}
    for i, v in enumerate(V.itertuples()):
        r = np.searchsorted(C[v.rg]["D"], v.day); a = np.asarray(CL[v.rg][r]); big = C[v.rg]["adv"][r] >= 20e6
        for tt, g in ((t, 1), (t0, 0)): b = v.bar + 3 + g; f = (a[b + 12] / a[b] - 1) * 100; tt[i] = v.side * (np.nanmean(f[v.syms]) - np.nanmean(f[big]))
    for nm, pp in (("FIT+CHECK", ("FIT", "CHECK")), ("FIT", ("FIT",)), ("CHECK", ("CHECK",)), ("RECENT", ("RECENT",))): m = V.per.isin(pp); rep += [dict(test="P5 next close", sample=nm) | stat(t[m]), dict(test="P5 signal close", sample=nm) | stat(t0[m])]
    A = atr(P); W = V[V.l30 * V.side > 0]; X = pd.concat([pd.DataFrame([trade(P, A, v.date, v.m, v.side) for v in q.itertuples()]).assign(setup=s, per=q.per.to_numpy()) for s, q in (("with|ran_with|15:55", W), ("with|any|15:55", V))]); Y = pd.read_csv(RES / "t2_trades.csv"); Z = X.merge(Y, on=["date", "setup"], how="outer", suffixes=("", "_l"), indicator=True); print("trades mine", len(X), "theirs", len(Y), "unmatched", int((Z._merge != "both").sum()), "reason or side differs", int(((Z.reason != Z.reason_l) | (Z.side != Z.side_l)).sum()), "largest R gap", abs(Z.R - Z.R_l).max(), "ATR gap", abs(Z.dist - Z.dist_l).max()); X.to_csv(RES / "sk1_trades.csv", index=False, float_format="%.6f")
    k = abs(Z.R - Z.R_l) > 1e-4; print("trades with an R gap", int(k.sum())); print(Z[k][["date", "setup", "dist", "dist_l", "reason", "reason_l", "R", "R_l"]].to_string()) if k.any() else 0
    for (s, p), g in X.reset_index(drop=True).groupby(["setup", "per"]): rep.append(dict(test="net R " + s, sample=p) | stat(g.R) | dict(gross=g.gross.mean(), wo_best=g.R.drop(g.R.idxmax()).mean()))
    for s, q in (("with|ran_with|15:55", W), ("with|any|15:55", V)): q = q[q.per == "CHECK"]; rep.append(dict(test="one minute later " + s, sample="CHECK") | stat([trade(P, A, v.date, v.m, v.side, 3)["R"] for v in q.itertuples()]))
    rng = np.random.default_rng(1); memo = {}
    def look(x, m, s):
        if (x, m, s) not in memo: memo[x, m, s] = trade(P, A, x, m, s)["R"]
        return memo[x, m, s]
    for s, q in (("with|ran_with|15:55", W), ("with|any|15:55", V)):
        q = q[q.per == "CHECK"]; S = np.zeros(1000)
        for v in q.itertuples(): c = Q[(Q.date.str[:4] == v.date[:4]) & (abs(Q.bar - v.bar) <= 2) & (np.sign(Q.l30) == np.sign(v.l30)) & (Q.date != v.date)]; r = np.array([look(x, m, v.side) for x, m in zip(c.date, c.m)]); S += rng.choice(r, 1000)
        S /= len(q); act = X[(X.setup == s) & (X.per == "CHECK")].R.mean(); rep.append(dict(test="placebo " + s, sample="CHECK", mean=S.mean(), hi=np.quantile(S, .95), p=(S < act).mean(), n=len(q)))
    O = pd.DataFrame(rep); O.to_csv(RES / "sk1_tests.csv", index=False, float_format="%.6g"); V.drop(columns="syms").to_csv(RES / "sk1_events.csv", index=False, float_format="%.5f"); print(O.round(4).to_string())
