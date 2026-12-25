"""B8 skeptic 4 (meaning). POST HOC, nothing here was pre-registered. 2-year screen only. Educational only - not financial advice.
python sk4_meaning.py decomp  -> results/sk4_decomp.csv    R before costs split into: window + market gate / which gated minutes / other conditions / trigger, main window and after it
python sk4_meaning.py random  -> results/sk4_random.csv    the same split for random specs WITHOUT the profit filter (what does the filter select?)
python sk4_meaning.py dose    -> results/sk4_dose.json     planted-dose power, other horizons, pooled slope of randomly picked doses
python sk4_meaning.py compare -> results/sk4_compare.json  top 30 against t4b comparators, one-sided, by side
"""
import json, sys
from types import SimpleNamespace
from lib import *
from mcf.research.generator import screen as SC
from mcf.research.generator.spec import IND
OUT = Path(__file__).parents[1] / "results"; P = Panel() if sys.argv[1] != "compare" else None
main = np.array([d <= MAIN_END for d in P.days]) if P else None

def split(r, K, tr, hand=None):
    """per trade: g (clipped gross), c (same-minute market), comp (same-minute stocks meeting all but K), cost"""
    if hand is None:
        base = P.where(r, drop={K}); v = np.asarray(P.a[K][base], np.float32); hit = np.ones(len(base), bool)
        for n, op, x in r.conds:
            if n == K: hit &= cmp(v, op, np.float32(np.float16(x)))
        fires, oth = base[hit], base[~hit & np.isfinite(v)]
    else:
        i, c = P.hand(hand); o = allbut(c, "K"); fires, oth = i[o & c["K"]], i[o & ~c["K"]]
    tr = P.first(fires) if tr is None else tr
    if not len(tr): return None
    ff = np.full(P.sd[-1] + 1, 10**9); f = P.first(fires); ff[P.sd[f]] = P.bar[f]; oth = oth[P.bar[oth] < ff[P.sd[oth]]]
    G = P.a[f"g_{r.side}_{r.geom}"]; v = np.clip(np.asarray(G[oth], float), -3, 3); ok = np.isfinite(v)
    n = np.bincount(P.slot[oth[ok]], minlength=P.n_days * 63); m = np.bincount(P.slot[oth[ok]], v[ok], minlength=P.n_days * 63); s = P.slot[tr]
    raw = np.asarray(G[tr], float); g = np.clip(raw, -3, 3)
    with np.errstate(all="ignore"): comp = np.where(n[s] > 0, m[s] / n[s], np.nan)
    return pd.DataFrame(dict(g=g, c=P.ctrl(r)[s], comp=comp, cost=raw - P.net(r, tr), day=P.day[tr])).dropna(subset=["g", "c"])

SLOTDAY = np.arange(len(P.days) * 63) // 63 if P else None
def gate(r):
    """equal-weight mean of the same-minute market result over window minutes: all days, and minutes where the market gate holds"""
    if not hasattr(P, "ctx"): 
        u, f = np.unique(P.slot, return_index=True); P.ctx = (u, {k: np.asarray(P.a[k])[f] for k in CONTEXT}, P.tod[f])
    u, X, tod = P.ctx; c = P.ctrl(r)[u]; w = (tod >= r.window[0]) & (tod <= r.window[1]) & P.keep[SLOTDAY[u]] & np.isfinite(c); h = w.copy()
    for n, op, v in r.conds or []:
        if n in CONTEXT: h &= cmp(X[n], op, np.float32(np.float16(v)))
    return c, w, h, SLOTDAY[u]

