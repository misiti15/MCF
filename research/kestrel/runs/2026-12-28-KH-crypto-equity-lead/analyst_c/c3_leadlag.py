"""Step 3 (EXPLORATORY, descriptive): lead-lag of 1-minute bitcoin returns vs each group's 1-minute returns, lags -5..+5.
DEV sessions only, minutes 09:50..15:54. Positive lag k = bitcoin at minute t against the group at minute t + k
(bitcoin leads). Only real consecutive bars are used (no filled prices), so a stale follower bar cannot fake a lead."""
import sys, json, glob, pickle
sys.path.insert(0, __import__("os").path.dirname(__file__))
from c_lib import *
B = Bars(); meta = pickle.load(open(f"{S}/analyst_c/meta.pkl", "rb")); pit = meta["pit"]
n = len(B.sessions); LAGS = list(range(-5, 6)); W0, W1 = 20, 385
R = np.full_like(B.C, np.nan); R[:, :, 1:] = np.log(B.C[:, :, 1:] / B.C[:, :, :-1])     # real consecutive bars only

# spot BTC/USD on the same minute grid (bar start, UTC -> ET); DEV dates only
spot = np.full((n, 390), np.nan)
for f in sorted(glob.glob(f"{S}/crypto_full/*.parquet")):
    mth = os.path.basename(f)[:7]
    if mth > DEV_END[:7]: continue                       # never open a month after the DEV block ends
    d = pd.read_parquet(f); assert str(d.t.min())[:10] >= "2025-03-01"
    d = d[d.symbol == "BTC/USD"].drop_duplicates("t"); et = d.t.dt.tz_convert("America/New_York")
    d = d.assign(day=et.dt.strftime("%Y-%m-%d"), m=(et.dt.hour * 60 + et.dt.minute - 570))
    d = d[(d.day <= DEV_END) & (d.m >= 0) & (d.m < 390) & d.day.isin(B.si)]
    spot[d.day.map(B.si).values, d.m.values] = d.c.values
RS = np.full_like(spot, np.nan); RS[:, 1:] = np.log(spot[:, 1:] / spot[:, :-1])
spot_ok = np.array([(d >= "2025-09-16") and d != "2026-03-12" for d in B.sessions])

def group_ret(names, i, min_n):
    ks = [IX[s] for s in names if pit[s][i]]
    if len(ks) < min_n: return None
    x = R[i, ks, :]; c = np.isfinite(x).sum(0)
    with np.errstate(invalid="ignore"):
        return np.where(c >= min_n, np.nansum(x, 0) / np.maximum(c, 1), np.nan)

def lagcorr(x, y):
    out = {}
    for k in LAGS:
        a = x[W0:W1]; idx = np.arange(W0, W1) + k; ok = (idx >= W0) & (idx < W1)
        b = np.full(len(a), np.nan); b[ok] = y[idx[ok]]
        m = np.isfinite(a) & np.isfinite(b)
        out[k] = np.corrcoef(a[m], b[m])[0, 1] if m.sum() >= 200 else np.nan
    return out

