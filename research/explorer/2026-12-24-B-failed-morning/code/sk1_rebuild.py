"""Skeptic 1: independent rebuild of B5 from the panel npz files (imports no analyst code; analyst files are read only to compare).
Rebuilds events, controls, betas, F1/F2, nested fifths, T2 raw/adjusted, both finalists (normal + late entry), market mean, control differences.
Educational only - not financial advice"""
import os, re, glob, numpy as np, pandas as pd
DATA = os.environ["B5_DATA"]; RES = os.path.dirname(os.path.abspath(__file__)) + "/../results/"; ROOT = RES + "../../../../"
DROP = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-02", "2026-12-15"}
DAYS = sorted(f[-14:-4] for f in glob.glob(DATA + "/panel/????-??-??.npz")); DAYS = [d for d in DAYS if d not in DROP]
assert not any("2024-11-01" <= d <= "2025-03-31" for d in DAYS)
per = lambda d: "TEST" if d[:4] == "2026" else "FIT"
Z = {}
for d in DAYS:
    with np.load(f"{DATA}/panel/{d}.npz") as f: Z[d] = {k: f[k].astype(float) if f[k].dtype.kind == "f" else f[k] for k in ("sym", "adv", "atr", "pc", "d_ret", "o", "c")}
def carry(c):
    c = c.copy()
    for t in range(1, 78): c[:, t] = np.where(np.isnan(c[:, t]), c[:, t - 1], c[:, t])
    return c
# groups (word list = the project's definition; own second list as a sensitivity)
am = pd.read_csv(ROOT + "research/swarm1010/w3_daily/assets_meta.csv"); un = pd.read_csv(ROOT + "data/universe.csv")
W = r"\bETFs?\b|\bETNs?\b|\bFunds?\b|ProShares|Direxion|iShares|SPDR|Tradr|GraniteShares|T-Rex|YieldMax|Vanguard|VanEck|Grayscale|\b[23]X\b|Notes due"
fund = set(am.symbol[am.is_etf.astype(str) == "True"]) | set(un.symbol[un["name"].astype(str).str.contains(W, case=False, regex=True)])
COMMON = (set(am.symbol) | set(un.symbol)) - fund; ETB = set(un.symbol[un.easy_to_borrow.astype(str) == "True"])
# per-session regression sums, universe-wide index
ALL = sorted(set().union(*[set(Z[d]["sym"]) for d in DAYS])); POS = {s: i for i, s in enumerate(ALL)}; SUM = np.zeros((len(DAYS), len(ALL), 5)); IN = np.zeros((len(DAYS), len(ALL)), bool); M = {}
for a, d in enumerate(DAYS):
    z = Z[d]; z["C"] = carry(z["c"]); z["ix"] = np.array([POS[s] for s in z["sym"]]); i = z["i"] = int(np.where(z["sym"] == "SPY")[0][0])
    r = np.log(z["C"][:, 1:] / z["C"][:, :-1]); x = np.broadcast_to(r[i], r.shape); g = ~np.isnan(r); y = np.where(g, r, 0); x = np.where(g, x, 0)
    SUM[a, z["ix"]] = np.stack([g.sum(1), x.sum(1), y.sum(1), (x * x).sum(1), (x * y).sum(1)], 1); IN[a, z["ix"]] = True; M[d] = (z["c"][i] - z["o"][i, 4]) / z["atr"][i]
def ext(m, k):
    b = list(range(4, min(17, k - 1) + 1)); j = max(b, key=lambda q: abs(m[q])); return j, m[j]
def trig(m):
    for k in range(16, 54):                              # bar 16 ends 10:55, bar 53 ends 14:00
        j, x = ext(m, k); D = 1 if x > 0 else -1
        if abs(x) >= .2 and D * m[k] <= -.05 and D * m[k - 1] > -.05: return k, j, x
EV = {d: q for d in DAYS if (q := trig(M[d]))}
CT = []
for d, (k, j, x) in EV.items():
    w = []
    for q in DAYS:
        if q == d or per(q) != per(d) or (q in EV and EV[q][0] <= k): continue
        jj, y = ext(M[q], k)
        if x * y > 0 and abs(abs(x) - abs(y)) <= .1 and abs(y) >= .2 and M[q][k] * np.sign(y) > -.05: w.append((abs(abs(x) - abs(y)), q, jj, y))
    CT += [(d, q, k, jj, y) for _, q, jj, y in sorted(w)[:3]]
def betas(d):
    a = DAYS.index(d); z = Z[d]; u = [b for b in range(max(0, a - 20), a) if (pd.Timestamp(d) - pd.Timestamp(DAYS[b])).days <= 45]; S = SUM[u][:, z["ix"]].sum(0); cnt = IN[u][:, z["ix"]].sum(0)
    n, x, y, xx, xy = S.T
    with np.errstate(all="ignore"): b = np.where(cnt >= 10, (n * xy - x * y) / (n * xx - x * x), np.nan)
    m = z["d_ret"][z["i"]]
    for q in np.where(cnt < 10)[0]:
        r = z["d_ret"][q]; g = ~np.isnan(r) & ~np.isnan(m)
        if g.sum() >= 10: b[q] = np.polyfit(m[g], r[g], 1)[0]
    return np.where(np.isnan(b), np.nan, np.clip(b, .2, 3))