def summ(r, d, per):
    """additive split on trades that have a comparator; market part further split into window, gate and minute choice"""
    q = main if per == "main" else ~main; d = d[q[d.day]]; e = d.dropna(subset=["comp"])
    if len(e) < 20 or e.day.nunique() < 5: return {}
    c, w, h, sd = gate(r); w, h = w & q[sd], h & q[sd]; a = c[w].mean(); b = c[h].mean() if r.conds else np.nan
    o = dict(n=len(d), n_comp=len(e), days=e.day.nunique(), gross=e.g.mean(), window=a, gate=b - a, minutes=e.c.mean() - (b if r.conds else a), market=e.c.mean(), state=(e.comp - e.c).mean(), trigger=(e.g - e.comp).mean(), cost=e.cost.mean())
    for k, x in dict(market=e.c, state=e.comp - e.c, trigger=e.g - e.comp, gross=e.g, net=e.g - e.cost, rest=e.g - e.c, restnet=e.g - e.c - e.cost).items(): o[k + "_t"] = tmean(x, e.day)[2]
    o["gate_t"] = tmean(c[h], sd[h])[2] if r.conds else np.nan
    z = e.g - e.cost; o.update(net=z.mean(), rest=(e.g - e.c).mean()); dd = pd.DataFrame(dict(x=z, d=e.day)).groupby("d").x.mean(); o["net_equal_days"] = dd.mean()
    v = oneday(z, e.day); o.update(net_wo_best=v["wo_best"], net_best_share=v["best_share"]); x = pd.Series((e.g - e.c).to_numpy()); v = oneday(x, e.day); o.update(rest_wo_best=v["wo_best"], rest_best_share=v["best_share"]); return o

if sys.argv[1] == "decomp":
    R = []
    for rank, key, fam, K, *_ in SU.S:
        if rank in SU.NOT_TESTABLE: continue
        r, tr = P.trades(rank, key); d = split(r, K, tr, None if r.conds else key)
        for per in ("main", "after"): R.append(dict(per=per, rank=rank, key=key, fam=fam, side=r.side, geom=r.geom, gen=bool(r.conds), **summ(r, d, per)))
    F = pd.DataFrame(R); F.to_csv(OUT / "sk4_decomp.csv", index=False)
    for per in ("main", "after"):
        x = F[(F.per == per) & F.n.notna()]; print(per); print(x.drop(columns=["per", "fam", "geom", "gen"]).round(3).to_string())
        for nm, y in (("GEN", x[x.gen]), ("GEN long", x[x.gen & (x.side == "long")]), ("GEN short", x[x.gen & (x.side == "short")]), ("hand", x[~x.gen])):
            print(nm, len(y), y[["gross", "window", "gate", "minutes", "market", "state", "trigger", "cost", "net", "net_equal_days"]].mean().round(3).to_dict(), "| pays cost: gross", int((y.gross > y.cost).sum()), "rest", int((y.rest > y.cost).sum()), "trigger", int((y.trigger > y.cost).sum()), "t(rest-cost)>=2:", int((y.restnet_t >= 2).sum()))

if sys.argv[1] == "random":
    shim = SimpleNamespace(a=P.a, split=np.array([0 if d <= "2025-12-31" else 1 for d in P.days], np.int8)[P.day]); sp, _ = SC.generate(SC.quantile_table(shim, seed=2026122899), int(sys.argv[2]), 2026122899, set(), set()); R = []
    early = np.array([d <= "2025-12-31" for d in P.days])
    for s in sp:
        r = Rule(s.side, s.geom, s.min_adv, WINDOWS[s.window], conds=[tuple(c) for c in s.conds]); K = next((c[0] for c in s.conds if c[0] in IND and IND[c[0]][0] == "trigger"), None); d = split(r, K, None)
        if d is None: continue
        m = d[main[d.day]]; z = m.g - m.cost; e = early[m.day]
        if e.sum() < 30 or (~e).sum() < 15 or not 1 <= len(m) / main.sum() <= 40: continue
        o = summ(r, d, "main")
        if o: R.append(dict(name=s.key(), side=s.side, geom=s.geom, K=K, net_early=z[e].mean(), net_late=z[~e].mean(), **o))
    F = pd.DataFrame(R); F.to_csv(OUT / "sk4_random.csv", index=False); F["passes"] = (F.net_early > 0) & (F.net_late > 0); F["top"] = F.net >= F.net.quantile(.9); cols = ["gross", "market", "state", "trigger", "cost", "net", "trigger_t"]
    print(len(sp), "specs", len(F), "tradable;", F.groupby("passes")[cols].mean().round(3).to_string()); print(F.groupby("passes").size().to_dict()); print(F.groupby("top")[cols].mean().round(3).to_string()); print(F.groupby("side")[cols].mean().round(3).to_string())
    print("share of the spread in gross R across random rules (cov with gross / var)", {k: round(np.cov(F[k], F.gross)[0, 1] / F.gross.var(), 2) for k in ("market", "state", "trigger")}, "corr early/late net", round(F.net_early.corr(F.net_late), 3))

