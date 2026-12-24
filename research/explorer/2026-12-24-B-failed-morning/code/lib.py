"""B5 shared library: panel days, event finder, per-stock table (features before the trigger, returns after it), costs, day statistics.
Bar j starts 09:30 + 5j min (09:50 = bar 4; the bar ending 11:00 = 17; the 15:55 bar = 77). Educational only - not financial advice."""
import glob, os, re, sys
import numpy as np, pandas as pd
DATA = os.environ["B5_DATA"]; HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + "/../results"; ROOT = HERE + "/../../../.."
HALF = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27",      # half days
        "2026-12-02", "2026-12-15"}                                 # stored bar files stop at 12:02 and 10:43 ET (A17)
K0, K1 = 16, 53            # trigger bar k: the bar ending 10:55 (starts 10:50) .. ending 14:00 (starts 13:55)
def days(): return [d for d in (os.path.basename(f)[:-4] for f in sorted(glob.glob(DATA + "/panel/*.npz"))) if ".tmp" not in d and d not in HALF]
def period(d): return "FIT" if d <= "2025-12-31" else "TEST"
def day(d):
    z = np.load(f"{DATA}/panel/{d}.npz"); return {k: z[k] for k in z.files}
def ff(c, o):              # last known close per bar (before the first print: that print's open)
    return pd.DataFrame(c).ffill(axis=1).to_numpy()
def groups():
    """symbol -> 'common' | 'etf'; anything absent = 'unknown'."""
    a = pd.read_csv(ROOT + "/research/swarm1010/w3_daily/assets_meta.csv"); u = pd.read_csv(ROOT + "/data/universe.csv")
    rx = re.compile(r"\bETFs?\b|\bETNs?\b|\bFunds?\b|ProShares|Direxion|iShares|SPDR|Tradr|GraniteShares|T-Rex|YieldMax|Vanguard|VanEck|Grayscale|\b[23]X\b|Notes due", re.I)
    g = {s: ("etf" if e else "common") for s, e in zip(a.symbol, a.is_etf.astype(str) == "True")}
    for s, n in zip(u.symbol, u["name"].astype(str)):
        if rx.search(n): g[s] = "etf"
        else: g.setdefault(s, "common")
    return g, dict(zip(u.symbol, u.easy_to_borrow.astype(str) == "True"))
def spy_m(z):
    i = int(np.flatnonzero(z["sym"] == "SPY")[0]); return i, (z["c"][i] - z["o"][i, 4]) / z["atr"][i]
def extreme(m, k):
    """Largest |m| on bars 4..min(17, k-1): (bar, signed value)."""
    e = min(17, k - 1); j = 4 + int(np.nanargmax(np.abs(m[4:e + 1]))); return j, m[j]
def trigger(m):
    for k in range(K0, K1 + 1):
        j, x = extreme(m, k)
        if abs(x) >= .20 and m[k] * np.sign(x) <= -.05 and m[k - 1] * np.sign(x) > -.05: return k, j, x
    return None
class Hist:
    """Rolling store of the last 20 earlier panel sessions inside 45 calendar days: SPY slope sums and volume to each bar."""
    def __init__(s): s.q = []
    def add(s, d, z):
        i, _ = spy_m(z); c = ff(z["c"], z["o"]); r = np.diff(np.log(c), axis=1); x = r[i]; ok = np.isfinite(r) & np.isfinite(x)
        r0 = np.where(ok, r, 0); X = np.where(ok, x, 0)
        s.q.append((d, dict(zip(z["sym"], np.c_[(r0 * X).sum(1), (X * X).sum(1), r0.sum(1), X.sum(1), ok.sum(1)])), dict(zip(z["sym"], np.nancumsum(z["v"], 1)))))
        s.q = s.q[-20:]
    def look(s, d, z, k):
        """beta (raw slope; daily fallback), sessions used, mean earlier volume to the end of bar k."""
        lim = str((pd.Timestamp(d) - pd.Timedelta(days=45)).date()); q = [t for t in s.q if t[0] >= lim]; i, _ = spy_m(z); n = len(z["sym"])
        b, m, v = np.full(n, np.nan), np.zeros(n, int), np.full(n, np.nan); ds = z["d_ret"][i]
        for a, y in enumerate(z["sym"]):
            w = [t[1][y] for t in q if y in t[1]]; m[a] = len(w)
            if len(w) >= 10:
                t = np.sum(w, 0); b[a] = (t[0] - t[2] * t[3] / t[4]) / (t[1] - t[3] ** 2 / t[4]); v[a] = np.mean([p[2][y][k] for p in q if y in p[2]])
            else:
                g = z["d_ret"][a]; ok = np.isfinite(g) & np.isfinite(ds)
                if ok.sum() >= 10: b[a] = np.cov(g[ok], ds[ok])[0, 1] / np.var(ds[ok], ddof=1)
        return np.clip(b, .2, 3), m, v
