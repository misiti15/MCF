"""B17 skeptic 1: look-ahead and data checks. python sk1_scramble.py pool|events|path|cent|minute . pool / events run the ORIGINAL signal code on bars whose future was replaced by noise.
Needs MCF_ROOT, B16_DATA, B12_DATA. Educational only - not financial advice."""
import json, os, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve(); RES = HERE.parents[1] / "results"; D = Path(os.environ["B16_DATA"]); import sk1_rebuild as K; g = np.random.default_rng(99)
assert Path(K.__file__).parent == HERE.parent
def save(name, rows): r = pd.DataFrame(rows); r.to_csv(RES / f"sk1_{name}.csv", index=False, float_format="%.5f"); print(r.to_string())
def noise(d, m):
    d = d.astype({q: "float64" for q in ("open", "high", "low", "close", "volume")}); n = int(m.sum()); c = 50 * np.exp(np.cumsum(g.normal(0, .02, n))); o = c * np.exp(g.normal(0, .02, n)); d.loc[m, "close"] = c; d.loc[m, "open"] = o; d.loc[m, "high"] = np.maximum(o, c) * 1.02; d.loc[m, "low"] = np.minimum(o, c) * .98; d.loc[m, "volume"] = g.uniform(1e3, 1e7, n); return d
def pool():
    sys.path.insert(0, str(HERE.parents[2] / "2026-12-25-B-signal-pileups/code")); import fires as F
    R = F.rules()[:200]; need = sorted({c[0] for r in R for c in r["conds"] if c[0] not in F.CONTEXT}); z = np.load(D / "fires_old.npz"); names = open(F.HERE / "research/lab_symbols.txt").read().split(); bars = pd.read_parquet(D / "bars_old.parquet").set_index(["day", "bar"]); etb = K.sample("old")[0]; pos = [names.index(s) for s in g.choice(etb, 30, replace=False)]; keep = np.array([not any(c[0].startswith("orb_fail") or c[0] == "compress6_atr" for c in r["conds"]) for r in R]); t = same = hold = early = nob = mark = 0; seen = set()
    def feat(d):
        x = F.heat_frame(d); x = x.join(F.extra_features(d, x)); dv = (d.close * d.volume).groupby(d.index.date).sum(); x["date"] = d.index.date; x["adv20"] = x.date.map(dv.shift(1).rolling(20, min_periods=5).mean()); y = x[(x.tod >= 950) & (x.tod <= 1500) & x.atr_d.notna() & x.rsi.notna()].copy(); y["symbol"] = "X"; q = F.compute(y.reset_index(drop=True), names=need, context=False); q.index = y.index; q["adv20"], q["tod"] = y.adv20, y.tod; return q
    for p in pos:
        d = pd.read_parquet(D / f"5Min_old/{names[p].replace('/', '_')}.parquet").drop_duplicates("ts").set_index("ts").astype(float); w = np.flatnonzero((z["sym"] == p) & keep[z["s"]] & (z["day"] > 460)); 
        for q in g.choice(w, min(12, len(w)), replace=False):
            day = (pd.Timestamp("2020-01-01") + pd.Timedelta(days=int(z["day"][q]))); start = day.tz_localize("America/New_York") + pd.Timedelta(minutes=9 * 60 + 45 + 5 * int(z["bar"][q])); r = R[z["s"][q]]          # bar 0 = the bar that starts 09:45 and closes 09:50
            x = d[(d.index >= start - pd.Timedelta(days=60)) & (d.index < start + pd.Timedelta(days=3))]; t += 1; a = feat(x).loc[start]; b = feat(noise(x, x.index > start)).loc[start]; same += np.allclose(a[need].astype(float), b[need].astype(float), rtol=1e-6, atol=1e-7, equal_nan=True) and np.isclose(a.adv20, b.adv20); c = bars.loc[(int(z["day"][q]), int(z["bar"][q]))]
            ok = lambda row, cx: row.adv20 >= r["adv"] * .999 and r["lo"] <= row.tod <= r["hi"] and all(F.OPS[o](np.float32(cx[n] if n in F.CONTEXT else row[n]), np.float32(v)) for n, o, v in r["conds"]); hold += ok(b, c); seen.add(int(z["s"][q])); mark += int(b.tod) == int((start + pd.Timedelta(minutes=5)).strftime("%H%M"))
            pre = start - pd.Timedelta(minutes=5); nob += pre in x.index
    save("lookahead_pool", [dict(check="pool: original signal code, all later bars replaced by noise", fires=t, symbols=len(pos), rules=len(seen), features_identical=same, rule_still_true=hold, bar_label_is_close_time=mark)])
