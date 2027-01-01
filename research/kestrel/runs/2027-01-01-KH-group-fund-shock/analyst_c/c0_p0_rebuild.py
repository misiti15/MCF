"""KH-15 analyst C: independent rebuild of the DEV-score P0 (own M0 scores from frozen/m0_devfit.json, own bins, own
pandas-merge matcher) and the matched pairs used by C2 / C4.  Educational only - not financial advice."""
import json, numpy as np, pandas as pd
from common import *

m0 = json.load(open(f"{RUN}/frozen/m0_devfit.json"))
print("m0 keys", list(m0.keys()))
PRC = [c + "_pr" for c in PR16]
feat = m0.get("features") or m0.get("cols") or PRC
assert [f.replace("_pr", "") for f in feat] == PR16, feat
coef, icpt = np.asarray(m0["coef"], float).ravel(), float(np.ravel(m0["intercept"])[0])


def score(df):
    return 1 / (1 + np.exp(-(df[PRC].to_numpy(float) @ coef + icpt)))


def bins(df):
    z = df.z1.to_numpy(float)
    zb = (z >= 1).astype(int) + (z >= 2) + (z >= 3)
    r = np.minimum(np.floor(df.rng_30_pr.to_numpy(float) * 3).astype(int), 2)
    v = np.minimum(np.floor(df.rvol_sofar_pr.to_numpy(float) * 3).astype(int), 2)
    return zb * 9 + r * 3 + v


u = p0_units(PRC + ["z1", "has_sigma", "m0", "bin", "n_cand", "n_ranked", "n_y1"])
assert u.has_sigma.all()
u["m0c"], u["binc"] = score(u), bins(u)
print("units", len(u), "sessions", u.session.nunique(), "events", u.event_id.nunique(),
      "| my m0 vs builder max abs diff", float(np.abs(u.m0c - u.m0).max()), "| bin mismatches", int((u.binc != u.bin).sum()))
p = rd("pool15_dev", ["session", "t", "symbol", "group", "pool_ok", "has_sigma", "y", "z1"] + PRC)
p = p[p.pool_ok & p.has_sigma].copy()
p["m0c"], p["binc"] = score(p), bins(p)
p = p.drop(columns=PRC)
u["uid"] = np.arange(len(u))
mg = u[["uid", "session", "t", "binc", "group", "symbol", "m0c"]].merge(
    p[["session", "t", "binc", "group", "symbol", "m0c", "y"]].rename(
        columns={"group": "cgroup", "symbol": "ctl_symbol", "m0c": "cm0", "y": "cy"}), on=["session", "t", "binc"])
mg = mg[(mg.cgroup != mg.group) & (mg.ctl_symbol != mg.symbol)]
mg["d"] = (mg.m0c - mg.cm0).abs()
mg = mg.sort_values(["uid", "d", "ctl_symbol"], kind="stable")
mg["ctl_rank"] = mg.groupby("uid").cumcount() + 1
pairs = mg[mg.ctl_rank <= 5]
cm = pairs.groupby("uid").cy.mean()
u["ctl_y"] = u.uid.map(cm)
print("units without a control", int(u.ctl_y.isna().sum()), f"{u.ctl_y.isna().mean():.2%}", "| builder n_cand==0:", int((u.n_cand == 0).sum()))
# compare with the builder's convenience pairs
b = rd("ctrl15_dev")
b = b[(b.tag_kind == "fund_only")].merge(u[["session", "t", "event_id", "group", "symbol", "uid"]], on=["session", "t", "event_id", "group", "symbol"])
a = set(zip(pairs.uid, pairs.ctl_symbol)); bb = set(zip(b.uid, b.ctl_symbol))
print("pairs mine", len(a), "builder", len(bb), "common", len(a & bb))
m = u.dropna(subset=["ctl_y"]).copy()
m["d"] = m.y.astype(float) - m.ctl_y
ps = m.groupby("session").agg(d=("d", "mean"), hit=("y", "mean"), ctl=("ctl_y", "mean"), n=("d", "size"))
st = sess_stats(ps.d * 100, n=len(m), label="P0 rebuild (DEV-score)")
st.update(hit_rate_units=float(m.y.mean() * 100), hit_rate_controls=float(m.ctl_y.mean() * 100),
          ratio=float(m.y.mean() / m.ctl_y.mean()), base_rate=float((u.n_y1 / u.n_ranked).mean() * 100),
          sess_mean_hit=float(ps.hit.mean() * 100), sess_mean_ctl=float(ps.ctl.mean() * 100))
st["mde_141_sessions_80pct_bar2.15"] = (2.15 + 0.84) * st["sd"] / np.sqrt(141)
st["mde_dev_sessions"] = (2.15 + 0.84) * st["sd"] / np.sqrt(st["sessions"])
print(json.dumps(st, indent=1))
# width: events / tagged rows / unique names / hits a session
w = u.groupby("session").agg(events=("event_id", "nunique"), rows=("uid", "size"), names=("symbol", "nunique"), hits=("y", "sum"))
hn = u[u.y].groupby("session").symbol.nunique().reindex(w.index).fillna(0)
w["hit_names"] = hn
print(w.describe().loc[["mean", "50%"]].round(2))
st["width"] = {k: {"mean": float(w[k].mean()), "median": float(w[k].median())} for k in w}
bg = []
for g, x in m.groupby("group"):
    q = x.groupby("session").d.mean() * 100
    r = sess_stats(q, n=len(x), label=f"P0 rebuild {g} (breakdown of row 1, analyst B owns G rows)")
    r.update(hit=float(x.y.mean() * 100), ctl=float(x.ctl_y.mean() * 100)); bg.append(r)
save("c0_p0_rebuild.json", {"p0": st, "by_group": bg})
pd.DataFrame(bg).round(3).to_csv(f"{HERE}/c0_p0_by_group.csv", index=False)
print(pd.DataFrame(bg)[["cell", "n", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t", "hit", "ctl"]].round(2).to_string())
pairs[["uid", "ctl_symbol", "ctl_rank", "d"]].merge(u[["uid", "session", "t", "event_id", "group", "symbol"]], on="uid").to_parquet(f"{S}/analyst_c_pairs_dev.parquet")
