"""Independent check of T4/T5 from raw engine logs + capsule journals. Own loader, own optimal matcher (no track imports).
FASTSIG-KA / FASTSIG-LEAK vs Live (run 1). LR8 costs from mcf.costs. usage: check.py <scratch>  Educational only - not financial advice."""
import gzip, json, os, re, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from scipy.optimize import linear_sum_assignment
S = Path(sys.argv[1]); H = Path(__file__).resolve().parent; R = S / "eng/roots/cap"
sys.path.insert(0, str(S / "eng/wt")); os.chdir(S / "eng/wt")
import mcf.costs as C
MODEL = C.live_model(C._report_cfg())
DAYS = ["2026-12-02", "2026-12-15", "2026-12-21", "2026-12-22", "2026-12-23"]
WIN = {"TEST": DAYS, "FRESH": DAYS[2:], "wo1202": DAYS[1:], **{f"LOO-{d}": [x for x in DAYS if x != d] for d in DAYS}}
ARMS = ["K0", "K1", "K2", "LEAK", "LEAKSIP", "K3a", "K3b"]
U = lambda x: pd.to_datetime(pd.Series(x).astype(str), utc=True, format="ISO8601")
fam = lambda s: re.sub(r"(-(FD|WB\d+|RQ[A-Za-z0-9]*(-\d+)?))+$", "", str(s))
out = {"note": "Educational only - not financial advice"}
# population from the capsule's own setup files
tasks = [(n, f.stem, d) for d in DAYS for f in sorted((R / d / "setups").glob("*.json")) if f.stem != "graveyard"
         for n, v in json.loads(f.read_text())["strategies"].items() if isinstance(v, dict) and v.get("enabled")]
theirs = {tuple(x) for x in json.load(open(H.parent / "t4_replay/data/tasks_test.json"))}
out["tasks"] = {"mine": len(tasks), "theirs": len(theirs), "same": set(tasks) == theirs}
# live
T, G = [], []
for d in DAYS:
    for f in sorted((R / d / "journal").glob("*.db")):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        T.append(pd.read_sql("select * from trades where run_id=1", c).assign(account=f.stem, D=d)); G.append(pd.read_sql("select * from signals where run_id=1", c).assign(account=f.stem, D=d)); c.close()
T = pd.concat([x for x in T if len(x)], ignore_index=True); G = pd.concat([x for x in G if len(x)], ignore_index=True)
out["live_date_ok"] = bool((T.date.astype(str).str[:10] == T.D).all())
# against the shared tables built straight from the live journals
q = pd.read_parquet(S / "tables/trades.parquet"); q = q[(q.run_id == 1) & q.date.astype(str).str[:10].isin(DAYS)]
k = lambda x: set(zip(x.account, x.strategy, x.symbol, x.entry_time.astype(str), x.exit_price.astype(str) if "exit_price" in x else x["exit"].astype(str)))
out["journal_vs_tables"] = {"capsule": len(T), "tables": len(q), "sym_diff": len(k(T) ^ k(q))}
Lall = C.with_cost_r(T).rename(columns={"r_multiple": "r", "strategy": "setup"}); Lall["e"] = U(Lall.entry_time).values; Lall["e"] = pd.to_datetime(Lall.e, utc=True)
out["live_no_exit_nongy"] = int((Lall.exit_time.isna() & (Lall.account != "graveyard")).sum())
out["live_dup_lots_nongy"] = int(Lall[Lall.account != "graveyard"].duplicated(["setup", "symbol", "e"]).sum())
Lall = Lall[Lall.exit_time.notna()].drop_duplicates(["account", "setup", "symbol", "e"])
G["t"] = U(G.ts).values; G["t"] = pd.to_datetime(G.t, utc=True); G["reason"] = G.reason.fillna("")
etb = {}
for d, s, n in G[G.reason.str.contains("not shortable/ETB", regex=False) & (G.account != "graveyard")][["D", "symbol", "strategy"]].itertuples(index=False): etb.setdefault((d, s), set()).add(fam(n))
BR = {}
for d in DAYS:
    b = pd.read_csv(R / d / "borrow/snapshot.csv", keep_default_na=False)
    ok = lambda v: str(v) in ("1", "1.0", "True"); BR.update({(d, s): ok(a) and ok(e) for s, a, e in zip(b.symbol, b.shortable, b.easy_to_borrow)})


def rd(f):
    try: return pd.read_csv(f, keep_default_na=False, na_values=[""], dtype={"symbol": str})
    except pd.errors.EmptyDataError: return pd.DataFrame()


