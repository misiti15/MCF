"""Part 1a/1c follow-up (post hoc, descriptive): thin up-day cases, plateau without its big days. Educational only - not financial advice."""
import re, itertools
from pathlib import Path
src = (Path(__file__).parent / "p1a_audit.py").read_text().split("rep, spl = [], []")[0]
exec(compile(src, str(Path(__file__).parent / "p1a_audit.py"), "exec"))
rep = pd.read_csv(OUT / "p1a_pool111.csv")
print(rep[rep.pool_id.isin(["POOL1222-152", "POOL1222-198"])][["pool_id", "ctx", "lr8_n", "lr8_avg", "up_n", "up_days", "up_avg", "up_t", "pool_up", "pool_up_n"]].to_string())
s6 = json.loads(sh[sh.pool_id == "POOL1222-006"].iloc[0].spec_json); BIG = ["2025-04-07", "2026-04-02", "2026-10-20"]; L = []
for o, x, f in itertools.product((.3, .42, .55), (1.4, 1.6, 1.8), (.25, .5, .75)):
    new = {"or_high_dist_atr": o, "range_exp": x, "spy_fo": f}
    idx = fin("holdtr", rows(dict(s6, conds=[[c[0], c[1], new[c[0]]] for c in s6["conds"]]))); r = P.r("holdtr", idx); d = P.days[day[idx]]; v = np.asarray(sp[idx]) == 1; up = P.daytype[day[idx]] == "up"
    g = pd.Series(r).groupby(d).agg(["sum", "count", "mean"]); b = g["sum"].sort_values(ascending=False)
    m = ~np.isin(d, BIG); q = lambda k: r[k].mean() if k.any() else np.nan
    L.append(dict(orh=o, rexp=x, spy_fo=f, best1=b.index[0], best2=b.index[1], n_big=int((~m).sum()), n=len(r), ex0407=q(d != BIG[0]), ex0407_up=q((d != BIG[0]) & up), ex0407_upfit=q((d != BIG[0]) & up & ~v), ex3=q(m), ex3_up=q(m & up), ex3_upvalid=q(m & up & v), day_mean=g["mean"].mean(), day_green=(g["sum"] > 0).mean()))
    if (o, x, f) == (.42, 1.6, .5): print(b.head(5).to_string(), g.loc[BIG].to_string(), "green days", (g["sum"] > 0).mean(), "n days", len(g))
L = pd.DataFrame(L); L.round(4).to_csv(OUT / "p1c_plateau006_bigdays.csv", index=False); print(L.round(3).to_string())
print({c: int((L[c] > 0).sum()) for c in ("ex0407", "ex0407_up", "ex0407_upfit", "ex3", "ex3_up", "ex3_upvalid", "day_mean")})
