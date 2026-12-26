"""B13 Part 4: Live shorts (Testing A-H + Generator; no Graveyard) on funds against stocks, borrow skips, pool rules in Live. DESCRIPTION ONLY, no verdict, never a live filter.
R = LR8 for every row (checked against the journals). Lots = one per setup, symbol, side, day and 5 minutes across accounts (B12's once()). Half days 11-27 and 12-24 left out.
Env as lib.py plus B13_LIVE = folder with <account>/journal.db taken read-only from origin/mcf-data*. Educational only - not financial advice."""
import glob, os, re, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd, yaml, lib
from classes import ETF, NOT
sys.path.insert(0, os.environ["MCF_ROOT"])
from mcf.config import load_config
from mcf.costs import cost_r_lr8
SRC = lib.ROOT / "research/explorer/2026-12-24-A-seat-use/data"; J = Path(os.environ["B13_LIVE"]); T = Path(os.environ["MCF_ROOT"]); OFF = {"2026-11-27", "2026-12-24"}
AC = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen"]
PER = {"all 10-06..12-23": ("2026-10-06", "2026-12-23"), "before ARENA 10-06..12-01": ("2026-10-06", "2026-12-01"), "ARENA 12-02..12-23": ("2026-12-02", "2026-12-23"), "a 10-06..11-11": ("2026-10-06", "2026-11-11"), "b 11-12..11-20 LR8 booked": ("2026-11-12", "2026-11-22"),
       "c 11-23..12-01 burst brake": ("2026-11-23", "2026-12-01"), "d ARENA from 12-03 HALT-SCALE": ("2026-12-03", "2026-12-23")}
save = lambda d, n: d.round(4).to_csv(lib.RES / f"t4_{n}.csv", index=False)

def kinds():
    """classes.csv for the 1,226 lab names; every other listed name gets the same name test (labelled ext, beyond PREREG)"""
    c = pd.read_csv(lib.RES / "classes.csv", keep_default_na=False).set_index("symbol").kind; u = pd.read_csv(lib.ROOT / "data/universe.csv", keep_default_na=False, dtype=str).drop_duplicates("symbol").set_index("symbol")
    def k(s):
        n = u.name.get(s)
        if n is None: return "UNKNOWN"
        if s in NOT or not ETF.search(n): return "STOCK"
        return "INVERSE" if re.search(r"\bBear\b|\bShort (?!-Term)|UltraShort|UltraPro Short|2X Short|Inverse", n, re.I) and "Short-Term" not in n else "FUND"
    c = c.replace({"PLAIN": "FUND", "LEVLONG": "FUND", "COMBOND": "FUND"}); return c, k, u

def once(t):
    """as in B12: copies of one signal in DIFFERENT accounts within 5 minutes = one lot, R averaged"""
    t = t.sort_values(["setup", "date", "symbol", "sec"]).reset_index(drop=True); g = np.zeros(len(t), int); n = -1; prev = None; acc = set(); t0 = 0
    for i, (k, s, a) in enumerate(zip(zip(t.setup, t.date, t.symbol), t.sec, t.account)):
        if k != prev or s - t0 > 300 or a in acc: n += 1; prev, t0, acc = k, s, set()
        acc.add(a); g[i] = n
    u = t.groupby(g).first(); m = t.groupby(g)[["r", "gross"]].mean(); u["r"], u["gross"] = m.r, m.gross; return u.reset_index(drop=True)

def d1(x, mt, md, B=5000):
    """mean over setups of (stock avg - fund avg); 95% range from redrawing sessions together across setups. Columns: after cost, before cost"""
    a = x[x.cls.isin(["STOCK", "FUND"])]; q = a.groupby(["setup", "cls"]).agg(n=("r", "size"), d=("date", "nunique")).unstack(); ok = q[((q.n >= mt) & (q.d >= md)).all(axis=1)].index
    if not len(ok): return dict(setups=0)
    a = a[a.setup.isin(ok)]; u, di = np.unique(a.date, return_inverse=True); si = pd.Categorical(a.setup, categories=ok).codes; f = (a.cls == "FUND").to_numpy().astype(int); A = np.zeros((3, 2, len(u), len(ok)))
    for j, v in enumerate((a.r, a.gross, np.ones(len(a)))): np.add.at(A[j], (f, di, si), np.asarray(v, float))
    p = A.sum(2); per = p[:2] / p[2]; D = per[:, 0] - per[:, 1]; W = np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), size=B).astype(float); o = dict(setups=len(ok), n_stock=int(p[2, 0].sum()), n_fund=int(p[2, 1].sum()), days=len(u))
    with np.errstate(all="ignore"): N = [W @ A[2, k] for k in (0, 1)]; X = [np.nanmean(W @ A[j, 0] / N[0] - W @ A[j, 1] / N[1], axis=1) for j in (0, 1)]
    for j, t in enumerate(("net", "gross")): o |= {f"stock_{t}": per[j, 0].mean(), f"fund_{t}": per[j, 1].mean(), f"D1_{t}": D[j].mean(), f"lo_{t}": np.nanpercentile(X[j], 2.5), f"hi_{t}": np.nanpercentile(X[j], 97.5)}
    o["setups_stock_better"] = int((D[0] > 0).sum()); return o