def engine(arm):
    L, W, SG, ran, st = [], [], [], [], dict(own_dropped=0, other_family_quote=0, decisions_model_fallback=0, decisions_sip=0, book_own_family_lots=0)
    B = S / f"eng/runs/test_{arm}"
    for n, a, d in tasks:
        p = B / a / d
        if not (p / f"{n}.stats.json").exists(): continue
        ran.append((n, a, d)); z = json.loads((p / f"{n}.stats.json").read_text())["ka_quotes"]
        for k_ in st: st[k_] += z.get(k_, 0)
        t = rd(p / f"{n}.trades.csv.gz"); w = rd(p / f"{n}.whatif.csv.gz"); s = rd(p / f"{n}.signals.csv.gz")
        if len(s): SG.append(s.assign(account=a, D=d, setup=n))
        if len(w): W.append(w[w.meta.fillna("").str.contains("not shortable|ETB") & (w.side == -1)].assign(account=a, D=d))
        if not len(t): continue
        for o, g in t[t.broker_order_id.notna()].groupby("broker_order_id"):
            f = g.iloc[0]; qn = g.shares.abs().sum(); risk = abs(f.entry - f.stop) * qn; parts = [x for _, r in g.iterrows() for x in C.parts_from_row(r)]
            c = C.lot_costs(int(f.side), f.entry, qn, parts, None if pd.isna(f.target) else float(f.target), d, MODEL)["total"]
            L.append((n, a, d, f.symbol, int(f.side), f.signal_time, U(g.exit_time).max(), str(f.exit_reason), (g.pnl.sum() - c) / risk, c / risk, "lot", f.entry, f.stop))
    cols = ["setup", "account", "D", "symbol", "side", "sig", "xt", "why", "r", "c", "kind", "entry", "stop"]; P = pd.DataFrame(L, columns=cols)
    med = P.groupby(["setup", "why"]).c.median().to_dict(); a_ = P.c.median(); w = pd.concat(W)
    w = pd.DataFrame({"setup": w.strategy, "account": w.account, "D": w.D, "symbol": w.symbol, "side": w.side, "sig": w.signal_time, "why": w.exit_reason, "r": [r - med.get((s, e), a_) for r, s, e in zip(w.r_multiple, w.strategy, w.exit_reason)], "kind": "whatif"})
    n_w = len(w); P = pd.concat([P, w], ignore_index=True); b = [BR.get((d, s)) for d, s in zip(P.D, P.symbol)]; o = [bool(etb.get((d, s), set()) - {fam(n)}) for d, s, n in zip(P.D, P.symbol, P.setup)]
    P["b"] = b; P["o"] = o; drop = (P.side == -1) & (np.array([x is False for x in b]) | P.o); P = P[~drop]; P = P[(P.kind == "lot") | np.array([x is True for x in P.b], dtype=bool)].copy()
    P["e"] = pd.to_datetime(U(P.sig).values, utc=True) + pd.Timedelta(seconds=54.92171); P["r"] = P.r - .036
    return P.reset_index(drop=True), pd.concat(SG, ignore_index=True), ran, st


def match(L, P, tol=120, extra_key=()):
    key = ["setup", "symbol", "D", *extra_key]; g = {k_: v.index.to_numpy() for k_, v in P.groupby(key)}; M = []
    for k_, v in L.groupby(key):
        if k_ not in g: continue
        i, j = v.index.to_numpy(), g[k_]; dt = np.abs((L.e[i].values[:, None] - P.e[j].values[None]) / np.timedelta64(1, "s")); cost = np.where(dt <= tol, dt - 1e6, 0.)
        a, b = linear_sum_assignment(cost); M += [(i[x], j[y]) for x, y in zip(a, b) if dt[x, y] <= tol]
    return M


def tci(v): v = np.array(v); n = len(v); h = stats.t.ppf(.975, n - 1) * v.std(ddof=1) / n ** .5; return [round(float(z), 3) for z in (v.mean(), v.mean() - h, v.mean() + h)]


