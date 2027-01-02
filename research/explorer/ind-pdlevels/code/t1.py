"""T1 of I16 (PREREG.md "T1. Each reading alone" + critic review): each prior-day-level / round-number reading alone -> P(next 3-min bar up), walk-forward by month.
Source of every number: 2-year backtest bars (1-min SIP, Hunch's 200 names). Adapted from ../ind-bb/code/t1.py (I14; itself I12's / I1's t1.py); no new engine:
the model is ielib.Bin1, the folds are ielib.Pack.folds, the scorer is ielib.skill's day-clustered ratio estimator (re-implemented with bincount and asserted equal).
usage: MCF_ROOT=... python t1.py PACK_DIR RESULTS_DIR SCRATCH_DIR [workers=1]      (DRY=1: labels and the next-bar move shuffled across rows, code test only, written to SCRATCH_DIR/dry_results)

Planned configurations scored here: 54.
  15 readings alone (M1 label)                                          kind "reading"      Holm over 15, queue bar t >= 3.73
   2 controls: ret1 alone (20 bins), per-ticker base rate               kind "control"
  15 x 2 checks (Holm over 15 printed inside each check table):
     bounce   refit on "next bar's close > the close of its own first minute" (pk.skip > 0)   against that label's training base rate
     ret1     after-last-bar control, exact form of critic clarification 2: 5 ret1 quintiles cut on the training rows x the reading's cells (missing = its own cell),
              shrunk with k = 2000 to the training base rate                                   against ret1 alone (the same 5 quintiles, same k)
   7 split-sensitivity refits (kind "nosplit", described, no verdict, outside Holm): the seven cents / round-price readings refitted AND scored on the names
     without a split (ex-date on or after 2025-03-01) only; list = RESULTS/t1_split_names.csv, written by splits.py before any scoring; against those names' training base rate
Every row: Brier (primary) and log-loss skill, day-clustered 95% CI and t, p from t with (days - 1) df, the date x bar clustered SE and t next to it,
value without the best day and without the top 2 days, best-day share, hit rate next to the majority rate, ECE, calibration slope,
and (critic clarification 1, same fit, not a configuration) the same skill on the rows where the reading exists ("ex_" columns): a Holm / queue-bar pass counts only if it also holds there.
Splits of the same predictions (not configurations): months, 5 time buckets, hindsight SPY open-to-close terciles (cut on the test sessions; a report split, never an input).
Direction of each reading's link (described, not a configuration): realised up-rate in the top quarter of the reading's cells minus the bottom quarter, on the M1 label
and the first-minute label, day-clustered.
Stage 1 (alone + controls) writes RESULTS/t1_main.csv first; stage 2 adds the checks.
Writes RESULTS/t1_main.csv, t1_checks.csv, t1_months.csv, t1_time.csv, t1_daytype.csv, t1_bins.csv, t1_direction.csv, t1_scoreboard.txt, t1_run.json.
Nothing per row is saved (SCRATCH_DIR holds only t1_partial.csv, the rows finished so far).
Educational only - not financial advice."""
import os, sys, time, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L

