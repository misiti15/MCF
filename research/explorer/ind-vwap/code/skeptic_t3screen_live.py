"""Skeptic for I1 / T3, Live part: everything re-derived from the journals and the 1-min bars with own code (no import from t3_live.py or mcf.costs).
usage: skeptic_t3screen_live.py SCRATCH RESULTS     Source: Live (run kind paper), LR8 costs. Educational only - not financial advice."""
import glob, re, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
S, RES = Path(sys.argv[1]), Path(sys.argv[2])
CK = S / "skeptic_t3screen"; CK.mkdir(exist_ok=True)

def lr8(r):
    """own LR8: $ cost of one lot (stop 2c/4bp, market 1c/1bp, entry 1bp, target at limit, SEC/TAF/CAT 2026 rates)"""
    q, e, sd = abs(r.shares), r.entry, r.side; m = re.search(r"exit_parts=([^;]+)", str(r.meta or ""))
    if m: P = [(p.split(":")[0], *map(float, p.split(":")[1].split("@"))) for p in m[1].split(",")]
    else: w = str(r.exit_reason).split("+")[-1]; P = [("stop" if w == "breakeven" else w, q, r.exit)]
    c = e * q / 1e4
    for w, n, px in P:
        if w == "stop": c += n * max(.02, 4e-4 * px)
        elif w in ("flatten", "timestop", "scaleout", "unprotected", "spy_exit"): c += n * max(.01, 1e-4 * px)
        elif w == "target" and r.target == r.target and r.target is not None: c += n * max(0, sd * (px - r.target))
    sells = [(q, e)] if sd == -1 else [(n, px) for _, n, px in P]
    return c + sum(20.6 * n * p / 1e6 + min(n * .000195, 9.79) for n, p in sells) + 5e-5 * (q + sum(n for _, n, _ in P))

