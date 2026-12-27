"""B18 skeptic 3 (post hoc): NBBO half-spreads of tail stocks on shock and calm days against the plan's cost. Requests <= 300. Educational only - not financial advice."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, lib, net
P = __file__.rsplit("/", 2)[0] + "/results/"; OUT = P + "sk3_quotes.csv"
def pick():
    s = lib.sample().set_index("date"); g = np.random.default_rng(303); E = pd.read_parquet(lib.D + "/elig.parquet", columns=["date", "sym", "beta", "rc", "adv"]); W = {u: list(g.choice(s.index[(s.use == u) & (lib.period(s.index) != "APR25")], 30, replace=False)) for u in ("shock", "calm")}; R = []
    F = {}
    for f in glob.glob(lib.D + "/bars/*.npz"):
        for d in np.unique(np.load(f)["day"]): F[d] = f
    for u in W:
        for d in W[u]:
            z = np.load(F[d]); k = z["day"] == d; n = z["sym"][k]; c = z["x"][k][:, 1]; e = E[E.date == d].set_index("sym"); i = [a in e.index and a not in ("SPY", "QQQ") for a in n]; n, c = n[i], c[i]; b = e.beta[n].to_numpy(); m = z["x"][k][z["sym"][k] == "SPY"][0, 1]
            r = c[:, 8] / c[:, 1] - 1 - b * (m[8] / m[1] - 1); v = np.flatnonzero(np.isfinite(r)); o = v[np.argsort(r[v])]; q = max(int(len(o) * .1), 1)      # the S1 tails, 09:50-11:00
            for side, pool in (("weak", o[:q]), ("strong", o[-q:])): j = g.choice(pool); R.append((u, d, side, n[j], e.rc[n[j]], e.adv[n[j]], e.beta[n[j]]))
    return pd.DataFrame(R, columns="use date side sym rc adv beta".split())
def one(a):
    d, s, h = a; t = pd.Timestamp(f"{d} {h}", tz="America/New_York"); q = net.pages("quotes", [s], (t + pd.Timedelta(seconds=2)).isoformat(), (t + pd.Timedelta(seconds=12)).isoformat(), cap=1).get(s, [])
    q = [(x["bp"], x["ap"], pd.Timestamp(x["t"]).value) for x in q if x["bp"] > 0 and x["ap"] >= x["bp"]]
    if not q: return np.nan, 0
    b, p, ts = map(np.array, zip(*q)); w = np.diff(np.r_[ts, max((t + pd.Timedelta(seconds=12)).value, ts[-1] + 1)]).astype(float); return float((1e4 * (p - b) / (p + b) * w).sum() / w.sum()), len(q)     # time-weighted half-spread in bp of mid
if __name__ == "__main__":
    n = pd.Timestamp.now(tz="America/New_York"); assert n.dayofweek > 4 or not 565 <= n.hour * 60 + n.minute <= 965, "market hours"
    S = pick(); S = pd.concat([S.assign(at=h) for h in ("10:00", "11:00")] + [S[::2].assign(at="15:50") if False else S.groupby(["use", "date"]).nth(0).reset_index().assign(at="15:50")[S.columns.tolist() + ["at"]]], ignore_index=True)
    print("requests planned", len(S)); assert len(S) <= 300
    with ThreadPoolExecutor(4) as ex: q = list(ex.map(one, S[["date", "sym", "at"]].itertuples(index=False, name=None)))
    S["hs"], S["nq"] = zip(*q); cent = 100 / S.rc; S["plan"] = np.where(S["at"] == "15:50", np.maximum(1, cent), (1 + cent) * np.where(S["at"] == "10:00", 1.4, 1)); S["excess"] = S.hs - S.plan; S.to_csv(OUT, index=False, float_format="%.3f"); print("requests used", net.N[0], "no quote", S.hs.isna().sum())
S = pd.read_csv(OUT); S = S[S.hs.notna()]
g = S.groupby(["at", "use"]); T = pd.DataFrame(dict(n=g.size(), hs_mean=g.hs.mean(), hs_med=g.hs.median(), hs_p75=g.hs.quantile(.75), hs_max=g.hs.max(), plan=g.plan.mean(), plan_med=g.plan.median(), hs_trim=g.hs.apply(lambda v: v.clip(upper=v.quantile(.95)).mean()), above=g.apply(lambda v: (v.hs > v.plan).mean()), rc_med=g.rc.median(), adv_med=g.adv.median())); print(T.round(2).to_string())
for u in ("shock", "calm"):
    v = S[S.use == u]
    for t in ("10:00", "11:00", "15:50"): d = v[v["at"] == t]; e = d.groupby("date").excess.mean(); print(u, t, "excess over plan", round(e.mean(), 2), "+-", round(e.std() / len(e) ** .5, 2), "median", round(d.excess.median(), 2))
