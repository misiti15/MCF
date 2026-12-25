"""B8 skeptic 1: independent rebuild from the panel files (does not import lib.py). 2-year screen. `python sk1_rebuild.py stats | raw RAWDIR`.
stats = trade lists, same-minute control, dose slope, date-clustered SE, pooled slope, T2 (11, 14, 9), against results/*.csv.
raw = the panel's R, close, ATR %, a few conditions rebuilt from raw 1-minute packs. Educational only - not financial advice."""
import glob, json, os, re, ast, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import rankdata
from setups import S as SETUPS
RES = Path(__file__).parents[1] / "results"; ROOT = Path(os.environ["MCF_ROOT"]); PD = Path(os.environ["B8_PANEL"])
col = lambda k: np.load(PD / f"a_{k}.npy", mmap_mode="r")
DAYS = pd.to_datetime(pd.read_csv(PD / "days.csv").date); SYM = pd.read_csv(PD / "syms.csv", keep_default_na=False).symbol.to_numpy(str)
day, sym, tod = np.load(PD / "day.npy"), np.load(PD / "sym.npy"), np.array(col("tod")); adv = np.array(col("adv20"))
halfs = pd.to_datetime(["2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24", "2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"])
assert not DAYS.between("2024-11-01", "2025-02-28").any()
good_day = (~DAYS.isin(halfs) & ~DAYS.between("2025-03-03", "2025-03-21") & (DAYS <= "2026-10-05")).to_numpy()
ROWOK = good_day[day] & np.array(col("m_full"))                 # main window only
sdkey = day.astype(np.int64) * 5000 + sym                       # own symbol-day key
minute = tod.astype(np.int32) // 100 * 60 + tod % 100; slotkey = day.astype(np.int64) * 1000 + minute - 590
HB = {"RWN3": ("short", "t1s1", 95e6, 950, 1030), "RWR4": ("short", "t05s1", 95e6, 950, 1100), "RWN5": ("short", "t1s1", 95e6, 1005, 1130),
      "HV1X": ("short", "t05s1c", 95e6, 1400, 1500), "ST3": ("short", "t1s1", 95e6, 950, 1500), "RW5": ("short", "t1s1", 95e6, 950, 1500)}
OPS = {"<=": np.less_equal, "<": np.less, ">=": np.greater_equal, ">": np.greater, "==": np.equal}

def spec(key):
    if key in HB: return dict(zip(("side", "geom", "adv", "lo", "hi"), HB[key]), conds=None)
    t = open(glob.glob(str(ROOT / f"research/generator/modules/{key}-*.py"))[0]).read(); g = lambda n: ast.literal_eval(re.search(rf"^{n} = (\[.*?\n\]|[^#\n]+)", t, re.M | re.S).group(1).strip())
    return dict(side=g("SIDE"), geom=g("GEOM"), adv=g("MIN_ADV"), lo=g("WINDOW")[0], hi=g("WINDOW")[1], conds=g("CONDS"))
def first_rows(i):                                               # earliest bar per symbol-day
    d = pd.DataFrame({"k": sdkey[i], "m": minute[i], "i": i}).sort_values(["k", "m"]); return np.sort(d.drop_duplicates("k").i.to_numpy())
def lag(k, i):                                                   # value of the row before in the same symbol-day
    c = col(k); j = np.maximum(i - 1, 0); return np.where((i > 0) & (sdkey[j] == sdkey[i]), np.asarray(c[j], float), np.nan)
def base(s): return np.flatnonzero(ROWOK & (adv >= s["adv"]) & (tod >= s["lo"]) & (tod <= s["hi"]))
def handconds(key, i):
    v = lambda k: np.asarray(col(k)[i], float); up = lambda k, x: ((v(k) > x) & (lag(k, i) <= x), np.isfinite(v(k)) & np.isfinite(lag(k, i)))
    if key == "RWN3": k, f = up("vwap_atr", 0); return k, f, (v("sma50_dist_pct") > 0) & (v("x_fromOpen") < -2) & (v("spy_fo") > 0)
    if key == "RWN5": k, f = up("vwap_atr", 0); return k, f, (v("sma50_dist_pct") > 0) & (v("x_fromOpen") < -2) & (v("x_fromOpen") < v("spy_fo")) & (v("volumeRatio") >= .45) & (DAYS.dt.dayofweek == 0).to_numpy()[day[i]]
    raise KeyError(key)
