"""Classes of every no-signal lab setup-day, shares and session-clustered intervals. Reads recompute.py's tables. Educational only."""
from lib import *; sys.path.insert(0, str(S)); from pop import d as POP
Q = pd.concat([pd.read_parquet(S / f"t1/stats_{d}.parquet") for d in DAYS], ignore_index=True); K = ["date", "account", "setup"]; Q["cls"] = Q.cls.astype(object); U = pd.concat([pd.read_parquet(S / f"t1/statsunk_{d}.parquet") for d in DAYS], ignore_index=True)
U = U.set_index(K); Q["unknown_names"] = [int(U.names.get(tuple(k), 0)) for k in Q[K].to_numpy()]; Q["unknown_hit_names"] = [int(U.hit_names.fillna(0).get(tuple(k), 0)) for k in Q[K].to_numpy()]
act = Q[~Q.nosig]; anyact = act.groupby("setup").size(); hitany = Q.groupby("setup").n_hits.sum(); N = Q[Q.nosig].copy(); N["cls_raw"] = N.cls
low = (N.unknown_hit_names > 0) & ~N.cls.str[0].isin(["0", "1"]); N["thin_unsure"] = low
nan = (N.nan_open > 0) & N.cls.str[0].isin(["2", "3", "4"]); N.loc[nan, "cls"] = "5 NOT TESTED"
never = [s for s in N.setup.unique() if s not in anyact.index]; N["never_fired"] = N.setup.isin(never)
past = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz"); past = past[past.date < DAYS[0]].groupby("setup").signals.sum()      # amendment 13: proof of life = any earlier Live signal row
dead = [s for s in never if not past.get(s, 0) > 0 and not hitany[s] > 0]; N["alive_not_proven"] = N.setup.isin(dead); N.loc[N.alive_not_proven & N.cls.str[0].isin(["2", "3", "4"]), "cls"] = "5 NOT TESTED"
def boot(x, by="date", n=10000, seed=1):
    g = x.groupby(by).y.agg(["sum", "size"]).to_numpy(float); r = np.random.default_rng(seed); i = r.integers(0, len(g), (n, len(g))); s = g[i].sum(1); return [round(float(v) * 100, 2) for v in np.percentile(s[:, 0] / s[:, 1], [2.5, 97.5])]
fam = POP.drop_duplicates("setup").set_index("setup").family.to_dict(); N["family"] = N.setup.map(fam)
def table(x):
    n = len(x); z = x[x.cls.str[0] != "0"].copy(); z["y"] = z.cls.str[0] == "1"; m = int(z.y.sum()); s = z.groupby("date").y.agg(["sum", "size"]); s["r"] = s["sum"] / s["size"]; a = z.groupby("account").y.agg(["sum", "size"]); a["r"] = a["sum"] / a["size"]
    return dict(silent=n, counts=x.cls.value_counts().sort_index().to_dict(), denominator=len(z), missed=m, missed_pct=round(100 * m / len(z), 2), ci_session=boot(z), ci_family=boot(z, "family"), ci_module=boot(z, "module"), worst_session=[s.r.idxmax(), int(s["sum"][s.r.idxmax()]), int(s["size"][s.r.idxmax()])], worst_account=[a.r.idxmax(), int(a["sum"][a.r.idxmax()]), int(a["size"][a.r.idxmax()])],
                missed_plus_thin_unsure=int((z.y | z.thin_unsure).sum()), not_tested=int((z.cls.str[0] == "5").sum()))
out = dict(all17=table(N), without_1224=table(N[N.date != HALF]), to_1222=table(N[N.date <= "2026-12-22"]), gen=table(N[N.setup.str.startswith("GEN-")]), other=table(N[~N.setup.str.startswith("GEN-")]), split_exact=[int(Q.exact.sum()), len(Q)])
out["never_fired"] = {s: dict(days=int((N.setup == s).sum()), recompute_hits_any_day=int(hitany[s]), live_signals_before_window=int(past.get(s, 0)), classes=N[N.setup == s].cls_raw.value_counts().to_dict()) for s in never}
out["nan_open_days"] = N[nan][K + ["nan_open", "cls_raw"]].to_dict("records"); out["thin_unsure_days"] = N[low][K + ["unknown_names", "unknown_hit_names", "cls_raw"]].to_dict("records"); out["missed_days"] = N[N.cls.str[0] == "1"][K + ["n_hits", "hit_names", "refire", "geom", "gate_cols"]].to_dict("records")
mh = pd.read_parquet(S / "t1/missed_hits.parquet"); out["missed_first_look"] = [dict(zip(K + ["symbol", "tod", "emit", "geom_ok", "poll"], r)) for r in mh[K + ["symbol", "tod", "emit", "geom_ok", "dec"]].itertuples(index=False)]
r = N[N.cls.str[0] == "1"]; out["missed_setups_3plus_sessions"] = r.setup.value_counts()[lambda x: x >= 3].to_dict(); w = r.groupby(["account", "date"]).size(); out["missed_account_sessions_3plus"] = {str(k): int(v) for k, v in w[w >= 3].items()}
N.to_parquet(S / "classes.parquet", index=False); H = pd.concat([pd.read_parquet(S / f"t1/hits_{d}.parquet") for d in DAYS], ignore_index=True); H.to_parquet(S / "hits.parquet", index=False); out["hits_rows"] = len(H)
c = N[K + ["module", "cls", "gate_cols", "gate_conds", "bars", "bars_gate_on", "names", "n_stock", "stock_names", "best_stock", "best_all", "n_market", "n_hits", "hit_names", "unknown_names", "unknown_hit_names", "nan_open", "never_fired", "alive_not_proven", "cls_raw", "one_short"]]; c.to_csv(HERE / "classes.csv.gz", index=False)
json.dump(out, open(HERE / "classes.json", "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str))
