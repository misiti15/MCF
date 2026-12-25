"""B11 skeptic 3 (meaning and data). Source: 10-year index bars; finalist trades = Backtester on 10-year index bars; Live from results/t4_live.csv.
A data integrity / bad ticks, B spike days bar by bar, C entry realism, D wick-driven exits, E costs, F Live vs SPY's own path, G B1 clock.
Everything here is post hoc unless it re-checks a stated number. Run: B11_DATA=<bars> python code/sk3_meaning.py
Educational only - not financial advice."""
import glob, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, numpy as np, pandas as pd
R = lib.RES; hm = lambda m: f"{int(m)//60}:{int(m)%60:02d}"; S = []
def add(part, item, value, n=""): S.append(dict(part=part, item=item, value=value, days=n)); print(part, "|", item, "|", value, "|", n, flush=True)
def st(x): x = np.asarray(x, float); return x.mean(), x.mean() / (x.std(ddof=1) / len(x) ** .5), len(x)
D = {}; E = []; W = {}
for s in ("SPY", "QQQ"):
    raw = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{lib.DATA}/{s}_*.parquet"))]); d = lib.bars(s); D[s] = d
    drop = sorted(set(raw.date) - set(d.date) - lib.HALF); n = d.groupby("date").m.size()
    add("A", f"{s} sessions raw / used / dropped beyond half days", f"{raw.date.nunique()} / {d.date.nunique()} / {drop}")
    add("A", f"{s} used days with missing 5-min bars", str({k: sorted(hm(m) for m in set(range(570, 960, 5)) - set(d[d.date == k].m)) for k in n[n < 78].index}))
    W[s] = {c: lib.wide(d, c) for c in "ohlcv"}; W[s]["vw"] = d.pivot(index="date", columns="m", values="vw").reindex(columns=range(570, 960, 5))
    e = lib.events(s, 15, 3, d); E.append(e)
    # bad tick: wick beyond both neighbours' ranges and own body, by > 4 x the median bar range of the surrounding 7 bars
    g = d.copy(); q = g.groupby("date"); rng = (g.h - g.l); med = rng.groupby(g.date).transform(lambda x: x.rolling(7, center=True, min_periods=3).median())
    body_h, body_l = g[["o", "c"]].max(axis=1), g[["o", "c"]].min(axis=1); nh = np.maximum(q.h.shift(1), q.h.shift(-1)); nl = np.minimum(q.l.shift(1), q.l.shift(-1))
    g["bad"] = ((g.h - np.maximum(body_h, nh)) > 4 * med) | ((np.minimum(body_l, nl) - g.l) > 4 * med); g["wick_bp"] = 1e4 * np.maximum(g.h - body_h, body_l - g.l) / g.o
    b = g[g.bad]; D[s]["bad"] = g.bad.values
    add("A", f"{s} suspicious wicks (all bars) / largest", f"{len(b)} of {len(g)}; " + "; ".join(f"{r.date} {hm(r.m)} {r.wick_bp:.0f}bp" for r in b.nlargest(5, "wick_bp").itertuples()))
    jump = 1e4 * np.abs(np.log(g.o / q.c.shift(1))); j = g.assign(j=jump)[jump > 40]
    add("A", f"{s} bar opens more than 40 bp from the previous close", f"{len(j)}; " + "; ".join(f"{r.date} {hm(r.m)} {r.j:.0f}" for r in j.nlargest(5, "j").itertuples()))
E = pd.concat(E, ignore_index=True)
# ---- C entry realism (P1 sample)
rows = []
for r in E.itertuples():
    w = W[r.sym]; m = r.m + 5; tc, o, h, l, c, x = w["c"].at[r.date, r.m], *(w[k].at[r.date, m] for k in "ohlc"), w["c"].at[r.date, lib.FLAT]; vw = w["vw"].at[r.date, m]; f = -r.dir
    prev = [w[k].at[r.date, r.m] for k in "hl"]
    rows.append(dict(sym=r.sym, date=r.date, split=r.split, dir=r.dir, close_min=r.close_min, trig_bar_range_bp=1e4 * (prev[0] - prev[1]) / tc, open_gap_bp_in_fade_dir=1e4 * f * (o / tc - 1), entry_bar_range_bp=1e4 * (h - l) / o,
        rev_open=1e4 * f * np.log(x / o), rev_vwap=1e4 * f * np.log(x / vw), rev_worst=1e4 * f * np.log(x / (l if f < 0 else h)), rev_next=1e4 * f * np.log(x / w["o"].at[r.date, m + 5]), exit_equals=1))
