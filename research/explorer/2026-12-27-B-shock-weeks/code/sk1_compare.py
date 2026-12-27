"""sk1: per-day comparison of the rebuild with days_fit / days_hold. Educational only - not financial advice."""
import os, numpy as np, pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results"); D = os.environ["SW_DATA"]
m = pd.read_csv(R + "/sk1_days.csv"); o = pd.concat([pd.read_csv(R + f"/days_{k}.csv").assign(per=k) for k in ("fit", "hold", "apr")]); o = o[o.use != "calm"]
print("use", o.use.unique(), o.groupby("per").date.nunique().to_dict())
j = m.merge(o, on=["date", "test", "delay"], how="outer", suffixes=("_m", "_o"), indicator=True); print(j._merge.value_counts().to_dict())
j["d"] = j.bp_m - j.bp_o; j["dc"] = j.cost_m - j.cost_o; j["dn"] = j.n_m - j.n_o
a = j.groupby(["per", "delay", "test"]).apply(lambda g: pd.Series(dict(n=len(g), mine=g.bp_m.mean(), theirs=g.bp_o.mean(), corr=g.bp_m.corr(g.bp_o), mad=g.d.abs().mean(), maxd=g.d.abs().max(), exact=(g.d.abs() < .01).mean(), cost_m=g.cost_m.mean(), cost_o=g.cost_o.mean(), dn=g.dn.mean())), include_groups=False)
print(a.round(3).to_string()); j.sort_values("d", key=abs, ascending=False).to_csv(R + "/sk1_compare.csv", index=False, float_format="%.4f")
print(j.sort_values("d", key=abs, ascending=False)[["date", "test", "delay", "bp_m", "bp_o", "n_m", "n_o"]].head(12).to_string())
e = j[j.test == "I1"].drop_duplicates("date"); x = e.groupby("ep_o").agg(a=("ep_m", "min"), b=("ep_m", "max"), f=("date", "min"), l=("date", "max"), n=("date", "size")); print(x.to_string())
f = pd.read_parquet(D + "/../sk1_facts.parquet")
for p, q in (("braw", "my_b"), ("nret", "my_n"), ("prev", "my_prev"), ("prevm", "my_prevm"), ("gap", "my_gap"), ("rc", "my_rc"), ("adv", "my_adv")):
    d = (f[p] - f[q]).abs() / (f[p].abs() if p in ("adv", "rc") else 1); print(p, "max", d.max(), "p99", d.quantile(.99), "share>1e-3", (d > 1e-3).mean(), "nan", f[q].isna().sum())
print("rc<5", (f.my_rc < 5).sum(), "adv<50M", (f.my_adv < 5e7).sum(), "rows", len(f))
