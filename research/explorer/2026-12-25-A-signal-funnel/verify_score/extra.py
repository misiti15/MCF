"""VERIFIER 1 extra checks: spread charge realism, exit-time spread, rule 19 / rule 21 pairs, delayed rows, MDE, L3 family."""
import json, numpy as np, pandas as pd, sys
from scipy import stats, optimize
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import myyard as Y
T = Y.T + "ver1/"; r = pd.read_pickle(T + "joined.pkl"); full = pd.read_pickle(T + "my.pkl")
E = {}
def S(m):
    m = pd.Series(m).dropna(); n = len(m); se = m.std() / np.sqrt(n); t = m.mean() / se
    return dict(sess=n, mean=round(m.mean(), 4), t=round(t, 2), p=round(2 * stats.t.sf(abs(t), n - 1), 4))
def sd(d, c): 
    x = d.groupby(["day", "symbol"])[c].mean(); n = x.groupby("day").size(); return x.groupby("day").mean()[n >= 5]
ok = r[r.arena & (r.status == "ok")].copy(); ok["risk"] = (ok.ref - ok.stop).abs()
big = ok[(ok.gate == "TAKEN") & ((ok.gross - ok.r_gross).abs() > 1e-3) | (ok.gate == "TAKEN") & (ok.r - ok.r_yard).abs().gt(.01)]
print(big[["oid", "why", "exit_reason_y", "lx", "r", "r_yard", "live"]].to_string())
# 1. does Live pay the quoted half spread? regress (yardstick with no spread minus Live) on the charge, taken rows
tk = ok[(ok.gate == "TAKEN") & ok.live.notna() & ok.own.notna()].copy()
hs = tk.own / 2e4; tk["charge"] = (hs * tk.fill + np.where(tk.why == "target", 0, hs * tk.ex)) / tk.risk
tk["nos"] = tk.r + tk.charge; tk["gap"] = tk.nos - tk.live
for lab, d in (("all taken", tk), ("15-30 bps", tk[tk.own > 15]), ("20-30 bps", tk[tk.own > 20]), ("spread/stop .15-.25", tk[(tk.own * tk.ref / 1e4 / tk.risk).between(.15, .25)])):
    E["charge_paid " + lab] = dict(n=len(d), mean_charge=round(d.charge.mean(), 4), mean_live_shortfall=round(d.gap.mean(), 4), ratio=round(d.gap.mean() / d.charge.mean(), 2)); 
# entry side only: Live entry vs own quote mid, share of half spread paid
_, o = Y.load(); o = o[(o.kind == "main") & (o.gate == "TAKEN")]
i = o["info"].map(json.loads); o["bid"] = i.map(lambda z: z.get("bid")); o["ask"] = i.map(lambda z: z.get("ask")); o = o.dropna(subset=["bid", "ask", "entry"])
mid = (o.bid + o.ask) / 2; h = (o.ask - o.bid) / 2; o["pay"] = o.side * (o.entry - mid); o["h"] = h; o["bps"] = 2 * h / mid * 1e4
for a, b in ((0, 10), (10, 20), (20, 31)):
    d = o[o.arena & (o.bps > a) & (o.bps <= b)]; E[f"live entry vs mid, spread {a}-{b} bps"] = dict(n=len(d), median_share_of_half_spread=round((d.pay / d.h).median(), 2), mean_bps_paid=round((d.pay / d.entry * 1e4).clip(-100, 100).mean(), 2), mean_half_spread_bps=round(d.bps.mean() / 2, 2))
# 2. exit half spread from the quote nearest the exit instead of the blocked quote
q = Y.quotes(); q["m"] = q.qt.dt.hour * 60 + q.qt.dt.minute - 570; Q = {k: (v.m.to_numpy(), v.bps.to_numpy()) for k, v in q.groupby(["day", "symbol"])}
u = ok[ok.gate.isin(["SPREAD", "SPREAD-STOP", "COST"]) & (ok.tmask == 0)].copy()
def xq(z, w=15):
    a = Q.get((z.day, z.symbol)); 
    if a is None: return np.nan
    m = np.abs(a[0] - z.kx) <= w; e = a[0] > z.j + 1; m &= e
    return np.median(a[1][m]) if m.any() else np.nan
u["xb"] = [xq(z) for z in u.itertuples()]
for G, d in u.groupby("gate"):
    k = d[d.xb.notna() & (d.why != "target")]; rat = (k.xb / k.own).median()
    n = d.r + np.where(d.why == "target", 0, d.own / 2e4 * d.ex / d.risk); 
    base = n - np.where(d.why == "target", 0, d.xb.fillna(d.own) / 2e4 * d.ex / d.risk); d = d.assign(a=base, b=n - np.where(d.why == "target", 0, np.where(d.xb.notna(), d.xb, d.own * rat) / 2e4 * d.ex / d.risk), c=n)
    E["exit spread at exit " + G] = dict(rows_with_exit_quote=len(k), median_ratio_exit_to_block=round(rat, 2), replace_where_known=S(sd(d, "a")), replace_all_by_ratio=S(sd(d, "b")), entry_half_only=S(sd(d, "c")))