GR = {"EX": (EX, 2), "MIN": (MIN, 3), "TRE": (TRE, 1), "LEV": (LEV, 2), "CTL 1x funds": (CTL, 2), "STK": (STK, 3)}
OUT = {"corr": {}, "reg": {}, "names": {}}
for drv, X, sel in (("IBIT", R[:, IX["IBIT"], :], np.ones(n, bool)), ("BTC/USD spot (Alpaca)", RS, spot_ok)):
    targets = dict(GR)
    for g, (names, mn) in targets.items():
        rows_ = []
        for i in B.dev_idx:
            if not sel[i]: continue
            y = group_ret(names, i, mn)
            if y is None: continue
            c = lagcorr(X[i], y); c["session"] = B.sessions[i]; rows_.append(c)
        d = pd.DataFrame(rows_)
        OUT["corr"][f"{drv} -> {g}"] = {"sessions": len(d), **{str(k): dict(mean=float(d[k].mean()), day_t=day_t(d[k].dropna().values),
                                         share_pos=float((d[k] > 0).mean())) for k in LAGS}}
        # distributed-lag regression pooled, session jackknife: y[t] = a + sum_{k=0..5} b_k x[t-k]
        XX, YY, SS = [], [], []
        for i in B.dev_idx:
            if not sel[i]: continue
            y = group_ret(names, i, mn)
            if y is None: continue
            t = np.arange(W0 + 5, W1)
            xs = np.column_stack([X[i][t - k] for k in range(6)]); m = np.isfinite(xs).all(1) & np.isfinite(y[t])
            XX.append(xs[m]); YY.append(y[t][m]); SS.append(np.full(m.sum(), i))
        XX = np.vstack(XX); YY = np.concatenate(YY); SS = np.concatenate(SS)
        def fit(mask):
            A = np.column_stack([np.ones(mask.sum()), XX[mask]]); return np.linalg.lstsq(A, YY[mask], rcond=None)[0][1:]
        b = fit(np.ones(len(YY), bool))
        # delete-10-sessions block jackknife for the delayed share
        us = np.unique(SS); blocks = np.array_split(us, 30); sh_ = []
        for bl in blocks:
            bb = fit(~np.isin(SS, bl)); sh_.append(bb[1:].sum() / bb.sum())
        sh_ = np.array(sh_); G_ = len(sh_)
        OUT["reg"][f"{drv} -> {g}"] = dict(n_minutes=int(len(YY)), b=[float(v) for v in b], delayed_share=float(b[1:].sum() / b.sum()),
                                           delayed_share_se=float(math.sqrt((G_ - 1) / G_ * ((sh_ - sh_.mean()) ** 2).sum())))
        print(drv, g, "sessions", len(d), " ".join(f"{k:+d}:{d[k].mean():+.3f}" for k in LAGS), "| b", np.round(b, 3), "delayed", round(OUT['reg'][f'{drv} -> {g}']['delayed_share'], 3), "se", round(OUT['reg'][f'{drv} -> {g}']['delayed_share_se'], 3))
# IBIT vs spot (clock check, both directions) and SPY -> STK for context
rows_ = []
for i in B.dev_idx:
    if spot_ok[i]:
        c = lagcorr(RS[i], R[i, IX["IBIT"], :]); rows_.append(c)
d = pd.DataFrame(rows_); OUT["corr"]["BTC/USD spot -> IBIT"] = {"sessions": len(d), **{str(k): dict(mean=float(d[k].mean()), day_t=day_t(d[k].dropna().values), share_pos=float((d[k] > 0).mean())) for k in LAGS}}
print("spot->IBIT", " ".join(f"{k:+d}:{d[k].mean():+.3f}" for k in LAGS))
rows_ = []
for i in B.dev_idx:
    y = group_ret(STK, i, 3)
    if y is not None: rows_.append(lagcorr(R[i, IX["SPY"], :], y))
d = pd.DataFrame(rows_); OUT["corr"]["SPY -> STK"] = {"sessions": len(d), **{str(k): dict(mean=float(d[k].mean()), day_t=day_t(d[k].dropna().values), share_pos=float((d[k] > 0).mean())) for k in LAGS}}
print("SPY->STK", " ".join(f"{k:+d}:{d[k].mean():+.3f}" for k in LAGS))
# per name: lag -1, 0, +1, +2
for s in STK + LEV + CTL:
    rows_ = []
    for i in B.dev_idx:
        if pit[s][i]:
            rows_.append(lagcorr(R[i, IX["IBIT"], :], R[i, IX[s], :]))
    d = pd.DataFrame(rows_)
    if len(d) < 20: continue
    OUT["names"][s] = dict(sessions=len(d), **{str(k): float(d[k].mean()) for k in (-2, -1, 0, 1, 2)}, t_plus1=day_t(d[1].dropna().values), t_minus1=day_t(d[-1].dropna().values))
    print(s, OUT["names"][s])
json.dump(OUT, open(f"{S}/analyst_c/c3_results.json", "w"), indent=1, default=float)