if sys.argv[1] == "dose":
    T = pd.read_csv(OUT / "t1_dose.csv"); T = T[T.b.notna()].set_index("rank"); se = T.se.to_numpy(); rng = np.random.default_rng(1226); S = {}
    from math import erf
    pn = np.vectorize(lambda z: .5 * (1 - erf(z / 2 ** .5)))
    for b in (0, .1, .2, .3, .5):
        p = np.sort(pn(rng.normal(b / se, 1, (4000, len(se)))), 1); k = (p <= .1 * np.arange(1, len(se) + 1) / 30); n = np.where(k.any(1), len(se) - k[:, ::-1].argmax(1), 0); S[f"planted_{b}"] = dict(mean_pass=float(n.mean()), p_any=float((n > 0).mean()), p_3plus=float((n >= 3).mean()))
    A = pd.read_csv(OUT / "t4a_indicators.csv").dropna(); W = A.pivot(index="rank", columns="ind", values="b"); 
    sim = np.zeros(5000)
    for k, g in A.groupby("rank"): sim += rng.choice(g.b.to_numpy(), 5000) * rng.choice([-1, 1], 5000) / A["rank"].nunique()
    S["random_dose_pooled"] = dict(sd=float(sim.std()), p=float((sim >= T.b.mean()).mean()), obs=float(T.b.mean()))
    side = T.side.map({"long": 1, "short": -1}); c = W.mul(side, axis=0).mean().sort_values(); c2 = W.mean().sort_values(); S["one_indicator_all_setups_side_signed"] = {"extremes": pd.concat([c.head(4), c.tail(4)]).round(3).to_dict(), "n_ind": len(c), "abs_ge_obs": int((c.abs() >= T.b.mean()).sum())}; S["one_indicator_same_sign_abs_ge_obs"] = int((c2.abs() >= T.b.mean()).sum())
    S["pct_of_random_mean"] = float(T.pct_of_random.mean()); S["pct_top20"] = int((T.pct_of_random >= .8).sum()); S["leave_out"] = {str(k): round(float(T.b.drop(k).mean()), 3) for k in (2, 14)}; S["wo_2_and_14"] = float(T.b.drop([2, 14]).mean()); S["ivw"] = [float((T.b / T.se**2).sum() / (1 / T.se**2).sum()), float((1 / T.se**2).sum() ** -.5)]
    H = []
    for rank, key, fam, K, (D, sg), *_ in SU.S:
        if rank in SU.NOT_TESTABLE: continue
        r, tr = P.trades(rank, key); idx = tr[main[P.day[tr]]]; z = rk(sg * P.val(D, idx)); s1 = 1 if r.side == "long" else -1; o = dict(rank=rank)
        for y in ("fwd_30", "fwd_60", "fwd_eod"):
            if (y, r.adv) not in P._c:
                v = np.asarray(P.a[y], np.float32); ok = np.isfinite(v) & (P.adv >= r.adv) & np.asarray(P.a["m_full"])
                with np.errstate(all="ignore"): P._c[y, r.adv] = np.bincount(P.slot[ok], np.clip(v[ok], -4, 4), minlength=P.n_days * 63) / np.bincount(P.slot[ok], minlength=P.n_days * 63)
            c = P._c[y, r.adv][P.slot[idx]]; q = np.clip(np.asarray(P.a[y][idx], float), -4, 4); X = controls(P, idx, c, skip=(D,)); dd = dose(s1 * (q - c), z, X, P.day[idx]); o[y], o[y + "_se"] = dd[0], dd[1]; o[y + "_mean"] = np.nanmean(s1 * (q - c))
        H.append(o)
    H = pd.DataFrame(H); H.to_csv(OUT / "sk4_horizons.csv", index=False)
    S["horizons_no_exit"] = {y: dict(pooled=float(H[y].mean()), se_if_indep=float((H[y + "_se"] ** 2).sum() ** .5 / len(H)), right=int((H[y] > 0).sum()), mean_t2=int((H[y] / H[y + "_se"] >= 2.5).sum()), rest_mean=float(H[y + "_mean"].mean())) for y in ("fwd_30", "fwd_60", "fwd_eod")}
    (OUT / "sk4_dose.json").write_text(json.dumps(S, indent=1)); print(json.dumps(S, indent=1))

