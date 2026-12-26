"""Recount from raw tables: population, calibration a/b/c, intervals, poll statistics, poll trace of every trigger moment."""
from vlib import *; from pop import d as POP
SG = pd.read_csv("/home/user/rs/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz"); SG = SG[(SG.date >= "2026-12-02") & (SG.account != "graveyard")]
L = POP[POP.type == "lab"].copy(); K = ["date", "account", "setup"]; R = {}
R["pop"] = dict(all=len(POP), silent=int(POP.nosig.sum()), silent_to_1222=int((POP.nosig & (POP.date <= "2026-12-22")).sum()), lab_silent=int(L.nosig.sum()), lab_active=int((~L.nosig).sum()))
# is any 'silent' setup-day in the raw signals?
raw = set(map(tuple, SG[K].drop_duplicates().to_numpy())); R["pop"]["silent_with_raw_signal"] = sum(tuple(x) in raw for x in POP[POP.nosig][K].to_numpy()); R["pop"]["active_without_raw_signal"] = sum(tuple(x) not in raw for x in POP[~POP.nosig][K].to_numpy())
T = pd.read_parquet(S / "hits.parquet"); live = SG.merge(L[K], on=K)[K + ["symbol", "ts"]]; lv = live.drop_duplicates(K + ["symbol"])[K + ["symbol"]]
def cal(h, days):
    l = lv[lv.date.isin(days)]; x = l.merge(h[K + ["symbol"]].drop_duplicates(), on=K + ["symbol"], how="left", indicator=True); x["ok"] = x._merge == "both"; g = x.groupby(K).ok.agg(["max", "size", "sum"]); o = g[g["size"] == 1]
    return dict(a=[int((g["sum"] > 0).sum()), len(g)], b=[int(x.ok.sum()), len(x)], c=[int((o["sum"] > 0).sum()), len(o)])
R["calib_T1_hits"] = cal(T, DAYS); done = [d for d in DAYS if (W / f"H_{d}.parquet").exists()]
if done:
    H = pd.concat(pd.read_parquet(W / f"H_{d}.parquet") for d in done); R["my_days"] = len(done); R["calib_my_hits"] = cal(H, done)
    sil = L[L.nosig & L.date.isin(done)][K]; mh = H.merge(sil, on=K); th = T.merge(sil, on=K); c = K + ["symbol", "tod"]; j = mh[c].merge(th[c], on=c, how="outer", indicator=True)
    R["silent_hits_mine_vs_T1"] = j._merge.value_counts().to_dict(); R["silent_days_with_hit_mine"] = len(mh[K].drop_duplicates()); R["silent_days_done"] = len(sil); print(j[j._merge != "both"].to_string())
    ov = H[c].merge(T[c], on=c, how="outer", indicator=True); full = ov[ov.date == "2026-12-08"]; R["full_session_1208"] = full._merge.value_counts().to_dict()
def fam(s): return "GEN" if s.startswith("GEN") else s.split("-")[0]
def boot(m, by, n=10000):
    g = m.groupby(by).miss.agg(["sum", "size"]).to_numpy(float); r = np.random.default_rng(1); i = r.integers(0, len(g), (n, len(g))); v = g[i, 0].sum(1) / g[i, 1].sum(1) * 100; return [round(float(x), 2) for x in np.percentile(v, [2.5, 97.5])]
CL = pd.read_parquet(S / "classes.parquet"); cl = CL[~CL.cls.str.startswith("0")].copy(); cl["miss"] = cl.cls.str.startswith("1").astype(int); cl["fam"] = cl.setup.map(fam); R["classes_T1"] = CL.cls.value_counts().to_dict()
R["lab"] = dict(n=[int(cl.miss.sum()), len(cl)], ses=boot(cl, "date"), fam=boot(cl, "fam"), fam_T1=boot(cl, "family"))
co = POP[(POP.type != "lab") & POP.nosig].copy(); mc = {("2026-12-02", "BEG-GNG-gap-and-go-long"), ("2026-12-04", "BEG-GNG-gap-and-go-long"), ("2026-12-18", "orb20_a-WB3")}; co["miss"] = [int((a, b) in mc) for a, b in zip(co.date, co.setup)]; co["fam"] = co.setup.map(fam); al = pd.concat([cl[["date", "fam", "miss"]], co[["date", "fam", "miss"]]])
R["all"] = dict(n=[int(al.miss.sum()), len(al)], ses=boot(al, "date"), fam=boot(al, "fam")); nx = al.drop(co[co.setup.str.startswith("IDX")].index, errors="ignore")
R["ge3"] = dict(setup=int((cl[cl.miss == 1].groupby("setup").date.nunique() >= 3).sum()), acct=int((cl[cl.miss == 1].groupby(["date", "account"]).setup.nunique() >= 3).sum()))
# ---- polls
def slim(p, a, d):
    k = set().union(*(set(T[(T.date == d) & (T.account == a) & (T.setup == r.setup)].symbol) for r in CL[(CL.date == d) & (CL.account == a) & CL.cls.str.startswith("1")].itertuples()), set())
    return [dict(t=q["t"], lm=q["lm"], stale=q["stale"], late={h: k & set(v) for h, v in q["late"].items() if k & set(v)}, miss={h: k & set(v) for h, v in q["miss"].items() if k & set(v)}) for q in p]
