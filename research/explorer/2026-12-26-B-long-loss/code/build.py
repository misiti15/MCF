"""B15 build: Live lots + what the market, the average stock and similar stocks did in the SAME entry-to-exit window. No new simulator (ENG1-A): pure accounting on real fills and 1-minute bars.
Source: Live journals (run kind paper), Testing A-H + Setup Generator, no Graveyard. R = LR8 for every row.
Env: B15 = scratch folder with j/<branch>.db, bars/1min-*.parquet, bars/1day-*.parquet; MCF_ROOT = trunk checkout. Writes B15/lots.pkl. Prints counts and identity checks only, never averages.
Educational only - not financial advice."""
import glob, os, sqlite3, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
S = Path(os.environ["B15"]); sys.path.insert(0, os.environ["MCF_ROOT"])
from mcf.config import load_config
from mcf.costs import cost_r_lr8
A, Z = "2026-10-06", "2026-12-24"; K = 20
def lots():
    P = []; cfg = load_config()
    for f in sorted(glob.glob(str(S / "j/*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql("select t.* from trades t join runs r on r.id=t.run_id where r.kind='paper' and exit_time is not null", c); c.close()
        q["date"] = q.date.str[:10]; q = q[q.date.between(A, Z)].reset_index(drop=True); q["r"] = cost_r_lr8(q, cfg).astype(float); q["account"] = Path(f).stem.replace("mcf-data-", ""); P.append(q)
    t = pd.concat(P, ignore_index=True).rename(columns={"strategy": "setup"}); D = (t.entry - t.stop).abs(); t["D"] = D; t["gross"] = pd.to_numeric(t.pnl) / (D * t.shares.abs())
    for k in ("entry", "exit"):
        e = pd.to_datetime(t[k + "_time"], utc=True, format="mixed").dt.tz_convert("America/New_York"); t[k + "_d"] = e.dt.strftime("%Y-%m-%d"); t[{"entry": "es", "exit": "xs"}[k]] = (e.dt.hour * 3600 + e.dt.minute * 60 + e.dt.second - 34200).astype(float)
    bad = t.r.isna() | ~np.isfinite(t.gross) | (t.entry_d != t.date) | (t.exit_d != t.date); print("rows", len(t), "dropped (no R / risk / not same day)", int(bad.sum())); t = t[~bad]
    # one signal copied in DIFFERENT accounts within 5 minutes = one lot (B14 rule), R averaged, first row's fill times kept
    t = t.sort_values(["setup", "side", "date", "symbol", "es"]).reset_index(drop=True); g = np.zeros(len(t), int); n = -1; prev = None; acc = set(); t0 = 0
    for i, (k, s, a) in enumerate(zip(zip(t.setup, t.side, t.date, t.symbol), t.es, t.account)):
        if k != prev or s - t0 > 300 or a in acc: n += 1; prev, t0, acc = k, s, set()
        acc.add(a); g[i] = n
    t["lot"] = g; t["copies"] = t.groupby("lot").id.transform("size"); return t
def px(M, sec, j):
    """last completed 1-minute close at each time (bars that ended by then); before the first bar -> that bar's open row 0"""
    m = np.clip((sec // 60).astype(int), 0, M.shape[0] - 1); return M[m, j]
def one(a):
    d, x = a; h = pd.read_parquet(S / f"bars/1day-{d}.parquet"); h["d"] = h.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"); h = h[h.d < d].sort_values(["symbol", "ts"]); h = h[h.d >= sorted(h.d.unique())[-40:][0]]
    h["pc"] = h.groupby("symbol").close.shift(); h["tr"] = np.maximum(h.high, h.pc) - np.minimum(h.low, h.pc); h["ret"] = h.close / h.pc - 1; h["dv"] = h.close * h.volume
    spy = h[h.symbol == "SPY"].set_index("d").ret; h["m"] = h.d.map(spy); g = h.groupby("symbol"); l20 = h[g.cumcount(ascending=False) < 20].groupby("symbol"); u = pd.DataFrame(dict(n=g.size(), close=g.close.last(), last=g.d.last(), atr=l20.tr.mean(), adv=l20.dv.mean()))   # last 20 sessions before today
    q = h.dropna(subset=["ret", "m"]); q = q.assign(rm=q.ret * q.m, mm=q.m ** 2); s = q.groupby("symbol")[["ret", "m", "rm", "mm"]].mean(); u["beta"] = (s.rm - s.ret * s.m) / (s.mm - s.m ** 2); u["atrp"] = u.atr / u.close
    b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts", "open", "close"]); ts = b.ts.dt.tz_convert("America/New_York"); b["m"] = ts.dt.hour * 60 + ts.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]
    u = u[(u.n >= 30) & np.isfinite(u.beta) & (u.atrp > 0)]; pool = u[(u.adv >= 20e6) & (u.close >= 5)].index; keep = pool.union(x.symbol.unique()).union(["SPY"]); b = b[b.symbol.isin(keep)]
    C = b.pivot(index="m", columns="symbol", values="close").reindex(range(390)); O = b.sort_values("m").groupby("symbol").open.first(); cnt = C.notna().sum()
    M = np.vstack([O.reindex(C.columns).to_numpy()[None], C.ffill().to_numpy()]); sy = {s: i for i, s in enumerate(C.columns)}                 # row m = price known m minutes after 9:30
    M = np.where(np.isnan(M), np.nan, M); pool = [s for s in pool if s in sy and cnt[s] >= 60 and s != "SPY"]; pj = np.array([sy[s] for s in pool]); U = u.loc[pool]
    x = x.copy(); x["has_bars"] = x.symbol.isin(sy) & x.symbol.isin(u.index); y = x[x.has_bars]; j = y.symbol.map(sy).to_numpy(); es, xs = y.es.to_numpy(), y['xs'].to_numpy()
    own0, own1 = px(M, es, j), px(M, xs, j); R = own1 / own0 - 1; w = (y.entry / y.D).to_numpy() * y.side.to_numpy(); me = np.clip((es // 60).astype(int), 0, 390); mx = np.clip((xs // 60).astype(int), 0, 390)
    P0 = M[:, pj]; ret = P0[mx] / P0[me] - 1; spyr = M[mx, sy["SPY"]] / M[me, sy["SPY"]] - 1
    V = u.loc[y.symbol]; z = lambda f, v: (f(v) - f(U).mean()) / f(U).std(); F = [lambda q: np.log(q.atrp), lambda q: np.log(q.adv), lambda q: q.beta.clip(-4, 6)]
    dist = sum((z(f, V).to_numpy()[:, None] - z(f, U).to_numpy()[None]) ** 2 for f in F); own = j[:, None] == pj[None]; dist[own] = np.inf; bad = ~np.isfinite(ret); dist[bad] = np.inf
    mean = lambda D_: (lambda o: (np.take_along_axis(ret, o, 1).mean(1), np.sqrt(np.take_along_axis(D_, o, 1)).max(1), o))(np.argpartition(D_, K, 1)[:, :K])
    sim, far, _ = mean(dist)
    # state match: also today's move since the open and over the last 30 minutes, both in daily ATRs, known at entry
    at = U.atrp.to_numpy(); s1 = (P0[me] / P0[0] - 1) / at; s2 = (P0[me] / P0[np.maximum(me - 30, 0)] - 1) / at; oa = V.atrp.to_numpy(); o1 = (own0 / M[0, j] - 1) / oa; o2 = (own0 / M[np.maximum(me - 30, 0), j] - 1) / oa
    sd1 = np.nanstd(s1, 1)[:, None]; sd2 = np.nanstd(s2, 1)[:, None] + 1e-9; D2 = dist + ((s1 - o1[:, None]) / sd1) ** 2 + ((s2 - o2[:, None]) / sd2) ** 2; D2[~np.isfinite(D2)] = np.inf; st, far2, _ = mean(D2)
    r_all = np.where(own | bad, np.nan, ret); y = y.assign(adv=V.adv.to_numpy(), atrp=oa, beta=V.beta.to_numpy(), D_atr=(y.D / y.entry).to_numpy() / oa, since_open=o1, last30=o2, spy_since=M[me, sy["SPY"]] / M[0, sy["SPY"]] - 1, far=far, far2=far2, w=w, ret_own=R, ret_spy=spyr, ret_avg=np.nanmean(r_all, 1), ret_sim=sim, ret_state=st)
    for nm, hh in (("60", np.minimum(me + 60, 385)), ("eod", np.full(len(me), 385 if cnt["SPY"] > 300 else 205))):       # fixed holds, no exits: excess over the similar stocks, in daily ATRs
        rr = P0[hh] / P0[me] - 1; o = np.argpartition(np.where(np.isfinite(rr), dist, np.inf), K, 1)[:, :K]; y["own_" + nm] = (M[hh, j] / own0 - 1) / oa; y["sim_" + nm] = np.take_along_axis(rr, o, 1).mean(1) / oa; y["spy_" + nm] = (M[hh, sy["SPY"]] / M[me, sy["SPY"]] - 1) / oa
    y["pool"] = len(pool); return pd.concat([y, x[~x.has_bars]])
if __name__ == "__main__":
    t = lots(); days = sorted(t.date.unique()); print("account rows", len(t), "lots", t.lot.nunique(), "sessions", len(days))
    with Pool(4) as p: x = pd.concat(p.map(one, [(d, t[t.date == d]) for d in days], chunksize=1), ignore_index=True)
    # exact split of each row's R:  net = market + group + pick + fill - cost
    x["market"] = x.w * x.beta * x.ret_spy; x["group"] = x.w * x.ret_sim - x.market; x["pick"] = x.w * (x.ret_own - x.ret_sim); x["fill"] = x.gross - x.w * x.ret_own; x["cost"] = x.gross - x.r
    x["avg_stock"] = x.w * x.ret_avg; x["state"] = x.w * (x.ret_state - x.ret_sim); x["trigger"] = x.w * (x.ret_own - x.ret_state)
    num = ["r", "gross", "market", "group", "pick", "fill", "cost", "avg_stock", "state", "trigger"]; ok = x[num].notna().all(axis=1); full = x.groupby("lot")["lot"].transform("size") == ok.groupby(x.lot).transform("sum"); x["split_ok"] = ok & full
    m = x.groupby("lot")[num].mean(); u = x.sort_values(["lot", "es"]).groupby("lot").first(); u[num] = m; u["accounts"] = x.groupby("lot").account.agg(lambda v: ",".join(sorted(v))); u = u.reset_index().drop(columns=["broker_order_id"])
    e = (u.market + u.group + u.pick + u.fill - u.cost - u.r)[u.split_ok].abs().max(); print("identity error max", e); print("lots", len(u), "with full split", int(u.split_ok.sum()), "| by side", u.groupby("side").split_ok.agg(["size", "sum"]).to_dict("index")); print("pool size min/med", u.pool.min(), u.pool.median(), "| match distance q50/q90/q99", u.far.quantile([.5, .9, .99]).round(2).tolist()); print("abs fill residual q50/q90/q99 (R)", u["fill"].abs().quantile([.5, .9, .99]).round(3).tolist()); print("lots per session:", u.groupby(["date", "side"]).size().unstack().fillna(0).astype(int).T.to_string()); u.to_pickle(S / "lots.pkl")
