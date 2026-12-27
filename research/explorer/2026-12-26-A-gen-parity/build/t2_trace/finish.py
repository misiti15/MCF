"""Follow-ups: odd rows, coded MISSED days traced with the same tracer, gate margins of the MISSED hits, loop timing, clusters, results.json. Educational only - not financial advice."""
from tracer import *; sys.path[:0] = [str(S), str(HERE.parent / "t1_classes")]; from pop import d as POP
o = json.load(open(T / "analysis.json")); r = {}
nc = json.load(open(T / "new_module_commits.json")); print("new modules, commits !=1:", {m: v for m, v in nc.items() if len(v) != 1})
for m, v in nc.items():
    f = POP[POP.module == m].date.min(); w = [x for x in v if x > f + "T14:30:00Z"]
    if w: print("changed after first seat", m, f, w)
print(open(T / "v1_odd.csv").read()); print(pd.read_csv(HERE / "evaluated_not_journaled.csv")[["date", "account", "setup", "symbol", "tod", "thin", "D", "short", "exp", "row"]].to_string())
J = pd.read_csv(SIG, keep_default_na=False); J = J[J.date >= "2026-12-02"]; print(J.account.value_counts().to_dict())
r["journal_rows_nine_accounts"] = int((J.account != "graveyard").sum())
# coded: BEG-GNG / orb20 trigger bars; Live writes a row only when the name's latest bar IS the trigger bar
cod = [("BEG-GNG-gap-and-go-long", "2026-12-02", "NWL", 605), ("BEG-GNG-gap-and-go-long", "2026-12-04", "ATRC", 630), ("orb20_a-WB3", "2026-12-18", "STAG", 591)]; C = []
for s, d, n, D in cod:
    a = POP[(POP.setup == s) & (POP.date == d)].account.iloc[0]; P = polls(a, d); on = [p for p in P if p[2].get(n, p[1]) == D]; nx = next(p for p in P if p[1] >= D); pv = [p for p in P if p[1] < D]; M = minutes(d)[n][0]
    q = [json.loads(l) for f in glob.glob(str(T / f"quotes/{a}/quotes/{d}/*.gz")) for l in gzip.open(f, "rt") if l.strip()]
    C.append(dict(date=d, account=a, setup=s, symbol=n, bar_close=fmt(D + 1), deciding_minute=fmt(D), name_has_that_bar=bool((M == D).any()), poll_on_it=bool(on), prev_poll=clk(pv[-1][0]) if pv else "", next_poll=clk(nx[0]), code="M2a before the first poll" if not pv else "M2c no poll on the trigger minute", quote_rows_setup=sum(z["strat"] == s for z in q)))
print(pd.DataFrame(C).to_string())
L = pd.read_csv(HERE / "missed_lab_hits.csv"); L = L[L.emit].assign(code=lambda x: x.why); A = pd.concat([L[["date", "account", "setup", "symbol", "adv_musd", "bar_close", "deciding_minute", "prev_poll", "next_poll", "code", "quote_rows_setup"]].assign(kind="lab"), pd.DataFrame(C)[["date", "account", "setup", "symbol", "bar_close", "deciding_minute", "prev_poll", "next_poll", "code", "quote_rows_setup"]].assign(kind="coded")]).sort_values(["date", "account"])
oth = pd.read_csv(HERE / "missed_lab_hits.csv"); oth = oth[~oth.emit].groupby(["date", "account", "setup"]).bar_close.apply(lambda x: " ".join(x) + " (M4 quiet by rule after the lost first hit)").rename("later_hits"); A = A.merge(oth.reset_index(), how="left"); A.to_csv(HERE / "missed_days_final.csv", index=False)
print("clusters", A.groupby(["account", "date"]).size()[lambda x: x >= 2].to_dict(), A.setup.value_counts()[lambda x: x >= 2].to_dict())
# combined share
N = pd.read_parquet(S / "classes.parquet"); N = N[N.cls.str[0] != "0"][["date", "account", "setup"]]; cd = POP[POP.nosig & (POP.type != "lab")][["date", "account", "setup"]]; Z = pd.concat([N, cd]); mk = set(map(tuple, A[["date", "account", "setup"]].to_numpy())); Z["y"] = [tuple(x) in mk for x in Z.to_numpy()]; Z["family"] = Z.setup.map(POP.drop_duplicates("setup").set_index("setup").family)
def boot(x, by, n=10000):
    g = x.groupby(by).y.agg(["sum", "size"]).to_numpy(float); i = np.random.default_rng(1).integers(0, len(g), (n, len(g))); s = g[i].sum(1); return [round(float(v), 2) for v in np.percentile(100 * s[:, 0] / s[:, 1], [2.5, 97.5])]
r["combined"] = dict(missed=int(Z.y.sum()), denominator=len(Z), pct=round(100 * Z.y.mean(), 2), ci_session=boot(Z, "date"), ci_family=boot(Z, "family"))
# gate margins + evaluated precision of context setups
import lib; Q = pd.concat([pd.read_parquet(f) for f in glob.glob(str(S / "t1/stats_2026*.parquet"))]); X = pd.concat([pd.read_parquet(f) for f in sorted(T.glob("traced_*.parquet"))]); X = X[X.emit & X.ok].merge(Q[["date", "account", "setup", "context"]], on=["date", "account", "setup"]); j = pd.read_csv(HERE / "evaluated_not_journaled.csv"); jb = set(map(tuple, j[["date", "account", "setup", "symbol", "tod"]].to_numpy())); X["bad"] = [tuple(x) in jb for x in X[["date", "account", "setup", "symbol", "tod"]].to_numpy()]; r["evaluated_by_context"] = {str(k or "none"): [int(g.bad.sum()), len(g)] for k, g in X.groupby("context")}
mg = []; GM = json.load(open(HERE.parent / "t1_classes/gate_map.json")); CL = pd.read_parquet(S / "classes.parquet")
for x in L.itertuples():
    c = CL[(CL.date == x.date) & (CL.account == x.account) & (CL.setup == x.setup)].iloc[0]; f = lib.frame(x.date); h = int(x.bar_close[:2]) * 100 + int(x.bar_close[3:]); fr = f[(f.symbol == x.symbol) & (f.tod == h)]; cols = [k for k in str(c.gate_cols).split("+") if k and k != "nan"]; t = lib.context(x.account, x.date)[0] if cols else None
    mg.append(dict(date=x.date, setup=x.setup, symbol=x.symbol, gate=c.gate_conds, value={k: round(float(t[k].reindex(fr.index).iloc[0]), 4) for k in cols if t is not None and k in t}, conds=[k[0] for k in GM[f"{x.setup}||{c.module}"]], raw={k: round(float(fr[k].iloc[0]), 4) for kk in GM[f"{x.setup}||{c.module}"] for k in kk[2] if k in fr and k not in cols}))
for m in mg: print(json.dumps(m))
# loop timing
tm = {}
for a in sorted(POP.account.unique()):
    g4, g = [], []
    for d in sorted(POP.date.unique()):
        P = [p for p in polls(a, d) if 589 <= p[1] < 900]
        for p, q in zip(P, P[1:]): (g4 if p[1] % 5 == 4 else g).append(q[0] - p[0])
    tm[a] = dict(after_bucket_close_median_s=float(np.median(g4)), p90_s=float(np.percentile(g4, 90)), other_polls_median_s=float(np.median(g)))
r["seconds_to_next_poll"] = tm; print(json.dumps(r, indent=1)); json.dump(r, open(T / "finish.json", "w"), indent=1)