def q5(v):
    n = len(v); r = np.empty(n, int); r[np.argsort(v, kind="stable")] = np.arange(1, n + 1); return (5 * r + n - 1) // n     # integer ceiling
def nested(v, b):
    o = np.zeros(len(v), int); B = q5(b)
    for f in range(1, 6): o[B == f] = q5(v[B == f])
    return o
def cost(day, adv, p, short):
    sp = np.where(adv >= 1e9, 8, np.where(adv >= 1e8, 10, np.where(adv >= 5e7, 12, 16))); c = 0.01 / p * 1e4
    sec = .278 if day < "2025-05-14" else (0 if day < "2026-04-04" else .206); taf = .000195 if day[:4] == "2026" else .000166
    return 1 + np.maximum(1, c) + np.maximum(sp, c) + sec + (taf + .0001) / p * 1e4 + 1.2 * short
def one(d, k, j, x, late=0, clip=2000, prerank=False, keep=False, com=COMMON):
    z = Z[d]; i = z["i"]; D = np.sign(x); s = -D; o, C, atr = z["o"], z["C"], z["atr"]; b = z.setdefault("beta", betas(d)); p0 = o[:, 4]; e = k + 2 + late
    leg = lambda a, q: (a - q) / q; mv1 = leg(C[:, j], p0); mv2 = leg(C[:, k], C[:, j]); f1 = D * p0 / atr * (mv1 - b * mv1[i]); f2 = D * p0 / atr * (mv2 - b * mv2[i])
    px = o[:, e]; out = np.where(np.isnan(o[:, 77]), C[:, 76], o[:, 77]); r = np.clip(1e4 * leg(out, px), -clip, clip); spy = r[i]; gap = o[:, 0] / z["pc"]
    base = np.array([t in com for t in z["sym"]]) & (gap >= .6) & (gap <= 1.6) & ~np.isnan(b) & ~np.isnan(f1) & ~np.isnan(f2); has = ~np.isnan(px)
    g = base if prerank else base & has; h = has[g]; b, f1, f2, r, px, adv, sym = b[g], f1[g], f2[g], r[g], px[g], z["adv"][g], z["sym"][g]; A, B = nested(f1, b), nested(f2, b)
    y = s * (r - b * spy); ok = h & ((s > 0) | np.array([t in ETB for t in sym])); net = s * r - cost(d, adv, px, s < 0)
    R = dict(raw=y[(A == 5) & h].mean() - y[(A == 1) & h].mean(), x=s * spy, fin1=net[(A == 1) & ok].mean(), fin2=net[(B == 5) & ok].mean(), g1=(s * r)[(A == 1) & ok].mean(), g2=(s * r)[(B == 5) & ok].mean(), mkt=net[ok].mean(), s=s, n=len(r))
    return (R, pd.DataFrame(dict(sym=sym, beta=b, F1=f1, F2=f2, rc=r, px=px))) if keep else R
def run(**kw):
    E = pd.DataFrame({d: one(d, *q, **kw) for d, q in EV.items()}).T.astype(float); K = pd.DataFrame([dict(event=d, day=q, **one(q, k, j, x, **{**kw, "late": 0})) for d, q, k, j, x in CT]); b = np.polyfit(K.x, K.raw, 1)[0]
    E["adj"] = E.raw - b * E.x; return E, K, b