def events():
    import panel as P
    A = np.load(D / "cube_old.npy", mmap_mode="r"); me = pickle.load(open(D / "meta_old.pkl", "rb")); U = np.flatnonzero([x not in P.HALF | P.BAD for x in me["days"]]); etb = K.sample("old")[0]; n = m = fire = atrs = betas = later = 0
    for s in g.choice(etb, 15, replace=False):
        i = me["sym"].index(s); X, Y = np.array(A[i]), np.array(A[0]); sp = P.daily(Y, me["days"], me["f"][0]); q = P.daily(X, me["days"], me["f"][i]); F, ok, b, _ = P.detect(q, sp); cand = np.argwhere(F.any((0, 1)) & (np.cumsum(F.any((0, 1)), 1) <= 3)); cand = cand[(cand[:, 0] > 90) & (cand[:, 1] >= 4) & (cand[:, 1] <= 51)]
        for t, k in cand[g.choice(len(cand), min(8, len(cand)), replace=False)] if len(cand) else []:
            c = U[t]; X2, Y2 = X.copy(), Y.copy()
            for Z in (X2, Y2):
                w = np.zeros(Z.shape[1:], bool); w[c, k + 1:] = True; w[c + 1:] = True; r = 50 * np.exp(np.cumsum(g.normal(0, .01, w.sum()))); Z[3][w] = r; Z[0][w] = r * 1.005; Z[1][w] = r * 1.02; Z[2][w] = r * .98; Z[4][w] = g.uniform(1e3, 1e7, w.sum())
            sp2 = P.daily(Y2, me["days"], me["f"][0]); q2 = P.daily(X2, me["days"], me["f"][i]); F2, ok2, b2, _ = P.detect(q2, sp2); n += 1; e1, e2 = F[1:, :, t, :k + 1], F2[1:, :, t, :k + 1]; m += (e1 == e2).all(); fire += int(e1.sum()); atrs += q["atr"][t] == q2["atr"][t]; betas += b[t] == b2[t] or (np.isnan(b[t]) and np.isnan(b2[t])); later += (F[1:, :, t, k + 1:] != F2[1:, :, t, k + 1:]).any()
    save("lookahead_events", [dict(check="events: original detector, all later bars of stock and SPY replaced by noise", cuts=n, fires_up_to_cut=fire, all_16_events_identical=m, atr_identical=atrs, beta_identical=betas, later_bars_changed_as_expected=later)])
def path():
    """a stopped trade may not depend on bars after its exit bar; ATR and entry may not depend on bars after the decision (own code, already equal to the study's numbers)"""
    C = K.ctx("old"); cal, use, S, mk, fac = C; R = []; L, ix = K.sample("old"); n = same = na = sa = 0
    for s in L[:12]:
        d = K.raw(s, "old"); z = K.facts(d, cal, fac[fac.symbol == s].set_index("date").f); G = {k: v[use] for k, v in K.tables(d, cal).items()}; z = z[use]; T = pd.read_parquet(D / "trades_old.parquet", filters=[("i", "==", ix[s])], columns=["t", "k", "side", "kH25", "gH25", "jH25", "kH100", "gH100", "jH100"])
        for nm, st in (("25", .25), ("100", 1.)):
            y = T[T[f"k{'H' + nm}"] == 2]; y = y.iloc[g.choice(len(y), min(60, len(y)), replace=False)]
            for r in y.itertuples():
                j = r.k + int(getattr(r, "jH" + nm)); H = {q: v[r.t:r.t + 1].copy() for q, v in G.items()}
                for v in H.values(): v[0, j + 1:] = np.where(np.isfinite(v[0, j + 1:]), g.uniform(1, 500, 77 - j), np.nan)
                x = K.exits(H, {q: v[r.t:r.t + 1] for q, v in S.items()}, np.array([0]), np.array([r.k + 1]), np.array([float(r.side)]), np.array([z.atr.iloc[r.t]]), st, np.inf)[1][0]; n += 1; same += abs(x - getattr(r, "gH" + nm)) < .01
        dates = z.index.to_numpy()
        for t in g.choice(np.flatnonzero(z.atr.notna()), 5): m = (d.date >= dates[t]) & (d.m > 595); q = K.facts(noise(d, m.to_numpy()), cal, fac[fac.symbol == s].set_index("date").f)[use]; na += 1; sa += q.atr.iloc[t] == z.atr.iloc[t] and q.jump.iloc[t] == z.jump.iloc[t] and q.adv.iloc[t] == z.adv.iloc[t]
    save("lookahead_path", [dict(check="stopped trades unchanged when bars after the exit bar are noise", cases=n, identical=same), dict(check="ATR, volume floor and opening jump unchanged when bars from the entry day on are noise", cases=na, identical=sa)])
