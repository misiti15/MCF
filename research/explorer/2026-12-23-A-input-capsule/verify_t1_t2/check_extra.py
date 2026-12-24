"""Independent recounts: split basis, plain-recipe holes and profile error, stale borrow, branch growth, universe churn, bar revisions.
usage: check_extra.py <scratch> <out>   Educational only - not financial advice."""
import json, pickle, sqlite3, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); X = S / "verify_t12/x"; NY = "America/New_York"; sys.path.insert(0, "/home/user/MCF"); R = {}
ACC = "primary testing testing2 gen graveyard livelab explore1 testingd testinge testingf".split(); BR = {a: "mcf-data" + ("" if a == "primary" else "-" + a) for a in ACC}
def rd(p, cols=None): x = pd.read_parquet(p, columns=cols); x["symbol"] = x.symbol.astype(str); return x
def et(x): return pd.DatetimeIndex(x.ts).tz_convert(NY)
def git(*a): return subprocess.run(["git", "-C", "/home/user/MCF", *a], capture_output=True, text=True).stdout
days = sorted(p.name[5:15] for p in (S / "packs_all").glob("1min-*.parquet")); Q = pd.read_parquet(S / "tables/quotes.parquet"); Q["day"] = Q.t.str[:10]; qd = sorted(Q.day.unique())
# 1 split basis of refetched packs: original partial vs packs_all vs capsule
for D in ("2026-12-02", "2026-12-15"):
    o = rd(S / f"packs/1min-{D}.parquet"); n = rd(S / f"packs_all/1min-{D}.parquet"); c = rd(X / D / "bars/1min.parquet"); u = {"last_min_orig": str(et(o).max())[11:16], "only_in_orig": len(set(o.symbol) - set(n.symbol))}
    for k, y in (("packs_all", n), ("capsule", c)):
        y = y.assign(ts=pd.to_datetime(y.ts, utc=True)); j = o.assign(ts=pd.to_datetime(o.ts, utc=True)).merge(y, on=["symbol", "ts"], suffixes=("", "_n")); m = (j.close / j.close_n).groupby(j.symbol).median(); u[k + "_off"] = {a: round(float(b), 3) for a, b in m[(m - 1).abs() > .01].items()}; u[k + "_matched"] = [len(j), len(o)]
    d1 = rd(X / D / "bars/1day.parquet"); d1["day"] = et(d1).strftime("%Y-%m-%d"); dv = d1[d1.day == D].set_index("symbol"); mv = c.assign(ts=et(c)); mo = mv.groupby("symbol").volume.sum(); k = dv.index.intersection(mo.index); u["daily_row_of_D_volume_vs_full_day_minutes_median"] = round(float((dv.volume[k] / mo[k]).median()), 3); u["RETO"] = [float(dv.close.get("RETO", np.nan)), float(mv[mv.symbol == "RETO"].close.iloc[-1]) if "RETO" in set(mv.symbol) else None]
    R["split_" + D] = u
for D in ("2026-12-10", "2026-12-22"):
    d1 = rd(X / D / "bars/1day.parquet"); d1["day"] = et(d1).strftime("%Y-%m-%d"); dv = d1[d1.day == D].set_index("symbol"); mo = rd(X / D / "bars/1min.parquet").groupby("symbol").volume.sum(); k = dv.index.intersection(mo.index); R["daily_row_vs_minutes_" + D] = round(float((dv.volume[k] / mo[k]).median()), 3)
# 2 plain-recipe holes
sy = {d: set(rd(S / f"packs_all/1min-{d}.parquet", ["symbol"]).symbol) for d in days if d >= "2026-10-28"}
for p in sorted(X.iterdir()):
    D = p.name; uni = set(pd.read_csv(p / "universe/testing.csv", keep_default_na=False).symbol); lb = [str(x.date()) for x in pd.bdate_range(pd.Timestamp(D) - pd.Timedelta(days=24), pd.Timestamp(D) - pd.Timedelta(days=1)) if str(x.date()) in sy]
    r = {"lookback_sessions": len(lb), "absent_from_prev_session_pack": len(uni - sy[lb[-1]]), "absent_from_at_least_one": len({s for s in uni if any(s not in sy[x] for x in lb)}), "present_under_5": sum(sum(s in sy[x] for x in lb) < 5 for s in uni)}
    if D in ("2026-12-10", "2026-12-22"):
        C = {}
        for x in lb[-15:]:
            b = rd(S / f"packs_all/1min-{x}.parquet", ["symbol", "ts", "volume"]); t = et(b); b = b[(t.hour * 60 + t.minute) < 630]; C[x] = b.groupby("symbol").volume.sum()
        C = pd.DataFrame(C).iloc[:, -14:]; plain = C.mean(axis=1); full = pd.Series({s: float(v.avg_cum[59]) for s, v in pickle.loads((p / "priors/live.pkl").read_bytes()).items() if v.avg_cum is not None}); q = (plain / full).dropna(); h = {s for s in uni if any(s not in sy[x] for x in lb)}
        r["profile_10:30_off_over_10pct"] = {"all": int(((q - 1).abs() > .1).sum()), "names_with_a_hole": int(((q - 1).abs() > .1)[q.index.isin(h)].sum()), "names_without_a_hole": int(((q - 1).abs() > .1)[~q.index.isin(h)].sum()), "n": len(q), "median_ratio": round(float(q.median()), 4)}
    R["holes_" + D] = r