def st(v): v = v.dropna(); w = v.sort_values(); return f"{len(v)} {v.mean():+.2f} t{v.mean() / v.std() * len(v) ** .5:+.2f} wo1 {w[:-1].mean():+.2f} wo2 {w[:-2].mean():+.2f} share {w.iloc[-1] / v.sum() if v.sum() > 0 else float('nan'):.2f}"
def show(n, v): T = v.index >= "2026"; print(f"{n:22s} FIT {st(v[~T])} | TEST {st(v[T])} | ALL {st(v)}")
def main():
    pd.set_option("display.width", 200); X = pd.read_csv(RES + "events.csv").set_index("day"); print("sessions", len(DAYS), "events mine/theirs", len(EV), len(X), "same k,j,x:", all(d in EV and EV[d][0] == r.k and EV[d][1] == r.j and abs(EV[d][2] - r.x) < 1e-6 for d, r in X.iterrows()))
    P = pd.concat([pd.read_parquet(f"{DATA}/ct_{p}.parquet", columns=["event", "day"]).drop_duplicates() for p in ("FIT", "TEST")]); print("control pairs", len(CT), len(P), "same set", {(a, b) for a, b, *_ in CT} == set(zip(P.event, P.day)))
    E, K, b = run(); T = pd.concat([pd.read_parquet(f"{DATA}/ev_{p}.parquet") for p in ("FIT", "TEST")]); T = T[T.grp == "common"]; print("dup index", T.index.duplicated().sum()); mx = {}
    for d, q in EV.items():
        t = one(d, *q, keep=True)[1].set_index("sym"); u = T[T.day == d].set_index("sym"); assert set(t.index) == set(u.index), (d, set(t.index) ^ set(u.index)); u = u.reindex(t.index)
        for c in t: mx[c] = max(mx.get(c, 0), float((t[c] - u[c]).abs().max()))
    print("max abs per-stock difference", {k: f"{v:.2g}" for k, v in mx.items()}, "b", round(b, 4))
    a = pd.read_csv(RES + "t23_t2_days.csv").set_index("day"); f = pd.read_csv(RES + "t5_oos_days.csv").set_index("d"); f.index.name = "day"
    for m, v in dict(raw=a.raw, adj=a.adj, x=a.x, fin1=f["F1|1|out|c|with"], fin2=f["F2|5|out|c|with"], mkt=f.ALL).items(): q = (E[m] - v).abs(); print(f"day by day {m}: n {q.notna().sum()} max diff {q.max():.4f} on {q.idxmax()}; days off > 0.02: {(q > .02).sum()}")
    def block(E, K, tag):
        print("--", tag)
        for c in ("raw", "adj", "fin1", "fin2"): show(c, E[c])
    block(E, K, "main"); show("gross1", E.g1); show("gross2", E.g2); show("market", E.mkt); show("fin1-market", E.fin1 - E.mkt); show("fin2-market", E.fin2 - E.mkt); show("SPY x", E.x)
    for c in ("fin1", "fin2"):
        for s, n in ((1, "down-fail(long)"), (-1, "up-fail(short)")): show(c + " " + n, E[c][E.s == s])
        show(c + " - controls", (E[c] - K.groupby("event")[c].mean()).dropna())
    show("F1 adj - controls", (E.adj - (K.raw - b * K.x).groupby(K.event).mean()).dropna())
    E.round(4).to_csv(RES + "sk1_days.csv", index_label="day"); K.round(4).to_csv(RES + "sk1_controls.csv", index=False)
    block(*run(late=1)[:2], "one bar later"); block(*run(prerank=True)[:2], "ranked before dropping no-entry-print stocks"); block(*run(clip=1e9)[:2], "no clip")
    own = set(un.symbol[un["name"].astype(str).str.contains(r"etf|etn|fund|trust|proshares|direxion|ishares|spdr|leverag|bull|bear|2x|3x|daily", case=False)]); block(*run(com=COMMON - own)[:2], f"stricter own fund words (drops {len(COMMON & own)} more)")
    c = ["2026-12-16", "2026-12-21", "2026-12-23"]; block(E.drop(c), K, "without events after 12-02"); print(E.loc[c, ["raw", "adj", "fin1", "fin2", "mkt", "x"]].round(1).to_string())
    print("-- SPY by eye"); 
    for d in ("2025-04-09", "2025-10-16", "2026-12-16"):
        z = Z[d]; i = z["i"]; k, j, x = EV[d]; o, c = z["o"][i], z["c"][i]; print(d, f"ATR {z['atr'][i]:.3f} pc {z['pc'][i]} P0 {o[4]:.2f} extreme bar {j} c {c[j]:.2f}; k {k} closes k-1..k {c[k-1]:.2f} {c[k]:.2f} level {o[4] - np.sign(x) * .05 * z['atr'][i]:.2f}; open k+1..k+2 {o[k+1]:.2f} {o[k+2]:.2f}; 15:55 open {o[77]:.2f}; signed bp {-np.sign(x) * (o[77] / o[k+2] - 1) * 1e4:+.1f}")
    print("-- daily bars: SPY pc vs previous panel session's last close, and median abs gap of all names (bp)")
    A = sorted(f[-14:-4] for f in glob.glob(DATA + "/panel/2026-1[12]-??.npz")); L = {}
    for d in A:
        with np.load(f"{DATA}/panel/{d}.npz") as z:
            i = list(z["sym"]).index("SPY"); cl = {s: q for s, q in zip(z["sym"], carry(z["c"].astype(float))[:, -1])}; e = [abs(p / L[s] - 1) * 1e4 for s, p in zip(z["sym"], z["pc"]) if s in L and L[s] > 0]
            if d >= "2026-11-30": print(d, "prev", str(z["prev"]), f"pc {z['pc'][i]:.2f} prev last bar {L['SPY']:.2f} atr {z['atr'][i]:.3f} median|diff| {np.nanmedian(e):.1f} max bar {np.where(~np.isnan(z['c'][i]))[0].max()}")
            L = cl
if __name__ == "__main__": main()