def cent():
    """raw price = split-adjusted price x factor must sit on whole cents. Tested with the day's own factor and with the neighbour day's factor around each split"""
    R = []
    for rg in ("old", "new"):
        me = pickle.load(open(D / f"meta_{rg}.pkl", "rb")); f = me["f"]; days = np.array(me["days"]); lo, hi = K.SPAN[rg]; inn = (days >= lo) & (days <= hi); ch = np.abs(f[:, 1:] / f[:, :-1] - 1) > .04; ev = np.argwhere(ch & inn[1:]) ; ev = ev[ev[:, 0] > 0]; own, prev, nxt = [], [], []; jump = []
        for i, t0 in ev:
            t = t0 + 1; d = K.raw(me["sym"][i], rg); a, b = d[d.date == days[t]], d[d.date == days[t - 1]]
            if len(a) < 20 or len(b) < 20: continue
            grid = lambda p, q: float(np.mean(np.abs(p * q * 100 - np.round(p * q * 100)) < .1)); pa, pb = a[["open", "high", "low"]].to_numpy(float).ravel(), b[["open", "high", "low"]].to_numpy(float).ravel()
            if max(f[i, t], f[i, t - 1]) <= 30: own += [grid(pa, f[i, t]), grid(pb, f[i, t - 1])]; prev.append(grid(pa, f[i, t - 1])); nxt.append(grid(pb, f[i, t]))
            jump.append(abs(a.open.iloc[0] / b.close.iloc[-1] - 1))
        R.append(dict(range=rg, factor_changes_in_window=len(ev), checked=len(prev), share_on_cent_grid_own_factor=np.mean(own), split_day_with_old_factor=np.mean(prev), day_before_with_new_factor=np.mean(nxt), median_overnight_move=np.median(jump), overnight_move_above_40pct=int((np.array(jump) > .4).sum()), missing_factor_share=float(np.isnan(f[:, inn][me["etb"]]).mean())))
    save("cent_grid", R)
