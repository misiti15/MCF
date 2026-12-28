"""I1 / T3 Live: does the VWAP reading at entry separate winners from losers in OUR trades? PREREG.md section T3. Source: Live (run kind "paper"), LR8 costs in.
usage: t3_live.py features|test JOURNALS LIVE1 SCRATCH RESULTS     (features writes SCRATCH/t3_trades.pkl; test reads it + RESULTS/t3_live_rules.csv)
Reading at entry: 1-min SIP bars of that day whose minute had ENDED by signal_time. 3-min readings use complete 3-min bars only. Report only: no gate, no filter. Educational only - not financial advice."""
import glob, sqlite3, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, "/home/user/MCF"); warnings.simplefilter("ignore")
MODE, J, L1, SC, RES = sys.argv[1], *map(Path, sys.argv[2:6]); A, Z, ERA = "2026-10-06", "2026-12-24", "2026-12-02"
NAME = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E", "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator", "mcf-data-graveyard": "Graveyard"}
VARS = ["v_sd", "v_datr", "v_slope5", "v_side", "v_cross", "v_width"]; SIGNED = VARS[:4]

def trades():
    from mcf.config import load_config
    from mcf.costs import with_cost_r
    cfg = load_config(); P = []
    for f in sorted(glob.glob(str(J / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql("select t.* from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null", c); c.close(); q = with_cost_r(q, cfg); q["account"] = NAME[Path(f).stem]; P.append(q)
    t = pd.concat(P, ignore_index=True).rename(columns={"strategy": "setup", "r_multiple": "r"}); t["date"] = t.date.str[:10]; t = t[t.date.between(A, Z)]
    t["sig"] = pd.to_datetime(t.signal_time, utc=True, format="mixed"); t["r"] = pd.to_numeric(t.r, errors="coerce"); print("Live closed trades", len(t), "no R:", int((~np.isfinite(t.r)).sum())); return t[["account", "setup", "side", "date", "symbol", "sig", "r"]].reset_index(drop=True)
def read(b, sig):
    """readings of one symbol-day at each signal time; b = its 1-min bars in time order"""
    ms = b.t.dt.tz_convert("America/New_York"); mi = (ms.dt.hour * 60 + ms.dt.minute - 570).to_numpy(); k = mi >= 0; b, mi = b[k], mi[k]; c, h, l, v = (b[x].to_numpy(float) for x in "chlv"); tp = (h + l + c) / 3; ref = tp[0]; x = tp - ref; V = v.cumsum()
    with np.errstate(all="ignore"): m = (v * x).cumsum() / V; vw = ref + m; sd = np.sqrt(np.maximum((v * x * x).cumsum() / V - m * m, 0))
    b3 = mi // 3; last = np.r_[np.flatnonzero(np.diff(b3)), len(b3) - 1]; B = b3[last]; c3, w3 = c[last], vw[last]; h3 = np.maximum.reduceat(h, np.r_[0, last[:-1] + 1]); l3 = np.minimum.reduceat(l, np.r_[0, last[:-1] + 1])
    pc = np.r_[np.nan, c3[:-1]]; tr = np.fmax(h3 - l3, np.fmax(abs(h3 - pc), abs(l3 - pc))); atr = pd.Series(tr).rolling(14, min_periods=5).mean().to_numpy(); sg = np.maximum(np.sqrt(pd.Series((np.log(c3 / pc) * 1e4) ** 2).ewm(span=60, ignore_na=True, min_periods=5).mean().to_numpy()), 1)
    s = np.sign(c3 - w3); flip = np.r_[False, (s[1:] != s[:-1]) & (s[1:] != 0)]; st = np.maximum.accumulate(np.where(np.r_[True, flip[1:]], np.arange(len(s)), 0)); run = np.arange(len(s)) - st + 1; cr = np.cumsum(flip & (B >= 6))
    end = (b.t.dt.tz_convert("UTC").dt.tz_localize(None) + pd.Timedelta(minutes=1)).to_numpy(dtype="datetime64[ns]"); e3 = (pd.Timestamp(ms.iloc[0].date(), tz="America/New_York") + pd.to_timedelta(570 + (B + 1) * 3, unit="min")).tz_convert("UTC").tz_localize(None).to_numpy(dtype="datetime64[ns]") if len(B) else []
    o = []
    for q in sig:
        i = np.searchsorted(end, q, side="right") - 1; j = np.searchsorted(e3, q, side="right") - 1
        if i < 0: o.append([np.nan] * 8); continue
        z = np.nan if not sd[i] > 0 else np.clip((c[i] - vw[i]) / sd[i], -8, 8); y = [np.nan] * 4
        if j >= 0: y = [np.clip((w3[j] - w3[j - 5]) / atr[j], -20, 20) if j >= 5 and atr[j] > 0 else np.nan, s[j] * run[j], cr[j], (sd[last[j]] / c3[j] * 1e4) / sg[j]]
        o.append([z, c[i] - vw[i], *y, (q - end[i]) / np.timedelta64(1, "s"), i + 1])
    return o
def features():
    t = trades(); D = {k: pd.read_parquet(SC / f"daily_{k}.parquet").sort_values(["symbol", "date"]) for k in ("raw", "split")}; d = D["split"].reset_index(drop=True); r = D["raw"].reset_index(drop=True); assert (d.symbol == r.symbol).all() and (d.date == r.date).all()
    pc = d.groupby("symbol").c.shift(); d["tr"] = np.fmax(d.h - d.l, np.fmax((d.h - pc).abs(), (d.l - pc).abs())); d["datr"] = d.groupby("symbol").tr.transform(lambda x: x.rolling(14, min_periods=14).mean().shift(1)); d["split_later"] = (d.c / r.c - 1).abs() > .002
    F = []
    for dt, g in t.groupby("date"):
        b = pd.read_parquet(L1 / f"{dt}.parquet"); b = b[b.symbol.isin(g.symbol)].sort_values(["symbol", "t"]); by = dict(tuple(b.groupby("symbol")))
        for s, u in g.groupby("symbol"):
            if s in by: F.append(pd.DataFrame(read(by[s].reset_index(drop=True), u.sig.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy(dtype="datetime64[ns]")), index=u.index, columns=["v_sd", "dist", *VARS[2:], "stale_s", "nbars"]))
    t = t.join(pd.concat(F)); t = t.merge(d[["symbol", "date", "datr", "split_later"]], on=["symbol", "date"], how="left"); t["v_datr"] = np.where(t.split_later.fillna(True).astype(bool), np.nan, t.dist / t.datr); t.to_pickle(SC / "t3_trades.pkl")
    print("no bars", int(t.nbars.isna().sum()), "| later split", int(t.split_later.fillna(False).sum()), "| no daily", int(t.datr.isna().sum())); print("reading age s:", t.stale_s.describe(percentiles=[.5, .9, .99]).round(1).to_dict()); print(t[VARS].describe().round(3).T.to_string())

def prep(t, x, mn=20):
    """within-setup z of the side-signed reading and centred R; setups with >= mn usable trades"""
    u = t[np.isfinite(t[x]) & np.isfinite(t.r)].copy(); u["x"] = u[x] * (u.side if x in SIGNED else 1); g = u.groupby("setup"); u = u[(g.x.transform("size") >= mn) & (g.x.transform("std") > 0)].copy(); g = u.groupby("setup")
    u["z"] = ((u.x - g.x.transform("mean")) / g.x.transform("std")).clip(-5, 5); u["rc"] = u.r - g.r.transform("mean"); pr = g.x.rank(pct=True, method="average"); u["third"] = np.where(pr <= 1 / 3, 0, np.where(pr <= 2 / 3, 1, 2)); return u
def clus(inf, day):
    d = pd.Series(inf).groupby(np.asarray(day)).sum(); G = len(d); return np.sqrt((d ** 2).sum() * G / max(G - 1, 1)), G
def slope(u):
    """OLS of R on z with setup fixed effects (z re-centred), day-clustered"""
    g = u.groupby("setup"); z = (u.z - g.z.transform("mean")).to_numpy(); r = (u.r - g.r.transform("mean")).to_numpy(); Q = z @ z; b = z @ r / Q; inf = z * (r - b * z) / Q; se, G = clus(inf, u.date); return b, se, G, pd.Series(z * r / Q).groupby(u.date.to_numpy()).sum(), inf
def auc(z, w):
    k = stats.rankdata(z); n1 = w.sum(); n0 = len(w) - n1; return (k[w].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
def row(u, **k):
    if len(u) < 50 or u.date.nunique() < 5: return dict(**k, n=len(u), days=u.date.nunique())
    b, se, G, dc, _ = slope(u); tt = b / se; p = 2 * stats.t.sf(abs(tt), G - 1); q = stats.t.ppf(.975, G - 1); hi, lo = u[u.third == 2], u[u.third == 0]; D = hi.r.mean() - lo.r.mean()
    inf = np.where(u.third == 2, (u.r - hi.r.mean()) / len(hi), 0) - np.where(u.third == 0, (u.r - lo.r.mean()) / len(lo), 0); sd, _ = clus(inf, u.date); c = (hi.groupby("date").r.sum() / len(hi)).sub(lo.groupby("date").r.sum() / len(lo), fill_value=0); s = np.sign(D) or 1; bd = (c * s).idxmax(); wo = hi[hi.date != bd].r.mean() - lo[lo.date != bd].r.mean()
    z, w, dy = u.z.to_numpy(), (u.r > 0).to_numpy(), u.date.to_numpy(); a = auc(z, w); jk = np.array([auc(z[dy != d], w[dy != d]) for d in np.unique(dy)]); ase = np.sqrt((G - 1) / G * ((jk - jk.mean()) ** 2).sum()); ps = u.groupby("setup").apply(lambda v: (v.z - v.z.mean()) @ v.r)
    bs = (dc * np.sign(b)).idxmax(); uw = u[u.date != bs]
    return dict(**k, n=len(u), days=G, setups=u.setup.nunique(), avgR=u.r.mean(), win=w.mean(), slope=b, se=se, t=tt, p=p, lo=b - q * se, hi=b + q * se, slope_best_day=bs, slope_best_day_share=dc[bs] / b, slope_wo_best=slope(uw)[0], mde80=(stats.t.ppf(.975, G - 1) + stats.t.ppf(.8, G - 1)) * se, mde80_holm4=(stats.t.ppf(1 - .0125 / 2, G - 1) + stats.t.ppf(.8, G - 1)) * se,
        R_low=lo.r.mean(), R_mid=u[u.third == 1].r.mean(), R_high=hi.r.mean(), high_minus_low=D, hl_lo=D - q * sd, hl_hi=D + q * sd, hl_t=D / sd, hl_best_day=bd, hl_best_share=(c * s).max() / (c * s).sum() if (c * s).sum() > 0 else np.nan, hl_wo_best=wo, x_low=lo.x.median(), x_high=hi.x.median(), auc=a, auc_lo=a - q * ase, auc_hi=a + q * ase, setups_pos=int((ps > 0).sum()), setups_neg=int((ps < 0).sum()))
def diff(u, v):
    """USES slope minus NOT slope, day-clustered jointly"""
    bu, _, _, _, iu = slope(u); bv, _, _, _, iv = slope(v); se, G = clus(np.r_[iu, -iv], np.r_[u.date, v.date]); return bu - bv, se, (bu - bv) / se, G
def test():
    t = pd.read_pickle(SC / "t3_trades.pkl"); R = pd.read_csv(RES / "t3_live_rules.csv"); t = t.merge(R[["setup", "group", "reads", "composite"]], on="setup", how="left"); t["pool"] = np.where(t.account == "Graveyard", "Live Graveyard", "Live"); t["era"] = np.where(t.date < ERA, "before 12-02", "from 12-02")
    # coverage and overlap
    o = []
    for p, g in t.groupby("pool"):
        k = g.groupby(["symbol", "date"]); a = k.account.transform("nunique"); s = k.setup.transform("nunique"); g = g.sort_values(["setup", "side", "date", "symbol", "sig"]); lot = (g.groupby(["setup", "side", "date", "symbol"]).sig.diff().dt.total_seconds() < 300) & (g.account != g.groupby(["setup", "side", "date", "symbol"]).account.shift())
        n20 = g[np.isfinite(g.v_sd)].groupby("setup").size(); o.append(dict(pool=p, trades=len(g), sessions=g.date.nunique(), setups=g.setup.nunique(), symbol_days=k.ngroups, share_symbolday_in_2plus_accounts=(a > 1).mean(), share_symbolday_in_2plus_setups=(s > 1).mean(), same_signal_copies=int(lot.sum()), no_v_sd=int(g.v_sd.isna().sum()), no_v_datr=int(g.v_datr.isna().sum()), later_split=int(g.split_later.fillna(False).sum()), unknown_rule=int((g.group == "unknown").sum()), setups_20plus=int((n20 >= 20).sum()), trades_in_20plus=int(n20[n20 >= 20].sum()), uses_trades=int((g.group == "USES").sum()), not_trades=int((g.group == "NOT").sum()), composite_trades=int(g.composite.sum())))
        t.loc[g.index[lot], "copy"] = True
    O = pd.DataFrame(o); O.to_csv(RES / "t3_live_coverage.csv", index=False); print(O.T.to_string()); M, S, DF, TH = [], [], [], []
    for p in ("Live", "Live Graveyard"):
        for x in VARS:
            U = {}
            for g in ("USES", "NOT"):
                u = prep(t[(t.pool == p) & (t.group == g)], x); U[g] = u; k = dict(source=p, reading=x, group=g, primary=x in VARS[:2] and p == "Live"); M.append(row(u, **k, config="planned"))
                for d in ("side", "era"):
                    for a, v in u.groupby(d): S.append(row(v, **k, split=d, level={1: "long", -1: "short"}.get(a, a)))
                for q, v in u.groupby("third"): TH.append(dict(**k, third=["low", "mid", "high"][q], n=len(v), days=v.date.nunique(), x_median=v.x.median(), avgR=v.r.mean(), win=(v.r > 0).mean()))
            a, se, tt, G = diff(U["USES"], U["NOT"]); DF.append(dict(source=p, reading=x, uses_minus_not=a, se=se, t=tt, days=G))
            if x in VARS[:2] and p == "Live":
                T = t[(t.pool == p)]
                for g in ("USES", "NOT"):
                    v = T[(T.group == g) & (~T.composite.astype(bool))] if g == "USES" else T[(T.group == "NOT") | T.composite.fillna(False).astype(bool)]; M.append(row(prep(v, x), source=p, reading=x, group=g, primary=False, config="[added] heat-score setups counted as NOT")); M.append(row(prep(T[(T.group == g) & T["copy"].isna()], x), source=p, reading=x, group=g, primary=False, config="[added] same-signal copies removed"))
    M = pd.DataFrame(M); i = M.index[M.primary]; pv = M.loc[i, "p"].to_numpy(); od = np.argsort(pv); h = np.empty(4); h[od] = np.minimum(1, np.maximum.accumulate(pv[od] * (4 - np.arange(4)))); M.loc[i, "p_holm4"] = h
    M.to_csv(RES / "t3_live_main.csv", index=False); pd.DataFrame(S).to_csv(RES / "t3_live_splits.csv", index=False); pd.DataFrame(DF).to_csv(RES / "t3_live_uses_minus_not.csv", index=False); pd.DataFrame(TH).to_csv(RES / "t3_live_thirds.csv", index=False)
    pd.set_option("display.width", 250); c = ["source", "reading", "group", "config", "n", "days", "setups", "avgR", "slope", "lo", "hi", "t", "p", "p_holm4", "slope_wo_best", "slope_best_day_share", "mde80", "mde80_holm4"]; print(M[c].round(4).to_string()); print(M[["source", "reading", "group", "R_low", "R_mid", "R_high", "high_minus_low", "hl_lo", "hl_hi", "hl_t", "hl_best_share", "hl_wo_best", "auc", "auc_lo", "auc_hi", "setups_pos", "setups_neg", "x_low", "x_high"]].round(3).to_string()); print(pd.DataFrame(DF).round(4).to_string()); print(pd.DataFrame(S)[["source", "reading", "group", "split", "level", "n", "days", "avgR", "slope", "lo", "hi", "t", "high_minus_low", "auc"]].round(3).to_string())
if __name__ == "__main__": features() if MODE == "features" else test()