C = pd.DataFrame(rows); C.drop(columns="exit_equals").round(3).to_csv(R + "/sk3_entry.csv", index=False); P = C[C.split != "RECENT"]
add("C", "open minus trigger close, fade direction, mean / median abs / 95pct abs bp", f"{P.open_gap_bp_in_fade_dir.mean():.2f} / {P.open_gap_bp_in_fade_dir.abs().median():.2f} / {P.open_gap_bp_in_fade_dir.abs().quantile(.95):.1f}", P.date.nunique())
add("C", "range of the entry bar, median / 95pct bp", f"{P.entry_bar_range_bp.median():.1f} / {P.entry_bar_range_bp.quantile(.95):.1f}")
for k, t in dict(rev_open="next open (as filed)", rev_vwap="entry-bar VWAP (about 2.5 min late)", rev_next="one bar late", rev_worst="worst price of entry bar (bound)").items():
    for side, z in (("all", P), ("up", P[P.dir > 0])): v = st(z.groupby("date")[k].mean()); add("C", f"P1 fade {side}, {t}", f"{v[0]:+.2f} bp t {v[1]:.2f}", v[2])
# all qualifying bars per day rather than the first
al = []
for s in D:
    c = np.log(W[s]["c"]); mv = c - c.shift(3, axis=1); sig = np.sqrt((mv ** 2).rolling(20, min_periods=20).mean().shift(1)); gp = c.index >= "2025-03-01"; sig.loc[gp] = np.sqrt((mv[gp] ** 2).rolling(20, min_periods=20).mean().shift(1))
    cols = [m for m in c.columns if m + 5 >= 605 and m + 5 <= 720]; z = (mv / sig)[cols]; o = np.log(W[s]["o"])
    for i, m in np.argwhere((z.abs() >= 3).values): dd, mm = z.index[i], cols[m]; al.append((s, dd, mm, -np.sign(mv.at[dd, mm]) * 1e4 * (c.at[dd, lib.FLAT] - o.at[dd, mm + 5])))
A = pd.DataFrame(al, columns="sym date m rev".split()); a = A[A.date < "2024-11-01"]
add("C", "P1 using LAST qualifying bar of the day", "%+.2f bp t %.2f" % st(a.sort_values("m").groupby(["sym", "date"]).tail(1).groupby("date").rev.mean())[:2], a.date.nunique())
add("C", "P1 using the average of ALL qualifying bars", "%+.2f bp t %.2f" % st(a.groupby("date").rev.mean())[:2], a.date.nunique())
# ---- D/E finalists: wick-driven exits, bad ticks, stop overshoot, cost
T = pd.read_csv(R + "/t3_trades.csv"); T["et"] = pd.to_datetime(T.entry_time.str[:16]); T["m0"] = T.et.dt.hour * 60 + T.et.dt.minute
bad = {s: set(zip(D[s].date[D[s].bad], D[s].m[D[s].bad])) for s in D}; q = []
for r in T.itertuples():
    w = W[r.symbol]; tgt = r.entry + r.side * r.dist if "|1R" in r.strategy else None; px = why = None; hitbad = False   # stop on a 5-minute CLOSE only, target on a close only
    for m in range(r.m0, 955, 5):
        c = w["c"].at[r.day, m]; hi, lo = w["h"].at[r.day, m], w["l"].at[r.day, m]
        if (r.side > 0 and lo <= r.stop) or (r.side < 0 and hi >= r.stop): hitbad |= (r.day, m) in bad[r.symbol]
        if r.side * (c - r.stop) <= 0: px, why = c, "stop"; break
        if tgt and r.side * (c - tgt) >= 0: px, why = tgt, "target"; break
    if px is None: px, why = w["o"].at[r.day, 955], "time"
    q.append((r.side * (px - r.entry) / r.dist, why, hitbad))