def minute():
    """the only 1-minute bars on disk: SPY, QQQ, IWM. Same random entries and stops walked on 1-minute and on 5-minute bars"""
    R = []
    for rg in ("old", "new"):
        spy = K.raw("SPY", rg); cal = sorted(x for x in spy.date.unique() if K.SPAN[rg][0] > "0" and x <= K.SPAN[rg][1])
        for s in ("SPY", "QQQ", "IWM"):
            d = K.raw(s, rg); z = K.facts(d, cal, pd.Series(1., index=cal)); G = K.tables(d, cal); m = pd.read_parquet(D / f"1Min_{rg}/{s}.parquet"); ny = m.ts.dt.tz_convert("America/New_York"); m["date"], m["m"] = ny.dt.strftime("%Y-%m-%d"), ny.dt.hour * 60 + ny.dt.minute; m = m.drop_duplicates(["date", "m"]); M = {c: m.pivot(index="date", columns="m", values=c).reindex(index=cal, columns=range(570, 960)).to_numpy(float) for c in ("open", "high", "low", "close")}
            for t in range(len(cal)):
                if cal[t] < K.SPAN[rg][0] or cal[t] in K.EARLY + K.OUTAGE or not z.atr.iloc[t] > 0: continue
                for a in g.integers(4, 66, 3):
                    e5, e1 = G["open"][t, a], M["open"][t, a * 5]
                    if not (np.isfinite(e5) and np.isfinite(e1) and np.isfinite(M["open"][t, 385])): continue
                    for sd in (1, -1):
                        q = dict(rg=rg, sym=s, side=sd, dent=abs(e5 / e1 - 1) * 1e4)
                        for nm, st in (("25", .25), ("50", .5), ("100", 1.)):
                            k_ = np.array([t]), np.array([a]), np.array([float(sd)]), np.array([z.atr.iloc[t]]); _, x, kd, *_ = K.exits(G, G, *k_, st, np.inf); lvl = e1 - sd * st * z.atr.iloc[t]; O, H, L = (M[c][t, a * 5:385] for c in ("open", "high", "low")); hit = np.flatnonzero((L <= lvl) if sd > 0 else (H >= lvl)); q[f"g5_{nm}"], q[f"s5_{nm}"] = x[0], kd[0] == 2
                            if len(hit): h = hit[0]; fill = O[h] if h > 0 and sd * (O[h] - lvl) < 0 else lvl; nx = M["open"][t, a * 5 + h + 1]
                            else: fill = nx = M["open"][t, 385]; 
                            q[f"g1_{nm}"], q[f"n1_{nm}"], q[f"s1_{nm}"] = sd * (fill / e1 - 1) * 1e4, sd * ((nx if np.isfinite(nx) else fill) / e1 - 1) * 1e4, bool(len(hit)) or sd * (fill - lvl) <= 0
                        q["atr"] = z.atr.iloc[t] / e5 * 1e4; R.append(q)
    r = pd.DataFrame(R); out = []
    for nm in ("25", "50", "100"):
        o = dict(stop=nm, entries=len(r), days=1, stopped_5min=r[f"s5_{nm}"].mean(), stopped_1min=r[f"s1_{nm}"].mean(), same_decision=(r[f"s5_{nm}"] == r[f"s1_{nm}"]).mean(), mean_atr_bp=r.atr.mean(), avg_5min=r[f"g5_{nm}"].mean(), avg_1min=r[f"g1_{nm}"].mean(), avg_next_minute_fill=r[f"n1_{nm}"].mean()); st = r[r[f"s1_{nm}"]]; o["stop_fill_1min_minus_5min_bp"] = (st[f"g1_{nm}"] - st[f"g5_{nm}"]).mean(); o["next_minute_minus_stop_price_bp"] = (st[f"n1_{nm}"] - st[f"g1_{nm}"]).mean()
        if nm != "25": o |= dict(price_part_5min=(r[f"g5_{nm}"] - r.g5_25).mean(), price_part_1min=(r[f"g1_{nm}"] - r.g1_25).mean(), price_part_next_minute=(r[f"n1_{nm}"] - r.n1_25).mean())
        o.pop("days"); out.append(o)
    save("minute_path", out)
