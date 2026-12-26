"""Verifier T4 (own code): index-dip table and triggers, and the seven other coded setups, rebuilt from raw packs with own numpy logic (no T4 code, no live strategy classes; only the
frozen inverse-fund list for shorts). Educational only - not financial advice. usage: coded.py idx | coded.py day DAY..."""
from gates import *; from loo import priors; sys.path.insert(0, str(M)); import gzip, sqlite3
ALLD = sorted(f.name[5:15] for f in (S / "packs_all").glob("1min-*.parquet"))
def tmin(x): return x - 570 if isinstance(x, int) else int(str(x)[:2]) * 60 + int(str(x)[3:5]) - 570
def idx():
    R = []
    for d in [x for x in ALLD if x >= "2026-11-05"]:
        x = raw(d, ["SPY", "QQQ"]); B = {s: g for s, g in x.groupby("symbol")}
        for n, s, dip, by in (("IDX1-qqq100-0955-TQQQ-hold", "QQQ", 1., 25), ("IDX1-qqq100-0955-TQQQ-trail", "QQQ", 1., 25), ("IDX2-spy075-0945-3x-trail", "SPY", .75, 15), ("IDX3-spy075-0955-3x-trail", "SPY", .75, 25), ("IDX5-spy050-0945-3x-trail", "SPY", .5, 15)):
            b = B[s]; m, h, l, c = (b[k].to_numpy() for k in ("m", "high", "low", "close")); o = b.open.iloc[0]; end = m + 1; mx = (1 - l[end <= by].min() / o) * 100; tr = ""
            if True:       # sessions before the window use the 12-02 block
                a = {"IDX1-qqq100-0955-TQQQ-hold": "explore1", "IDX1-qqq100-0955-TQQQ-trail": "livelab", "IDX2-spy075-0945-3x-trail": "testing", "IDX3-spy075-0955-3x-trail": "testingf", "IDX5-spy050-0945-3x-trail": "testinge"}[n]; p = snap(a, max(d, "2026-12-02"))["strategies"][n]
                assert p["enabled"] and p["dip_pct"] == dip and tmin(p["dip_by"]) == by and p["signal_symbol"] == s and p["trigger"] == "recovery", (d, n, p); fr, un, rf = tmin(p["entry_from"]), tmin(p["entry_until"]), p["recovery_frac"]
            if mx >= dip:
                for i in range(len(m)):
                    if fr <= end[i] <= un:
                        lo = l[:i + 1].min()
                        if c[i] >= lo + rf * (o - lo): tr = f"{(570 + m[i]) // 60:02d}:{(570 + m[i]) % 60:02d}"; break
            R.append(dict(date=d, setup=n, dip=mx, short=dip - mx, trig=tr))
    return pd.DataFrame(R)
if __name__ == "__main__" and sys.argv[1] == "idx":
    r = idx(); t = pd.read_csv(Path(__file__).parent.parent / "t4_coded/idx_days.csv").merge(r, on=["date", "setup"]); print(len(r), "max dip diff", (t.max_dip_pct - t.dip).abs().max(), "trigger mismatches", (t.trigger.fillna("") != t.trig).sum(), len(t[t.account.notna()]))
    w = r[r.date >= "2026-12-02"]; print("window triggers", (w.trig != "").sum(), len(w)); print(w.groupby("setup").short.agg(["min", "median"]).round(3)); print(w.loc[w.groupby("setup").short.idxmin()][["setup", "date", "dip", "short"]]); print(t[(t.date < "2026-12-02") & (t.trig != "") & t.account.notna()][["date", "setup", "account", "trig", "live_rows"]].to_string()); print(t[(t.date < "2026-12-02") & t.account.notna()].shape)