# 3 stale borrow: snapshot in the capsule vs that morning's own flags and vs live's ETB skips
for p in sorted(X.iterdir()):
    D = p.name; b = pd.read_csv(p / "borrow/snapshot.csv", keep_default_na=False); f = lambda s: s.astype(str).str.lower().isin(["true", "1"]); b["ok"] = f(b.shortable) & f(b.easy_to_borrow); b = b.set_index("symbol").ok; u = pd.read_csv(p / "universe/testing.csv", keep_default_na=False); u["ok"] = f(u.shortable) & f(u.easy_to_borrow); u = u.set_index("symbol").ok
    s = Q[(Q.day == D) & (Q.side == -1) & (Q.account != "graveyard")]; etb = s.why.fillna("").str.contains("ETB"); past = s.status.eq("submitted") | s.bid.notna(); s = s[etb | past]; liv = ~s.why.fillna("").str.contains("ETB"); o = {"snapshot": json.loads((p / "borrow/info.json").read_text())["fetched_at_et"], "universe_flags_changed": int((b.reindex(u.index) != u).sum()), "universe_n": len(u), "short_rows": len(s)}
    for k, z in (("snapshot", b), ("universe.csv", u)): v = z.reindex(s.sym).to_numpy(); o[k + "_disagrees_with_live_pct"] = round(100 * float((v != liv.to_numpy()).mean()), 2)
    R["borrow_" + D] = o
# 4 branch growth
g = {}
for a in ACC:
    for l in git("ls-tree", "-r", "-l", "origin/" + BR[a]).splitlines():
        m, f = l.split("\t"); d = next((z[:10] for z in f.split("/") if z[:10] in qd), None)
        if d: k = "polls" if f.startswith("polls/") else "other"; g[(d, k)] = g.get((d, k), 0) + int(m.split()[3])
R["branch_mb_per_session"] = {k: round(np.mean([g.get((d, k), 0) for d in qd]) / 1e6, 1) for k in ("polls", "other")}
# 5 orders before the quote log
n = 0; ds = set(); al = 0
for a in ACC:
    c = sqlite3.connect(f"file:{S}/tables/{a}.db?mode=ro", uri=True); r = c.execute("select substr(created_at,1,10),count(*) from orders where run_id=1 and substr(created_at,1,10)<'2026-11-18' group by 1").fetchall(); al += sum(x[1] for x in r)
    if a != "graveyard": n += sum(x[1] for x in r); ds |= {x[0] for x in r}
R["orders_pre_1118"] = {"non_graveyard": n, "sessions": len(ds), "with_graveyard": al}
c = sqlite3.connect(f"file:{S}/tables/primary.db?mode=ro", uri=True); R["orders_join"] = c.execute("select substr(o.created_at,1,7),count(*),sum(o.broker_order_id in (select broker_order_id from signals where run_id=1)) from orders o where run_id=1 group by 1").fetchall()
# 6 universe churn (primary, Testing H files saved by commit) - from the 8 capsules only: pairs of adjacent sessions
U = {p.name: pd.read_csv(p / "universe/primary.csv", keep_default_na=False).set_index("symbol") for p in X.iterdir()}
for a, b in (("2026-12-21", "2026-12-22"), ("2026-12-22", "2026-12-23")): A, B = U[a], U[b]; k = A.index.intersection(B.index); R[f"churn_{a}_{b}"] = [int((A.easy_to_borrow[k].astype(str) != B.easy_to_borrow[k].astype(str)).sum()), len(set(B.index) - set(A.index)), len(set(A.index) - set(B.index))]
# 7 decision reference vs final pack close (non-Graveyard), capsule sessions
T = []; 
for p in sorted(X.iterdir()):
    D = p.name; m = rd(p / "bars/1min.parquet", ["symbol", "ts", "close"]); m["m"] = et(m).strftime("%H:%M"); s = Q[(Q.day == D) & (Q.account != "graveyard")].copy(); t = pd.to_datetime(s.t, format="ISO8601").dt.tz_convert(NY) if hasattr(pd.to_datetime(s.t, format="ISO8601"), "dt") else None
    m = m.set_index(["symbol", "m"]).close; best = np.zeros(len(s), bool); first = None
    for lag in range(1, 7):
        z = m.reindex(pd.MultiIndex.from_arrays([s.sym, (t - pd.Timedelta(minutes=lag)).dt.strftime("%H:%M")])).to_numpy(); e = np.abs(z / s.ref.to_numpy() - 1) < 1e-6
        if lag == 1: first = e.mean()
        best |= e
    T.append((D, len(s), round(100 * float(first), 2), round(100 * float(best.mean()), 2)))
R["ref_equals_final_close"] = T
A = pd.read_csv(S / "rb/research/explorer/2026-12-23-A-input-capsule/t2_inputs/input_audit.csv"); R["audit_rows"] = [len(A), A.gap_severity.tolist()]
L = list((S / "t2_inputs/logs").glob("2026-12-22_*")); import gzip; R["logs_1222"] = [len(L), sum(p.stat().st_size for p in L) / 1e6, sum(len(gzip.compress(p.read_bytes())) for p in L) / 1e3]
print(json.dumps(R, indent=1, default=str)); json.dump(R, open(sys.argv[2], "w"), indent=1, default=str)