T[["close_R", "close_why", "badtick_stop"]] = q
T["cost_chk_bp"] = [1 + (max(200 / r.raw_exit, 4) if r.exit_reason == "stop" else 0 if r.exit_reason == "target" else max(100 / r.raw_exit, 1)) * r.raw_exit / r.entry + .206 + 1e4 * (.000195 + .0001) / r.entry for r in T.itertuples()]
add("E", "finalist cost per trade: largest gap to a hand formula of LR8, bp", f"{(T.cost_bp - T.cost_chk_bp).abs().max():.4f}", T.day.nunique())
U = T[T.split != "RECENT"]
for n, z in U.groupby("strategy"):
    add("D", f"{n}: stopped trades whose stop was touched on a suspicious wick", f"{int((z.badtick_stop & (z.exit_reason == 'stop')).sum())} of {int((z.exit_reason == 'stop').sum())}", z.day.nunique())
    add("D", f"{n}: gross R filed (0 cost)", "%+.3f t %.2f" % st(z.groupby("day").gross_R.mean())[:2], z.day.nunique())
    add("D", f"{n}: stop and target only on 5-min closes, gross R", "%+.3f t %.2f" % st(z.groupby("day").close_R.mean())[:2], z.day.nunique())
    v = z.assign(x=z.gross_R - 2 * z.cost_bp * z.entry / z.dist / 1e4); add("E", f"{n}: net R at twice LR8", "%+.3f t %.2f" % st(v.groupby("day").x.mean())[:2], z.day.nunique())
# ---- F Live against SPY's own path on the same 14 / 15 days
L = pd.read_csv(R + "/t4_live.csv"); L = L[L.table == "day"]; f = []
for s in D:
    p = L[L["index"] == s].pivot(index="day", columns="cut", values=["event", "base"])
    for r in E[(E.sym == s) & (E.date >= "2026-10-06")].itertuples():
        o = W[s]["o"].at[r.date, r.m + 5]; g = lambda k: r.dir * 1e4 * (W[s]["c"].at[r.date, min(k, lib.FLAT)] / o - 1)
        f.append(dict(index=s, day=r.date, spike="up" if r.dir > 0 else "down", trigger=hm(r.close_min), follow_60=g(r.m + 60), follow_120=g(r.m + 120), follow_1555=g(lib.FLAT), with_R=p.at[r.date, ("event", "with")], against_R=p.at[r.date, ("event", "against")]))
F = pd.DataFrame(f); F["gap_R"] = F.with_R - F.against_R; F.round(3).to_csv(R + "/sk3_live_vs_index.csv", index=False)
for s, z in F.groupby("index"):
    for k in ("follow_120", "follow_1555"): add("F", f"{s} index itself kept going, {k}", "%+.1f bp t %.2f, %d of %d days" % (*st(z[k])[:2], (z[k] > 0).sum(), len(z)), len(z))
    add("F", f"{s} correlation of Live with-minus-against with the index follow to 15:55 / 120 min", f"{z.gap_R.corr(z.follow_1555):.2f} / {z.gap_R.corr(z.follow_120):.2f}", len(z))
z = F[F["index"] == "SPY"]; add("F", "SPY days in the biggest 2 by gap", z.nlargest(2, "gap_R")[["day", "gap_R"]].round(2).values.tolist()); add("F", "SPY gap without 11-20 and 11-25", "%+.3f t %.2f" % st(z[~z.day.isin(["2026-11-20", "2026-11-25"])].gap_R)[:2], 12)
# ---- G SPY on 2025-04-07 / 2026-04-02 from the entry clocks of B1's shorts (p0_bestdays tods, first and last listed)
for i, d, ts in (("117", "2025-04-07", (600, 620)), ("144", "2025-04-07", (595, 625)), ("188", "2025-04-07", (595, 660)), ("166", "2025-04-07", (840, 880)), ("128", "2025-04-07", (840, 885)), ("006", "2026-04-02", (620, 640))):
    w = W["SPY"]; o = lambda m: w["o"].at[d, m]; add("G", f"B1 short {i} on {d}: SPY short from {hm(ts[0])} / {hm(ts[1])} to 15:55, bp", " / ".join(f"{-1e4 * (w['c'].at[d, lib.FLAT] / o(m) - 1):+.0f}" for m in ts), 1)