RES, LOT, SIG = {}, {}, {}
for arm in ARMS:
    P, sg, ran, st = engine(arm); rs = set(ran); inn = [x in rs for x in zip(Lall.setup, Lall.account, Lall.D)]; L = Lall[inn].reset_index(drop=True)
    M = match(L, P); L["m"] = False; P["m"] = False; L.loc[[i for i, _ in M], "m"] = True; P.loc[[j for _, j in M], "m"] = True; LOT[arm] = (L, P); SIG[arm] = sg
    o = {"ran": len(ran), "stats": st, "win": {}}; pairs = pd.DataFrame([(L.D[i], L.r[i], P.r[j], L.setup[i], L.account[i] == P.account[j], L.side[i] == P.side[j]) for i, j in M], columns=["D", "l", "p", "setup", "acc", "side"])
    for w, ds in {**WIN, **{d: [d] for d in DAYS}}.items():
        a, b = L[L.D.isin(ds)], P[P.D.isin(ds)]; pr = pairs[pairs.D.isin(ds)]; z = o["win"][w] = dict(live=len(a), eng=len(b), matched=int(a.m.sum()), match=round(100 * a.m.mean(), 3), extra=round(100 * (~b.m).sum() / len(a), 3))
        z["net"] = round(z["match"] - z["extra"], 3); z["pair_bias"] = round(float((pr.p - pr.l).mean()), 4); z["avg_live"], z["avg_eng"] = round(float(a.r.mean()), 4), round(float(b.r.mean()), 4)
        x = a.groupby("setup").r.agg(["mean", "size"]).join(b.groupby("setup").r.agg(["mean", "size"]), lsuffix="l", rsuffix="p", how="inner"); x = x[(x.sizel >= 10) & (x.sizep >= 10)]
        z["setups"], z["pearson"], z["sign"] = len(x), round(float(x.meanl.corr(x.meanp)), 3) if len(x) > 2 else None, round(100 * float((np.sign(x.meanl) == np.sign(x.meanp)).mean()), 1) if len(x) else None
    o["pair_side_mismatch"], o["pair_acct_mismatch"] = int((~pairs.side).sum()), int((~pairs.acc).sum())
    sess = pairs.assign(d=pairs.p - pairs.l).groupby("D").d.agg(["sum", "size"]); rng = np.random.default_rng(1); ix = rng.integers(0, 5, (20000, 5)); bs = sess["sum"].values[ix].sum(1) / sess["size"].values[ix].sum(1); o["pair_bias_session_boot95"] = [round(float(q_), 4) for q_ in np.percentile(bs, [2.5, 97.5])]
    o["tol"] = {t: [round(100 * len(m_) / len(L), 2), round(100 * (len(P) - len(m_)) / len(L), 2)] for t in (60, 180, 300, 900) for m_ in [match(L, P, t)]}
    x = Lall[(Lall.account != "graveyard")]; m_ = match(x.reset_index(drop=True), P); o["all_nongy_live"] = [len(x), round(100 * len(m_) / len(x), 2), round(100 * (len(P) - len(m_)) / len(x), 2)]
    y = "CWT14-failbrk-orl-p10-long-WB5"; a, b = L[L.setup != y], P[P.setup != y]; o["wo_WB5"] = [len(a), round(100 * a.m.mean(), 2), round(100 * (~b.m).sum() / len(a), 2)]; o["WB5_extra"] = int(((P.setup == y) & ~P.m).sum())
    RES[arm] = o
    # signal identity per setup x symbol x 5 min bucket
    ls = G[[x in rs for x in zip(G.strategy, G.account, G.D)]]; kk = lambda s, n, t: set(zip(s[n], s.D, s.symbol, pd.to_datetime(U(t).values, utc=True).floor("5min"))); a, b = kk(ls, "strategy", ls.ts), kk(sg, "setup", sg.ts)
    o["signals"] = dict(live=len(a), match=round(100 * len(a & b) / len(a), 2), extra=round(100 * len(b - a) / len(a), 2))
out["arms"] = RES
def cmp(a, b):
    d = [RES[a]["win"][x]["net"] - RES[b]["win"][x]["net"] for x in DAYS]; g = lambda w: round(RES[a]["win"][w]["net"] - RES[b]["win"][w]["net"], 2)
    return dict(TEST=g("TEST"), FRESH=g("FRESH"), wo1202=g("wo1202"), daily=[round(x, 2) for x in d], better=sum(x > 0 for x in d), t=tci(d), loo=[g(f"LOO-{d_}") for d_ in DAYS])
