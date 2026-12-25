"""B12 skeptic 1: independent rebuild (no lib.py, fires.py or analyst script). raw = own indicators, breadth and close table from the 5-minute files; fires = 13 rules' first signals against fires_old.npz; tests = P1, P2, P5, finalists' trades and placebo.
Usage: MCF_ROOT=.. B12_DATA=.. python sk1_rebuild.py raw old|new | fires | tests. Educational only - not financial advice."""
import ast, glob, json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as win
from scipy import stats as st
from scipy.signal import lfilter
RT = Path("/home/user/MCF"); DATA = Path(os.environ["B12_DATA"]); TR = Path(os.environ["MCF_ROOT"]); RES = Path(__file__).resolve().parents[1] / "results"; TMP = DATA.parent / "sk1"; TMP.mkdir(exist_ok=True)
SY = (RT / "research/lab_symbols.txt").read_text().split(); D0 = np.datetime64("2020-01-01"); FIRST = {"old": "2021-01-04", "new": "2025-03-24"}; CTX = ("breadth", "breadth_open", "spy_fo", "qqq_fo")
PICK = [11, 19, 34, 81, 117, 123, 132, 140, 145, 155, 170, 248, 259]; W = dict(OPEN=(590, 630), AM=(590, 660), LAM=(630, 720), MID=(660, 780), LUNCH=(690, 840), PM=(780, 900), LATE=(840, 900))
def hm(x): return x // 100 * 60 + x % 100
def rules():
    out = [dict(id=r.pool_id, j=json.loads(r.spec_json)) for r in pd.read_csv(RT / "research/gen_pool_1222/pool.csv").itertuples()]; out = [dict(id=o["id"], side=1 if o["j"]["side"] == "long" else -1, w=W[o["j"]["window"]], adv=float(o["j"]["min_adv"]), c=o["j"]["conds"]) for o in out]
    for f in sorted(glob.glob(str(TR / "research/generator/modules/GEN*.py"))):
        v = {t.id: ast.literal_eval(n.value) for n in ast.parse(Path(f).read_text()).body if isinstance(n, ast.Assign) for t in n.targets if getattr(t, "id", "") in ("SIDE", "WINDOW", "MIN_ADV", "CONDS")}
        out.append(dict(id=Path(f).stem, side=1 if v["SIDE"] == "long" else -1, w=tuple(map(hm, v["WINDOW"])), adv=float(v["MIN_ADV"]), c=v["CONDS"]))
    return out
def cmp(x, op, v, f32=True):
    if f32: x, v = np.asarray(x, np.float32), np.float32(v)
    with np.errstate(invalid="ignore"): return dict(zip(("<", "<=", ">", ">=", "=="), (x < v, x <= v, x > v, x >= v, x == v)))[op]
def roll(x, n, f=np.sum):                                                                    # exact window, no running-sum drift
    o = np.full(len(x), np.nan); o[n - 1:] = f(win(x, n), axis=1) if len(x) >= n else 0; return o
