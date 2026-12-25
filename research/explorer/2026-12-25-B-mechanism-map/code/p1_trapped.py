"""B8 POST HOC p1 (not in PREREG): the bare 'down > 2% from open, one-bar cross above VWAP, above SMA50' short (= NS3 morning rule) on a fixed list of slices.
Sources: 2-year screen (panel) and Live (trades file), never pooled. Writes results/p1_trapped.csv and results/p1_live.csv. Educational only - not financial advice."""
from lib import *
OUT = Path(__file__).parents[1] / "results"; P = Panel(); SEL = "2026-10-07"   # last date of the data the modules were selected on
D = P.days; dow = np.array([pd.Timestamp(d).dayofweek for d in D]); G = np.clip(np.asarray(P.a["g_short_t1s1"], np.float32), -3, 3)
R = rule("RWN5"); i, c = P.hand("RWN5"); v = lambda k: np.asarray(P.a[k][i], float)          # RWN5's window 09:50-11:30 and floor $95M; its other conditions are not used
bare = c["K"] & c["sma"] & c["fromOpen"]; fire = i[bare]; ev = P.first(fire)
ff = np.full(P.sd[-1] + 1, 10**9); ff[P.sd[ev]] = P.bar[ev]
early = P.bar[i] < ff[P.sd[i]]                                                                # comparator has not fired yet that day
A = i[c["fromOpen"] & ~c["K"] & c["fin"] & early]; B = i[c["fromOpen"] & c["sma"] & ~c["K"] & c["fin"] & early]
CT = P.ctrl(R)

def at(idx, lag):
    j = np.minimum(idx + lag, P.n - 1); return j, P.sd[j] == P.sd[idx]
def vs(ix, comp, lag):
    j, ok = at(comp, lag); y = np.where(ok, G[j], np.nan); f = np.isfinite(y); s = P.slot[comp[f]]
    n = np.bincount(s, minlength=P.n_days * 63); m = np.bincount(s, y[f], minlength=P.n_days * 63); j, ok = at(ix, lag); q = P.slot[ix]
    with np.errstate(all="ignore"): return np.where(ok & (n[q] > 0), G[j] - m[q] / n[q], np.nan)
CACHE = {l: (vs(ev, A, l), vs(ev, B, l)) for l in (0, 1)}
def line(name, dm, lag=0, extra=None):
    k = dm[P.day[ev]] & (True if extra is None else extra); ix = ev[k]; j, ok = at(ix, lag); j, day = j[ok], P.day[ix[ok]]
    a, b = (tmean(x[k], P.day[ix]) for x in CACHE[lag]); o = oneday(P.net(R, j), day); g = tmean(G[j], day); x = tmean(G[j] - CT[P.slot[j]], day)
    s = pd.Series(P.net(R, j)).groupby(day).agg(["sum", "size"]).sort_values("sum"); w2 = s["sum"][:-2].sum() / max(s["size"][:-2].sum(), 1)
    return dict(slice=name, n=o["n"], days=o["days"], gross=g[0], gross_t=g[2], vs_all=x[0], vs_all_t=x[2], koA=a[0], koA_se=a[1], koA_t=a[2], koA_n=a[3], koB=b[0], koB_se=b[1], koB_t=b[2], koB_n=b[3],
                net=o["avg"], net_t=o["day_t"], net_wo_best=o["wo_best"], net_wo_top2=w2, best_share=o["best_share"])
pre, post = D <= SEL, D > SEL; al = np.ones(len(D), bool); apr = (D >= "2025-04-03") & (D <= "2025-04-11")
L = [line("1 bare, to 2026-10-07 (contaminated)", pre), line("2 bare, after 2026-10-07", post)]
L += [line(f"4 half-year {h}", np.array([(d[:4] + ("H1" if d[5:7] <= "06" else "H2")) == h for d in D])) for h in ("2024H2", "2025H1", "2025H2", "2026H1", "2026H2")]
L += [line("5 to 10-07 without 2025-04-03..04-11", pre & ~apr), line("5 only 2025-04-03..04-11", apr), line("6 one bar later, to 10-07", pre, 1), line("6 one bar later, after 10-07", post, 1)]
L += [line("7 Monday, to 10-07", pre & (dow == 0)), line("7 other days, to 10-07", pre & (dow != 0)), line("7 Monday, after 10-07", post & (dow == 0)), line("7 other days, after 10-07", post & (dow != 0))]
KEEP_EV, KEEP_C = ev, dict(CACHE)
for rk_, key in ((11, "RWN3"), (14, "RWN5")):                                                 # the modules' own trades (RWN5 = the -WB3 mask), same comparators A and B
    ev = P.trades(rk_, key)[1]; CACHE = {0: (vs(ev, A, 0), vs(ev, B, 0))}; nm = {"RWN3": "NM-RWN3", "RWN5": "NM-RWN5-WB3"}[key]
    L += [line(f"ref module {nm}, to 10-07 (contaminated)", pre), line(f"ref module {nm}, after 10-07", post)]
