"""B8 T5/T6 map: how much of each setup's R is just the same-minute market average (c), how much is stock choice. 2-year screen and Live, never pooled.
Prereg T6 = gross / cost / c / rest. POST HOC (labelled ph_ or in the summary): unclipped c, minute baseline, look-alike peers, beta. Descriptive only.
Educational only - not financial advice."""
import json, warnings, numpy as np, pandas as pd
from lib import *
warnings.filterwarnings("ignore"); OUT = Path(__file__).parents[1] / "results"; P = Panel(); H = Path(__file__).parents
D_ = P.days; main = np.array([d <= MAIN_END for d in D_]); live = ~main; FULL = np.asarray(P.a["m_full"])
E_ = np.isin(P.syms, list(etfs()))
_c = {}
def ctab(r, clip):
    """same-minute mean table (slot) and its minute-of-day baseline over the kept days of each window"""
    k = (r.side, r.geom, r.adv, clip)
    if k not in _c:
        v = np.asarray(P.a[f"g_{r.side}_{r.geom}"], np.float32); ok = np.isfinite(v) & (P.adv >= r.adv) & FULL; v = np.clip(v, -3, 3) if clip else v
        n = np.bincount(P.slot[ok], minlength=P.n_days * 63); c = np.bincount(P.slot[ok], v[ok], minlength=P.n_days * 63) / n; _c[k] = c
    return _c[k]
def peers(r, idx, fire, clip=False):
    """means over look-alikes of the same minute that did not fire: (a) same volatility fifth, (b) same volatility third x same third of move since the open, (c) HV1X: its own ETF list"""
    need = np.zeros(P.n_days * 63, bool); need[P.slot[idx]] = True
    s = np.flatnonzero(need[P.slot] & (P.adv >= r.adv) & FULL); g = np.asarray(P.a[f"g_{r.side}_{r.geom}"][s], float); fin = np.isfinite(g); s, g = s[fin], g[fin]; g = np.clip(g, -3, 3) if clip else g
    sl = P.slot[s]; pr = lambda x: pd.Series(np.nan_to_num(np.asarray(x[s], float))).groupby(sl).rank(pct=True).to_numpy()
    a, f = pr(P.a["atr_d_pct"]), pr(P.a["fromOpen_atr"]); ok = ~np.asarray(P.a[fire][s]); pos = np.searchsorted(s, idx); hit = s[np.minimum(pos, len(s) - 1)] == idx; out = []
    for code in (np.minimum((a * 5).astype(int), 4), np.minimum((a * 3).astype(int), 2) * 3 + np.minimum((f * 3).astype(int), 2)) + ((E_[P.sym[s]].astype(int),) if r.geom == "t05s1c" else ()):
        k = sl * 10 + code; n = np.bincount(k[ok], minlength=P.n_days * 630); m = np.bincount(k[ok], g[ok], minlength=P.n_days * 630) / n; m[n < (3 if len(out) == 2 else 5)] = np.nan
        out.append(np.where(hit, m[k[np.minimum(pos, len(s) - 1)]], np.nan))
    return out
