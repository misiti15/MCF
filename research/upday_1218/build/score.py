"""Score PREREG configs. Educational only - not financial advice."""
import numpy as np, pandas as pd
W = "<scratch>/work/build"
T = pd.read_parquet(f"{W}/trades.parquet"); R = pd.read_parquet(f"{W}/random.parquet")
G = pd.read_csv(f"{W}/../gate_days.csv"); G["date"] = pd.to_datetime(G["date"]).dt.date
gate = dict(zip(G.date, G.OPN60.astype(bool)))
T["ds"] = T.date.astype(str)
T["gate"] = T.date.map(gate)
assert T.gate.notna().all(), T[T.gate.isna()].ds.unique()[:5]
T = T.merge(R.rename(columns={"mean": "rnd"})[["date", "tod", "geom", "rnd"]], on=["date", "tod", "geom"], how="left")
T["ex"] = T.r - T.rnd
def split(d): return np.where(d < "2026-01-01", "TRAIN", np.where(d <= "2026-10-05", "VALID", "FWD"))
T["sp"] = split(T.ds)
alld = sorted(T.date.unique()); ngate = sum(gate.get(d, False) for d in alld)
def stats(x, col="r"):
    if not len(x): return dict(n=0)
    g = x.groupby("date")[col].agg(["sum", "size", "mean"])
    mu = x[col].mean(); se = np.sqrt(((g["sum"] - g["size"] * mu) ** 2).sum()) / len(x)
    s = g["sum"].sort_values(ascending=False)
    wo1 = (x[col].sum() - s.iloc[0]) / (len(x) - g.loc[s.index[0], "size"]) if len(g) > 1 else np.nan
    wo2 = (x[col].sum() - s.iloc[:2].sum()) / (len(x) - g.loc[s.index[:2], "size"].sum()) if len(g) > 2 else np.nan
    return dict(n=len(x), days=len(g), per_day=len(x) / len(g), avg=mu, wo_best=wo1, wo_top2=wo2,
                best_share=s.iloc[0] / x[col].sum() if x[col].sum() > 0 else np.nan, day_t=mu / se if se > 0 else np.nan,
                green=(g["sum"] > 0).mean(), total=x[col].sum())
rows = []
for (k, geom), x in T.groupby(["setup", "geom"]):
    on, off = x[x.gate], x[~x.gate]
    for lab, y in (("ON", on), ("OFF", x), ("NOT", off)):
        r = dict(setup=k, geom=geom, gate=lab, **stats(y))
        r["ex_avg"] = y.ex.mean(); r["ex_t"] = stats(y, "ex").get("day_t")
        for sp in ("TRAIN", "VALID", "FWD"):
            z = y[y.sp == sp]; r[f"{sp}_n"] = len(z); r[f"{sp}_avg"] = z.r.mean() if len(z) else np.nan; r[f"{sp}_days"] = z.date.nunique()
        tc = y[(y.ds >= "2025-10-01") & (y.ds <= "2026-11-04")]; r["T1check_n"] = len(tc); r["T1check_avg"] = tc.r.mean() if len(tc) else np.nan
        rows.append(r)
S = pd.DataFrame(rows)
# gated vs ungated-other-days difference, Welch over day means
def welch(a, b):
    return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)) if len(a) > 2 and len(b) > 2 else np.nan
d = []
for (k, geom), x in T.groupby(["setup", "geom"]):
    a = x[x.gate].groupby("date").r.mean(); b = x[~x.gate].groupby("date").r.mean()
    d.append(dict(setup=k, geom=geom, diff_daymean=a.mean() - b.mean(), welch_t=welch(a, b),
                  TRAIN_diff=x[x.gate & (x.sp == "TRAIN")].r.mean() - x[~x.gate & (x.sp == "TRAIN")].r.mean(),
                  VALID_diff=x[x.gate & (x.sp == "VALID")].r.mean() - x[~x.gate & (x.sp == "VALID")].r.mean()))
Dd = pd.DataFrame(d)
S = S.merge(Dd, on=["setup", "geom"])
on = S.gate == "ON"
S["finalist"] = on & (S.avg > 0) & (S.wo_best > 0) & (S.TRAIN_diff > 0) & (S.VALID_diff > 0) & (S.ex_avg > 0) & (S.day_t >= 2.52)
S["lead"] = on & (S.avg > 0) & (S.wo_best > 0) & (S.TRAIN_diff > 0) & (S.VALID_diff > 0) & (S.ex_avg > 0) & ~S.finalist
S["really_bad"] = ((S.avg <= -0.05) & (S.day_t <= -2)) | ((S.TRAIN_avg < -0.03) & (S.VALID_avg < -0.03) & (S.FWD_avg < -0.03))
S["tierA_T1"] = (S.avg >= -0.0383) & (S.wo_best >= -0.0674) & (S.T1check_n >= 20) & (S.T1check_avg >= -0.0464)
S.to_csv(f"{W}/results.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
print("sessions", len(alld), "gate days", ngate)
print(S[["setup","geom","gate","n","days","per_day","avg","wo_best","wo_top2","best_share","day_t","green","ex_avg","ex_t","TRAIN_avg","VALID_avg","FWD_avg","FWD_n","diff_daymean","welch_t","finalist","lead","really_bad","tierA_T1"]].round(3).to_string())
# random baseline on gate days vs all
R["gate"] = R.date.map(gate)
print(R.groupby(["geom", "gate"])["mean"].mean().round(4))