ev, CACHE = KEEP_EV, KEEP_C
F = pd.DataFrame(L); F.insert(1, "source", "2-year screen"); F.to_csv(OUT / "p1_trapped.csv", index=False); pd.set_option("display.width", 300); print(F.drop(columns="source").round(3).to_string()); print("last scored panel day", max(D[P.keep]))
for nm, pm in (("to 10-07", pre), ("after 10-07", post)):                                    # Monday minus other days, comparator-adjusted (A) and net
    for lab, y in (("koA", CACHE[0][0]), ("net", P.net(R, ev))):
        m, o = (tmean(y[pm[P.day[ev]] & q], P.day[ev][pm[P.day[ev]] & q]) for q in (dow[P.day[ev]] == 0, dow[P.day[ev]] != 0)); d, s = m[0] - o[0], np.hypot(m[1], o[1]); print(f"Monday minus others {nm} {lab}: {d:+.3f}R t {d / s:.2f}")
y0, y1 = CACHE[0]; z = pd.DataFrame(dict(date=D[P.day[ev]], net=P.net(R, ev), koA=y0, koB=y1)); z = z[pd.to_datetime(z.date).dt.dayofweek == 0]
md = z.groupby("date").agg(n=("net", "size"), net=("net", "mean"), koA=("koA", "mean"), koB=("koB", "mean")); md.insert(0, "source", "2-year screen")
# Live record
t = pd.read_csv(Path(__file__).parents[2] / "2026-12-24-A-seat-use/data/trades.csv.gz"); t["m"] = t.entry_time.str[:16]; t = t[t.date <= "2026-12-23"].drop_duplicates(["setup", "symbol", "m"])
fam = t[t.setup.str.contains(r"(?i)ns3|failed-vwap-reclaim")]; q = []
def rec(name, x):
    for w, z in (("whole", x), ("since 2026-10-18", x[x.date >= "2026-10-18"])):
        if len(z) < 1: continue
        o = oneday(z.r, z.date); s = z.groupby("date").r.agg(["sum", "size"]).sort_values("sum"); q.append(dict(setup=name, window=w, source="Live", **o, total=z.r.sum(), wo_top2=s["sum"][:-2].sum() / max(s["size"][:-2].sum(), 1), best_day=s.index[-1]))
for s, x in fam.groupby("setup"): rec(s, x)
p = fam[~fam.setup.str.contains("NS3V1")].sort_values("m"); p = p[p.entry_time.str[11:16] <= "11:35"].drop_duplicates(["date", "symbol"]); rec("POOL family, same 1R, entry to 11:35, first per symbol-day", p)
print("Live rows", len(t)); pd2 = pd.to_datetime(p.date).dt.dayofweek; rec("POOL Mondays", p[pd2 == 0]); rec("POOL other days", p[pd2 != 0])
lm = p[pd2 == 0].groupby("date").r.agg(["size", "mean"]).assign(source="Live"); print(md[md.index > SEL].round(3).to_string()); print(lm.round(3).to_string())
for nm, h in (("Mondays to 10-07", md[md.index <= SEL]), ("Mondays after 10-07", md[md.index > SEL])): print(nm, "equal-weight days: mean / sd / t / share of days > 0", {k: (round(h[k].mean(), 3), round(h[k].std(), 3), round(h[k].mean() / h[k].std() * len(h) ** .5, 2), round((h[k] > 0).mean(), 2)) for k in ("net", "koA", "koB")})
print("pool members kept:", p.setup.value_counts().to_dict()); Q = pd.DataFrame(q); Q.to_csv(OUT / "p1_live.csv", index=False); print(Q.drop(columns="source").round(3).to_string())