PK, RES, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); NW = int(sys.argv[4]) if len(sys.argv) > 4 else 1
RES.mkdir(exist_ok=True, parents=True); OUT.mkdir(exist_ok=True, parents=True)
K, QBAR = 2000, 3.73
t0 = time.time(); pk = L.Pack(PK); V = pk.valid; m = pk.m; W = 121 * len(pk.sym); NS = len(pk.sym)
R15, CAT = m["pd15"], set(m["pd_cat"])
assert len(R15) == 15 and len(CAT) == 7 and CAT <= set(R15) and len(pk.sym) == 200
CENTS = ["d05", "d10", "d100", "on_round", "rn_atr", "rn_side", "rn_cross"]; assert set(CENTS) <= set(R15)                 # PREREG: the seven cents / round-price readings of the split sensitivity
SPLITN = sorted(pd.read_csv(RES / "t1_split_names.csv").symbol); assert set(SPLITN) <= set(pk.sym) and 0 < len(SPLITN) < 200  # written by splits.py before any scoring
pos = lambda i: (np.searchsorted(V, i[0]), np.searchsorted(V, i[-1]) + 1)
F = [(mo, pos(a), pos(b)) for mo, a, b in pk.folds()]; T0, T1 = F[0][2][0], F[-1][2][1]; it = V[T0:T1]; NT = T1 - T0
assert sum(b[1] - b[0] for _, _, b in F) == NT and len(F) == 16
for mo, a, b in F: assert pk.day[a[1] - 1] < pk.day[b[0]]                        # training ends on an earlier session than the test month
ND = len(pk.dates); day = pk.day[T0:T1].astype(np.int64); tod = pk.tod(it); sy = pk.s(it); bar = (it // NS) % 121; barkey = day * 121 + bar
ud = np.unique(day); DF = len(ud) - 1
mon_codes = sorted(set(pk.month[ud])); monidx = np.array([mon_codes.index(x) if x in mon_codes else -1 for x in pk.month])[day]; assert len(mon_codes) == 16
HOLM1 = float(stats.t.isf(.025 / 15, DF))

# labels (all aligned with V)
nxt = pk.ret[1][V]                                                               # next bar's move in bp (the label's source; NOT the ret1 input)
Y = {"M1": pk.y[V].astype(np.float64)}
sk_ = pk.skip[V]; Y["skip"] = np.where(np.isfinite(sk_), (sk_ > 0).astype(float), np.nan)
DRY = bool(os.environ.get("DRY"))                                               # code test only: every label is shuffled across rows first, so no number of a DRY run is a result
if DRY:
    _o = np.random.default_rng(123).permutation(len(V)); Y = {k_: v_[_o] for k_, v_ in Y.items()}; nxt = nxt[_o]; print("*** DRY=1: labels shuffled, code test only; nothing below is a result ***", flush=True)
nxt_t = nxt[T0:T1]

# report splits (hindsight day type = split only)
_, spy_oc, _ = L.daytype(pk); q3 = np.quantile(spy_oc[ud], [1 / 3, 2 / 3]); dty = np.digitize(spy_oc, q3)[day]
def grid(name): return np.load(pk.d / f"{name}.npy", mmap_mode="r").reshape(-1)


SPLITS = {"month": (monidx, mon_codes), "time": (tod, L.TOD), "spy_day": (dty, ["down third", "middle third", "up third"])}
def wf(x, y, cat=False, ticker=False):
    """walk-forward P(up), training base rate, cell code and number of non-missing cells on the test rows. x, y aligned with V.
    Rows with a NaN label are not fitted on (their prediction is written and dropped by the scorer)."""
    p, b0, c, nc = np.full(NT, np.nan), np.full(NT, np.nan), np.zeros(NT, np.int16), np.zeros(NT, np.int16)
    for j, (_, a, b) in enumerate(F):
        xa, xb = x[a[0]:a[1]], x[b[0]:b[1]]
        ya = y[a[0]:a[1]]; k = np.isfinite(ya); xa, ya = xa[k], ya[k]; s = slice(b[0] - T0, b[1] - T0)
        if ticker: base = ya.mean(); n = int(max(xa.max(), xb.max())) + 1; t = (np.bincount(xa, ya, n) + K * base) / (np.bincount(xa, minlength=n) + K); p[s] = t[xb]; b0[s] = base
        else: M = L.Bin1(20, K, cat).fit(xa, ya); c[s] = M.code(xb); p[s] = M.t[c[s]]; b0[s] = M.base; nc[s] = len(M.e) + 1
    return p, b0, c, nc


def joint(y, r, x, cat):
    """after-last-bar control (PREREG critic clarification 2): 5 training quintiles of r x the cells of x (missing = its own cell), shrunk k = 2000 to the training base rate;
    returns (two-way table, r alone with the same 5 quintiles and k) on the test rows"""
    p, p0 = np.full(NT, np.nan), np.full(NT, np.nan)
    for _, a, b in F:
        a_, b_ = slice(*a), slice(*b); k = np.isfinite(y[a_]); ra, xa, ya = r[a_][k], x[a_][k], y[a_][k]; M = L.Bin1(5, K).fit(ra, ya); X = L.Bin1(20, K, cat).fit(xa, ya); n, w = len(M.t), len(X.t)
        c = M.code(ra) * w + X.code(xa); t = (np.bincount(c, ya, n * w) + K * M.base) / (np.bincount(c, minlength=n * w) + K)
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


def score(p, b0, y, tag, ex=None):
    """main row + split rows for the prediction p against the baseline b0 on the rows with a label"""
    k = np.isfinite(y) & np.isfinite(p) & np.isfinite(b0); p_, b_, y_, d = p[k], b0[k], y[k], day[k]; (B, G), (B0, G0) = L.bl(p_, y_), L.bl(b_, y_); s = stat(B0 - B, B0, d); g = stat(G0 - G, G0, d)
    _, seb, _, _, nb = cl(B0 - B, B0, barkey[k], ND * 121)
    r = dict(tag, brier_skill=s["skill"], lo=s["lo"], hi=s["hi"], se_day=s["se"], t=s["t"], p2=float(2 * stats.t.sf(abs(s["t"]), max(s["days"] - 1, 1))),
             se_bar=100 * seb, t_bar=s["skill"] / (100 * seb) if seb > 0 else np.nan, bars=nb,
             ll_skill=g["skill"], ll_lo=g["lo"], ll_hi=g["hi"], ll_t=g["t"], wo_best_day=s["wo_best_day"], wo_top2_days=s["wo_top2_days"], best_day_share=s["best_day_share"], days_better=s["days_better"],
             n=s["n"], days=s["days"], base_oos=y_.mean(), hit=((p_ > .5) == y_).mean(), hit_majority=((b_ > .5) == y_).mean(), share_guess_up=(p_ > .5).mean(),
             ece=L.ece(p_, y_), ece_base=L.ece(b_, y_), calib_slope=calib(p_, y_), p_sd=p_.std())
    if ex is not None:                                                           # critic clarification 1: the same predictions on the rows where the reading exists
        e_ = ex[k]
        if e_.sum() > 1 and len(np.unique(d[e_])) > 1:
            se_, ge_ = stat((B0 - B)[e_], B0[e_], d[e_]), stat((G0 - G)[e_], G0[e_], d[e_])
            r.update(ex_brier_skill=se_["skill"], ex_lo=se_["lo"], ex_hi=se_["hi"], ex_t=se_["t"], ex_p2=float(2 * stats.t.sf(abs(se_["t"]), max(se_["days"] - 1, 1))), ex_ll_skill=ge_["skill"],
                     ex_wo_best_day=se_["wo_best_day"], ex_wo_top2_days=se_["wo_top2_days"], ex_n=se_["n"], ex_days=se_["days"], ex_share=float(e_.mean()))
    sp = []
    for nm, (zc, labs) in SPLITS.items():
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


def direction(v, c, nc):
    """realised up-rate in the top quarter of the reading's cells minus the bottom quarter (cells are ordered by the reading; the missing cell is left out), in points,
    day-clustered, on both labels. Above 0 = a high reading was followed by more up bars (continuation for a signed reading); below 0 = fewer (reversal)."""
    q = np.ceil(nc / 4).astype(np.int64); top = (c < nc) & (c >= nc - q); bot = c < q; o = dict(variant=v, cells_top_bottom=int(np.median(q)), share_top=float(top.mean()), share_bottom=float(bot.mean()))
    for lab in ("M1", "skip"):
        y = Y[lab][T0:T1]; k = np.isfinite(y); r = []
        for u in (top & k, bot & k): a, n = np.bincount(day[u], y[u], ND), np.bincount(day[u], minlength=ND); r.append((a, n, a.sum() / n.sum()))
        (a1, n1, r1), (a2, n2, r2) = r; e = (a1 - r1 * n1) / n1.sum() - (a2 - r2 * n2) / n2.sum(); G = int(((n1 + n2) > 0).sum()); se = 100 * np.sqrt((e ** 2).sum() * G / (G - 1)); d = 100 * (r1 - r2)
        o.update({f"up_top_{lab}": 100 * r1, f"up_bottom_{lab}": 100 * r2, f"diff_pts_{lab}": d, f"diff_se_{lab}": se, f"diff_t_{lab}": d / se if se > 0 else np.nan})
    o["mean_next_bp_top"] = float(nxt_t[top].mean()); o["mean_next_bp_bottom"] = float(nxt_t[bot].mean()); o["link"] = "continuation" if o["diff_pts_M1"] > 0 else "reversal"; return o


# controls, computed once in the parent (the workers inherit them by fork)
RET1 = grid("ret1")[V].astype(np.float32); TK = pk.s(V)
P_R1, B0M, _, _ = wf(RET1, Y["M1"]); P_TK, _, _, _ = wf(TK, Y["M1"], ticker=True)
P_R5 = np.full(NT, np.nan)                                                       # ret1 alone in the after-last-bar form: 5 training quintiles, k = 2000 (the baseline of the "ret1" check; not a configuration)
for _, a, b in F: P_R5[b[0] - T0:b[1] - T0] = L.Bin1(5, K).fit(RET1[a[0]:a[1]], Y["M1"][a[0]:a[1]]).prob(RET1[b[0]:b[1]])


KEEP = ~np.isin(np.array(pk.sym), SPLITN)[TK]                                   # rows of the names without a split (aligned with V)


def one(v):
    """stage 1: the reading alone (M1 label) + its cells and direction"""
    cat = v in CAT; x = grid(v)[V].astype(np.float32); yM = Y["M1"][T0:T1]; ex = np.isfinite(x[T0:T1])
    p, b0, c, nc = wf(x, Y["M1"], cat); assert np.allclose(b0, B0M); r0, spl = score(p, b0, yM, dict(variant=v, kind="reading", label="M1", vs="training base rate"), ex); bn = bins_of(v, x[T0:T1], p, c); dr = direction(v, c, nc)
    r0["missing_share"] = float(1 - ex.mean()); r0["cells_max"] = int(c.max()) + 1
    if v in CENTS:                                                               # companion of the same fit (not a configuration): the all-names predictions scored on the no-split names' rows
        r1, _ = score(np.where(KEEP[T0:T1], p, np.nan), b0, yM, {}); r0.update(keepnames_brier_skill=r1["brier_skill"], keepnames_lo=r1["lo"], keepnames_hi=r1["hi"], keepnames_t=r1["t"], keepnames_n=r1["n"])
    print(f"{v:11s} alone {r0['brier_skill']:+.4f}% [{r0['lo']:+.4f},{r0['hi']:+.4f}] t {r0['t']:+.2f} t_bar {r0['t_bar']:+.2f} wo2 {r0['wo_top2_days']:+.4f} | where it exists {r0.get('ex_brier_skill', np.nan):+.4f}% t {r0.get('ex_t', np.nan):+.2f} | "
          f"{dr['link']} {dr['diff_pts_M1']:+.2f} pts (first-minute {dr['diff_pts_skip']:+.2f}) | {time.time()-t0:.0f}s", flush=True)
    return [r0], spl, bn, dr


def two(v):
    """stage 2: the two planned checks of one reading: bounce (first-minute label) and after-last-bar (on top of ret1)"""
    cat = v in CAT; x = grid(v)[V].astype(np.float32); yM = Y["M1"][T0:T1]; ex = np.isfinite(x[T0:T1]); rows, spl = [], []
    def add(p, b, y, kind, label, vs):
        r, s = score(p, b, y, dict(variant=v, kind=kind, label=label, vs=vs), ex); rows.append(r); spl.extend(s); return r
    pp, bb, _, _ = wf(x, Y["skip"], cat); rb = add(pp, bb, Y["skip"][T0:T1], "bounce", "skip", "training base rate")
    pj, pj0 = joint(Y["M1"], RET1, x, cat); assert np.allclose(pj0, P_R5); rr = add(pj, pj0, yM, "ret1", "M1", "ret1 alone (5 quintiles)")
    print(f"{v:11s} over ret1 {rr['brier_skill']:+.4f}% [{rr['lo']:+.4f},{rr['hi']:+.4f}] t {rr['t']:+.2f} | bounce {rb['brier_skill']:+.4f}% [{rb['lo']:+.4f},{rb['hi']:+.4f}] t {rb['t']:+.2f} | {time.time()-t0:.0f}s", flush=True)
    return rows, spl


def three(v):
    """split sensitivity: the reading refitted on the no-split names' training rows and scored on their test rows only (other rows: no prediction)"""
    cat = v in CAT; x = grid(v)[V].astype(np.float32); y = Y["M1"]; p, b0 = np.full(NT, np.nan), np.full(NT, np.nan)
    for _, a, b in F:
        ka = KEEP[a[0]:a[1]]; M = L.Bin1(20, K, cat).fit(x[a[0]:a[1]][ka], y[a[0]:a[1]][ka]); kb = KEEP[b[0]:b[1]]; s = slice(b[0] - T0, b[1] - T0)
        p[s] = np.where(kb, M.prob(x[b[0]:b[1]]), np.nan); b0[s] = np.where(kb, M.base, np.nan)
    r, s = score(p, b0, y[T0:T1], dict(variant=v, kind="nosplit", label="M1", vs="training base rate of the no-split names"), np.isfinite(x[T0:T1]))
    print(f"{v:11s} no-split names {r['brier_skill']:+.4f}% [{r['lo']:+.4f},{r['hi']:+.4f}] t {r['t']:+.2f} rows {r['n']} | {time.time()-t0:.0f}s", flush=True)
    return [r], s


def holm(p, fam=15):
    p = np.asarray(p, float); o = np.argsort(p); h = np.full(len(p), np.nan); h[o] = np.minimum(1, np.maximum.accumulate(p[o] * np.maximum(fam - np.arange(len(p)), 1))); return h


def finish(M):
    """Holm over the 15 inside each table (positive skill required), on all rows and on the rows where the reading exists; a pass counts only if it holds on both (critic clarification 1)"""
    M = M.copy()
    for kind in M.kind.unique():
        if kind in ("control", "nosplit"): continue                               # the split sensitivity is described only: outside Holm
        k = M.kind == kind; assert k.sum() == 15; M.loc[k, "p_holm"] = holm(M.loc[k, "p2"].to_numpy(), 15); M.loc[k, "ex_p_holm"] = holm(M.loc[k, "ex_p2"].to_numpy(), 15)
    M["pass_holm_all_rows"] = (M.p_holm < .05) & (M.brier_skill > 0); M["pass_holm_exists"] = (M.ex_p_holm < .05) & (M.ex_brier_skill > 0); M["pass_holm"] = M.pass_holm_all_rows & M.pass_holm_exists
    k = M.kind == "reading"; M["pass_queue_bar"] = k & (M.t >= QBAR) & (M.ex_t >= QBAR); return M


if __name__ == "__main__":
    yM = Y["M1"][T0:T1]
    (B_, _), (B0_, _) = L.bl(P_R1, yM), L.bl(B0M, yM); a_, b_ = stat(B0_ - B_, B0_, day), L.skill(B_, B0_, day)      # parity of the bincount scorer with ielib.skill (same formula), on the ret1 control
    assert all(np.isclose(a_[k], b_[k], rtol=1e-7, atol=1e-10, equal_nan=True) for k in ("skill", "se", "t", "lo", "hi", "wo_best_day", "best_day_share", "days_better")) and a_["days"] == b_["days"]
    print("split sensitivity: names with a split", len(SPLITN), "kept", 200 - len(SPLITN), "| test rows kept", int(KEEP[T0:T1].sum()), "of", NT, flush=True)
    print("rows valid", len(V), "test", NT, "test sessions", len(ud), "fit sessions", [(mo, len(np.unique(pk.day[a[0]:a[1]]))) for mo, a, b in F], flush=True)
    print("SPY open-to-close tercile cuts %", q3.round(3), "| test rows without a first-minute trade", int(np.isnan(Y["skip"][T0:T1]).sum()), "| tie share", float((nxt_t == 0).mean()),
          "| Holm first step t", round(HOLM1, 3), "| queue bar t", QBAR, flush=True)
    if DRY: RES = OUT / "dry_results"; RES.mkdir(exist_ok=True)                  # a DRY run never writes into the results folder
    main, spl, bins, dirs = [], [], [], []
    for v, p, b, vs in (("ret1", P_R1, B0M, "training base rate"), ("ticker", P_TK, B0M, "training base rate")):
        r, s = score(p, b, yM, dict(variant=v, kind="control", label="M1", vs=vs)); main.append(r); spl += s
        print(f"control {v:10s} {r['brier_skill']:+.4f}% [{r['lo']:+.4f},{r['hi']:+.4f}] t {r['t']:+.2f}", flush=True)
    r5, _ = score(P_R5, B0M, yM, dict(variant="ret1_q5", kind="baseline", label="M1", vs="training base rate"))      # the baseline of the after-last-bar check, printed for reference (same input as the ret1 control)
    print(f"baseline ret1 5 quintiles {r5['brier_skill']:+.4f}% t {r5['t']:+.2f}", flush=True)
    ff = dict(index=False, float_format="%.6g")
    with Pool(NW) as P:
        for rows, s, bn, dr in P.imap(one, R15, chunksize=1): main += rows; spl += s; bins += bn; dirs.append(dr); pd.DataFrame(main).to_csv(OUT / "t1_partial.csv", **ff)
        M = finish(pd.DataFrame(main)); M.to_csv(RES / "t1_main.csv", **ff); pd.DataFrame(bins).to_csv(RES / "t1_bins.csv", **ff); pd.DataFrame(dirs).to_csv(RES / "t1_direction.csv", **ff)
        S = pd.DataFrame(spl); S[S.split == "month"].to_csv(RES / "t1_months.csv", **ff); print("stage 1 written (t1_main.csv, t1_months.csv: readings alone + controls)", round(time.time() - t0), "s", flush=True)
        for rows, s in P.imap(two, R15, chunksize=1): main += rows; spl += s; pd.DataFrame(main).to_csv(OUT / "t1_partial.csv", **ff)
        for rows, s in P.imap(three, CENTS, chunksize=1): main += rows; spl += s; pd.DataFrame(main).to_csv(OUT / "t1_partial.csv", **ff)
    M = finish(pd.DataFrame(main)); CK = ("bounce", "ret1"); k = M.kind == "reading"; S = pd.DataFrame(spl)
    M0 = pd.read_csv(RES / "t1_main.csv"); M1_ = M[M.kind.isin(["reading", "control"])]; assert np.allclose(M0.brier_skill, M1_.brier_skill) and list(M0.pass_holm) == list(M1_.pass_holm)      # stage-1 file unchanged by stage 2
    M[~M.kind.isin(["reading", "control"])].to_csv(RES / "t1_checks.csv", **ff)
    for nm, f in (("month", "t1_months.csv"), ("time", "t1_time.csv"), ("spy_day", "t1_daytype.csv")): S[S.split == nm].to_csv(RES / f, **ff)
    A = M[k]; C = M[M.kind == "ret1"]; a = A.loc[A.brier_skill.idxmax()]; b = C.loc[C.brier_skill.idxmax()]; npass = {kind: int(M[M.kind == kind].pass_holm.sum()) for kind in ("reading",) + CK}
    npass_all = {kind: int(M[M.kind == kind].pass_holm_all_rows.sum()) for kind in ("reading",) + CK}
    C_, B_ = M[M.kind == "ret1"].set_index("variant"), M[M.kind == "bounce"].set_index("variant"); labs = []
    for v in A.variant[A.pass_holm]:                                             # critic clarification 3: mandatory label per Holm pass
        echo = not (C_.lo[v] > 0) or not (B_.brier_skill[v] > 0); labs.append(f"{v}: WEAK" + (" (last-bar echo / bounce)" if echo else ""))
    lab = "no reading passes Holm over 15 alone (no WEAK from T1)" if not labs else "; ".join(labs) + " - if T2 shows no incremental skill"
    NS_ = M[M.kind == "nosplit"]; ns = NS_.loc[NS_.brier_skill.idxmax()]; assert len(NS_) == 7
    nconf = len(M); assert nconf == 54
    txt = (f"Educational only - not financial advice\nI16 T1 scoreboard cell (2-year backtest bars): best of 15 alone: {a.variant} {a.brier_skill:+.4f}% [{a.lo:+.4f}, {a.hi:+.4f}] t {a.t:+.2f} | "
           f"best of 15 over ret1: {b.variant} {b.brier_skill:+.4f}% [{b.lo:+.4f}, {b.hi:+.4f}] t {b.t:+.2f}\n"
           f"pass Holm over 15 (all rows AND rows where the reading exists): alone {npass['reading']}; first-minute label {npass['bounce']}; over ret1 {npass['ret1']}   (all rows only: {npass_all})\n"
           f"pass the queue bar (t >= {QBAR}, also where the reading exists): {int(A.pass_queue_bar.sum())}\nlabel (fixed in PREREG): {lab}\nsplit sensitivity (7 cents / round-price readings, {200 - len(SPLITN)} names without a split, described only): best {ns.variant} {ns.brier_skill:+.4f}% [{ns.lo:+.4f}, {ns.hi:+.4f}] t {ns.t:+.2f}\nconfigurations scored: {nconf} (54 planned, 0 added)\n")
    (RES / "t1_scoreboard.txt").write_text(txt)
    json.dump(dict(configs=nconf, planned=54, split_names=SPLITN, nosplit_names=200 - len(SPLITN), nosplit_test_rows=int(KEEP[T0:T1].sum()), added=0, dry=DRY, test_rows=int(NT), test_sessions=int(len(ud)), valid_rows=int(len(V)), holm_first_step_t=HOLM1, queue_bar_t=QBAR, df=DF, holm_passes=npass, holm_passes_all_rows_only=npass_all,
                   labels=labs, ret1_q5_baseline=dict(brier_skill=r5["brier_skill"], lo=r5["lo"], hi=r5["hi"], t=r5["t"]), spy_tercile_cuts_pct=[float(x) for x in q3],
                   tie_share=float((nxt_t == 0).mean()), rows_without_first_minute=int(np.isnan(Y["skip"][T0:T1]).sum()), base_rate_oos=float(yM.mean()), base_rate_firstmin_oos=float(np.nanmean(Y["skip"][T0:T1])),
                   fit_sessions={mo: int(len(np.unique(pk.day[a[0]:a[1]]))) for mo, a, b in F}, test_rows_by_month={mo: int(b[1] - b[0]) for mo, a, b in F}, seconds=round(time.time() - t0)), open(RES / "t1_run.json", "w"), indent=1)
    pd.set_option("display.width", 260); print(M[["variant", "kind", "brier_skill", "lo", "hi", "t", "ex_brier_skill", "ex_t", "ll_skill", "wo_best_day", "wo_top2_days", "p_holm", "pass_holm"]].round(5).to_string()); print(txt); print("done", round(time.time() - t0), "s")