def split(key, s, K):                                            # rows meeting all but K, and whether K holds / is finite
    i = base(s)
    if s["conds"] is None: k, f, rest = handconds(key, i); return i[rest], k[rest], f[rest]
    for n, op, v in s["conds"]:
        if n != K: i = i[OPS[op](np.asarray(col(n)[i], np.float32), np.float32(np.float16(v)))]
    x = np.asarray(col(K)[i], np.float32); h = np.logical_and.reduce([OPS[op](x, np.float32(np.float16(v))) for n, op, v in s["conds"] if n == K]); return i, h, np.isfinite(x)
_C = {}
def control(s):                                                  # clipped universe mean per date-minute as a lookup Series
    k = (s["side"], s["geom"], s["adv"])
    if k not in _C:
        i = np.flatnonzero(ROWOK & (adv >= s["adv"])); g = np.asarray(col(f"g_{s['side']}_{s['geom']}")[i], np.float64); ok = np.isfinite(g)
        _C[k] = pd.Series(np.minimum(np.maximum(g[ok], -3), 3)).groupby(slotkey[i][ok]).mean()
    return _C[k]
rank = lambda x: np.where(np.isfinite(x), rankdata(np.where(np.isfinite(x), x, np.inf)) / np.isfinite(x).sum() - .5, np.nan)
def value(D, i): return np.asarray(col(D[:-4])[i], float) / np.asarray(col("atr_d_pct")[i], float) if D.endswith("/atr") else np.asarray(col(D)[i], float)
def fit(y, z, C, d):
    """full regression with the dose first; cluster sandwich by date; also leave-one-date-out (CR3) SE and the bootstrap pieces"""
    X = np.column_stack([z, C]); ok = np.isfinite(y) & np.isfinite(X).all(1); X, y, d = X[ok], y[ok], d[ok]; A = np.linalg.inv(X.T @ X); b = A @ X.T @ y; e = y - X @ b
    u, g = np.unique(d, return_inverse=True); G = len(u); sc = np.zeros((G, X.shape[1])); np.add.at(sc, g, X * e[:, None]); V = A @ (sc.T @ sc) @ A * G / (G - 1)
    XX = X.T @ X; Xy = X.T @ y; jk = np.array([(np.linalg.pinv(XX - X[g == q].T @ X[g == q]) @ (Xy - X[g == q].T @ y[g == q]))[0] for q in range(G)])
    e0 = y - X[:, 1:] @ np.linalg.lstsq(X[:, 1:], y, rcond=None)[0]; h = X @ A[0]                # influence of each row on the dose slope
    return b[0], np.sqrt(V[0, 0]), np.sqrt((G - 1) / G * ((jk - b[0]) ** 2).sum()), len(y), u, np.bincount(g, h * e0), np.bincount(g, h * e)
def dayt(x, d):
    ok = np.isfinite(x); x, d = x[ok], d[ok]; s = pd.Series(x - x.mean()).groupby(d).sum(); G = len(s); se = np.sqrt((s ** 2).sum() * G / (G - 1)) / len(x); return x.mean(), se, x.mean() / se, len(x), G