def load():
    o = []
    for f in sorted(glob.glob(str(S / "j/*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); k = pd.read_sql("select id from runs where kind='paper'", c).id.tolist()
        t = pd.read_sql(f"select * from trades where run_id in ({','.join(map(str, k))}) and exit_time is not null", c); t["acct"] = Path(f).stem.replace("mcf-data", "").strip("-") or "primary"; o.append(t)
    t = pd.concat(o, ignore_index=True); t["date"] = t.date.str[:10]; risk = (t.entry - t.stop).abs() * t.shares.abs(); c = np.array([lr8(r) for r in t.itertuples()])
    t["r_own"] = (t.pnl - c) / risk; t["r_book"] = t.pnl_adj / risk; t["r"] = np.where((t.date >= "2026-11-12") & t.r_book.notna(), t.r_book, t.r_own); t["risk_bp"] = (t.entry - t.stop).abs() / t.entry * 1e4
    return t

def reading(t):
    d = {k: pd.read_parquet(S / f"t3live/daily_{k}.parquet") for k in ("raw", "split")}; D = {}
    for s, g in d["split"].sort_values("date").groupby("symbol"):
        pc = g.c.shift(); tr = pd.concat([g.h, pc], axis=1).max(axis=1) - pd.concat([g.l, pc], axis=1).min(axis=1); D[s] = pd.Series(tr.rolling(14).mean().shift().to_numpy(), index=g.date.to_numpy())
    m = d["raw"].merge(d["split"], on=["symbol", "date"]); bad = set(map(tuple, m[(m.c_x / m.c_y - 1).abs() > .002][["symbol", "date"]].to_numpy()))
    X = np.full((len(t), 4), np.nan); sig = pd.to_datetime(t.signal_time, utc=True, format="mixed")
    for dt, ix in t.groupby("date").groups.items():
        b = pd.read_parquet(S / f"live1/{dt}.parquet"); B = {s: g.sort_values("t") for s, g in b.groupby("symbol")}
        for i in ix:
            g = B.get(t.symbol[i]); 
            if g is None: continue
            for lag, col in ((0, 0), (1, 2)):                    # lag 1 = one whole minute older
                h = g[(g.t + pd.Timedelta(minutes=1 + lag) <= sig[i]) & (g.t >= pd.Timestamp(f"{dt} 09:30", tz="America/New_York"))]
                if not len(h): continue
                p = (h.h + h.l + h.c) / 3; w = h.v / h.v.sum(); vw = (p * w).sum(); sd = np.sqrt((w * (p - vw) ** 2).sum()); e = h.c.iloc[-1] - vw
                X[i, col] = np.clip(e / sd, -8, 8) if sd > 0 else np.nan
                if col == 0 and (t.symbol[i], dt) not in bad: X[i, 1] = e / D.get(t.symbol[i], pd.Series(dtype=float)).get(dt, np.nan)
    t[["v_sd", "v_datr", "v_sd_lag"]] = X[:, :3]; return t

def z_(u, x, fe=("setup",), mn=20):
    u = u[np.isfinite(u[x]) & np.isfinite(u.r)].copy(); u["x"] = u[x] * u.side; u = u[u.groupby("setup").x.transform("size") >= mn].copy(); g = u.groupby("setup").x; u = u[g.transform("std") > 0].copy(); g = u.groupby("setup").x
    pr = g.rank(pct=True); u["third"] = np.select([pr <= 1 / 3, pr <= 2 / 3], [0, 1], 2); u["z"] = ((u.x - g.transform("mean")) / g.transform("std")).clip(-5, 5); return u
def dem(u, v, fe):
    v = v.copy()
    for _ in range(60 if len(fe) > 1 else 1):
        for f in fe: v = v - v.groupby([u[c] for c in f] if isinstance(f, tuple) else u[f]).transform("mean")
    return v.to_numpy()
def ols(u, fe=("setup",), clu="date", w=None, r="r"):
    z, y = dem(u, u.z, fe), dem(u, u[r], fe); Q = z @ z; b = z @ y / Q; i = z * (y - b * z) / Q; d = pd.Series(i).groupby(u[clu].to_numpy()).sum(); G = len(d); se = np.sqrt((d ** 2).sum() * G / (G - 1)); q = stats.t.ppf(.975, G - 1)
    return dict(n=len(u), days=u.date.nunique(), setups=u.setup.nunique(), slope=b, se=se, t=b / se, lo=b - q * se, hi=b + q * se, p=2 * stats.t.sf(abs(b / se), G - 1)), pd.Series(z * y / Q).groupby(u.date.to_numpy()).sum()
def full(u, name, **k):
    o, c = ols(u); s = np.sign(o["slope"]); bd = (c * s).idxmax(); o.update(test=name, best_day=bd, best_share=c[bd] / o["slope"], wo_best=ols(u[u.date != bd])[0]["slope"]); w2 = (c * s).nlargest(2).index; o["wo_top2"] = ols(u[~u.date.isin(w2)])[0]["slope"]
    m = u.groupby("third").r.mean(); o.update(low=m[0], mid=m[1], high=m[2], hl=m[2] - m[0]); h, l = u.third == 2, u.third == 0; i = np.where(h, (u.r - m[2]) / h.sum(), 0) - np.where(l, (u.r - m[0]) / l.sum(), 0); d = pd.Series(i).groupby(u.date.to_numpy()).sum(); o["hl_se"] = np.sqrt((d ** 2).sum() * len(d) / (len(d) - 1))
    e = pd.Series(np.where(h, u.r / h.sum(), 0) - np.where(l, u.r / l.sum(), 0)).groupby(u.date.to_numpy()).sum(); o["hl_best_day"] = e.idxmax() if o["hl"] > 0 else e.idxmin(); o["hl_best_share"] = e[o["hl_best_day"]] / o["hl"]; v = u[u.date != o["hl_best_day"]]; o["hl_wo_best"] = v[v.third == 2].r.mean() - v[v.third == 0].r.mean()
    z, w = stats.rankdata(u.z), (u.r > 0).to_numpy(); n1 = w.sum(); o["auc"] = (z[w].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(w) - n1)); return {**k, **o}

if __name__ == "__main__":
    f = CK / "live.pkl"
    if f.exists(): t = pd.read_pickle(f)
    else: t = reading(load()); t.to_pickle(f)
    R = pd.read_csv(RES / "t3_live_rules.csv").set_index("setup"); t = t.rename(columns={"strategy": "setup"}); t["group"] = t.setup.map(R.group); t["comp"] = t.setup.map(R.composite); 
    th = pd.read_pickle(S / "t3live/t3_trades.pkl"); a = t.sort_values(["date", "symbol", "setup", "signal_time"]).reset_index(drop=True)
    print("rows", len(t), len(th)); post = t[(t.date >= "2026-11-12") & t.pnl_adj.notna()]; print("own LR8 vs booked after 11-12: corr", post.r_own.corr(post.r_book), "median |gap|", (post.r_own - post.r_book).abs().median(), "mean gap", (post.r_own - post.r_book).mean(), "share gap>.02", ((post.r_own - post.r_book).abs() > .02).mean())
    k = ["setup", "symbol", "date", "sig"]; t["sig"] = pd.to_datetime(t.signal_time, utc=True, format="mixed"); J = t.assign(acct2=t.acct).merge(th.assign(sig=pd.to_datetime(th.sig)), on=k + ["side"], suffixes=("", "_o")); print("matched", len(J)); 
    for x in ("r", "v_sd", "v_datr"): g = (J[x] - J[x + "_o"]).abs(); print(x, "max gap", g.max(), "share>1e-3", (g > 1e-3).mean(), "nan mine/theirs", J[x].isna().sum(), J[x + "_o"].isna().sum())
    L = t[t.acct != "graveyard"].copy(); print("Live", len(L), L.date.nunique(), L.setup.nunique(), "avg", L.r.mean(), "missing pnl_adj", L.pnl_adj.isna().sum(), "r quantiles", L.r.quantile([0, .001, .01, .5, .99, .999, 1]).round(2).to_dict()); print("side values", L.side.value_counts().to_dict(), "stop on the right side", ((L.entry - L.stop) * L.side > 0).mean()); et = pd.to_datetime(L.entry_time, utc=True, format="mixed"); print("entry-signal s", (et - L.sig).dt.total_seconds().describe(percentiles=[.01, .5, .99]).round(1).to_dict(), "sig second-of-5min", ((L.sig.dt.minute % 5 * 60 + L.sig.dt.second)).describe(percentiles=[.5, .9, .99]).round(0).to_dict())
    print("11-25 total R", L[L.date == "2026-11-25"].r.sum(), len(L[L.date == "2026-11-25"])); print(L[L.date == "2026-11-25"].groupby(["group", "side"]).r.agg(["size", "sum", "mean"])); L["b5"] = L.sig.dt.floor("5min"); L["ds"] = L.date + L.side.astype(str); L["sdy"] = L.symbol + L.date
    key = ["symbol", "side", "date", "b5"]; g = L.groupby(key); print("trades sharing symbol, side and 5-min bar with another trade (any setup)", (g.r.transform("size") > 1).mean(), "unique bets", g.ngroups); L["dup"] = g.r.transform("size")
    M, U = [], {}
    for x in ("v_sd", "v_datr"):
        for gr in ("USES", "NOT"):
            u = z_(L[L.group == gr], x); U[x, gr] = u; M.append(full(u, "main (re-derived)", reading=x, group=gr)); 
            for nm, kw in (("setup + day x side fixed effects", dict(fe=("setup", "ds"))), ("setup x day fixed effects", dict(fe=(("setup", "date"),))), ("clustered by symbol", dict(clu="symbol"))): M.append(dict(reading=x, group=gr, test=nm, **ols(u, **kw)[0]))
            v = u.copy(); v["r"] = v.r.clip(-1.5, 3); M.append(full(v, "R clipped to -1.5..3", reading=x, group=gr))
            q = u.groupby(["setup", "date"]).ngroup(); v = u.sort_values("sig").drop_duplicates(key); v = z_(v, x); M.append(full(v, "one trade per symbol, side, 5-min bar", reading=x, group=gr))
        if x == "v_sd":
            for gr in ("USES", "NOT"): M.append(full(z_(L[L.group == gr], "v_sd_lag"), "reading one minute older", reading=x, group=gr))
    M = pd.DataFrame(M); i = M[M.test == "main (re-derived)"].index; pv = M.p[i].to_numpy(); o = np.argsort(pv); h = np.zeros(4); h[o] = np.minimum(1, np.maximum.accumulate(pv[o] * np.arange(4, 0, -1))); M.loc[i, "holm"] = h; M.round(5).to_csv(RES / "skeptic_t3screen_live.csv", index=False)
    pd.set_option("display.width", 260, "display.max_columns", 40); print(M[["reading", "group", "test", "n", "days", "setups", "slope", "lo", "hi", "t", "holm", "best_day", "best_share", "wo_best", "wo_top2", "low", "mid", "high", "hl", "hl_se", "hl_best_day", "hl_best_share", "hl_wo_best", "auc"]].round(3).to_string())
    # USES minus NOT: joint day-clustered; within side; setups as the unit; without its most helpful days
    def gap(a, b):
        A, ca = ols(a); B, cb = ols(b); ia = dem(a, a.z, ("setup",)); ra = dem(a, a.r, ("setup",)); ib = dem(b, b.z, ("setup",)); rb = dem(b, b.r, ("setup",)); i = np.r_[ia * (ra - A["slope"] * ia) / (ia @ ia), -ib * (rb - B["slope"] * ib) / (ib @ ib)]; d = pd.Series(i).groupby(np.r_[a.date, b.date]).sum(); G = len(d); se = np.sqrt((d ** 2).sum() * G / (G - 1)); return A["slope"] - B["slope"], se
    P = []; rng = np.random.default_rng(0)
    for x in ("v_sd", "v_datr"):
        a, b = U[x, "USES"], U[x, "NOT"]; d, se = gap(a, b); P.append((x, "USES minus NOT", d, se)); D = {}
        for sd, nm in ((1, "longs only"), (-1, "shorts only")): e = gap(a[a.side == sd], b[b.side == sd]); D[sd] = e; P.append((x, nm, *e))
        w = (b.side == 1).mean(); P.append((x, "side mix of NOT applied to both", w * D[1][0] + (1 - w) * D[-1][0], np.nan)); 
        j = {q: gap(a[a.date != q], b[b.date != q])[0] for q in sorted(set(b.date))}; q = max(j, key=lambda q: j[q] if d < 0 else -j[q]); P.append((x, f"without {q}", *gap(a[a.date != q], b[b.date != q])))
        c = pd.concat([a, b]); st = c.groupby("setup").group.first(); z = dem(c, c.z, ("setup",)); y = dem(c, c.r, ("setup",)); T = pd.DataFrame(dict(s=c.setup.to_numpy(), zy=z * y, zz=z * z)).groupby("s").sum().loc[st.index]; lab = (st == "USES").to_numpy(); f_ = lambda l: T.zy[l].sum() / T.zz[l].sum() - T.zy[~l].sum() / T.zz[~l].sum(); pm = [f_(rng.permutation(lab)) for _ in range(5000)]; P.append((x, f"shuffled setup labels p={(np.abs(pm) >= abs(d)).mean():.3f}", d, np.std(pm)))
        print(x, "side mix USES / NOT long share", (a.side == 1).mean(), (b.side == 1).mean())
    P = pd.DataFrame(P, columns=["reading", "what", "diff", "se"]); P["t"] = P["diff"] / P.se; P.round(5).to_csv(RES / "skeptic_t3screen_gap.csv", index=False); print(P.round(4).to_string()); pd.to_pickle(U, CK / "U.pkl")