if sys.argv[1] == "compare":
    F = pd.read_csv(OUT / "t2_knock.csv"); F = F[F.testable]; F["gen"] = F.key.str.startswith("GEN"); C = pd.read_csv(OUT / "t4b_comparators.csv"); C = C[C.testable]; S = {}
    q = lambda x: dict(k=len(x), mean_b=round(x.b.mean(), 3), median_b=round(x.b.median(), 3), pos=round((x.b > 0).mean(), 2), mean_t=round(x.t.mean(), 2), t_ge_1_65=round((x.t >= 1.645).mean(), 3), t_ge_2=round((x.t >= 2).mean(), 3), t_le_m1_65=round((x.t <= -1.645).mean(), 3)) if len(x) else {}
    for s in ("all", "long", "short"):
        h = lambda x: x if s == "all" else x[x.side == s]
        S[s] = dict(top_gen=q(h(F[F.gen])), top_hand=q(h(F[~F.gen])), pool=q(h(C[C.src == "pool"])), random=q(h(C[C.src == "random"])))
    rng = np.random.default_rng(1227); g = F[F.gen]; ob = dict(b=g.b.mean(), t=g.t.mean())
    pl = C[C.src == "pool"]
    for m in ("b", "t"):
        sim = sum(rng.choice(pl[pl.side == s][m].to_numpy(), (20000, int((g.side == s).sum()))).sum(1) for s in ("long", "short")) / len(g); S["gen_vs_pool_same_sides_" + m] = dict(obs=float(ob[m]), pool_mean=float(sim.mean()), p_one_sided=float((sim >= ob[m]).mean()))
    for k in F[~F.gen].index: x = F.loc[k]; y = pl[pl.side == x.side]; S["hand_" + x.key] = dict(t=round(float(x.t), 2), pool_share_t_as_high=round(float((y.t >= x.t).mean()), 3), pool_share_b_as_high=round(float((y.b >= x.b).mean()), 3))
    (OUT / "sk4_compare.json").write_text(json.dumps(S, indent=1)); print(json.dumps(S, indent=1))

if sys.argv[1] == "days":   # GEN setups: trade-weighted vs day-weighted, and without the shock week 2025-04-03..04-11 (main window)
    R = []
    for rank, key, fam, K, *_ in SU.S:
        if rank in SU.NOT_TESTABLE or not key.startswith("GEN"): continue
        r, tr = P.trades(rank, key); tr = tr[main[P.day[tr]]]; g = np.clip(np.asarray(P.a[f"g_{r.side}_{r.geom}"][tr], float), -3, 3); c = P.ctrl(r)[P.slot[tr]]; n = P.net(r, tr); D = P.days[P.day[tr]]; q = ~((D >= "2025-04-03") & (D <= "2025-04-11"))
        f = pd.DataFrame(dict(g=g, c=c, rest=g - c, net=n, d=D)); e = f.groupby("d")[["g", "c", "rest", "net"]].mean().mean(); z = f.groupby("d").size().sort_values()
        R.append(dict(rank=rank, **{k: f[k].mean() for k in ("g", "c", "rest", "net")}, **{k + "_noApr": f[k][q].mean() for k in ("g", "c", "rest", "net")}, **{k + "_eqday": e[k] for k in ("g", "c", "rest", "net")}, top5days_share=z.tail(5).sum() / len(f)))
    F = pd.DataFrame(R); F.to_csv(OUT / "sk4_days.csv", index=False); print(F.round(3).to_string()); print(F.mean().round(3).to_string()); print((F[["net", "net_noApr", "net_eqday"]] > 0).sum())