out["compare"] = {f"{a}-{b}": cmp(a, b) for a, b in (("K2", "K0"), ("K1", "K0"), ("K2", "K1"), ("K3a", "K0"), ("K3b", "K0"), ("K3a", "K2"), ("K3b", "K3a"), ("LEAKSIP", "K2"))}
# discordance K2 vs K1 on live lots
a, b = LOT["K2"][0].m, LOT["K1"][0].m; out["K2_vs_K1_live_lots"] = {"only_K2": int((a & ~b).sum()), "only_K1": int((~a & b).sum())}
# cause split: what the other side did at the same poll, own code
def cause(r):
    r = str(r).lower()
    for k_, v in (("setup daily loss", "daily stop"), ("scaled loss", "daily stop"), ("burst", "burst brake"), ("spread", "spread"), ("shortable", "borrow"), ("etb", "borrow"), ("cost filter", "cost"), ("halted", "halt"), ("mismatch", "position mismatch")):
        if k_ in r: return v
    return "other: " + re.sub(r"[\d.]+", "#", r) if r and r != "nan" else "submitted"
GG = {k_: v for k_, v in G.groupby(["strategy", "D", "symbol"])}; rows = []
for arm in ("K2", "LEAK", "LEAKSIP"):
    L, P = LOT[arm]; sg = SIG[arm].copy(); sg["t"] = pd.to_datetime(U(sg.ts).values, utc=True); EE = {k_: v for k_, v in sg.groupby(["setup", "D", "symbol"])}
    for st_, X, own, oth, tm in (("missing", L[~L.m], GG, EE, "signal_time"), ("extra", P[~P.m], EE, GG, "sig")):
        for i, x in X.iterrows():
            t = U([x[tm]])[0] + pd.Timedelta(seconds=1); q = own.get((x.setup, x.D, x.symbol)); q = q[(q.t <= t) & (t - q.t < pd.Timedelta("300s"))]; t0 = q.t.max() if len(q) else t
            g = oth.get((x.setup, x.D, x.symbol)); c = "no row at poll"
            if g is not None:
                g = g[(g.t - t0).abs() <= pd.Timedelta("5s")]
                if len(g): c = "submitted" if (g.status == "submitted").any() else cause(g.reason.iloc[0])
            rows.append((arm, st_, x.setup, x.D, x.account, x.symbol, c, t0))
X = pd.DataFrame(rows, columns=["arm", "status", "setup", "D", "account", "symbol", "cause", "poll"]); X.to_csv(H / "mismatch_causes.csv", index=False)
out["causes"] = {a: {f"{c}": [int((g.status == "missing").sum()), int((g.status == "extra").sum())] for c, g in x.groupby("cause")} for a, x in X.groupby("arm")}
# 12-21 daily stop
y = "CWT14-failbrk-orl-p10-long-WB5"; D = "2026-12-21"; bars = pd.read_parquet(R / D / "bars/1min.parquet"); bars["ts"] = pd.to_datetime(bars.ts, utc=True); bars = {k_: g for k_, g in bars.groupby("symbol", observed=True)}
w = pd.Timestamp("2026-12-21 10:20:15", tz="America/New_York").tz_convert("UTC")
def standing(X, ex):
    tot = 0; n = 0
    for x in X[X.entry_t < w].itertuples():
        n += 1
        if getattr(x, ex) <= w: tot += x.r_raw_; continue
        b = bars[x.symbol]; c = float(b[b.ts + pd.Timedelta("1min") <= w].close.iloc[-1]); tot += (x.side * (c - x.entry) - max(.01, 1e-4 * c)) / abs(x.entry - x.stop)
    return n, round(tot, 2)
a = Lall[(Lall.setup == y) & (Lall.D == D)].copy(); a["entry_t"] = a.e; a["x"] = pd.to_datetime(U(a.exit_time).values, utc=True); a["r_raw_"] = a.r
b = LOT["LEAKSIP"][1]; b = b[(b.setup == y) & (b.D == D) & (b.kind == "lot")].copy(); b["entry_t"] = pd.to_datetime(U(b.sig).values, utc=True); b["x"] = pd.to_datetime(b.xt, utc=True); b["r_raw_"] = b.r + .036
out["stop_1221_102015"] = {"live": standing(a, "x"), "LEAKSIP": standing(b, "x")}
z = G[(G.strategy == y) & (G.D == D) & G.reason.str.contains("daily loss")]; out["WB5_1221_stop_skips"] = [len(z), str(z.t.min().tz_convert("America/New_York")), z.reason.str.replace(r"[\d.]+", "#", regex=True).value_counts().to_dict()]
json.dump(out, open(H / "results.json", "w"), indent=1, default=str); print(json.dumps(out, indent=0, default=str))