SEC = "XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY".split(); V = {}
def vol5(d):
    if d not in V: x = pd.read_parquet(S / f"five/{d}.parquet"); t = pd.to_datetime(x.ts, utc=True).dt.tz_convert("America/New_York"); V[d] = x.assign(k=(t.dt.hour * 60 + t.dt.minute - 570) // 5)[["symbol", "k", "volume", "close"]]
    return V[d]
def profile(d):
    """symbol -> mean cumulative volume at each 5-minute bin over the last 14 sessions the name traded (needs 5), split-adjusted; per the docstring of the live prior"""
    prev = [y for y in ALLD if y < d and (pd.Timestamp(d) - pd.Timestamp(y)).days <= 24]; dy = daily(d).set_index(["symbol", "day"]).close; T = {}
    for y in prev:
        x = vol5(y); x = x[(x.k >= 0) & (x.k < 78)]; p = x.pivot_table(index="symbol", columns="k", values="volume", aggfunc="sum").reindex(columns=range(78)); last = x.groupby("symbol").close.last(); r = dy.xs(y, level=1).reindex(last.index) / last; r = r.where((r - 1).abs() > .15, 1.).fillna(1.); T[y] = p.div(r.reindex(p.index), axis=0)
    A = pd.concat(T, names=["day", "symbol"]).reorder_levels(["symbol", "day"]).sort_index(); n = A.groupby(level=0).size(); return A[A.index.get_level_values(0).isin(n.index[n >= 5])]
def ref_at(P, s):
    x = P.loc[s]; seen = x.notna().any().to_numpy(); y = x.tail(14).fillna(0).cumsum(axis=1).mean().to_numpy()[seen]; k = np.flatnonzero(seen) * 5 + 4; return np.interp(np.arange(390), np.r_[-1, k], np.r_[0, y])
def run(d):
    from mcf.strategies.beginner_setups import never_short
    x = raw(d); B = {s: g for s, g in x.groupby("symbol")}; p = priors(d); PF = profile(d); have = set(PF.index.get_level_values(0)); out = []; end = 205 if d.endswith("24") else 390; RC = {}
    def rv(s):
        if s not in RC:
            b = B[s]; q = ref_at(PF, s) if s in have else np.full(390, np.nan); v = b.volume.cumsum().to_numpy(); q = q[b.m.to_numpy()]; RC[s] = np.where(q > 0, v / np.where(q > 0, q, 1), np.nan)
        return RC[s]
    for a, names in {"explore1": ["BEG-GNG-gap-and-go-long", "SR-R10F-inplay-momentum-1100"], "testingf": ["BEG-ORB-orb15-inplay-stopOR"], "livelab": ["orb20_a-WB3", "SR-R9D-inplay-sectorstrength-1130"], "testing": ["orb20_a"], "testingd": ["SR-R9F-inplay-momentum-vote"]}.items():
        sn = snap(a, d); u = sn["universe"]; Z = sn["strategies"]; names = [n for n in names if Z.get(n, {}).get("enabled")]
        if not names: continue
        pins = set()
        for v in Z.values():
            if v.get("enabled"):
                if (v.get("type") != "lab" or v.get("pin_symbols")) and isinstance(v.get("symbols"), list): pins |= set(v["symbols"])
                pins |= set(v.get("trade_candidates") or []) | ({v["signal_symbol"]} if v.get("signal_symbol") else set())
        U = (uni(a, d) - earn(a, d)) & set(p.index) & set(B); q = p.loc[sorted(U)]; fl = q.index.isin(list(pins)) | ((q.pc >= 5) & (q.atr / q.pc * 100 >= u["min_atr_pct"]) & (q.adv >= u["extended_min_avg_dollar_volume"])); q = q[fl]; thin = (q.adv < u["min_avg_dollar_volume"]) & ~q.index.isin(list(pins))
        # opening relative volume of thin names at their fifth bar; rank by relative volume at the 20th bar (bars, as live)
        o5 = {s: rv(s)[min(4, len(B[s]) - 1)] for s in q.index[thin]}; q = q[[not t or (np.isfinite(o5[s]) and o5[s] >= u["extended_min_rvol"]) for s, t in zip(q.index, thin)]]
        m20 = {s: B[s].m.to_numpy()[19] if len(B[s]) > 19 else 999 for s in q.index}; r20 = pd.Series({s: rv(s)[19] if len(B[s]) > 19 else np.nan for s in q.index})
        def rank_at(cut): z = r20.where([m20[s] < cut for s in r20.index]).dropna(); return z.rank(ascending=False, method="first")
        rk = {c: rank_at(c) for c in range(20, 121)}
        for n in names:
            b_ = Z[n]
            if "GNG" in n:
                for s in q.index[(q.pc >= 5) & (q.pc <= 200) & (q.adv >= 20e6)]:
                    b = B[s]; m = b.m.to_numpy()
                    if m[0] != 0 or (b.open.iloc[0] / q.pc[s] - 1) * 100 < 3: continue
                    j = np.flatnonzero(m == 19)
                    if not len(j) or not rv(s)[j[0]] >= 3: continue
                    h, l, c, v = (b[k].to_numpy(float) for k in ("high", "low", "close", "volume")); vw = np.cumsum((h + l + c) / 3 * v) / np.cumsum(v); H, Lo = float(h[:j[0] + 1].max()), l[:j[0] + 1].min(); trg = round(H + .01, 2)
                    for k in np.flatnonzero((m >= 20) & (m <= 89)):
                        if m[k] > end: break
                        di = trg - (max(Lo, vw[k - 1]) - .02)
                        if c[k - 1] > vw[k - 1] and .4 <= di / trg * 100 <= 3 and h[k] >= trg: out.append((a, d, n, s, 1, int(m[k]), round(di / trg * 100, 3))); break
            elif "ORB" in n or n.startswith("orb20"):
                beg = "ORB" in n; topn = b_.get("rank_max", b_.get("top_n", 20)); f = q[(q.atr >= .5) & (q.adv >= 20e6)] if beg else q[(q.pc >= max(5, float(b_.get("min_price", 5)))) & (q.adv / q.pc >= 1e6) & (q.atr >= .5)]
                for s in f.index:
                    if not any(rk[c].get(s, 999) <= topn for c in range(20, 121)): continue
                    b = B[s]; m = b.m.to_numpy(); j = np.flatnonzero(m == 19)
                    if m[0] != 0 and beg or not len(j): continue
                    j = j[0]; h, l, c, v = (b[k].to_numpy(float) for k in ("high", "low", "close", "volume")); o = b.open.iloc[0]
                    if not rv(s)[j] >= float(b_.get("min_rvol", 2 if beg else 1.5)): continue
                    e = m <= (14 if beg else 19); hi, lo, cc = float(h[e].max()), float(l[e].min()), c[e][-1]
                    if beg and c[j] < 10 or cc == o or hi <= lo: continue
                    sd = 1 if cc > o else -1
                    if beg and sd < 0 and never_short(s): continue
                    if not beg:
                        vw = (np.cumsum((h + l + c) / 3 * v) / np.cumsum(v))[j]
                        if sd * (c[j] - vw) <= 0: continue
                    trg = (round(hi + .01, 2) if sd > 0 else round(lo - .01, 2)) if beg else (hi + .01 if sd > 0 else lo - .01); k = np.flatnonzero((np.arange(len(m)) > j) & (h >= trg if sd > 0 else l <= trg))
                    if len(k) and m[k[0]] < 120 and m[k[0]] <= end and k[0] - j <= (100 if beg else 999):
                        # journaled when the name is inside the top-N at the poll on the bar, or later as "missed: triggered at"
                        on = [c_ for c_ in range(m[k[0]] + 1, 121) if rk[c_].get(s, 999) <= topn]
                        if on: out.append((a, d, n, s, sd, int(m[k[0]]), int(rk[m[k[0]] + 1].get(s, 999))))
            else:
                K, G = (10, [90]) if "R10F" in n else (20, [120]) if "R9D" in n else (20, [g for g in range(60, 241, 15) if g <= end]); done = set(); ga = {}
                for s in q.index[(q.pc >= 5) & (q.adv >= 10e6)]:
                    b = B[s]; m = b.m.to_numpy(); e = (m < 15).sum()
                    if s != "SPY" and m[0] == 0 and e >= 10 and b.close.iloc[e - 1] >= 5: ga[s] = abs(b.open.iloc[0] / q.pc[s] - 1)
                top = [s for s, _ in sorted(ga.items(), key=lambda z: (-z[1], z[0]))[:K]]
                for g in G:
                    F = []; ret = lambda s: (lambda b: b.close.iloc[-1] / (b.open.iloc[0] if b.m.iloc[0] == 0 else b.close.iloc[0]) - 1)(B[s][B[s].m < g])
                    lrs = {e: np.log(B[e][B[e].m < g].set_index("m").close).diff() for e in SEC if e in B}
                    for s in top:
                        b = B[s][B[s].m < g]
                        if b.m.iloc[-1] != g - 1 or len(b) < 11: continue
                        c = b.close.to_numpy(); lr = np.log(b.set_index("m").close).diff(); sg = max(lr.iloc[1:].tail(30).std(), 1e-4); vw = ((b.high + b.low + b.close) / 3 * b.volume).sum() / b.volume.sum(); ro = c[-1] / b.open.iloc[0] - 1; best, bc = "SPY", -9
                        for e, y in lrs.items():
                            z = pd.concat([lr, y], axis=1, join="inner").dropna()
                            if len(z) >= 20 and z.iloc[:, 0].std() > 0 and z.iloc[:, 1].std() > 0:
                                cc = np.corrcoef(z.iloc[:, 0], z.iloc[:, 1])[0, 1]
                                if cc > bc: best, bc = e, cc
                        rs = ro - ret(best); f15 = b.m < 15; orb = 1. if c[-1] > b.high[f15].max() else -1. if c[-1] < b.low[f15].min() else 0.; C = pd.Series(c); ema = np.sign(C.ewm(span=20, adjust=False).mean().iloc[-1] - C.ewm(span=60, adjust=False).mean().iloc[-1]); gp = b.open.iloc[0] / q.pc[s] - 1; vd = (c[-1] - vw) / (c[-1] * sg)
                        F.append(dict(s=s, zr=rs / (sg * g ** .5), zt=ro / (sg * g ** .5), vw=vd, orb=orb, v6=np.sign(gp) + np.sign(vd) + orb + np.sign(ro - ret("SPY")) + np.sign(rs) + ema))
                    F = pd.DataFrame(F)
                    if not len(F): continue
                    if "R10F" in n:
                        X = F[["zr", "zt", "vw", "orb"]]; F["S"] = (2 * X.rank(pct=True) - 1).mean(axis=1); ag = np.sign(X).eq(np.sign(F.S), axis=0).all(axis=1); BEST.append((d, round(F.S[ag].abs().max(), 3), round(F.S.abs().max(), 3))); y = F[ag & (F.S.abs() >= .7)]; y = y.assign(z=y.S.abs()).sort_values("z", ascending=False, kind="stable").head(1); pk = [(s, np.sign(v)) for s, v in zip(y.s, y.S)]
                    elif "R9D" in n: y = F[(np.sign(F.v6) * np.sign(F.zr) * F.v6.abs() >= 5)]; y = y.assign(z=y.zr.abs()).sort_values("z", ascending=False, kind="stable").head(5); pk = [(s, np.sign(v)) for s, v in zip(y.s, y.zr)]
                    else: pk = [(s, np.sign(v)) for s, v in zip(F.s, F.v6) if abs(v) >= 6]
                    for s, sd in pk:
                        if s in done or (sd < 0 and never_short(s)): continue
                        done.add(s); out.append((a, d, n, s, int(sd), g - 1, 0))
    return pd.DataFrame(out, columns=["account", "date", "setup", "symbol", "side", "bar", "x"])
if __name__ == "__main__" and sys.argv[1] == "day":
    BEST = []
    for d in sys.argv[2:]: run(d).to_pickle(W / f"coded-{d}.pkl"); print(d, flush=True)
    print(BEST)