def lag(x, k): o = np.full(x.shape, np.nan); o[..., k:] = x[..., :-k]; return o
def ema(x, n): a = 2 / (n + 1); return lfilter([a], [1, a - 1], x, zi=[(1 - a) * x[0]])[0]
def rsi(c, n): d = np.diff(c, prepend=np.nan); g, l = roll(np.maximum(d, 0), n), roll(np.maximum(-d, 0), n); return np.where(l == 0, 100., 100 * g / (g + l))
def one(a):
    """one symbol: its close / volume tables, validity, and stock-side hits of the 13 rules (float32 as the plan's code, and float64)"""
    j, rg, feats = a; f = DATA / f"5Min_{rg}" / f"{SY[j].replace('/', '_')}.parquet"
    if not f.exists(): return j, None
    x = pd.read_parquet(f); x = x[~x.ts.duplicated()]
    if len(x) < 300: return j, None
    loc = x.ts.dt.tz_localize(None).to_numpy(); day = (loc.astype("datetime64[D]") - D0).astype(int); m = ((loc - loc.astype("datetime64[D]")) / np.timedelta64(1, "m")).astype(int); o, h, l, c, v = (x[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    ud, st0, di = np.unique(day, return_index=True, return_inverse=True); en = np.r_[st0[1:], len(c)] - 1; H, L = np.maximum.reduceat(h, st0), np.minimum.reduceat(l, st0); C, O = c[en], o[st0]; pc = lag(C, 1)
    tr = np.fmax(H - L, np.fmax(abs(H - pc), abs(L - pc))); atr = pd.Series(tr).rolling(14, min_periods=10).mean().shift(1).to_numpy(); adv = pd.Series(np.add.reduceat(c * v, st0)).rolling(20, min_periods=5).mean().shift(1).to_numpy()
    s = (m - 570) // 5; G = lambda z: (lambda g: (g.__setitem__((di, s), z), g)[1])(np.full((len(ud), 78), np.nan)); fo = (c / O[di] - 1) * 100
    cum = lambda z: (lambda q: q - np.r_[0., q][st0][di])(np.cumsum(z)); cv = cum(v); vw = np.divide(cum((h + l + c) / 3 * v), cv, out=np.full(len(c), np.nan), where=cv > 0); vd = (c - vw) / vw * 100
    r14 = rsi(c, 14); val = G(np.isfinite(atr[di]) & np.isfinite(r14))[:, 3:66] == 1; res = dict(day=ud, close=G(c).astype(np.float32), adv=adv, valid=val, up=(G(vd)[:, 3:66] > 0) & val, uo=(G(fo)[:, 3:66] > 0) & val, fo=G(fo)[:, 3:66])
    if not feats: return j, res
    A = np.where(atr > 0, atr, np.nan); a = A[di]; sv = np.sign(c - o) * v; hl = np.where(h > l, h - l, np.nan); sma = lambda n: roll(c, n) / n; e9, e21 = ema(c, 9), ema(c, 21); f3 = roll(sv, 3) / np.where(roll(v, 3) > 0, roll(v, 3), np.nan); f9 = roll(sv, 9) / np.where(roll(v, 9) > 0, roll(v, 9), np.nan)
    g = lambda z: np.where(val, G(z)[:, 3:66], np.nan); X = {}; c2, AA = g(c), A[:, None]; hod, lod = (np.fmax.accumulate(G(h), 1), np.fmin.accumulate(G(l), 1))
    X["dist_pdl_atr"] = g((c - lag(L, 1)[di]) / a); X["dist_pdh_atr"] = g((lag(H, 1)[di] - c) / a); X["rsi5"] = g(rsi(c, 5)); X["rsiSlope"] = g(r14 - lag(r14, 3)); X["flow_shift"] = g(f3 - lag(f9, 3)); X["upper_wick"] = g((h - np.maximum(o, c)) / hl); X["lower_wick"] = g((np.minimum(o, c) - l) / hl)
    X["vwap_atr"] = g((c - vw) / a); X["sma50_dist_pct"] = g((c / sma(50) - 1) * 100); X["sma20_dist_pct"] = g((c / sma(20) - 1) * 100); ed = g((e9 / e21 - 1) * 100); X["emaDiff_chg3"] = ed - lag(ed, 3)
    d = c2 - lag(c2, 1); W7 = win(np.pad(d, ((0, 0), (6, 0)), constant_values=np.nan), 7, axis=1); gu, lo = np.maximum(W7, 0).sum(2), np.maximum(-W7, 0).sum(2); X["rsi7"] = np.where(lo == 0, np.where(gu > 0, 100., 50.), 100 * gu / np.where(gu + lo > 0, gu + lo, np.nan)); X["rsi7"][np.isnan(gu)] = np.nan
    W12 = win(np.pad(c2, ((0, 0), (11, 0)), constant_values=np.nan), 12, axis=1); mu, sd = W12.mean(2), W12.std(2); sd[sd <= 0] = np.nan; X["bb_pctb12"] = (c2 - mu) / (4 * sd) + .5; X["ret3_atr"] = (c2 - lag(c2, 3)) / AA; X["ret3"] = (c2 / lag(c2, 3) - 1) * 100
    orh, orl = (np.where(val[:, 0], q[:, 3], np.nan)[:, None] for q in (hod, lod)); X["or_low_dist_atr"] = (c2 - orl) / AA; X["orb_fail_up"] = np.where(np.isnan(c2), np.nan, np.logical_or.accumulate(c2 > orh, 1) & (c2 < orh)); X["orb_fail_dn"] = np.where(np.isnan(c2), np.nan, np.logical_or.accumulate(c2 < orl, 1) & (c2 > orl))
    br = g(h - l); pr = win(np.pad(lag(br, 1), ((0, 0), (5, 0)), constant_values=np.nan), 6, axis=1).mean(2); X["range_exp"] = np.divide(br, pr, out=np.full(br.shape, np.nan), where=pr > 0)
    sg = np.sign(g(vd)); run = np.full(sg.shape, np.nan); run[:, 0] = np.where(np.isnan(sg[:, 0]), np.nan, 1)
    for k in range(1, 63): new = np.isfinite(sg[:, k]) & np.isfinite(sg[:, k - 1]) & (sg[:, k] != sg[:, k - 1]); run[:, k] = np.where(new, 1, (run[:, k - 1] if k > 1 else np.ones(len(sg))) + 1)
    X["vwap_side_bars"] = sg * run; clk = 590 + 5 * np.arange(63); R = rules(); hits = {}
    for q in PICK:
        r = R[q]; ok = [(clk >= r["w"][0]) & (clk <= r["w"][1]) & (adv >= r["adv"])[:, None] & val] * 2; near = np.full(ok[0].shape, np.inf)
        for k, op, z in r["c"]:
            if k in CTX: continue
            ok = [ok[i] & cmp(X[k], op, z, i == 0) for i in (0, 1)]
        hits[q] = ok
    return j, res | dict(hits=hits)
def raw(rg):
    t = time.time(); T = []; n = len(SY); ud = None
    with Pool(3, maxtasksperchild=60) as p:
        spy = one((SY.index("SPY"), rg, False))[1]["day"]; D = spy[spy >= (np.datetime64(FIRST[rg]) - D0).astype(int)]; CL = np.lib.format.open_memmap(TMP / f"close_{rg}.npy", "w+", np.float32, (len(D), 78, n)); CL[:] = np.nan; AD = np.full((len(D), n), np.nan); N, U, UO = (np.zeros((len(D), 63)) for _ in range(3)); F = {}; H = {q: [] for q in PICK}; odd = 0
        for j, r in p.imap_unordered(one, [(j, rg, rg == "old") for j in range(n)], chunksize=4):
            if r is None: continue
            k = np.flatnonzero(r["day"] >= D[0]); odd += (~np.isin(r["day"][k], D)).sum(); k = k[np.isin(r["day"][k], D)]; i = np.searchsorted(D, r["day"][k]); CL[i, :, j] = r["close"][k]; AD[i, j] = r["adv"][k]; N[i] += r["valid"][k]; U[i] += r["up"][k]; UO[i] += r["uo"][k]
            if SY[j] in ("SPY", "QQQ"): F[SY[j]] = np.full((len(D), 63), np.nan); F[SY[j]][i] = r["fo"][k]
            for q in r.get("hits", {}):
                a, b = (z[k] for z in r["hits"][q]); y, s = np.nonzero(a | b); H[q].append(np.c_[np.full(len(y), j), i[y], s, a[y, s], b[y, s]])
            if j % 200 == 0: print(rg, j, round(time.time() - t), flush=True)
    np.savez(TMP / f"ctx_{rg}.npz", D=D, adv=AD, n=N, breadth=U / N, breadth_open=UO / N, spy_fo=F["SPY"], qqq_fo=F["QQQ"]); np.savez(TMP / f"hits_{rg}.npz", **{str(q): np.concatenate(h) for q, h in H.items() if h}); print(rg, "stock-days on days SPY lacks", odd, round(time.time() - t))
if __name__ == "__main__":
    if sys.argv[1] == "raw": raw(sys.argv[2])
    else: import sk1_tests; getattr(sk1_tests, sys.argv[1])()
