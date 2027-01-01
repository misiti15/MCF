"""T1 of I11 (PREREG.md "T1. Each reading alone"): each market-context reading alone -> P(next 3-min bar up), walk-forward by month.
Source of every number: 2-year backtest bars (1-min SIP, Hunch's 200 names). Adapted from ../ind-vwap/code/t1.py (I1) and ../ind-rs/code/t1*.py (I5); no new engine:
the model is ielib.Bin1, the folds are ielib.Pack.folds, the scorer is ielib.skill's day-clustered ratio estimator (re-implemented with bincount and asserted equal).
usage: MCF_ROOT=... python t1.py PACK_DIR RESULTS_DIR SCRATCH_DIR [workers=3]

Planned configurations scored here: 104 + the conditional ticker baselines.
  16 readings alone (M1 label)                                          kind "reading"      Holm over 16, queue bar t >= 3.73, 20 x 16 bar printed next to it
   3 controls: ret1 alone, per-ticker base rate, bar-of-day rate        kind "control"
  16 x 5 checks:
     bounce   refit on "next bar's close > the close of its own first minute"            against that label's training base rate
     ret1     20 ret1 bins x the reading's cells, k = 2000, shrunk to the ret1 bin       against the ret1-only table
     tod      p = logit(bar-of-day rate) + logit(Bin1) - logit(base)                     against the bar-of-day rate
     tie      refit and scored on rows whose next close changed                          against that label's training base rate
     placebo  the reading of ANOTHER session at the same bar and name (whole-session swap, one per fold, seed 0, training within training,
              test within the test month, no session keeps its own: ../ind-rs/code/t2.py order())   against the training base rate
   5 lagged Compass readings (the reading one 3-min bar earlier, from mkt_minute.npz)    kind "lag"
  + second baseline for readings that pass Holm alone: p = logit(ticker rate) + logit(Bin1) - logit(base), against the ticker rate   kind "over ticker rate"
Every row: Brier (primary) and log-loss skill, day-clustered 95% CI and t, p from t with (days - 1) df, the date x bar clustered SE and t next to it,
value without the best day and without the top 2 days, best-day share, hit rate next to the majority rate, ECE, calibration slope.
Splits of the same predictions (not configurations): months, 5 time buckets, hindsight SPY open-to-close terciles (cut on the test sessions),
hindsight SPY 09:50-to-close bucket at +-0.3%, beta sign, name class (../ind-rs/results/name_class.csv). The hindsight day type is a report split, never an input.
Writes RESULTS/t1_main.csv, t1_checks.csv, t1_months.csv, t1_time.csv, t1_daytype.csv, t1_daytype950.csv, t1_betasign.csv, t1_nameclass.csv, t1_bins.csv,
t1_over_ticker.csv, t1_scoreboard.txt, t1_run.json. Nothing per row is saved (SCRATCH_DIR is only created).
Educational only - not financial advice."""
import os, sys, time, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L