pd.DataFrame(S).to_csv(R + "/sk3_summary.csv", index=False)
# ---- B bar by bar
E["size"] = E.move.abs(); big = list(E.sort_values("size", ascending=False).drop_duplicates("date").date.head(8)); days = list(dict.fromkeys(["2025-04-07", "2026-04-02", *big, "2020-03-18", "2018-02-05"])); B = []
for d in days:
    for s in D:
        x = D[s][(D[s].date == d)].copy(); ev = E[(E.sym == s) & (E.date == d)]; x["mark"] = ""
        if len(ev): x.loc[x.m == ev.m.iloc[0], "mark"] = f"TRIGGER {ev.dir.iloc[0]:+d} {ev.move.iloc[0]*1e4:.0f}bp z{ev.z.iloc[0]:.1f}"; x.loc[x.m == ev.m.iloc[0] + 5, "mark"] = "ENTRY"
        x["bar"] = x.m.map(hm); x["sym"] = s; x["open_gap_bp"] = 1e4 * (x.o / x.c.shift(1) - 1); x["range_bp"] = 1e4 * (x.h - x.l) / x.o; x["vw_inside"] = (x.vw <= x.h + 1e-6) & (x.vw >= x.l - 1e-6); B.append(x[x.m.between(570, 955)])
B = pd.concat(B)[["sym", "date", "bar", "o", "h", "l", "c", "vw", "v", "open_gap_bp", "range_bp", "vw_inside", "bad", "mark"]]; B.round(3).to_csv(R + "/sk3_days.csv", index=False); print("days", days)
# ---- A2 do the bad ticks matter? drop them from the day range (P4 regime) and from target touches
G = D["SPY"].copy(); k = G.bad; G.loc[k, "h"], G.loc[k, "l"] = G.loc[k, ["o", "c"]].max(axis=1), G.loc[k, ["o", "c"]].min(axis=1)
G.loc[(G.date == "2025-05-19") & (G.m == 715), ["o", "l"]] = 592.93                     # bad open print, found in part A
s0, s1 = lib.shaky(D["SPY"]), lib.shaky(G); sel = s0[s0.notna() & (s0.index < "2024-11-01")].index; ch = sel[(s0[sel] != s1[sel])]
p = P.groupby("date").rev_open.mean(); g1 = s1.reindex(p.index); x, y = p[g1 == 1], p[g1 == 0]
add("A2", "P4 with bad ticks cleaned: shaky minus calm; spike days whose regime label changes", f"{x.mean() - y.mean():+.2f} bp t {(x.mean() - y.mean()) / (x.var() / len(x) + y.var() / len(y)) ** .5:.2f}; {len(set(ch) & set(p.index))}", len(x) + len(y))
hit = [((r.day, r.m0 + 5 * i) in bad[r.symbol]) for r in T.itertuples() for i in range(0, max(1, (955 - r.m0) // 5)) if r.exit_reason == "target" and r.m0 + 5 * i <= pd.Timestamp(r.exit_time[:16]).hour * 60 + pd.Timestamp(r.exit_time[:16]).minute]
add("A2", "finalist target trades that lived through a suspicious wick", int(sum(hit)))
evb = [(r.sym, r.date) for r in E.itertuples() if any((r.date, m) in bad[r.sym] for m in (r.m - 15, r.m, r.m + 5))]; add("A2", "k3 events with a suspicious bar at start, trigger or entry", str(evb))
add("A2", "largest open-vs-close step at entry, bp", f"{C.open_gap_bp_in_fade_dir.abs().max():.1f}")
# ---- H Live gap with period-matched baselines, weights = spike days per period (from the filed summary rows)
Q = pd.read_csv(R + "/t4_live.csv"); Q = Q[(Q.table == "summary") & (Q["index"] == "SPY")].set_index("cut")
for w_ in ("with", "against"): r_ = Q[Q.index.str.startswith(w_ + ", 1")]; add("H", f"Live SPY {w_} minus same-period baseline, weighted by spike days", f"{(r_['diff'] * r_.days).sum() / r_.days.sum():+.3f}R", int(r_.days.sum()))
pd.DataFrame(S).to_csv(R + "/sk3_summary.csv", index=False)
