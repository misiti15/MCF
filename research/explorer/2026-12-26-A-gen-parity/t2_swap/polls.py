"""A13 B3 poll swap: every emitted trigger of every GEN setup-day (own inputs, build t1/hits) checked against each of the 9 accounts' recorded polls and late-name lists of the same session.
Main rule (AMENDMENTS 10) = SOME non-stale poll had the bucket's deciding bar as the name's newest bar; `ok11` = A11's tracer (first matching poll decides). usage: polls.py DAY... -> SCRATCH/a13_t2/polls_DAY.parquet, pollmeta_DAY.json.
Offline recompute on Live poll logs. Educational only — not financial advice."""
import sys; sys.path[:0] = ["/home/user/mcf-research/research/explorer/2026-12-26-A-gen-parity/build/t2_trace"]
from tracer import *
ACC = ["gen", "primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf"]; O = S / "a13_t2"; O.mkdir(exist_ok=True)
def run(d):
    H = pd.concat([pd.read_parquet(S / f"t1/hits_{d}.parquet")]); H = H[H.setup.str.startswith("GEN-") & H.emit].copy(); H["cm"] = H.tod // 100 * 60 + H.tod % 100; u = H[["symbol", "cm"]].drop_duplicates(); M = minutes(d); Q = {a: polls(a, d) for a in ACC}
    Q["gen~cut11"] = [p for p in Q["gen"] if not (11 * 3600 <= p[0] < 11.5 * 3600)]
    R = []
    for x in u.itertuples():
        m = M.get(x.symbol, (np.array([], int), None))[0]; e = m[m >= x.cm - 1]; D = int(e[0]) if len(e) else None; r = dict(symbol=x.symbol, cm=x.cm, D=D)
        for a, P in Q.items(): r[a] = D is not None and any(not p[4] and p[2].get(x.symbol, p[1]) == D for p in P)
        R.append(r)
    R = pd.DataFrame(R); H = H.merge(R, on=["symbol", "cm"]); t = pd.read_parquet(T / f"traced_{d}.parquet"); t = t[["account", "setup", "symbol", "cm", "ok", "cause"]].drop_duplicates(["account", "setup", "symbol", "cm"]); H = H.merge(t, on=["account", "setup", "symbol", "cm"], how="left")
    for a in ACC:                                                    # was the name polled by that account at all?
        un = set(pd.read_csv(S / f"uni/{a}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol); p = S / f"live/{a}/earnings/{d}.json"; ea = set(json.load(open(p))["symbols"]) if p.exists() else set(); H["in_" + a] = H.symbol.isin(un - ea)
    H.to_parquet(O / f"polls_{d}.parquet", index=False)
    g = Q["gen"]; meta = {}; day = [p for p in g if 570 <= p[1] < 960]
    lmset = {a: {p[1] for p in P if 570 <= p[1] < 960} for a, P in Q.items()}; dec = {m for m in range(574, 900, 5)}
    late = {a: {} for a in Q}
    for a, P in Q.items():
        for p in P:
            if 590 <= p[1] < 900: late[a].setdefault(p[1], set()).update(p[2])
    for a, P in Q.items():
        o = [p for p in P if 570 <= p[1] < 960]; c = set(late[a]) & set(late["gen"]); s = [p[0] % 60 for p in o]
        i = sum(len(late[a][m] & late["gen"][m]) for m in c); n = sum(len(late[a][m] | late["gen"][m]) for m in c)
        gt = {p[1]: p[0] for p in o}; gg = {p[1]: p[0] for p in day}; dt = [abs(gt[m] - gg[m]) for m in set(gt) & set(gg)]
        meta[a] = dict(files=len(glob.glob(str(S / f"polls/{a.split('~')[0]}/polls/{d}/*.gz"))), polls=len(o), first=clk(o[0][0]) if o else None, last=clk(o[-1][0]) if o else None, stale=sum(p[4] for p in o), minutes_covered=len(lmset[a]), minutes_not_in_gen=len(lmset[a] - lmset["gen"]), gen_minutes_missing=len(lmset["gen"] - lmset[a]), decision_minutes_missing=len([m for m in dec if m not in lmset[a]]),
                       median_second=float(np.median(s)) if s else None, median_abs_sec_vs_gen=float(np.median(dt)) if dt else None, late_names_per_poll=float(np.mean([len(p[2]) for p in o])) if o else None, late_overlap_vs_gen=round(i / n, 4) if n else None, late_diff_names_per_minute=round((n - i) / max(1, len(c)), 1))
    json.dump(meta, open(O / f"pollmeta_{d}.json", "w"), indent=1); print(d, len(H), len(u), flush=True)
for d in sys.argv[1:]: run(d)