def same_day(x):
    """matched: setup-days with both kinds; stock minus fund inside each setup-day, weight = n_s n_f / (n_s + n_f) (= fixed effects per setup-day), t by day"""
    a = x[x.cls.isin(["STOCK", "FUND"])]; g = a.groupby(["setup", "date", "cls"]).r.agg(["mean", "size"]).unstack().dropna(); w = g["size"].STOCK * g["size"].FUND / (g["size"].STOCK + g["size"].FUND); D = g["mean"].STOCK - g["mean"].FUND
    if len(g) < 5: return dict(setup_days=len(g))
    b = (w * D).sum() / w.sum(); e = (w * (D - b)).groupby(level="date").sum(); k = len(e); wd = (w * D).groupby(level="date").sum(); da = w.index.get_level_values("date"); L = [(w * D)[da != i].sum() / w[da != i].sum() for i in wd.index]
    return dict(setup_days=len(g), days=k, diff=b, t=b / (np.sqrt((e ** 2).sum() * k / (k - 1)) / w.sum()), drop1day_min=min(L), drop1day_max=max(L), plain_mean_diff=D.mean())

def main():
    c, ext, u = kinds(); cfg = load_config()
    t = pd.read_csv(SRC / "trades.csv.gz", keep_default_na=False, na_values=[""]); t = t[t.account != "graveyard"]; s, j = [], []
    for a in AC:
        con = sqlite3.connect(f"file:{J}/{a}/journal.db?mode=ro", uri=True); q = pd.read_sql("select * from trades where run_id=1 and exit_time is not null and side=-1 and date<='2026-12-24z'", con); q["date"] = q.date.str[:10]; q["lr8"] = cost_r_lr8(q, cfg).astype(float); q["account"] = a; j.append(q)
        z = pd.read_sql("select day date, ts, symbol, strategy setup, status, reason from signals where run_id=1 and side=-1", con); z["account"] = a; s.append(z); con.close()
    j, s = pd.concat(j), pd.concat(s); s["date"] = s.date.str[:10]; s = s[(s.date <= "2026-12-23") & ~s.date.isin(OFF)]
    j["gross"] = pd.to_numeric(j.pnl) / ((j.entry - j.stop).abs() * j.shares.abs()); j["et"] = pd.to_datetime(j.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M:%S")
    k = ["account", "strategy", "symbol", "date", "et"]; j = j[j.lr8.notna()].drop_duplicates(k); h = t[t.side == -1].rename(columns={"setup": "strategy", "entry_time": "et"}).merge(j[k + ["lr8", "gross", "pnl_adj", "shares", "entry", "stop"]], on=k, how="left")
    booked = h.pnl_adj / ((h.entry - h.stop).abs() * h.shares.abs()); pre = h.date < "2026-11-12"
    print("R CHECK: rows", len(h), "found in journals", int(h.lr8.notna().sum()), "max |file R - LR8|", (h.r - h.lr8).abs().max().round(5), "| booked basis minus LR8, before 11-12:", (booked - h.r)[pre].mean().round(4), "from 11-12:", (booked - h.r)[~pre].mean().round(5), "| accounts", sorted(h.account.unique()), "| R below -3:", int((h.r < -3).sum()), "min", h.r.min())
    h = h.rename(columns={"strategy": "setup", "et": "entry_time"}); e = pd.to_datetime(h.entry_time); h["sec"] = e.dt.hour * 3600 + e.dt.minute * 60 + e.dt.second; x0 = once(h); x0["fam"] = np.where(x0.setup.str.startswith("GEN-"), "Generator", "Other"); h = h[~h.date.isin(OFF)]; n0 = len(h); x = once(h); print("short trades", n0, "-> lots", len(x), "days", x.date.nunique(), "avg R", x.r.mean().round(4))
    S = pd.unique(pd.concat([x.symbol, s.symbol])); E = {y: ext(y) for y in S if y not in c.index}
    for d in (x, s): d["lab"] = d.symbol.isin(c.index); d["cls"] = [c[y] if y in c.index else E[y] for y in d.symbol]; d["fam"] = np.where(d.setup.str.startswith("GEN-"), "Generator", "Other")
    print("names traded short:", x.groupby(["lab", "cls"]).symbol.nunique().to_dict(), "| unknown", sorted(x[x.cls == "UNKNOWN"].symbol.unique())); print("ext funds", x[~x.lab & (x.cls != "STOCK")].symbol.value_counts().head(25).to_dict())
    R, M = [], []
    for sc, y in (("classes.csv names", x[x.lab]), ("all names (ext)", x)):
        for p, (a, b) in PER.items():
            w = y[y.date.between(a, b)]
            for f in ("All", "Generator", "Other"):
                v = w if f == "All" else w[w.fam == f]; o = dict(scope=sc, period=p, family=f)
                for g in ("all", "STOCK", "FUND", "INVERSE", "UNKNOWN"):
                    r = v if g == "all" else v[v.cls == g]
                    if len(r): R.append({**o, "class": g, "setups": r.setup.nunique(), **lib.stats(r.r, r.date), "gross": r.gross.mean(), "cost": (r.gross - r.r).mean()})
                if p[1] != " ":
                    for lab, mt, md in (("20+ trades on 10+ days each (PREREG D1 floor)", 20, 10), ("5+ trades on 3+ days each (extra)", 5, 3)): M.append({**o, "rule": lab, **d1(v, mt, md)})
                    M.append({**o, "rule": "same setup, same day (setup-days with both)", **same_day(v)})
    R, M = pd.DataFrame(R), pd.DataFrame(M); save(R, "groups"); save(M, "within")
    A = R[R.scope.str.startswith("classes")]; C = ["period", "family", "class", "setups", "n", "days", "avg", "t", "eq_day", "eq_t", "wo_best", "wo_top2", "best_share", "best_day", "gross", "cost"]; print(A[C].round(3).to_string(index=False)); print("\nEXT\n", R[~R.scope.str.startswith("classes") & R.period.str.match("all|before|ARENA")][C].round(3).to_string(index=False)); print("\nWITHIN\n", M.round(3).to_string(index=False))
    y = x0[x0.fam == "Generator"]; print("\nGenerator shorts, half days kept, all names:", {a: round(b, 3) for a, b in lib.stats(y.r, y.date).items() if a not in ("best_day",)}, "| R below -3 left out:", {a: round(b, 3) for a, b in lib.stats(x[x.r > -3].r, x[x.r > -3].date).items() if a in ("n", "avg", "t", "eq_day")})
    q = x[x.lab & x.cls.isin(["STOCK", "FUND"])]; P = pd.DataFrame([{"setup": a, "class": b, **lib.stats(g.r, g.date)} for (a, b), g in q.groupby(["setup", "cls"])]); save(P, "setups")
    # borrow skips: one row per setup, symbol, day (before 11-19 the journal repeated them; since then one row a day)
    s["borrow"] = s.reason.eq("not shortable/ETB"); s["sent"] = s.status.eq("submitted"); s = s[~s.status.eq("shadow")]; z = s.groupby(["fam", "setup", "symbol", "date", "cls", "lab"]).agg(rows=("borrow", "size"), brow=("borrow", "sum"), borrow=("borrow", "max"), sent=("sent", "max")).reset_index(); Q = []
    for p in list(PER)[:3]:
        w = z[z.date.between(*PER[p])]
        for sc, y in (("classes.csv names", w[w.lab]), ("all names (ext)", w)):
            for f in ("All", "Generator", "Other"):
                for g in ("all", "STOCK", "FUND", "INVERSE", "UNKNOWN"):
                    v = y if f == "All" else y[y.fam == f]; tot = int(v.borrow.sum()); v = v if g == "all" else v[v.cls == g]
                    Q.append(dict(period=p, scope=sc, family=f, cls=g, journal_rows=int(v.brow.sum()), setup_symbol_days=len(v), borrow_skipped=int(v.borrow.sum()), signal_share=v.borrow.mean(), of_all_skips=v.borrow.sum() / max(tot, 1), skipped_and_never_sent=int((v.borrow & ~v.sent).sum()), symbols=v[v.borrow].symbol.nunique(), symbol_days=len(v[v.borrow].drop_duplicates(["symbol", "date"])), symbol_day_share=len(v[v.borrow].drop_duplicates(["symbol", "date"])) / max(len(v.drop_duplicates(["symbol", "date"])), 1)))
    Q = pd.DataFrame(Q); save(Q, "borrow"); print("\nBORROW\n", Q.round(3).to_string(index=False)); b = z[z.borrow]; k = b.groupby(["symbol", "cls", "lab"]).agg(skips=("borrow", "size"), days=("date", "nunique")).reset_index().sort_values("skips", ascending=False); k["etb_1005"] = (k.symbol.map(u.easy_to_borrow) == "True"); save(k, "borrow_names"); print(k.head(15).to_string(index=False)); print("skips on names easy to borrow on the 10-05 list:", int(k[k.etb_1005].skips.sum()), "of", int(k.skips.sum()), "| lots on names NOT easy on that list:", int((x.symbol.map(u.easy_to_borrow) != "True").sum()), "of", len(x))
    # pool rules in Live
    p = pd.read_csv(lib.ROOT / "research/gen_pool_1222/pool.csv"); p = p[p.side == "short"]; spec = lambda d: (d["side"], d["window"], d["geom"], float(d["min_adv"]), tuple(sorted((str(a), o, float(v)) for a, o, v in d["conds"]))); import json; L = {}
    for f in glob.glob(str(T / "config/account_*.yaml")) + [str(T / "config/default.yaml")]:
        for n, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
            if isinstance(v, dict) and (v.get("gen") or {}).get("spec"): L[n] = (v["gen"].get("key"), spec(v["gen"]["spec"]), {a for a, _, _ in v["gen"]["spec"]["conds"]}, v["gen"]["spec"])
    sp = {i: spec(json.loads(a)) for i, a in zip(p.pool_id, p.spec_json)}; allsig = set(s.setup) | set(j.strategy); reg = {json.loads(l)["k"] for l in open(T / "research/generator/registry.jsonl") if l.strip()}
    print("\nPOOL: names holding POOL in Live trades or signals", [n for n in allsig if "POOL" in n], "| Generator specs in configs", len(L), "| same key", sum(v[0] in set(p.spec_key) for v in L.values()), "| same spec", sum(v[1] in set(sp.values()) for v in L.values()), "| pool keys in the generator registry", int(p.spec_key.isin(reg).sum()), "| GEN shorts traded Live whose spec was found", x[(x.fam == "Generator") & x.setup.isin(L)].setup.nunique(), "of", x[x.fam == "Generator"].setup.nunique())
    print("missing specs", sorted(set(x[x.fam == "Generator"].setup) - set(L))); N = p[["pool_id", "max_overlap", "overlap_with"]].copy(); N["same_indicators_side_window"] = [";".join(n for n, v in L.items() if v[3]["side"] == "short" and v[3]["window"] == json.loads(a)["window"] and v[2] == {y[0] for y in json.loads(a)["conds"]}) for a in p.spec_json]; N["live_lots_of_nearest"] = N.overlap_with.map(x[x.fam == "Generator"].setup.value_counts()).fillna(0).astype(int); save(N, "pool_match"); print("pool shorts with a Live setup of the same indicators, side and window:", int((N.same_indicators_side_window != "").sum()), N[N.same_indicators_side_window != ""].to_dict("records"), "| highest overlap", N.max_overlap.max())
    g = x[x.fam == "Generator"]; G = g.groupby("date").agg(n=("r", "size"), avg=("r", "mean"), total=("r", "sum"), setups=("setup", "nunique"), fund_share=("cls", lambda v: (v == "FUND").mean())).reset_index(); save(G, "gen_days"); print("\nGen short days\n", G.sort_values("total").iloc[[0, 1, 2, -3, -2, -1]].round(3).to_string(index=False), "\nbiggest 5 days hold", round(G.n.nlargest(5).sum() / G.n.sum(), 3), "of lots; corr(day n, day avg)", G.n.corr(G.avg, method="spearman").round(3), "green days", (G.avg > 0).mean().round(3))
if __name__ == "__main__": main()