PK, RES, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); NW = int(sys.argv[4]) if len(sys.argv) > 4 else 3
RES.mkdir(exist_ok=True, parents=True); OUT.mkdir(exist_ok=True, parents=True)
K, QBAR = 2000, 3.73
t0 = time.time(); pk = L.Pack(PK); V = pk.valid; m = pk.m; W = 121 * len(pk.sym); NS = len(pk.sym)
R16, CAT, COMPASS = m["mkt16"], set(m["mkt_cat"]), m["mkt_a"]
assert len(R16) == 16 and len(CAT) == 8 and len(COMPASS) == 5 and len(pk.sym) == 200
pos = lambda i: (np.searchsorted(V, i[0]), np.searchsorted(V, i[-1]) + 1)
F = [(mo, pos(a), pos(b)) for mo, a, b in pk.folds()]; T0, T1 = F[0][2][0], F[-1][2][1]; it = V[T0:T1]; NT = T1 - T0
assert sum(b[1] - b[0] for _, _, b in F) == NT and len(F) == 16
for mo, a, b in F: assert pk.day[a[1] - 1] < pk.day[b[0]]                        # training ends on an earlier session than the test month
ND = len(pk.dates); day = pk.day[T0:T1].astype(np.int64); tod = pk.tod(it); sy = pk.s(it); bar = (it // NS) % 121; barkey = day * 121 + bar
ud = np.unique(day); assert len(ud) == 336, len(ud); DF = len(ud) - 1
mon_codes = sorted(set(pk.month[ud])); monidx = np.array([mon_codes.index(x) if x in mon_codes else -1 for x in pk.month])[day]; assert len(mon_codes) == 16
QBAR320 = float(stats.t.isf(.025 / 320, DF)); HOLM1 = float(stats.t.isf(.025 / 16, DF))

# labels (all aligned with V)
nxt = pk.ret[1][V]                                                               # next bar's move in bp (the label's source; NOT the ret1 input)
Y = {"M1": pk.y[V].astype(np.float64)}
sk_ = pk.skip[V]; Y["skip"] = np.where(np.isfinite(sk_), (sk_ > 0).astype(float), np.nan)
Y["tie"] = np.where(nxt != 0, Y["M1"], np.nan)
DRY = bool(os.environ.get("DRY"))                                               # code test only: every label is shuffled across rows first, so no number of a DRY run is a result
if DRY:
    _o = np.random.default_rng(123).permutation(len(V)); Y = {k_: v_[_o] for k_, v_ in Y.items()}; print("*** DRY=1: labels shuffled, code test only; nothing below is a result ***", flush=True)
nxt_t = nxt[T0:T1]

# report splits (hindsight day type = split only)
_, spy_oc, _ = L.daytype(pk); q3 = np.quantile(spy_oc[ud], [1 / 3, 2 / 3]); dty = np.digitize(spy_oc, q3)[day]
MM = np.load(pk.d / "mkt_minute.npz"); assert (MM["dates"] == pk.dates).all()
MMC = {v_: np.asarray(MM[v_]) for v_ in COMPASS}                                 # read in the parent: an open npz handle must not be shared by forked workers
s950 = MM["mk_spy950"]; spy950c = np.array([r[np.isfinite(r)][-1] if np.isfinite(r).any() else np.nan for r in s950])   # SPY 09:50 reference -> the session's last 1-min close
assert np.isfinite(spy950c[ud]).all(); d950 = np.where(spy950c > .3, 2, np.where(spy950c < -.3, 0, 1))[day]
beta = pk.f("beta_spy", it); bsg = np.where(np.isfinite(beta), (beta >= 0).astype(int), 2)
nc_ = pd.read_csv(Path(__file__).parents[2] / "ind-rs" / "results" / "name_class.csv").set_index("symbol").name_class.map({"single_stock": 0, "plain_etf": 1, "leveraged_or_inverse": 2})
assert set(pk.sym) == set(nc_.index) and nc_.notna().all(); ncl = nc_.reindex(pk.sym).to_numpy(int)[sy]
SPLITS = {"month": (monidx, mon_codes), "time": (tod, L.TOD), "spy_day": (dty, ["down third", "middle third", "up third"]),
          "spy_day950": (d950, ["down (< -0.3%)", "flat", "up (> +0.3%)"]), "beta_sign": (bsg, ["beta_spy < 0", "beta_spy >= 0", "beta_spy missing"]),
          "name_class": (ncl, ["single stock", "plain ETF", "leveraged / inverse"])}
FULLSPLIT = {"reading", "control", "ret1", "tod"}                                # the other checks get the month split only


def grid(name): return np.load(pk.d / f"{name}.npy", mmap_mode="r").reshape(-1)


def order(days, rng):
    """../ind-rs/code/t2.py order(): every session gets another session of the same set (one cycle; no session keeps its own)"""
    u = np.unique(days); q = rng.permutation(len(u)); nx = np.empty(len(u), int); nx[q] = np.roll(q, 1); return u, u[nx]


PERM = []                                                                        # per fold: source session for every session (training within training, test within the test month)
for mo, a, b in F:
    rng = np.random.default_rng(0); pm = np.full(ND, -1)
    ua, sa = order(pk.day[a[0]:a[1]], rng); ub, sb = order(pk.day[b[0]:b[1]], rng); pm[ua] = sa; pm[ub] = sb
    assert not (sa == ua).any() and not (sb == ub).any() and set(sa) == set(ua) and set(sb) == set(ub); PERM.append(pm)


def wf(x, y, cat=False, ticker=False, perm=False):
    """walk-forward P(up), training base rate and cell code on the test rows. x, y aligned with V (perm: x = the whole flat grid, swapped by sessions per fold).
    Rows with a NaN label are not fitted on (their prediction is written and dropped by the scorer)."""
    p, b0, c = np.full(NT, np.nan), np.full(NT, np.nan), np.zeros(NT, np.int16)
    for j, (_, a, b) in enumerate(F):
        if perm:
            src = lambda r: x[PERM[j][r // W] * W + r % W].astype(np.float32); xa, xb = src(V[a[0]:a[1]]), src(V[b[0]:b[1]])
        else: xa, xb = x[a[0]:a[1]], x[b[0]:b[1]]
        ya = y[a[0]:a[1]]; k = np.isfinite(ya); xa, ya = xa[k], ya[k]; s = slice(b[0] - T0, b[1] - T0)
        if ticker: base = ya.mean(); n = int(max(xa.max(), xb.max())) + 1; t = (np.bincount(xa, ya, n) + K * base) / (np.bincount(xa, minlength=n) + K); p[s] = t[xb]; b0[s] = base
        else: M = L.Bin1(20, K, cat).fit(xa, ya); c[s] = M.code(xb); p[s] = M.t[c[s]]; b0[s] = M.base
    return p, b0, c


def joint(y, r, x, cat):
    """I1 t1_added / I5 rslib.joint: 20 training-quantile bins of r x the cells of x, shrunk k = 2000 to the r-only table; returns (joint, r-only) on the test rows"""
    p, p0 = np.full(NT, np.nan), np.full(NT, np.nan)
    for _, a, b in F:
        a_, b_ = slice(*a), slice(*b); k = np.isfinite(y[a_]); ra, xa, ya = r[a_][k], x[a_][k], y[a_][k]; M = L.Bin1(20, K).fit(ra, ya); X = L.Bin1(20, K, cat).fit(xa, ya); n, w = len(M.t), len(X.t)
        c = M.code(ra) * w + X.code(xa); t = (np.bincount(c, ya, n * w) + K * np.repeat(M.t, w)) / (np.bincount(c, minlength=n * w) + K)
        s = slice(b[0] - T0, b[1] - T0); j = M.code(r[b_]); p[s] = t[j * w + X.code(x[b_])]; p0[s] = M.t[j]
    return p, p0


def calib(p, y):
    x = np.column_stack([np.ones(len(p)), L.logit(p)]); w = np.array([0., 1.])
    if x[:, 1].std() < 1e-9: return np.nan
    try:
        for _ in range(25):
            q_ = L.sig(x @ w); st = np.linalg.solve((x * (q_ * (1 - q_))[:, None]).T @ x, x.T @ (y - q_)); w += st
            if abs(st).max() < 1e-8: break
    except np.linalg.LinAlgError: return np.nan
    return float(w[1]) if abs(w[1]) < 1e3 else np.nan


def cl(g, z, key, n):
    """skill = sum g / sum z (g = baseline loss - model loss, z = baseline loss) with the cluster-robust SE of ielib.skill (ratio estimator) for any cluster key"""
    cnt = np.bincount(key, minlength=n); u = cnt > 0; d, zz = np.bincount(key, g, n)[u], np.bincount(key, z, n)[u]; s = d.sum() / zz.sum(); e = d - s * zz; G = int(u.sum())
    se = np.sqrt((e ** 2).sum() * G / max(G - 1, 1)) / zz.sum(); return s, se, d, zz, G


def stat(g, z, d):
    s, se, a, b, G = cl(g, z, d, ND); j = int(np.argmax(a)); w = np.argsort(-a)[2:]
    return dict(skill=100 * s, se=100 * se, t=s / se if se > 0 else np.nan, lo=100 * (s - 1.96 * se), hi=100 * (s + 1.96 * se), days=G, n=len(d), days_better=float((a > 0).mean()),
                wo_best_day=100 * (a.sum() - a[j]) / (b.sum() - b[j]) if G > 1 else np.nan, wo_top2_days=100 * a[w].sum() / b[w].sum() if len(w) else np.nan,
                best_day_share=float(a[j] / a.sum()) if a.sum() > 0 else np.nan)


def score(p, b0, y, tag, full):
    """main row + split rows for the prediction p against the baseline b0 on the rows with a label"""
    k = np.isfinite(y) & np.isfinite(p) & np.isfinite(b0); p_, b_, y_, d = p[k], b0[k], y[k], day[k]; (B, G), (B0, G0) = L.bl(p_, y_), L.bl(b_, y_); s = stat(B0 - B, B0, d); g = stat(G0 - G, G0, d)
    _, seb, _, _, nb = cl(B0 - B, B0, barkey[k], ND * 121)
    r = dict(tag, brier_skill=s["skill"], lo=s["lo"], hi=s["hi"], se_day=s["se"], t=s["t"], p2=float(2 * stats.t.sf(abs(s["t"]), max(s["days"] - 1, 1))),
             se_bar=100 * seb, t_bar=s["skill"] / (100 * seb) if seb > 0 else np.nan, bars=nb,
             ll_skill=g["skill"], ll_lo=g["lo"], ll_hi=g["hi"], ll_t=g["t"], wo_best_day=s["wo_best_day"], wo_top2_days=s["wo_top2_days"], best_day_share=s["best_day_share"], days_better=s["days_better"],
             n=s["n"], days=s["days"], base_oos=y_.mean(), hit=((p_ > .5) == y_).mean(), hit_majority=((b_ > .5) == y_).mean(), share_guess_up=(p_ > .5).mean(),
             ece=L.ece(p_, y_), ece_base=L.ece(b_, y_), calib_slope=calib(p_, y_), p_sd=p_.std())
    sp = []
    for nm, (zc, labs) in SPLITS.items():
        if nm != "month" and not full: continue
        zc = zc[k]
        for j, lb in enumerate(labs):
            u = zc == j
            if u.sum() < 2 or len(np.unique(d[u])) < 2: continue
            a, e = stat((B0 - B)[u], B0[u], d[u]), stat((G0 - G)[u], G0[u], d[u])
            sp.append(dict(tag, split=nm, bucket=lb, brier_skill=a["skill"], lo=a["lo"], hi=a["hi"], t=a["t"], ll_skill=e["skill"], n=a["n"], days=a["days"], wo_best_day=a["wo_best_day"],
                           wo_top2_days=a["wo_top2_days"], best_day_share=a["best_day_share"], p_up=y_[u].mean(), p_up_model=p_[u].mean(), p_up_baseline=b_[u].mean()))
    return r, sp


def bins_of(v, xt, p, c):
    """per Bin1 cell on the test rows: realised next-bar shares and the lean against the overall rate (points, day-clustered); described, not configurations"""
    yt, ys = Y["M1"][T0:T1], Y["skip"][T0:T1]; ks = np.isfinite(ys); mS = ys[ks].mean(); A, N = np.bincount(day, yt, ND), np.bincount(day, minlength=ND); R = A.sum() / N.sum(); G = int((N > 0).sum()); out = []
    for j in np.unique(c):
        u = c == j; w = np.isfinite(xt[u]); a, n = np.bincount(day[u], yt[u], ND), np.bincount(day[u], minlength=ND); r = a.sum() / n.sum(); e = (a - r * n) / n.sum() - (A - R * N) / N.sum()
        se = 100 * np.sqrt((e ** 2).sum() * G / (G - 1))
        out.append(dict(variant=v, bin=int(j), missing=bool(not w.any()), x_mean=float(xt[u][w].mean()) if w.any() else np.nan, x_min=float(xt[u][w].min()) if w.any() else np.nan, x_max=float(xt[u][w].max()) if w.any() else np.nan,
                        n=int(u.sum()), days=int((n > 0).sum()), bars=int(len(np.unique(barkey[u]))), p_up_model=100 * p[u].mean(), p_up_real=100 * r, lean_pts=100 * (r - R), lean_se=se, lean_t=100 * (r - R) / se if se > 0 else np.nan,
                        p_down_real=100 * (nxt_t[u] < 0).mean(), p_tie=100 * (nxt_t[u] == 0).mean(), mean_next_bp=float(nxt_t[u].mean()),
                        p_up_firstmin_label=100 * ys[u & ks].mean() if (u & ks).any() else np.nan, lean_firstmin_pts=100 * (ys[u & ks].mean() - mS) if (u & ks).any() else np.nan))
    return out


def lagged(v):
    """the reading one 3-min bar earlier, from the minute table (the grid equals the minute table at the bar's last minute: asserted)"""
    mm = MMC[v]; d_ = V // W; b_ = (V // NS) % 121 + m["g0"]; last = 3 * (b_ + 1) - 1; now = mm[d_, last]; g = grid(v)[V].astype(np.float32)
    assert np.array_equal(np.isnan(now), np.isnan(g)) and np.nanmax(np.abs(now - g)) < 1e-6, v
    return mm[d_, last - 3].astype(np.float32)


# controls, computed once in the parent (the workers inherit them by fork)
RET1 = grid("ret1")[V].astype(np.float32); TK = pk.s(V); BARV = ((V // NS) % 121).astype(np.int64)
P_R1, B0M, _ = wf(RET1, Y["M1"]); P_TK, _, _ = wf(TK, Y["M1"], ticker=True); P_BOD, _, _ = wf(BARV, Y["M1"], ticker=True)


def one(v):
    """all planned fits of one reading: alone, bounce, tie, over ret1, over time of day, placebo (+ lag for the Compass readings)"""
    cat = v in CAT; x = grid(v)[V].astype(np.float32); yM = Y["M1"][T0:T1]; rows, spl = [], []
    def add(p, b, y, kind, label, vs, full):
        r, s = score(p, b, y, dict(variant=v, kind=kind, label=label, vs=vs), full); rows.append(r); spl.extend(s); return r
    p, b0, c = wf(x, Y["M1"], cat); assert np.allclose(b0, B0M); r0 = add(p, b0, yM, "reading", "M1", "training base rate", True); bn = bins_of(v, x[T0:T1], p, c)
    r0["missing_share"] = float(np.isnan(x[T0:T1]).mean()); r0["cells_max"] = int(c.max()) + 1
    add(L.sig(L.logit(P_BOD) + L.logit(p) - L.logit(b0)), P_BOD, yM, "tod", "M1", "bar-of-day rate", True)
    for lab, kind in (("skip", "bounce"), ("tie", "tie")): pp, bb, _ = wf(x, Y[lab], cat); add(pp, bb, Y[lab][T0:T1], kind, lab, "training base rate", False)
    pj, pj0 = joint(Y["M1"], RET1, x, cat); assert np.allclose(pj0, P_R1); add(pj, pj0, yM, "ret1", "M1", "ret1-only table", True)
    pp, bb, _ = wf(grid(v), Y["M1"], cat, perm=True); rp = add(pp, bb, yM, "placebo", "M1", "training base rate", False)
    if v in COMPASS: pp, bb, _ = wf(lagged(v), Y["M1"], cat); add(pp, bb, yM, "lag", "M1", "training base rate", False)
    print(f"{v:13s} alone {r0['brier_skill']:+.4f}% [{r0['lo']:+.4f},{r0['hi']:+.4f}] t {r0['t']:+.2f} t_bar {r0['t_bar']:+.2f} wo2 {r0['wo_top2_days']:+.4f} | placebo {rp['brier_skill']:+.4f}% t {rp['t']:+.2f} | {time.time()-t0:.0f}s", flush=True)
    return rows, spl, bn


def holm(p, fam=16):
    p = np.asarray(p, float); o = np.argsort(p); h = np.full(len(p), np.nan); h[o] = np.minimum(1, np.maximum.accumulate(p[o] * np.maximum(fam - np.arange(len(p)), 1))); return h


if __name__ == "__main__":
    yM = Y["M1"][T0:T1]
    # parity of the bincount scorer with ielib.skill (same formula), on the ret1 control
    (B_, _), (B0_, _) = L.bl(P_R1, yM), L.bl(B0M, yM); a_, b_ = stat(B0_ - B_, B0_, day), L.skill(B_, B0_, day)
    assert all(np.isclose(a_[k], b_[k], rtol=1e-7, atol=1e-10, equal_nan=True) for k in ("skill", "se", "t", "lo", "hi", "wo_best_day", "best_day_share", "days_better")) and a_["days"] == b_["days"]
    print("rows valid", len(V), "test", NT, "test sessions", len(ud), "fit sessions", [(mo, len(np.unique(pk.day[a[0]:a[1]]))) for mo, a, b in F], flush=True)
    print("SPY open-to-close tercile cuts %", q3.round(3), "| 09:50-to-close buckets (down, flat, up) sessions", np.bincount(np.where(spy950c[ud] > .3, 2, np.where(spy950c[ud] < -.3, 0, 1)), minlength=3),
          "| test rows without a first-minute trade", int(np.isnan(Y["skip"][T0:T1]).sum()), "| tie share", float((nxt_t == 0).mean()), "| beta_spy < 0 share", float((bsg == 0).mean()),
          "| Holm first step t", round(HOLM1, 3), "| queue bar t", QBAR, "| 20 x 16 bar t", round(QBAR320, 3), flush=True)
    main, spl, bins = [], [], []
    for v, p, b, vs in (("ret1", P_R1, B0M, "training base rate"), ("ticker", P_TK, B0M, "training base rate"), ("bar_of_day", P_BOD, B0M, "training base rate")):
        r, s = score(p, b, yM, dict(variant=v, kind="control", label="M1", vs=vs), True); main.append(r); spl += s
        print(f"control {v:10s} {r['brier_skill']:+.4f}% [{r['lo']:+.4f},{r['hi']:+.4f}] t {r['t']:+.2f}", flush=True)
    with Pool(NW) as P:
        for rows, s, bn in P.imap(one, R16, chunksize=1): main += rows; spl += s; bins += bn
    M = pd.DataFrame(main)
    for kind in ("reading", "bounce", "ret1", "tod", "tie"):                     # Holm over the 16, inside each table; positive skill required
        k = M.kind == kind; assert k.sum() == 16; M.loc[k, "p_holm"] = holm(M.loc[k, "p2"].to_numpy(), 16)
    M["pass_holm"] = (M.p_holm < .05) & (M.brier_skill > 0); k = M.kind == "reading"
    M["pass_queue_bar"] = k & (M.t >= QBAR); M["pass_queue_bar_20x16"] = k & (M.t >= QBAR320)
    # conditional second baseline: only the readings that pass Holm alone
    sec = []
    for v in M[k & M.pass_holm].variant:
        p, b0, _ = wf(grid(v)[V].astype(np.float32), Y["M1"], v in CAT); r, s = score(L.sig(L.logit(P_TK) + L.logit(p) - L.logit(b0)), P_TK, yM, dict(variant=v, kind="over ticker rate", label="M1", vs="ticker rate"), True); sec.append(r); spl += s
    S = pd.DataFrame(spl); ff = dict(index=False, float_format="%.6g")
    M[M.kind.isin(["reading", "control"])].to_csv(RES / "t1_main.csv", **ff); M[~M.kind.isin(["reading", "control"])].to_csv(RES / "t1_checks.csv", **ff)
    pd.DataFrame(sec, columns=None if sec else list(M.columns[:12])).to_csv(RES / "t1_over_ticker.csv", **ff)
    for nm, f in (("month", "t1_months.csv"), ("time", "t1_time.csv"), ("spy_day", "t1_daytype.csv"), ("spy_day950", "t1_daytype950.csv"), ("beta_sign", "t1_betasign.csv"), ("name_class", "t1_nameclass.csv")):
        S[S.split == nm].to_csv(RES / f, **ff)
    pd.DataFrame(bins).to_csv(RES / "t1_bins.csv", **ff)
    A = M[k]; C = M[M.kind == "ret1"]; Td = M[M.kind == "tod"]; a = A.loc[A.brier_skill.idxmax()]; b = C.loc[C.brier_skill.idxmax()]
    n_alone, n_r1, n_tod, n_b, n_tie = int(A.pass_holm.sum()), int(C.pass_holm.sum()), int(Td.pass_holm.sum()), int(M[M.kind == "bounce"].pass_holm.sum()), int(M[M.kind == "tie"].pass_holm.sum())
    lab = "no reading passes Holm over 16 alone" if n_alone == 0 else "; ".join(x for x in ("WEAK (last bar only): no reading passes Holm over 16 in the over-ret1 table" if n_r1 == 0 else f"{n_r1} of 16 pass Holm in the over-ret1 table",
                                                                                         "WEAK (time of day only): no reading passes Holm over 16 in the over-time-of-day table" if n_tod == 0 else f"{n_tod} of 16 pass Holm in the over-time-of-day table"))
    nconf = len(M) + len(sec)
    txt = (f"Educational only - not financial advice\nI11 T1 scoreboard cell (2-year backtest bars): best of 16 alone: {a.variant} {a.brier_skill:+.4f}% [{a.lo:+.4f}, {a.hi:+.4f}] t {a.t:+.2f} | "
           f"best of 16 over ret1: {b.variant} {b.brier_skill:+.4f}% [{b.lo:+.4f}, {b.hi:+.4f}] t {b.t:+.2f}\n"
           f"pass Holm over 16: alone {n_alone}; first-minute label {n_b}; over ret1 {n_r1}; over time of day {n_tod}; changed closes {n_tie}\n"
           f"pass the queue bar (t >= {QBAR}): {int(A.pass_queue_bar.sum())}; pass the 20 x 16 bar (t >= {QBAR320:.2f}): {int(A.pass_queue_bar_20x16.sum())}\nlabel: {lab}\nconfigurations scored: {nconf} (104 planned + {len(sec)} ticker second baselines)\n")
    (RES / "t1_scoreboard.txt").write_text(txt)
    json.dump(dict(configs=nconf, planned=104, ticker_baselines=len(sec), test_rows=int(NT), test_sessions=int(len(ud)), valid_rows=int(len(V)), holm_first_step_t=HOLM1, queue_bar_t=QBAR, queue_bar_20x16_t=QBAR320, df=DF,
                   spy_tercile_cuts_pct=[float(x) for x in q3], daytype950_sessions=dict(zip(["down", "flat", "up"], [int(x) for x in np.bincount(np.where(spy950c[ud] > .3, 2, np.where(spy950c[ud] < -.3, 0, 1)), minlength=3)])),
                   tie_share=float((nxt_t == 0).mean()), rows_without_first_minute=int(np.isnan(Y["skip"][T0:T1]).sum()), beta_negative_share=float((bsg == 0).mean()), base_rate_oos=float(yM.mean()),
                   fit_sessions={mo: int(len(np.unique(pk.day[a[0]:a[1]]))) for mo, a, b in F}, test_rows_by_month={mo: int(b[1] - b[0]) for mo, a, b in F}, seconds=round(time.time() - t0)), open(RES / "t1_run.json", "w"), indent=1)
    pd.set_option("display.width", 260); print(M[["variant", "kind", "brier_skill", "lo", "hi", "t", "t_bar", "ll_skill", "wo_best_day", "wo_top2_days", "p_holm", "pass_holm"]].round(5).to_string()); print(txt); print("done", round(time.time() - t0), "s")
