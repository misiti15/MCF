"""A16 T1 census: how close each Live setup-day came to the -2R daily stop. Counts only, no changed trade list. Educational only - not financial advice.
usage: PYTHONPATH=/home/user/MCF python census.py <data dir>   writes days.csv, results.json next to this file."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
D, O = Path(sys.argv[1]), Path(__file__).parent
K = ["account", "date", "strategy"]
p = pd.read_parquet(D / "paths.parquet").rename(columns={"setup": "strategy"}); s = pd.read_parquet(D / "signals.parquet").rename(columns={"day": "date"}); x = pd.read_parquet(D / "trades.parquet")
s["t"] = pd.to_datetime(s.ts, utc=True, format="ISO8601").dt.floor("s"); r = s.reason.fillna("")
NO = r"^(?:burst brake|not shortable|split-tape|position mismatch|missed|same setup|shorts disabled|halted|price below minimum|daily loss limit|scaled loss limit|shock-v|before )"
s["reach"] = ~r.str.contains(NO); s["stop"] = r.str.startswith("setup daily loss limit"); s["taken"] = s.status == "submitted"
p["both"] = (p.account != "gen") & (p.date > "2026-12-02"); p["v"] = p.closed + np.where(p.both, p.open, 0.0)
p = p.merge(s[s.reach][["account", "t"]].drop_duplicates().assign(chk=True), on=["account", "t"], how="left"); p["chk"] = p.chk.eq(True)
p["latch"] = ((p.v <= -2) & p.chk) | (p.closed <= -2)
p = p.sort_values(K + ["t"]); g = p.groupby(K)
d = x.groupby(K).agg(trades=("r_lr8", "size"), day_r=("r_lr8", "sum"))
d["low"] = g.v.min().clip(upper=0); d["last_v"] = g.v.last(); d["both"] = g.both.first()
c = p[p.v <= -2].groupby(K).first(); d["cross"] = c.t; d["cross_closed"] = c.closed.le(-2).reindex(d.index)
d["polls_under"] = p[p.v <= -2].groupby(K).size(); d["latch"] = p[p.latch].groupby(K).t.first()
w = p[p.v <= -1.5].groupby(K).t.first(); d["at15"] = w
d["fire"] = s[s.stop].groupby(K).t.min(); d["fire_open"] = s[s.stop].sort_values("t").groupby(K).reason.first().str.contains("open").reindex(d.index)
def later(ref, flag):   # own signals strictly after a reference time
    z = s[s[flag]].merge(d[ref].dropna().rename("ref").reset_index(), on=K); return z[z.t > z.ref].groupby(K).size().reindex(d.index).fillna(0).astype(int)
s["any"] = True
for n, ref, fl in [("sig_after_cross", "cross", "any"), ("reach_after_cross", "cross", "reach"), ("taken_after_cross", "cross", "taken"), ("taken_after15", "at15", "taken"), ("reach_after15", "at15", "reach")]: d[n] = later(ref, fl)
d = d.reset_index(); d["under"] = d.low <= -2; d["noticed"] = d.fire.notna()
d["near"] = (d.low <= -1.5) & (d.low > -2); d["just"] = (d.low <= -2) & (d.low > -2.5); d["edge"] = d.near | d.just
d["edge25"] = (d.low <= -1.75) & (d.low > -2.25)
d["latent"] = d.under & ~d.noticed; d["latent_latched"] = d.latent & d.latch.notna(); d["touch_only"] = d.latent & d.latch.isna()
d["gen_family"] = np.where(d.strategy.str.startswith("GEN-"), "GEN", "other")
b = d.groupby("strategy").agg(n=("trades", "sum"), k=("trades", "size")); d["tpd"] = d.strategy.map(b.n / b.k)
d["busy"] = pd.cut(d.tpd, [0, 3, 6, 10, 999], labels=["<=3", "3-6", "6-10", ">10"]).astype(str)
et = d.cross.dt.tz_convert("America/New_York"); m = et.dt.hour * 60 + et.dt.minute
d["cross_et"] = et.dt.strftime("%H:%M"); d["hour"] = pd.cut(m, [0, 659, 779, 899, 1000], labels=["before 11:00", "11:00-12:59", "13:00-14:59", "15:00-close"]).astype(object)
# [added] either leg: Live latches on V or on closed R alone, so the edge is also read on M = min(V, closed)
p["m"] = p[["v", "closed"]].min(axis=1); d = d.merge(p.groupby(K).m.min().clip(upper=0).rename("lowM").reset_index(), on=K, how="left")
d["M_under"] = d.lowM <= -2; d["M_near"] = (d.lowM <= -1.5) & (d.lowM > -2); d["M_just"] = (d.lowM <= -2) & (d.lowM > -2.5); d["M_edge"] = d.M_near | d.M_just; d["M_latent"] = d.M_under & ~d.noticed
def ci(f, sub=None):      # share with session-clustered 95% range: linearised ratio, t with sessions-1 df; bootstrap over sessions beside it
    q = d if sub is None else d[sub]; a = q.assign(_y=f[q.index].astype(float)).groupby("date")._y.agg(["sum", "size"]); y, n = a["sum"].values, a["size"].values; G = len(a); m = y.sum() / n.sum()
    se = np.sqrt(G / (G - 1) * ((y - m * n) ** 2).sum()) / n.sum(); h = stats.t.ppf(.975, G - 1) * se
    i = np.random.default_rng(16).integers(0, G, (10000, G)); bo = np.quantile(y[i].sum(1) / n[i].sum(1), [.025, .975])
    return dict(k=int(y.sum()), n=int(n.sum()), sessions=G, share=round(100 * m, 1), lo=round(100 * max(0, m - h), 1), hi=round(100 * (m + h), 1), boot=[round(100 * v, 1) for v in bo])
R = {"note": "Live paper, LR8 costs in, 12-02..12-24, Testing A-H + Setup Generator. V = closed + open R (A-H from 12-03), closed R only on 12-02 and in the Generator."}
R["denominators"] = dict(setup_days=len(d), setups=int(d.strategy.nunique()), accounts=int(d.account.nunique()), sessions=int(d.date.nunique()), trades=int(d.trades.sum()))
main = {k: d[k] for k in ["edge", "near", "just", "under", "noticed", "latent", "latent_latched", "touch_only", "edge25", "M_edge", "M_near", "M_just", "M_under", "M_latent"]}
R["shares_all"] = {k: ci(v) for k, v in main.items()}
R["shares_AH_from_1203"] = {k: ci(v, d.both) for k, v in main.items()}
R["shares_closed_only_days"] = {k: dict(k=int(v[~d.both].sum()), n=int((~d.both).sum())) for k, v in main.items()}
R["edge_without_1202_1215"] = ci(d.edge, ~d.date.isin(["2026-12-02", "2026-12-15"])); R["edge_without_1224"] = ci(d.edge, d.date != "2026-12-24")
R["noticed_but_low_above_-2"] = d[d.noticed & ~d.under][K + ["low"]].to_dict("records")
e = [-np.inf, *np.arange(-4, .01, .25)]; cut = pd.cut(d.low, e, right=True)     # (a, b]: -2.00 itself is in the fired side
bands = pd.DataFrame({"setup_days": cut.value_counts(sort=False), "noticed": d[d.noticed].groupby(cut, observed=False).size(), "A_H_from_1203": d[d.both].groupby(cut, observed=False).size()}).reset_index(names="band"); bands["band"] = bands.band.astype(str)
bands["share_pct"] = (100 * bands.setup_days / len(d)).round(1); R["bands"] = bands.to_dict("records"); R["low_exactly_0"] = int((d.low == 0).sum())
def by(c, q=d):
    a = q.groupby(c, observed=True).agg(days=("trades", "size"), setups=("strategy", "nunique"), near=("near", "sum"), just=("just", "sum"), under=("under", "sum"), noticed=("noticed", "sum"), latent=("latent", "sum")); a["edge"] = a.near + a.just; a["edge_pct"] = (100 * a.edge / a.days).round(1); a["under_pct"] = (100 * a.under / a.days).round(1)
    return a.reset_index().to_dict("records")
d["busy"] = d.busy.replace({"<=3": "1: <=3", "3-6": "2: 3-6", "6-10": "3: 6-10", ">10": "4: >10"})
for c in ["account", "date", "gen_family", "busy"]: R["by_" + c] = by(c)
R["by_family_A_H_from_1203"] = by("gen_family", d[d.both]); R["by_busy_A_H_from_1203"] = by("busy", d[d.both])
def rec(q): n = len(q); return dict(n=n, end_above_m2=int((q.day_r > -2).sum()), end_above_0=int((q.day_r > 0).sum()), last_poll_above_m2=int((q.last_v > -2).sum()), last_poll_above_0=int((q.last_v > 0).sum()), median_low=round(q.low.median(), 2) if n else None, taken_after_cross_days=int((q.taken_after_cross > 0).sum()))
U = d[d.under]; cc = U.cross_closed.astype(bool)
R["recovery"] = {"all under": rec(U), "first cross on closed R": rec(U[cc]), "first cross on open R": rec(U[~cc]), "noticed": rec(U[U.noticed]), "noticed, journal says closed": rec(U[U.noticed & U.fire_open.eq(False)]), "noticed, journal says open": rec(U[U.noticed & U.fire_open.eq(True)]),
    "latent": rec(U[U.latent]), "latent, latched": rec(U[U.latent_latched]), "touched, never checked while under": rec(U[U.touch_only]), "just fired (-2.5,-2]": rec(U[U.just]), "A-H from 12-03, closed": rec(U[cc & U.both]), "A-H from 12-03, open": rec(U[~cc & U.both]), "closed-only days (Generator, 12-02)": rec(U[~U.both]), "near miss": rec(d[d.near])}
R["recovery_ci"] = {"all under above -2 at close": ci(d.day_r > -2, d.under), "open first cross": ci(d.day_r > -2, d.under & d.cross_closed.eq(False)), "closed first cross": ci(d.day_r > -2, d.under & d.cross_closed.eq(True))}
R["split_closed_open_bands"] = {n: {str(k): int(v) for k, v in pd.cut(q.low, [-np.inf, -4, -3, -2.5, -2]).value_counts(sort=False).items()} for n, q in [("closed", U[cc]), ("open", U[~cc])]}
R["split_closed_open_noticed"] = {n: dict(under=len(q), noticed=int(q.noticed.sum()), latent=int(q.latent.sum())) for n, q in [("closed", U[cc]), ("open", U[~cc]), ("closed A-H from 12-03", U[cc & U.both]), ("open A-H from 12-03", U[~cc & U.both])]}
L = d[d.latent]
R["latent_detail"] = dict(n=len(L), no_own_signal_after=int((L.sig_after_cross == 0).sum()), own_signal_after=int((L.sig_after_cross > 0).sum()), own_reaching_signal_after=int((L.reach_after_cross > 0).sum()), own_trade_after=int((L.taken_after_cross > 0).sum()), latched=int(L.latent_latched.sum()), touch_only=int(L.touch_only.sum()), polls_under_touch_only=L[L.touch_only].polls_under.describe().round(1).to_dict(), latched_with_own_trade_after_latch=int(sum((s.taken & (s.t >= z.latch) & (s.account == z.account) & (s.date == z.date) & (s.strategy == z.strategy)).any() for z in L[L.latent_latched].itertuples())))
T = d[d.near]; R["near_detail"] = {"n": len(T), "own trade taken after first poll at -1.5 or lower": int((T.taken_after15 > 0).sum()), "own signal reaching the check after it": int((T.reach_after15 > 0).sum())}
R["first_cross_time"] = {n: {**{k: int((q.hour == k).sum()) for k in ["before 11:00", "11:00-12:59", "13:00-14:59", "15:00-close"]}, "median": q.cross_et.sort_values().iloc[len(q) // 2]} for n, q in [("all", U), ("closed", U[cc]), ("open", U[~cc]), ("noticed", U[U.noticed]), ("latent", U[U.latent]), ("just", U[U.just])]}
lag = (U[U.noticed].fire - U[U.noticed].cross).dt.total_seconds() / 60; R["minutes_first_cross_to_first_refusal"] = dict(n=int(lag.notna().sum()), same_poll=int((lag <= 0).sum()), median=round(lag.median(), 1), p90=round(lag.quantile(.9), 1), max=round(lag.max(), 1))
# repeat visitors: setup names pooled over accounts; chance benchmark [added] shuffles the flag among setup-days of the same session
def rep(f, nsim=5000):
    k = d[f].groupby("strategy").size(); rng = np.random.default_rng(16); si = pd.factorize(d.strategy)[0]; y = f.values; gi = [np.flatnonzero(d.date.values == a) for a in d.date.unique()]; S = []
    for _ in range(nsim):
        z = np.concatenate([rng.permutation(i)[:y[i].sum()] for i in gi]); h = np.bincount(si[z], minlength=si.max() + 1); S.append(((h >= 1).sum(), (h >= 2).sum(), h[h >= 2].sum(), h.max()))
    S = np.array(S); q = [np.quantile(S[:, j], [.05, .5, .95]).round(1).tolist() for j in range(4)]; o2 = int((k >= 2).sum()); hist = k.value_counts().sort_index()
    return dict(days=int(f.sum()), setups=len(k), setups_2plus=o2, days_from_repeaters=int(k[k >= 2].sum()), max=int(k.max()), histogram={int(a): int(v) for a, v in hist.items()}, chance_setups_2plus_p5_p50_p95=q[1], chance_days_from_repeaters=q[2], chance_max=q[3], p_setups_2plus=round(float((S[:, 1] >= o2).mean()), 3), top=k.sort_values(ascending=False).head(6).to_dict())
R["repeat"] = {k: rep(d[k]) for k in ["near", "edge", "under"]}
R["final_live_r_le_-2_though_low_above"] = d[(d.day_r <= -2) & ~d.under][K + ["low", "last_v", "day_r"]].round(3).to_dict("records")
R["taken_after_first_cross"] = dict(days=int((d.taken_after_cross > 0).sum()), trades=int(d.taken_after_cross.sum()), noticed=int(((d.taken_after_cross > 0) & d.noticed).sum()), latched_later_unnoticed=int(((d.taken_after_cross > 0) & d.latent_latched).sum()), touch_only=int(((d.taken_after_cross > 0) & d.touch_only).sum()))
R["configurations"] = {"planned": 1, "added": ["edge within 0.25R of -2", "A-H from 12-03 only", "without 12-02 and 12-15", "without 12-24", "either-leg low M = min(V, closed)", "chance shuffle for repeats"]}
d[K + ["trades", "day_r", "low", "lowM", "last_v", "both", "cross_et", "cross_closed", "noticed", "fire_open", "latent", "latent_latched", "touch_only", "near", "just", "taken_after_cross", "busy", "gen_family"]].round(3).to_csv(O / "days.csv", index=False)
json.dump(R, open(O / "results.json", "w"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)); print(json.dumps(R, default=str))