tr = pd.read_csv(H[2] / "2026-12-24-A-seat-use/data/trades.csv.gz"); tr = tr[tr.date <= "2026-12-23"]; tr["k"] = tr.setup + "|" + tr.symbol + "|" + tr.entry_time.str[:16]; tr = tr.drop_duplicates("k")
e = pd.to_datetime(tr.entry_time); tr["bar"] = ((e.dt.hour * 60 + e.dt.minute) // 5 * 5 - 590) // 5; TOP = json.load(open(H[4] / "docs/live/c20.json"))["top_c20"]
dk = {d: i for i, d in enumerate(D_)}; sk = {s: i for i, s in enumerate(P.syms)}; ix = np.flatnonzero(live[P.day]); cd = P.sym[ix].astype(np.int64) * 10**6 + P.slot[ix]; o = np.argsort(cd); cd, ix = cd[o], ix[o]
def find(q): j = np.clip(np.searchsorted(cd, q), 0, len(cd) - 1); return np.where(cd[j] == q, ix[j], -1)
T, al, unm = [], [], []
for rank, key, fam, *_ in SU.S:
    r = rule(key); fire = "m_" + (key if key in HAND else str(rank)); x = tr[tr.setup == TOP[rank - 1]]
    q = (x.symbol.map(sk) * 10**6 + x.date.map(dk) * 63 + x.bar).fillna(-1).astype(np.int64).to_numpy(); m = find(q)
    # all Live trades, matched or not: only date and minute are needed for c
    sl = x.date.map(dk).to_numpy(float) * 63 + x.bar.to_numpy(); okb = np.isfinite(sl) & (x.bar.to_numpy() >= 0) & (x.bar.to_numpy() < 63); cu = np.full(len(x), np.nan); cu[okb] = ctab(r, False)[sl[okb].astype(int)]
    unm.append(pd.DataFrame(dict(rank=rank, fam=fam, day=x.date.map(dk).to_numpy(), net=x.r.to_numpy() * (.5 if r.geom == "t1s05" else 1.), c=cu, matched=m >= 0)))
    if rank in SU.NOT_TESTABLE: continue
    for sh in (-1, 0, 1):
        ms = find(q + sh); h = ms >= 0; al.append(pd.DataFrame(dict(sh=sh, live=x.r.to_numpy()[h], g=np.asarray(P.a[f"g_{r.side}_{r.geom}"][ms[h]], float))))
    _, full = P.trades(rank, key); two = full[main[P.day[full]]]; h = m >= 0; h[h] = P.keep[P.day[m[h]]] & FULL[m[h]]; lv = m[h]
    for src, idx in (("2-year screen", two), ("Live", lv)):
        if not len(idx): continue
        g = np.asarray(P.a[f"g_{r.side}_{r.geom}"][idx], float); g[~np.isfinite(g)] = np.nan; net = P.net(r, idx); d = pd.DataFrame(dict(src=src, rank=rank, key=key, fam=fam, side=r.side, geom=r.geom, day=P.day[idx], cost=g - net, screen_net=net, screen_gross=g))
        u = .5 if r.geom == "t1s05" else 1.   # Live R counts in stop distances: a half-size stop is 0.5 panel R (1R = 0.25 ATR)
        d["gross"] = g if src != "Live" else x.r.to_numpy()[h] * u + d.cost.to_numpy(); d["net"] = d.gross - d.cost; s = P.slot[idx]
        for cl, nm in ((True, "c_clip"), (False, "c")): d[nm] = ctab(r, cl)[s]
        c = ctab(r, False).reshape(P.n_days, 63); w = P.keep & (live if src == "Live" else main); d["base"] = np.nanmean(c[w], 0)[P.bar[idx]]
        srt = np.argsort(idx, kind="stable"); un, inv = np.unique(idx, return_inverse=True); pp = peers(r, un, fire); d["vol"], d["look"] = pp[0][inv], pp[1][inv]
        if key == "HV1X": e_ = pp[2][inv]; d["c"] = np.where(np.isfinite(e_), e_, d.c); pc = peers(r, un, fire, True)[2][inv]; d["c_clip"] = np.where(np.isfinite(pc), pc, d.c_clip)   # prereg: own ETF list
        T.append(d.dropna(subset=["gross", "cost", "c"]))
T = pd.concat(T, ignore_index=True); T["rest"] = T.gross - T.c; T["net_ex"] = T.net - T.c; T["timing"] = T.c - T.base; T["rest_clip"] = T.gross.clip(-3, 3) - T.c_clip
rows = []
for (src, rank), d in T.groupby(["src", "rank"], sort=False):
    w = dict(source=src, rank=rank, key=d.key.iloc[0], fam=d.fam.iloc[0], side=d.side.iloc[0], geom=d.geom.iloc[0], n=len(d), days=d.day.nunique())
    for k in ("gross", "cost", "c", "rest", "net", "net_ex"): m_, _, t_, *_ = tmean(d[k], d.day); w[k] = m_; w[k + "_t"] = t_
    for k in ("net", "c", "rest"): z = oneday(d[k], d.day); w[k + "_wo_best"] = z["wo_best"]; w[k + "_best_share"] = z["best_share"]
    w["market_share_of_gross"] = w["c"] / w["gross"] if w["gross"] > 0 else np.nan
    w.update(c_clipped_prereg=d.c_clip.mean(), rest_clipped_prereg=d.rest_clip.mean(), rest_clipped_t=tmean(d.rest_clip, d.day)[2], ph_minute_baseline=d.base.mean(), ph_timing=d.timing.mean())
    for k in ("vol", "look"): q = d.dropna(subset=[k]); w[f"ph_{k}_share_covered"] = len(q) / len(d); w[f"ph_c_same"], w[f"ph_{k}_peers"] = q.c.mean(), q[k].mean(); w[f"ph_{k}_minus_c"] = (q[k] - q.c).mean(); w[f"ph_rest_vs_{k}"], _, w[f"ph_rest_vs_{k}_t"], *_ = tmean(q.gross - q[k], q.day)
    w.pop("ph_c_same"); w["ph_beta"], _, w["ph_beta_t"], *_ = slope(d.gross, d.c, d.day); w["screen_gross_same_rows"] = d.screen_gross.mean(); rows.append(w)
F = pd.DataFrame(rows); F.to_csv(OUT / "t6_map.csv", index=False)
def pool(d, k, by):
    """weighted mean with day-clustered t; by = setup (equal weight) or trade"""
    d = d.dropna(subset=[k]); w = 1 / d.groupby("rank")["day"].transform("size") / d["rank"].nunique() if by == "setup" else pd.Series(1 / len(d), d.index)
    mu = (w * d[k]).sum(); dm = d[k] - (d.groupby("rank")[k].transform("mean") if by == "setup" else mu); s = (w * dm).groupby(d.day).sum(); G = len(s); se = np.sqrt((s ** 2).sum() * G / (G - 1)); tot = (w * d[k]).groupby(d.day).sum()
    return dict(avg=round(mu, 4), se=round(se, 4), t=round(mu / se, 2), wo_best=round(((mu - tot.max()) / (1 - w[d.day == tot.idxmax()].sum())), 4), best_share=round(tot.max() / mu, 2) if mu > 0 else None)
S = {}
for src, d in T.groupby("src"):
    S[src] = {by: {k: pool(d, k, by) for k in ("gross", "cost", "c", "timing", "base", "rest", "net", "net_ex", "c_clip", "rest_clip", "screen_gross")} for by in ("setup", "trade")}
    S[src]["n"], S[src]["days"] = len(d), int(d.day.nunique())
    for k in ("vol", "look"):
        q = d.dropna(subset=[k]).assign(diff=lambda v: v[k] - v.c, r2=lambda v: v.gross - v[k], n2=lambda v: v.net - v[k]); S[src]["peers_" + k] = dict(covered=len(q) / len(d), **{f"{by}_{z}": pool(q, z, by) for by in ("setup", "trade") for z in ("c", "diff", "r2", "n2")})
    rb = np.random.default_rng(7); u, i = np.unique(d.day, return_inverse=True); Wm = rb.multinomial(len(u), np.ones(len(u)) / len(u), 2000); q = d.assign(w=1 / d.groupby("rank").day.transform("size") / d["rank"].nunique())
    ms = {k: Wm @ np.bincount(i, q.w * q[k], minlength=len(u)) for k in ("c", "gross", "net", "net_ex")}; S[src]["market_share_of_gross_90pct_setup_w"] = np.nanquantile(np.where(ms["gross"] > 0, ms["c"] / ms["gross"], np.nan), [.05, .5, .95]).round(2).tolist()
    S[src]["corr_day_net_vs_c"] = float(np.corrcoef(np.bincount(i, q.w * q.net), np.bincount(i, q.w * q.c))[0, 1])
    q = d.groupby("rank")[["gross", "c", "rest", "net", "net_ex"]].mean(); S[src]["counts"] = dict(setups=len(q), net_pos=int((q.net > 0).sum()), net_ex_pos=int((q.net_ex > 0).sum()), rest_pos=int((q.rest > 0).sum()), c_pos=int((q.c > 0).sum()), c_bigger_than_rest=int((q.c > q.rest).sum())); S[src]["corr_live_rank_part"] = q.corr().net.round(2).to_dict()
    z = d.assign(g2=d.gross - d.groupby("rank").gross.transform("mean"), c2=d.c - d.groupby("rank").c.transform("mean")); S[src]["beta"] = [round(v, 3) for v in slope(z.g2, z.c2, z.day)[:3]]
    S[src]["fam"] = {f: dict(setups=int(q["rank"].nunique()), n=len(q), **{k: pool(q, k, "setup") for k in ("gross", "c", "rest", "net", "net_ex")}) for f, q in d.groupby("fam")}
    S[src]["side"] = {f: dict(setups=int(q["rank"].nunique()), n=len(q), **{k: pool(q, k, "setup") for k in ("gross", "c", "rest", "net")}) for f, q in d.groupby("side")}
    # do the families differ? Wald test on setup-level rests: between-family spread vs day-clustered noise (joint wild bootstrap by day)
    ids = sorted(d["rank"].unique()); fm = d.groupby("rank").fam.first()[ids]; M = np.zeros((P.n_days, len(ids))); mu = {k: d.groupby("rank")[k].mean()[ids].to_numpy() for k in ("rest", "c")}; W = np.random.default_rng(5).choice([-1., 1.], (5000, P.n_days))
    for k in ("rest", "c"):
        for j, i in enumerate(ids): q = d[d["rank"] == i]; M[:, j] = np.bincount(q.day, q[k] - q[k].mean(), minlength=P.n_days) / len(q)
        sd = np.sqrt((M ** 2).sum(0)); fs = fm.unique(); A = np.array([(fm == f).to_numpy() / (fm == f).sum() for f in fs]); vb = 1 / ((A @ M.T) ** 2).sum(1)
        q_ = lambda m: (vb * (m @ A.T - ((m @ A.T) * vb).sum(-1, keepdims=True) / vb.sum()) ** 2).sum(-1); ob = q_(mu[k][None])[0]; S[src][f"families_differ_{k}_p"] = float((1 + (q_(W @ M) >= ob).sum()) / 5001)
U = pd.concat(unm); U = U[U.c.notna()]; U["net_ex"] = U.net - U.c; A = pd.concat(al).dropna()
S["Live_all_trades_incl_unmatched"] = {by: {k: pool(U[U["rank"] != 21], k, by) for k in ("net", "c", "net_ex")} for by in ("setup", "trade")}; S["Live_all_trades_incl_unmatched"]["n"] = int((U["rank"] != 21).sum())
S["Live_by_matched"] = U[U["rank"] != 21].groupby("matched")[["net", "c", "net_ex"]].agg(["mean", "size"]).round(4).to_dict().__repr__(); q = U[U["rank"] == 21]; S["CWT09_live_approx_hold_c"] = dict(n=len(q), net=oneday(q.net, q.day), c=q.c.mean())
S["bar_alignment_corr"] = {int(k): [round(v.live.corr(v.g), 3), len(v)] for k, v in A.groupby("sh")}
(OUT / "t6_summary.json").write_text(json.dumps(S, indent=1, default=float)); print(json.dumps(S, indent=None, default=float).replace('"', ""))
pd.set_option("display.width", 250); print(F[["source", "rank", "key", "fam", "n", "days", "gross", "cost", "c", "c_t", "rest", "rest_t", "net", "net_t", "net_wo_best", "net_best_share", "net_ex", "net_ex_t", "c_clipped_prereg", "ph_vol_peers", "ph_look_peers", "ph_look_share_covered", "ph_rest_vs_look_t", "ph_beta", "screen_gross_same_rows"]].round(2).to_string())
