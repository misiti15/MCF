"""B15 skeptic 1: independent rebuild of lots, LR8 R and the split from journals + raw bars. No import of build.py, lib15.py or mcf. Source: Live.
Prices are looked up per symbol with a binary search on bar start times (no pivot / fill-forward). LR8 cost is re-derived for EVERY row (also where the journal booked it).
Also: alternative matching (ranks, whitened, 30 peers, near-copies of the own stock barred), mid-timing prices, bar staleness. Writes B15/sk1_lots.pkl.
Educational only - not financial advice."""
import glob, os, re, sqlite3
from multiprocessing import Pool
import numpy as np, pandas as pd
B = os.environ["B15"]; NY = "America/New_York"
def lr8(r):
    """own LR8: stop max(2c,4bp), target price improvement returned, market max(1c,1bp), entry 1bp, SEC/TAF/CAT"""
    m = re.search(r"exit_parts=([^;]+)", r.meta or ""); why = (r.exit_reason or "").replace("scaled+", ""); why = "stop" if why == "breakeven" else why; P = []
    if m:
        for z in m.group(1).split(","):
            g = re.fullmatch(r"([^:]+):([-\d.e]+)@([-\d.e]+)", z.strip())
            if g: P.append((float(g[2]), float(g[3]), g[1]))
    P = P or [(float(r.shares), float(r.exit), why)]; q = float(r.shares); c = r.entry * q * 1e-4 + 5e-5 * (q + sum(p[0] for p in P))
    for n, px, y in P:
        if y == "stop": c += n * max(.02, 4e-4 * px)
        elif y == "target": c += n * max(0, r.side * (px - r.target)) if r.target == r.target and r.target is not None else 0
        elif y in ("flatten", "timestop", "scaleout", "unprotected", "spy_exit"): c += n * max(.01, 1e-4 * px)
    sold = [(q, r.entry)] if r.side == -1 else [(p[0], p[1]) for p in P]; return c + sum(a * b for a, b in sold) * 20.6e-6 + sum(min(a * .000195, 9.79) for a, _ in sold)
def journal():
    L = []
    for f in sorted(glob.glob(B + "/j/*.db")):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql("select id,symbol,strategy,side,date,entry_time,entry,stop,target,exit_time,exit,exit_reason,r_multiple,shares,pnl,pnl_adj,meta from trades where run_id in (select id from runs where kind='paper') and exit_time not null", c); q["acct"] = os.path.basename(f)[:-3]; L.append(q)
    t = pd.concat(L, ignore_index=True); t["day"] = t.date.str.slice(0, 10); t = t[(t.day >= "2026-10-06") & (t.day <= "2026-12-24")].copy(); t["D"] = (t.entry - t.stop).abs(); t["risk"] = t.D * t.shares.abs(); t["gross"] = t.pnl / t.risk
    t["mycost"] = [lr8(r) for r in t.itertuples()]; t["net_mine"] = (t.pnl - t.mycost) / t.risk; t["net"] = np.where(t.day >= "2026-11-12", t.pnl_adj / t.risk, t.net_mine)
    for k, a in (("entry", "e"), ("exit", "x")): e = pd.to_datetime(t[k + "_time"], utc=True, format="mixed").dt.tz_convert(NY); t[a + "day"] = e.dt.date.astype(str); t[a + "s"] = (e - e.dt.normalize()).dt.total_seconds() // 1 - 34200
    t = t[np.isfinite(t.gross) & np.isfinite(t.net) & (t.eday == t.day) & (t.xday == t.day)].sort_values(["strategy", "side", "day", "symbol", "es"], kind="stable")
    lot = {}; out = []; n = 0
    for r in t.itertuples():          # same signal in another account within 5 min of the first copy = one lot
        k = (r.strategy, r.side, r.day, r.symbol); o = lot.get(k)
        if o is None or r.es - o[1] > 300 or r.acct in o[2]: n += 1; o = lot[k] = [n, r.es, set()]
        o[2].add(r.acct); out.append(o[0])
    t["lot"] = out; return t.reset_index(drop=True)