# break-even / p=.05-Holm fraction of the spread charge for the two EARNS gates
for G, mult in (("SPREAD", 5), ("SPREAD-STOP", 6)):
    d = u[u.gate == G]; ch = (d.own / 2e4 * d.fill + np.where(d.why == "target", 0, d.own / 2e4 * d.ex)) / d.risk
    v = {f: S(sd(d.assign(z=d.r + (1 - f) * ch), "z")) for f in (1, .9, .8, .75, .7, .6, .5, .4, .25)}
    E["share of charge at which EARNS dies " + G] = {str(f): (x["mean"], x["p"], "EARNS" if x["mean"] < 0 and x["p"] * mult < .05 else "no") for f, x in v.items()}
# 3. rule 19 (DAILY-STOP vs taken by non-stopped setups, same date / side / hour, other symbols, 5+)
ok["hr"] = pd.to_datetime(ok.ts, utc=True, format="ISO8601").dt.tz_convert("America/New_York").dt.hour
raw, _ = Y.load(); stopped = set(map(tuple, raw[raw.arena & (raw.gate == "DAILY-STOP")][["day", "strategy"]].drop_duplicates().to_numpy()))
t = ok[ok.gate == "TAKEN"]; tn = t[[(a, b) not in stopped for a, b in zip(t.day, t.setup)]]
def r19(b, t):
    g = {k: v for k, v in t.groupby(["day", "side", "hr"])}; L = []
    for z in b.itertuples():
        x = g.get((z.day, z.side, z.hr)); x = None if x is None else x[x.symbol != z.symbol]
        L.append(np.nan if x is None or len(x) < 5 else z.r - x.r.mean())
    b = b.assign(d=L); return {**S(sd(b.dropna(subset="d"), "d")), "matched": round(b.d.notna().mean(), 3)}
ds = ok[(ok.gate == "DAILY-STOP") & (ok.tmask == 0)]
E["rule19 non-stopped"] = r19(ds, tn); E["rule19 all taken"] = r19(ds, t)
# 4. rule 21 pairs within 60 minutes, same setup and day
ok["tm"] = pd.to_datetime(ok.ts, utc=True, format="ISO8601").astype("int64") / (1e9 if "ns" in str(pd.to_datetime(ok.ts, utc=True, format="ISO8601").dtype) else 1e6) / 60
t = ok[ok.gate == "TAKEN"]
for G in ("SPREAD", "SPREAD-STOP", "COST"):
    b = ok[(ok.gate == G) & (ok.tmask == 0)]; m = b.merge(t[["day", "setup", "tm", "r", "side"]], on=["day", "setup"], suffixes=("", "_t")); m = m[(m.tm - m.tm_t).abs() <= 60]; 
    x = m.groupby(["oid", "day", "symbol", "setup"]).agg(r=("r", "first"), rt=("r_t", "mean")).reset_index(); x["d"] = x.r - x.rt
    E["rule21 " + G] = {**S(sd(x, "d")), "pairs": len(m)}
# 5. delayed rows added at first block (SPREAD)
f = full[(full["kind"] == "first") & full.arena & (full.gate == "SPREAD") & (full.status == "ok")]
E["SPREAD with delayed rows"] = {**S(sd(pd.concat([ok[(ok.gate == "SPREAD") & (ok.tmask == 0)], f]), "r")), "added": len(f)}
# 6. MDE 80% power
for G in Y.SIX[:4]:
    m = sd(ok[(ok.gate == G) & (ok.tmask == 0)], "r"); n = len(m); se = m.std() / np.sqrt(n); c = stats.t.ppf(.975, n - 1)
    E["MDE " + G] = round(se * optimize.brentq(lambda d: stats.nct.sf(c, n - 1, d) + stats.nct.cdf(-c, n - 1, d) - .8, 1, 5), 3)
# 7. L3 family, all six gates pooled
l = ok[ok.gate.isin(Y.SIX) & (ok.tmask == 0) & ok.setup.str.startswith("L3")]; x = l.groupby(["day", "symbol"]).r.mean().groupby("day").mean(); E["L3 all gates"] = {**S(x), "n": len(l), "wo_best": round(x.sort_values()[:-1].mean(), 4)}
for k, v in E.items(): print(k, v)
json.dump(E, open(Y.D + "extra.json", "w"), indent=1, default=str)