def splits():
    """factor against splits I know from public record (date = first day at the new price), and how coarse the split-adjusted prices are"""
    f = pd.read_parquet(D / "factor.parquet"); R = []
    for s, day, r in (("AMZN", "2022-06-06", 20), ("GOOGL", "2022-07-18", 20), ("TSLA", "2022-08-25", 3), ("SHW", "2021-04-01", 3), ("NVDA", "2024-06-10", 10), ("CMG", "2024-06-26", 50), ("WMT", "2024-02-26", 3), ("GE", "2021-08-02", .125), ("AVGO", "2024-07-15", 10), ("NFLX", "2025-11-17", 10)):
        x = f[f.symbol == s].set_index("date").f; b = x[x.index < day]; a = x[x.index >= day]
        if len(a) and len(b): R.append(dict(symbol=s, day=day, known_ratio=r, factor_before=b.iloc[-1], factor_on_day=a.iloc[0], ratio=b.iloc[-1] / a.iloc[0]))
    save("splits", R); out = []
    for rg in ("old", "new"):
        me = pickle.load(open(D / f"meta_{rg}.pkl", "rb")); days = np.array(me["days"]); q = []
        for s in K.sample(rg)[0][:60] + ["NVDA", "AVGO", "NFLX", "CMG"]:
            i = me["sym"].index(s); d = K.raw(s, rg); d["f"] = d.date.map(pd.Series(me["f"][i], index=days)); p = d.open.to_numpy(float); q.append(pd.DataFrame(dict(f=d.f, cent=np.abs(p * 100 - np.round(p * 100)) < .02, bp=50 / p, miss=d.f.isna() & (d.date <= "2026-12-23"))))
        q = pd.concat(q)
        for nm, m in (("factor 1", (q.f - 1).abs() < .01), ("factor 1.5-9", q.f.between(1.5, 9.9)), ("factor 10+", q.f >= 9.9), ("factor missing", q.miss)): out.append(dict(range=rg, group=nm, bars=int(m.sum()), adjusted_price_on_whole_cents=q.cent[m].mean(), half_cent_bp=q.bp[m].mean()))
        import pyarrow.parquet as pq
        e = pd.read_parquet(D / f"trades_{rg}.parquet", columns=["i", "t", "kH25", "jH25", "b25", "b50", "b100"]); use = np.array([x not in K.EARLY + K.OUTAGE for x in days]); ff = me["f"][:, use]; out.append(dict(range=rg, group="share of all trades with factor 9.9+", bars=len(e), adjusted_price_on_whole_cents=float((ff[e.i, e.t] >= 9.9).mean()))); print(rg, "stopped in the entry bar at 0.25:", ((e.kH25 == 2) & (e.jH25 == 1)).mean(), "of stops", ((e.jH25 == 1)[e.kH25 == 2]).mean(), "stop and target in one bar", e.b25.mean(), e.b50.mean(), e.b100.mean())
    save("price_grid", out)
def inside():
    """share of stop-outs whose own 5-minute bar closes back on the good side of the stop, and what happens from the stop price to the next open and to 15:55"""
    C = K.ctx("old"); cal, use, S, mk, fac = C; L, ix = K.sample("old"); R = []
    for s in L[::4]:
        d = K.raw(s, "old"); z = K.facts(d, cal, fac[fac.symbol == s].set_index("date").f)[use]; G = {k: v[use] for k, v in K.tables(d, cal).items()}; T = pd.read_parquet(D / "trades_old.parquet", filters=[("i", "==", ix[s])], columns=["src", "t", "k", "side", "kH25", "kH50", "kH100", "jH25", "jH50", "jH100", "gH25", "gH50", "gH100"]); T = T[(z.index[T.t] >= "2021-04-01") & (z.index[T.t] <= "2024-09-30")]
        for nm in ("25", "50", "100"):
            y = T[(T[f"kH{nm}"] == 2) & T[f"gH{nm}"].notna()]; t, a, j, sd = y.t.to_numpy(int), y.k.to_numpy(int) + 1, y.k.to_numpy(int) + y[f"jH{nm}"].to_numpy(int), y.side.to_numpy(float); w = j < 77; t, a, j, sd, y = t[w], a[w], j[w], sd[w], y[w]; e = G["open"][t, a]; x = e * (1 + sd * y[f"gH{nm}"] / 1e4); lv = e - sd * float(nm) / 100 * z.atr.to_numpy()[t]; cl = G["close"][t, j]; R.append(pd.DataFrame(dict(stop=nm, src=y.src, t=t, back=sd * (cl - lv) > 0, to_close=sd * (cl / x - 1) * 1e4, to_end=sd * (G["open"][t, 77] / x - 1) * 1e4)))
    r = pd.concat(R); save("inside_bar", [dict(stop=n, src=k, stops=len(g_), days=g_.t.nunique(), closed_back_inside_same_bar=g_.back.mean(), stop_price_to_bar_close_bp=g_.to_close.mean(), stop_price_to_1555_bp=g_.to_end.mean()) for (n, k), g_ in r.groupby(["stop", "src"])])
if __name__ == "__main__": globals()[sys.argv[1]]()