def table(d, z, hist, k, j, x, extra=0):
    """Per-stock rows for a (pseudo-)trigger at bar k. Returns after entry are bp of price, NOT signed. extra=1 enters one bar later."""
    i, _ = spy_m(z); s = -np.sign(x); D = np.sign(x); c, o, atr = ff(z["c"], z["o"]), z["o"], z["atr"]; b, nb, vv = hist.look(d, z, k)
    p0 = o[:, 4]; u = lambda a, q: (a / q - 1); sp = lambda a, q: u(a[i], q[i]); px = p0 / atr
    f1 = (u(c[:, j], p0) - b * sp(c[:, j], p0)) * px * D; f2 = (u(c[:, k], c[:, j]) - b * sp(c[:, k], c[:, j])) * px * D
    e = k + 2 + extra; ent = o[:, e]; x60 = o[:, e + 12]; x60 = np.where(np.isfinite(x60), x60, c[:, e + 11]); xc = np.where(np.isfinite(o[:, 77]), o[:, 77], c[:, 76])
    t = pd.DataFrame(dict(day=d, period=period(d), k=k, s=s, sym=z["sym"], adv=z["adv"], atr=atr, px=ent, beta=b, nb=nb, F1=f1, F2=f2, F3=(c[:, k] - p0) / atr * D,
        F4=np.where(vv > 0, np.nancumsum(z["v"], 1)[:, k] / vv, np.nan), F5=b, F6=(o[:, 0] - z["pc"]) / atr * D, F7=z["d_ret"][:, -1] * z["pc"] / atr * D,
        r60=(x60 / ent - 1) * 1e4, rc=(xc / ent - 1) * 1e4, gap=o[:, 0] / z["pc"]))
    t["spy60"], t["spyc"] = t.r60[i], t.rc[i]; t["spy_px"] = ent[i]
    t = t[(t.sym != "SPY") & t.gap.between(.6, 1.6) & t.px.notna() & t.beta.notna() & t.F1.notna() & t.F2.notna()].copy()
    for h in ("60", "c"):
        t["r" + h] = t["r" + h].clip(-2000, 2000); t["h" + h] = t["r" + h] - t.beta * t["spy" + h]
    return t
def fifth(t, f, within="beta"):
    """1..5 inside each day (5 = most with the morning trend); formed inside beta fifths unless within=None."""
    q = lambda g: np.ceil(g.rank(method="first") / len(g) * 5)
    if within is None: return t.groupby("day")[f].transform(q)
    bf = t.groupby("day")[within].transform(q); return t.groupby(["day", bf])[f].transform(q)
def spread_bp(adv, px):
    s = np.select([adv >= 1e9, adv >= 1e8, adv >= 5e7], [8., 10., 12.], 16.); return np.maximum(s, 100 / px)
def fees_bp(day, px):      # mcf config: SEC $20.60 per $1M from 2026-04-04, else 0 (2024: 27.80); TAF per share sold; CAT per share per side
    sec = 27.8 if day < "2025-05-14" else 0. if day < "2026-04-04" else 20.6
    return sec / 100 + ((.000195 if day >= "2026-01-01" else .000166) + .0001) / px * 1e4
def cost_bp(t, side, hedged=False, wide=1.):
    """Round-trip cost in bp of price per stock row; side = +1 / -1 (array). wide=2 stresses the $25-50M guess."""
    s = spread_bp(t.adv.to_numpy(), t.px.to_numpy()); s = np.where(t.adv < 5e7, s * wide, s); f = np.array([fees_bp(a, p) for a, p in zip(t.day, t.px)])
    c = 1 + np.maximum(1, 100 / t.px.to_numpy()) + s + f + 1.2 * (np.asarray(side) < 0)
    if hedged: c = c + t.beta.to_numpy() * (1 + 1 + .3 + np.array([fees_bp(a, p) for a, p in zip(t.day, t.spy_px)]))
    return c
def stats(v):
    """v = one value per day (Series indexed by day): n, mean, se, t, mean w/o best day / best 2, best-day share of the total (None if total <= 0)."""
    v = pd.Series(v).dropna(); n = len(v); se = v.std(ddof=1) / np.sqrt(n); z = v.sort_values(); T = v.sum()
    return dict(n=n, mean=round(v.mean(), 3), se=round(se, 3), t=round(v.mean() / se, 2), wo1=round(z[:-1].mean(), 3), wo2=round(z[:-2].mean(), 3), best_share=round(z.iloc[-1] / T, 3) if T > 0 else None)