mn = lambda s: int(s[:2]) * 60 + int(s[3:5]); PL, first, sk, bc = {}, {}, [0, 0], [0, 0]; gaps = {}; stale = 0
for a in ACC:
    g1, g2 = [], []
    for d in DAYS:
        p = slim(polls(a, d), a, d); PL[a, d] = p; lm = sorted({mn(x["lm"]) for x in p}); first[a, d] = p[0]["t"] if p else None; stale += sum(bool(x["stale"]) for x in p); s = set(lm); end = 774 if d == "2026-12-24" else 899
        for m in range(589, end + 1):
            sk[1] += 1; sk[0] += m not in s
            if m % 5 == 4: bc[1] += 1; bc[0] += m not in s
        sec = [int(x["t"][:2]) * 3600 + int(x["t"][3:5]) * 60 + int(x["t"][6:8]) for x in p]
        for i in range(len(p) - 1): (g1 if mn(p[i]["lm"]) % 5 == 4 else g2).append(sec[i + 1] - sec[i]) if 589 <= mn(p[i]["lm"]) <= end else None
    gaps[a] = [float(np.median(g1)), float(np.median(g2))]
R["polls"] = dict(skipped_minutes=sk, skipped_bucket_minutes=bc, stale=stale, late_first={f"{a} {d}": t for (a, d), t in first.items() if t and t > "09:51"}, median_gap_after_close_vs_other=gaps)
# ---- which trigger moments did Live never evaluate? visible last bar at a poll with last minute lm = the name's last recorded minute <= lm
def trace(X):
    out = []
    for d, xd in X.groupby("date"):
        x = minute(d); x = x[x.symbol.isin(set(xd.symbol))]; mi = (x.ts.dt.hour * 60 + x.ts.dt.minute).to_numpy(); ms = {s: mi[ix] for s, ix in x.groupby("symbol").indices.items()}
        lms = {a: np.array(sorted({mn(q["lm"]) for q in PL[a, d]})) for a in ACC}
        for r in xd.itertuples():
            m = ms.get(r.symbol); cl_ = r.tod // 100 * 60 + r.tod % 100
            if m is None or not len(m): out.append((r.Index, -1, "no bars")); continue
            k = min(np.searchsorted(m, cl_ - 1), len(m) - 1); D = m[k]; nx = m[k + 1] if k + 1 < len(m) else 9999; l = lms[r.account]; ok = ((l >= D) & (l < nx)).any()
            why = "evaluated" if ok else ("before first poll" if nx - 1 < l[0] or D < l[0] else ("thin minute" if D >= cl_ else "no poll on last minute")); out.append((r.Index, int(D), why))
    return pd.DataFrame(out, columns=["i", "D", "why"]).set_index("i")
X = T[T.emit & T.geom_ok].reset_index(drop=True); X = X.join(trace(X)); R["moments_T1_emit"] = [len(X), X.why.value_counts().to_dict()]; X["lost"] = X.why != "evaluated"; R["lost_pct"] = round(X.lost.mean() * 100, 2); X["miss"] = X.lost; R["lost_ci_ses"] = boot(X, "date"); R["lost_by_acct"] = (X.groupby("account").lost.mean() * 100).round(2).to_dict()
# journal rows at the moments
lt = live.copy(); lt["sec"] = pd.to_datetime(lt.ts).dt.hour * 60 + pd.to_datetime(lt.ts).dt.minute; idx = lt.groupby(K + ["symbol"]).sec.apply(lambda v: set(v)).to_dict()
X["row"] = [any(D < q <= D + 4 for q in idx.get((r.date, r.account, r.setup, r.symbol), ())) for r, D in zip(X.itertuples(), X.D)]; R["row_near_moment"] = {k: [int(v["sum"]), int(v["size"])] for k, v in X.groupby("why").row.agg(["sum", "size"]).iterrows()}
rv = T.merge(L[~L.nosig][K], on=K)[K + ["symbol"]].drop_duplicates().merge(lv, on=K + ["symbol"], how="left", indicator=True); R["reverse"] = [int((rv._merge == "both").sum()), len(rv)]
MD = X.merge(CL[CL.cls.str.startswith("1")][K], on=K); print(MD[K + ["symbol", "tod", "D", "why"]].to_string())
print("poll log's own view of the thin names:")
for r in MD.itertuples():
    for q in PL[r.account, r.date]:
        l = mn(q["lm"]); c5 = r.tod // 100 * 60 + r.tod % 100
        if c5 - 2 <= l <= c5 + 5:
            lt_ = [k for k, v in q["late"].items() if r.symbol in v]; ms_ = [k for k, v in q["miss"].items() if r.symbol in v]; print(r.date, r.account, r.symbol, r.tod, "poll", q["t"], "lm", q["lm"], "late:last bar", lt_, "missing", ms_, "stale", q["stale"])
json.dump(R, open("recount.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
