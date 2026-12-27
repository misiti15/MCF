"""B18 skeptic 3 (post hoc): days with a high known range that the definition left in the calm group; paired spread check. Educational only - not financial advice."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, lib
P = __file__.rsplit("/", 2)[0] + "/results/"; x = pd.concat(lib.spy(), ignore_index=True); b = x.date >= "2025-01-01"
x["rng"] = x.groupby(b).tr.transform(lambda q: q.rolling(3).mean().shift(1)); x["ret"] = x.groupby(b).c.pct_change() * 100; t = lib.shock().merge(x, on="date"); z = t[(t.date >= "2026-10-29") & (t.date <= "2026-12-23")]; print(z[["date", "tr", "ret", "rng", "shock"]].round(2).to_string())
A = pd.concat([pd.read_csv(P + f"days_{w}.csv") for w in ("fit", "hold")]); A = A[A.delay == 0].merge(x[["date", "rng", "tr"]], on="date")
c = A[A.use == "calm"]; d = c.drop_duplicates("date"); print("calm control days", len(d), "with rng>=2:", (d.rng >= 2).sum(), d[d.rng >= 2].date.str[:4].value_counts().to_dict(), "own range>=3:", (d.tr >= 3).sum())
R = []
for t_, q in c[c.rng >= 2].groupby("test"): v = q.bp; i = v.abs().idxmax(); m = v.groupby(q.date.str[:7]).sum(); R.append((t_, len(v), q.date.str[:7].nunique(), v.mean(), v.mean() / v.std() * len(v) ** .5, v.drop((np.sign(v.mean()) * v).idxmax()).mean(), q.cost.mean()))
R = pd.DataFrame(R, columns="test days months bp day_t bp_wo_day cost".split()); R.to_csv(P + "sk3_missed.csv", index=False, float_format="%.3f"); print(R.round(2).to_string())
S = pd.read_csv(P + "sk3_quotes.csv"); S["missing"] = S.hs.isna(); print(S.groupby(["at", "use", "side"]).agg(n=("hs", "count"), missing=("missing", "sum"), hs=("hs", "mean"), med=("hs", "median"), plan=("plan", "mean")).round(2).to_string())
q = S.dropna(subset=["hs"]); g = q.groupby(["at", "use"]).excess
for h in ("10:00", "11:00", "15:50"): a, k = g.get_group((h, "shock")), g.get_group((h, "calm")); print(h, "shock minus calm excess", round(a.mean() - k.mean(), 2), "t", round((a.mean() - k.mean()) / (a.var() / len(a) + k.var() / len(k)) ** .5, 2))