def stats():
    ref = pd.read_csv(RES / "t1_dose.csv").set_index("rank"); t2 = pd.read_csv(RES / "t2_knock.csv").set_index("rank"); out, inf0, inf1 = [], {}, {}
    W = set(json.loads((ROOT / "research/ultimate_1119/round5/hunt_volume/H5V_symbols.json").read_text())["W"])
    for rk, key, fam, K, (D, sg), *_ in SETUPS:
        if rk == 21: continue
        s = spec(key); i = base(s); tr = first_rows(i[np.asarray(col("m_" + (key if key in HB else str(rk)))[i])]); own = np.nan
        if key in ("RWN3", "RWN5"): j, h, f = split(key, s, K); own = first_rows(j[h])
        elif s["conds"]: j, h, f = split(key, s, K); own = first_rows(j[h])
        par = len(np.intersect1d(own, tr)) / len(np.union1d(own, tr)) if np.ndim(own) else np.nan
        g = np.asarray(col(f"g_{s['side']}_{s['geom']}")[tr], float); c = control(s).reindex(slotkey[tr]).to_numpy()
        if key == "HV1X":
            o = np.flatnonzero(ROWOK & (adv >= 95e6) & (tod >= 1400) & np.isin(SYM, list(W))[sym] & ~np.array(col("m_HV1X"))); q = pd.Series(np.clip(np.asarray(col("g_short_t05s1c")[o], float), -3, 3)).groupby(slotkey[o]).agg(["mean", "count", "size"])
            z = q["mean"].where(q["size"] >= 3).reindex(slotkey[tr]).to_numpy(); c = np.where(np.isfinite(z), z, c)
        y = np.clip(g, -3, 3) - c; a, ad, m = (rank(np.asarray(v, float)) for v in (col("atr_d_pct")[tr], adv[tr], tod[tr])); z = rank(sg * value(D, tr))
        ctl = np.column_stack([np.ones(len(tr)), a, m, ad, c, a * c]); b, se, se3, n, u, s0, s1 = fit(y, z, ctl, day[tr]); inf0[rk], inf1[rk] = (pd.Series(x, u) for x in (s0, s1)); r = ref.loc[rk]
        out.append(dict(rank=rk, key=key, n=len(tr), n_ref=r.n, days=len(np.unique(day[tr])), own_rule_overlap=par, b=b, b_ref=r.b, se=se, se_ref=r.se, t=b / se, se_jack=se3, t_jack=b / se3, mean_y=np.nanmean(y), market=np.nanmean(c), market_ref=r.market))
    F = pd.DataFrame(out).set_index("rank"); F["db"] = F.b - F.b_ref; F["dse"] = F.se - F.se_ref; print(F.round(4).to_string()); print("max |db|", F.db.abs().max(), "max |dse|", F.dse.abs().max(), "n mismatches", int((F.n != F.n_ref).sum()))
    I0 = pd.DataFrame(inf0).fillna(0); I1 = pd.DataFrame(inf1).fillna(0); rng = np.random.default_rng(77)
    sig = rng.choice([-1., 1.], (20000, len(I0)))
    def pool(ks): p = F.b[ks].mean(); d = sig @ I0[ks].mean(1).to_numpy(); G = len(I1); return dict(pooled=p, boot_se=d.std(), boot_p=float((d >= p).mean()), sandwich_se=float(np.sqrt((I1[ks].mean(1) ** 2).sum() * G / (G - 1))), signs=int((F.b[ks] > 0).sum()), n=len(ks))
    al = list(F.index); print("POOLED all", pool(al)); print("signs null p95", np.quantile((sig @ I0.to_numpy() > 0).sum(1), [.5, .95]), "p(signs>=obs)", ((sig @ I0.to_numpy() > 0).sum(1) >= (F.b > 0).sum()).mean())
    print("p wrong rank 29", float(((sig @ I0[29].to_numpy()) <= F.b[29]).mean()), "need", .1 / 30)
    for nm, dr in (("w/o 14", [14]), ("w/o 14, 2", [14, 2]), ("w/o 14, 2, 29", [14, 2, 29])): print("POST HOC", nm, pool([k for k in al if k not in dr]))
    w = 1 / F.se ** 2; print("POST HOC precision-weighted", (w * F.b).sum() / w.sum(), "sandwich se", np.sqrt(((I1 * w / w.sum()).sum(1) ** 2).sum()), "median b", F.b.median())
    for rk in (11, 14, 9):
        key, K = next((x[1], x[3]) for x in SETUPS if x[0] == rk); s = spec(key); j, h, f = split(key, s, K); tr = first_rows(np.flatnonzero(ROWOK & (adv >= s["adv"]) & (tod >= s["lo"]) & (tod <= s["hi"]) & np.array(col("m_" + (key if key in HB else str(rk)))))); fm = pd.Series(minute[j[h]]).groupby(sdkey[j[h]]).min()
        o = j[~h & f]; ff = fm.reindex(sdkey[o]).fillna(9999).to_numpy(); o = o[minute[o] < ff]; gg = np.asarray(col(f"g_{s['side']}_{s['geom']}"), float) if 0 else col(f"g_{s['side']}_{s['geom']}")
        go = np.clip(np.asarray(gg[o], float), -3, 3); mu = pd.Series(go).groupby(slotkey[o]).mean().reindex(slotkey[tr]).to_numpy(); yt = np.clip(np.asarray(gg[tr], float), -3, 3); d = yt - mu
        b, se, t, n, G = dayt(d, day[tr]); print("T2", rk, key, f"n={len(tr)} with comparator={n} days={G} b={b:.4f} se={se:.4f} t={t:.3f} | study b={t2.b[rk]:.4f} t={t2.t[rk]:.3f} share={n/len(tr):.3f}/{t2.share[rk]:.3f}")
        ds = pd.Series(d[np.isfinite(d)]).groupby(day[tr][np.isfinite(d)]).agg(["sum", "size"]); q = ds["sum"].idxmax(); print("   w/o best day", (ds["sum"].sum() - ds["sum"][q]) / (ds["size"].sum() - ds["size"][q]), "best-day share", ds["sum"][q] / ds["sum"].sum())
    F.reset_index().to_csv(RES / "sk1_rebuild.csv", index=False)