def day(a):
    d, x = a; h = pd.read_parquet(f"{B}/bars/1day-{d}.parquet"); h["d"] = h.ts.dt.tz_convert(NY).dt.date.astype(str); h = h[h.d < d]; ds = np.sort(h.d.unique())[-40:]; h = h[h.d >= ds[0]]
    W = {c: h.pivot(index="d", columns="symbol", values=c) for c in ("high", "low", "close", "volume")}; S = {}; sc = W["close"]["SPY"].to_numpy()
    spd = dict(zip(W["close"].index[1:], sc[1:] / sc[:-1] - 1))
    for s in W["close"].columns:
        v = W["close"][s].to_numpy(); ok = ~np.isnan(v); v = v[ok]
        if len(v) < 30: continue
        dd = W["close"].index[ok]; hi, lo, vo = (W[c][s].to_numpy()[ok] for c in ("high", "low", "volume")); pc = np.r_[np.nan, v[:-1]]; tr = np.fmax(hi, pc) - np.fmin(lo, pc); r = v[1:] / v[:-1] - 1; m = np.array([spd.get(z, np.nan) for z in dd[1:]]); g = np.isfinite(r) & np.isfinite(m)
        be = np.cov(r[g], m[g], ddof=0)[0, 1] / np.var(m[g]); atrp = tr[-20:].mean() / v[-1]
        if np.isfinite(be) and atrp > 0: S[s] = (np.log(atrp), np.log((v * vo)[-20:].mean()), min(max(be, -4), 6), be, v[-1], (v * vo)[-20:].mean(), dict(zip(dd[1:], r)))
    b = pd.read_parquet(f"{B}/bars/1min-{d}.parquet", columns=["symbol", "ts", "open", "close"]); e = b.ts.dt.tz_convert(NY); b["m"] = e.dt.hour * 60 + e.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)].sort_values(["symbol", "m"]); bars = {s: (g.m.to_numpy(), g.close.to_numpy(), g.open.iloc[0]) for s, g in b.groupby("symbol", observed=True)}
    def P(s, k):          # price known k whole minutes after 9:30
        m, c, o = bars[s]; i = np.searchsorted(m, k, "left") - 1; return np.where(k == 0, o, np.where(i >= 0, c[np.maximum(i, 0)], np.nan))
    pool = [s for s in S if s in bars and s != "SPY" and S[s][4] >= 5 and S[s][5] >= 20e6 and len(bars[s][0]) >= 60]; F = np.array([S[s][:3] for s in pool]); mu, sd = F.mean(0), F.std(0, ddof=1); Z = (F - mu) / sd
    ke, kx = (np.clip(x[c] // 60, 0, 390).to_numpy(int) for c in ("es", "xs")); E, X = (np.array([P(s, k) for s in pool]) for k in (ke, kx)); Rk = X / E - 1; Rk1 = np.array([P(s, np.minimum(kx + 1, 390)) for s in pool]) / E - 1
    se, sx = P("SPY", ke), P("SPY", kx); idx = {s: i for i, s in enumerate(pool)}; rk = np.argsort(np.argsort(F, 0), 0) / len(pool); iv = np.linalg.inv(np.cov(rk.T)); srt = np.sort(F, 0); last = bars["SPY"][0][-1]; out = []
    dn = list(W["close"].index[1:]); T = np.array([[S[s][6].get(z, np.nan) for z in dn] for s in pool]); T = np.where(np.isfinite(T), T, 0); T = (T - T.mean(1)[:, None]) / T.std(1)[:, None]
    for i, r in enumerate(x.itertuples()):
        o = dict(lot=r.lot, id=r.id, acct=r.acct)
        if r.symbol in S and r.symbol in bars:
            f = np.array(S[r.symbol][:3]); q = ((Z - (f - mu) / sd) ** 2).sum(1); q[~np.isfinite(Rk[:, i])] = np.inf; own = idx.get(r.symbol)
            if own is not None: q[own] = np.inf
            nb = np.argsort(q)[:20]; k = np.array([ke[i], kx[i], min(ke[i] + 1, 390), min(kx[i] + 1, 390)]); p = P(r.symbol, k); w = r.side * r.entry / r.D; sim = Rk[nb, i].mean(); be = S[r.symbol][3]; mk = w * be * (sx[i] / se[i] - 1); ow = p[1] / p[0] - 1
            mid = (p[1] + p[3]) / (p[0] + p[2]) - 1; o.update(beta=be, ret_own=ow, ret_spy=sx[i] / se[i] - 1, ret_sim=sim, market=mk, group=w * sim - mk, pick=w * (ow - sim), fill=r.gross - w * ow, far=q[nb].max() ** .5, pool=len(pool), stale=kx[i] - 1 - (bars[r.symbol][0][np.maximum(np.searchsorted(bars[r.symbol][0], kx[i]) - 1, 0)]), cut=int(max(ke[i], kx[i]) > last + 1), fill_mid=r.gross - w * mid, fill_x1=r.gross - w * (p[3] / p[0] - 1), pick_x1=w * (p[3] / p[0] - 1 - Rk1[nb, i].mean()))
            u = np.array([np.searchsorted(srt[:, j], f[j]) for j in range(3)]) / len(pool); dv = rk - u; qa = np.einsum("ij,jk,ik->i", dv, iv, dv); qa[~np.isfinite(q)] = np.inf; tv = np.nan_to_num(np.array([S[r.symbol][6].get(z, 0) for z in dn])); tv = (tv - tv.mean()) / tv.std(); qa[np.abs(T @ tv / len(tv)) > .95] = np.inf; na = np.argsort(qa)[:30]; sa = Rk[na, i].mean(); o.update(pick_alt=w * (ow - sa), group_alt=w * sa - mk)
        out.append(o)
    return pd.DataFrame(out)
if __name__ == "__main__":
    t = journal(); print("rows", len(t), "lots", t.lot.nunique(), "days", t.day.nunique()); z = t[t.day >= "2026-11-12"]; e = (z.net_mine - z.net).abs(); print("own LR8 v booked (R), 11-12 on: n", len(z), "within .001:", (e < .001).mean(), "max", e.max(), "mean signed", (z.net_mine - z.net).mean()); print("r_multiple v gross max", (t.gross - t.r_multiple).abs().max())
    with Pool(3) as p: y = pd.concat(p.map(day, [(d, g) for d, g in t.groupby("day")], chunksize=1))
    t = t.merge(y, on=["acct", "id", "lot"], validate="1:1"); t["cost"] = t.gross - t.net; t["trading"] = t["fill"] - t.cost; t["trading_mid"] = t.fill_mid - t.cost; t["trading_x1"] = t.fill_x1 - t.cost
    N = ["net", "net_mine", "gross", "market", "group", "pick", "fill", "cost", "trading", "trading_mid", "trading_x1", "pick_x1", "pick_alt", "group_alt"]; g = t.sort_values(["lot", "es"]).groupby("lot"); u = g.first(); u[N] = g[N].mean(); u["ok"] = g["market"].count() == g.size(); u["cut"] = g.cut.max(); u.reset_index().to_pickle(B + "/sk1_lots.pkl"); print("split lots", int(u.ok.sum()))
