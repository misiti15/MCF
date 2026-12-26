"""Verifier: own classes of CONDS setups vs T1; bootstrap intervals; pattern present while the gate was shut. Educational only."""
from gates import *
X = pd.concat([pd.read_pickle(W / f"gen-{d}.pkl") for d in DAYS]); C = pd.read_parquet(S / "classes.parquet"); C["t"] = C.cls_raw.str[0]; C["f"] = C.cls.str[0]
m = X[X.nosig].merge(C[["date", "account", "setup", "t", "f", "stock_names"]], on=["date", "account", "setup"], suffixes=("", "_t1"), how="left"); print("setups", X.setup.nunique(), "silent days", len(m)); print(pd.crosstab(m.cls, m.t)); print(m[m.cls != m.t][["date", "setup", "cls", "t", "stock_names", "stock_names_t1", "extra"]].to_string())
a = X[~X.nosig]; print("active days found", (a.cls == "1").sum(), len(a)); q = m[m.f == "2"]; print("GATE OFF with stock pattern: mine", (q.stock_names > 0).sum(), "T1", (q.stock_names_t1 > 0).sum(), len(q)); r = C[C.f == "2"]; print("all", (r.stock_names > 0).sum(), len(r))
O = pd.read_csv(Path(__file__).parent.parent / "t3_anatomy/one_short_days.csv.gz"); z = m.merge(O[["date", "account", "setup", "names"]], on=["date", "account", "setup"]); print("one-short names equal", (z.names == z.one_short_names).sum(), len(z)); print(z[z.names != z.one_short_names][["date", "setup", "names", "one_short_names"]].head(12).to_string())
D = C[C.f != "0"]; rng = np.random.default_rng(7)
for c in "12345":
    g = D.assign(y=D.f == c).groupby("date").y.agg(["sum", "size"]).to_numpy(float); s = g[rng.integers(0, 17, (20000, 17))].sum(1); print(c, round(100 * g[:, 0].sum() / g[:, 1].sum(), 1), np.percentile(100 * s[:, 0] / s[:, 1], [2.5, 97.5]).round(1))