def path(h, l, c, e, R, side, geom, stop_after=None):
    """hand walk: enter at close e; each later 5-minute bar: stop first, then target, then move the trail for the NEXT bar"""
    tp, sl = {"t05s1": (.5, 1), "t1s1": (1, 1), "t1s05": (1, .5), "t05s05": (.5, .5), "hold": (None, 1), "holdtr": (None, 1), "t05s1c": (.5, 1)}[geom]; best = 0.; stop = -sl; q = 1 if side == "long" else -1; H, L = (h, l) if q == 1 else (l, h)
    for t in range(len(c) if stop_after is None else min(len(c), stop_after)):
        if q * (L[t] - e) / R <= stop + 1e-12: return stop, "stop" if best < 1 or geom != "holdtr" else "trail"
        if tp and q * (H[t] - e) / R >= tp - 1e-12: return tp, "target"
        best = max(best, q * (H[t] - e) / R)
        if geom == "holdtr" and best >= 1: stop = max(stop, best - 1)
        last = c[t]
    return q * (last - e) / R, "close"

def raw(folder, per=45):
    rng = np.random.default_rng(5); D = pd.read_parquet(ROOT / "research/history2y/data/daily.parquet"); D["date"] = pd.to_datetime(D.date); assert not D.date.between("2024-11-01", "2025-02-28").any()
    rows = []; pool_rows = []; frames = {}
    for f in sorted(Path(folder).glob("*.parquet")):
        dt = pd.Timestamp(f.stem); dc = int(np.flatnonzero(DAYS == dt)[0]); on = np.flatnonzero((day == dc) & ROWOK)
        T = []
        for rk, key, *_ in SETUPS:
            if rk == 21: continue
            s = spec(key); i = on[(adv[on] >= s["adv"]) & (tod[on] >= s["lo"]) & (tod[on] <= s["hi"])]; i = i[np.asarray(col("m_" + (key if key in HB else str(rk)))[i])]
            if len(i): T += [(rk, key, s["side"], s["geom"], x) for x in first_rows(i)]
        print(dt.date(), "panel rows", len(on), "setup trades", len(T), "setups firing", len({t[0] for t in T}))
        pk = [T[q] for q in rng.permutation(len(T))[:per]]
        gm = ["t05s1", "t1s1", "t1s05", "t05s05", "hold", "holdtr"]; pk += [(0, "random row", sd, g, on[rng.integers(len(on))]) for sd in ("long", "short") for g in gm for _ in range(5)] + [(0, "random row", "short", "t05s1c", on[rng.integers(len(on))]) for _ in range(5)]
        x = pd.read_parquet(f); x["symbol"] = x.symbol.astype(str); x = x[x.symbol.isin(set(SYM))]; t = pd.to_datetime(x.ts, utc=True).dt.tz_convert("America/New_York"); mm = (t.dt.hour * 60 + t.dt.minute).to_numpy(); x = x.assign(m=mm)[(mm >= 570) & (mm < 960)].sort_values(["symbol", "m"])
        x["b"] = (x.m - 570) // 5 * 5 + 575; B = x.groupby(["symbol", "b"]).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum")).reset_index()
        B["fo"] = (B.c / B.groupby("symbol").o.transform("first") - 1) * 100; tpv = (B.h + B.l + B.c) / 3 * B.v; B["vw"] = tpv.groupby(B.symbol).cumsum() / B.v.groupby(B.symbol).cumsum(); spy = B[B.symbol == "SPY"].set_index("b").fo; by = {k: g.reset_index(drop=True) for k, g in B.groupby("symbol")}
        d = D[D.date <= dt].sort_values(["symbol", "date"]); pc = d.groupby("symbol").close.shift(1); d["tr"] = np.fmax(d.high - d.low, np.fmax((d.high - pc).abs(), (d.low - pc).abs())); d = d.groupby("symbol").tail(15); at = d[d.date < dt].groupby("symbol").tr.apply(lambda v: v.tail(14).mean())
        # every row of the day: close and from-open against the raw bars
        chk = pd.DataFrame({"symbol": SYM[sym[on]], "b": minute[on], "pc": np.asarray(col("x_close")[on], float), "pfo": np.asarray(col("x_fromOpen")[on], float), "pvw": np.asarray(col("vwap_atr")[on], float), "patr": np.asarray(col("atr_d_pct")[on], float), "pspy": np.asarray(col("spy_fo")[on], float)}).merge(B, on=["symbol", "b"], how="left")
        A = chk.symbol.map(at).to_numpy(); print("  all rows: missing in raw", int(chk.c.isna().sum()), "| close off >0.01%", int(((chk.pc / chk.c - 1).abs() > 1e-4).sum()), "| from-open off >0.02pt", int(((chk.pfo - chk.fo).abs() > .02 + .001 * chk.fo.abs()).sum()), "| VWAP distance off >0.01 ATR", int(((chk.pvw - (chk.c - chk.vw) / A).abs() > .01).sum()),
              "| ATR% off >1% (rel)", int((np.abs(chk.patr / (A / chk.c * 100) - 1) > .01).sum()), "| SPY off", int(((chk.pspy - chk.b.map(spy)).abs() > .002).sum()), "of", len(chk))
        for rk, key, side, geom, i in pk:
            sy = SYM[sym[i]]; g = by[sy]; a = g[(g.b > minute[i]) & (g.b <= 955)]; e = float(g.c[g.b == minute[i]].iloc[0]); Rp = e * float(col("atr_d_pct")[i]) / 100 / 4; Rd = at[sy] / 4
            v = [path(a.h.to_numpy(), a.l.to_numpy(), a.c.to_numpy(), e, R, side, geom, 9 if geom == "t05s1c" else None) for R in (Rd, Rp)]; p = float(col(f"g_{side}_{geom}")[i]); rows.append(dict(date=str(dt.date()), rank=rk, key=key, symbol=sy, tod=int(tod[i]), side=side, geom=geom, panel=p, hand=v[0][0], hand_panelATR=v[1][0], how=v[0][1], full=g.b.max() >= 955, bars=len(a)))
    F = pd.DataFrame(rows); F["diff"] = F.panel - F.hand; F["mismatch"] = F["diff"].abs() > .005 + .002 * F.hand.abs(); F.to_csv(RES / "sk1_raw_check.csv", index=False)
    print(F.groupby(["date", F["rank"] > 0]).agg(n=("panel", "size"), mism=("mismatch", "sum"), maxdiff=("diff", lambda v: v.abs().max()), mean_panel=("panel", "mean"), mean_hand=("hand", "mean"))); print(F.groupby(["geom", "how"]).agg(n=("panel", "size"), mism=("mismatch", "sum"))); print(F[F.mismatch].to_string())
if __name__ == "__main__": stats() if sys.argv[1] == "stats" else raw(sys.argv[2])
