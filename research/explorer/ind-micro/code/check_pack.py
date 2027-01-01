"""I12 pack validation. INPUT AGAINST INPUT ONLY: no label, no forward return, no R is read or compared with any reading.
Educational only - not financial advice.

usage: MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python check_pack.py BARS1_DIR PACK_DIR SCRATCH_DIR OUT_JSON
Checks
 1. meta.json: dates (first / last / count, nothing before 2025-03-03, nothing in the locked block), symbols, lists, I1 conventions.
 2. bars on disk: all 200 symbols have a parquet; earliest timestamp of every file is after the locked block.
 3. shapes and dtypes of every grid; raw files.
 4. the 16 readings: NaN share on the guessable rows (ielib.Pack.valid), value ranges, category shares; identities between readings and v2's own inputs.
 5. point-in-time audit A (independent code): 3 random days x 5 random bars (seed 12). Each name's 1-min bars of that day are cut after the bar's
    last minute, turned into 3-min bars with plain pandas (not Hunch's bars3) and the 10 ms_* + clv0 / body / uwick / lwick / clv1 are recomputed with
    plain loops (mslib.ms_feats_slow), then compared with the pack. ATR for ms_pin's size rule is the pack's own raw_atr (Hunch's value).
 6. point-in-time audit B (the builder itself on cut input): for one of those bars per day, every 1-min bar after the bar's close (that day and all
    later days) is dropped, the builder's chunk() is re-run, and EVERY feature in the pack (Hunch inputs + ms_*) at that bar is compared.
    The same window is also built WITHOUT the cut: cut against not-cut is the clean look-ahead test; not-cut against the pack shows what the
    warm-up window's start alone changes (Hunch v2's rolling sums are float32 running totals from the first session loaded).
 7. ielib.Pack loads; folds() months and sizes (row counts only); row counts next to I11's pack (same bars, other build)."""
import json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
B1, PK, SCR, OUTJ = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
sys.argv = ["build.py", str(B1), str(SCR)]                     # build.py reads its paths at import; OUT = scratch (chunk() writes there)
import build as BD
import ielib, mslib
from mcf.data.bars import close_min
from mcf.hunch import data as D, v2 as V
SCR.mkdir(parents=True, exist_ok=True); R = {}; t0 = time.time()
def say(*a): print(*a, flush=True)
meta = json.load(open(PK / "meta.json")); dates = meta["dates"]; SYM = meta["symbols"]; nd = len(dates); G0 = meta["g0"]
LOCK = ("2024-11-01", "2025-02-28"); L = lambda f: np.load(PK / f"{f}.npy", mmap_mode="r")
eqn = lambda a, c: (a == c) | (np.isnan(a) & np.isnan(c))

# ---- 1. meta
R["meta"] = dict(first=dates[0], last=dates[-1], n=nd, sorted_unique=dates == sorted(set(dates)), before_2025_03_03=sum(d < "2025-03-03" for d in dates),
                 in_locked=sum(LOCK[0] <= d <= LOCK[1] for d in dates), n_symbols=len(SYM), g0=G0, n_base=len(meta["base"]), n_micro=len(meta["micro"]), n_ctx=len(meta["ctx"]),
                 ms=meta["ms"], ms_cat=meta["ms_cat"], ms_own=meta["ms_own"], ms16=meta["ms16"], nomicro=meta["nomicro"], nomicro_wide=meta["nomicro_wide"], vwap=meta["vwap"])
uni = [l.split("#")[0].strip() for l in open(Path(os.environ["MCF_ROOT"]) / "research/hunch/universe200.txt")]; uni = [s for s in uni if s]
M = R["meta"]; M["symbols_equal_universe200"] = sorted(uni) == sorted(SYM); M["symbols_equal_v2_order"] = SYM == BD.SYM
i1_base = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
M["base_equals_I1_expr"] = meta["base"] == i1_base; M["micro_equals_v2"] = meta["micro"] == V.MICRO_FEATURES
M["ctx_equals_v2"] = meta["ctx"] == [c for c in V.CTX_FEATURES if c != "sym_id"]; M["g0_equals_GUESS_FIRST"] = G0 == D.GUESS_FIRST
M["full_inputs_all_in_pack"] = all((PK / f"{f}.npy").exists() for f in set(meta["base"] + meta["micro"] + meta["ctx"] + meta["ms"]))
M["nomicro_in_micro_half"] = [f for f in meta["nomicro"] if f in meta["micro"]]; M["nomicro_in_ctx_half"] = [f for f in meta["nomicro"] if f in meta["ctx"]]
M["nomicro_wide_all_in_ctx_or_micro"] = all(f in meta["ctx"] + meta["micro"] for f in meta["nomicro_wide"]); M["ms_own_all_in_micro_half"] = all(f in meta["micro"] for f in meta["ms_own"])
M["ms_equals_mslib"] = meta["ms"] == mslib.MS and meta["ms_cat"] == mslib.MS_CAT
say("meta", M)

# ---- 2. bars on disk
miss = [s for s in uni if not (B1 / f"{s}.parquet").exists()]; first_ts, last_ts, nbars = {}, {}, 0
for s in uni:
    if s in miss: continue
    ix = pd.read_parquet(B1 / f"{s}.parquet", columns=["close"]).index; first_ts[s] = str(ix.min()); last_ts[s] = str(ix.max()); nbars += len(ix)
spy_days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d")))
R["bars"] = dict(n_universe=len(uni), n_parquet=len(uni) - len(miss), missing=miss, earliest=min(first_ts.values()), latest=max(last_ts.values()), total_1min_bars=int(nbars),
                 files_starting_before_2025_03_03=sum(v[:10] < "2025-03-03" for v in first_ts.values()), spy_sessions=len(spy_days), spy_first=spy_days[0], spy_last=spy_days[-1],
                 late_starters={s: v[:10] for s, v in first_ts.items() if v[:10] > "2025-03-03"}, pack_dates_equal_spy_days_after_warmup=dates == spy_days[BD.WARM:])
say("bars", R["bars"])

# ---- 3. shapes
bad = []; sz = 0; FE = list(dict.fromkeys(meta["base"] + meta["ms"]))
for f in FE:
    a = L(f); sz += a.nbytes
    if a.shape != (nd, 121, len(SYM)) or a.dtype != np.float16: bad.append((f, a.shape, str(a.dtype)))
for f in BD.RAW:
    a = L("raw_" + f); sz += a.nbytes
    if a.shape != (nd, 130, len(SYM)) or a.dtype != np.float32: bad.append(("raw_" + f, a.shape, str(a.dtype)))
R["shapes"] = dict(n_feature_grids=len(FE), grid_shape=[nd, 121, len(SYM)], raw_shape=[nd, 130, len(SYM)], bad=bad, bytes=int(sz), files_in_pack=len(list(PK.iterdir())))
say("shapes", R["shapes"])

# ---- 4. NaN shares, ranges, identities (rows only; nothing is compared with a label)
pk = ielib.Pack(PK); v = pk.valid; exist = np.isfinite(L("ret1").reshape(-1)); nex = int(exist.sum()); fl = np.asarray(L("raw_filled"))[:, G0:G0 + 121].reshape(-1)
bv = pk.b(v); tb = pk.tod(v); R["rows"] = dict(valid=int(len(v)), rows_with_ret1=nex, grid_cells=int(np.prod(pk.shape)), traded_bar_cells=int((fl == 0).sum()))
tab = []; X = {}
for f in meta["ms16"]:
    a = L(f).reshape(-1); x = np.asarray(a[v], np.float32); X[f] = x; ok = np.isfinite(x); allx = np.asarray(a, np.float32); fin = np.isfinite(allx)
    row = dict(reading=f, cat=f in meta["ms_cat"], own=f in meta["ms_own"], nan_valid=float(1 - ok.mean()), nan_first_bucket=float(1 - ok[tb == 0].mean()), nan_later=float(1 - ok[tb > 0].mean()), n_finite_grid=int(fin.sum()),
               min=float(x[ok].min()), p01=float(np.quantile(x[ok][::7], 0.01)), median=float(np.median(x[ok][::7])), p99=float(np.quantile(x[ok][::7], 0.99)), max=float(x[ok].max()),
               share_zero=float((x[ok] == 0).mean()), share_at_end=float((np.abs(x[ok]) == np.abs(x[ok]).max()).mean()), first_bar_with_value=int(bv[ok].min()), n_inf=int(np.isinf(allx).sum()))
    if row["cat"]: u, c = np.unique(x[ok], return_counts=True); row["values"] = {f"{k:g}": round(float(n / ok.sum()), 4) for k, n in zip(u, c)}
    tab.append(row); say(row)
R["readings"] = tab
for f in ("at_hi", "at_lo", "pressure", "ret1", "z0", "tick_bp"): X[f] = np.asarray(L(f).reshape(-1)[v], np.float32)
I = {}; tol = 2e-3                                               # float16 steps near 1 are 0.0005
I["abs_body_plus_wicks_eq_1_or_0"] = float((np.isclose(np.abs(X["body"]) + X["uwick"] + X["lwick"], 1, atol=tol) | ((X["body"] == 0) & (X["uwick"] == 0) & (X["lwick"] == 0))).mean())
I["clv0_minus_body_eq_lwick_minus_uwick"] = float(np.isclose(X["clv0"] - X["body"], X["lwick"] - X["uwick"], atol=tol).mean())
I["at_hi_iff_clv0_eq_1_or_no_range"] = float(((X["at_hi"] == 1) == ((X["clv0"] == 1) | ((X["uwick"] == 0) & (X["lwick"] == 0) & (X["body"] == 0)))).mean())
I["zero_range_bars_share"] = float(((X["uwick"] == 0) & (X["lwick"] == 0) & (X["body"] == 0)).mean())
I["sign_streak_eq_sign_z0"] = float((np.sign(X["ms_streak"]) == np.sign(X["z0"]))[np.isfinite(X["z0"])].mean())
I["sign_streak_eq_sign_ret1"] = float((np.sign(X["ms_streak"]) == np.sign(X["ret1"]))[np.isfinite(X["ret1"])].mean())
I["streak_ge5_implies_updn5_eq_5"] = float((np.abs(X["ms_updn5"])[np.abs(X["ms_streak"]) >= 5] == 5).mean())
I["inout_colour_eq_sign_body"] = float((np.sign(X["ms_inout"]) == np.sign(X["body"]))[X["ms_inout"] != 0].mean())
I["pin_up_implies_lwick_ge_2_3"] = float((X["lwick"][X["ms_pin"] == 1] >= 2 / 3 - tol).mean()); I["pin_dn_implies_uwick_ge_2_3"] = float((X["uwick"][X["ms_pin"] == -1] >= 2 / 3 - tol).mean())
I["engulf_up_implies_body_gt_0"] = float((X["body"][X["ms_engulf"] == 1] > 0).mean()); I["engulf_dn_implies_body_lt_0"] = float((X["body"][X["ms_engulf"] == -1] < 0).mean())
I["abs_pos3_le_1"] = float((np.abs(X["ms_pos3"]) <= 1).mean()); I["pos3_ge_body3_consistent_sign_share"] = float((np.sign(X["ms_pos3"]) == np.sign(X["ms_body3"])).mean())
# clv1 = clv0 of the previous grid bar where that bar exists in the grid (b >= 7); ms_clv3 = mean of clv0 over 3 bars (b >= 8), on the 3-D grids
c0 = np.asarray(L("clv0"), np.float32); c1 = np.asarray(L("clv1"), np.float32); c3 = np.asarray(L("ms_clv3"), np.float32); k = np.isfinite(c1[:, 1:]) & np.isfinite(c0[:, :-1])
I["clv1_eq_lag_clv0"] = float((c1[:, 1:][k] == c0[:, :-1][k]).mean()); I["clv1_rows_compared"] = int(k.sum())
k = np.isfinite(c3[:, 2:]) & np.isfinite(c0[:, :-2]) & np.isfinite(c0[:, 1:-1]) & np.isfinite(c0[:, 2:]); I["clv3_eq_mean_clv0_within_1e-3"] = float(np.isclose(c3[:, 2:][k], (c0[:, 2:][k] + c0[:, 1:-1][k] + c0[:, :-2][k]) / 3, atol=1e-3).mean()); del c0, c1, c3
# linear overlap of each new reading with v2's own inputs among the 16 + z0 (input against input; a 2% row sample)
sub = np.arange(0, len(v), 50); Zm = np.column_stack([np.nan_to_num(X[f][sub]) for f in meta["ms_own"]] + [np.clip(np.nan_to_num(X["z0"][sub]), -5, 5), np.ones(len(sub))]).astype(np.float64); r2 = {}
for f in meta["ms"]:
    y = np.nan_to_num(X[f][sub]).astype(np.float64); b_, *_ = np.linalg.lstsq(Zm, y, rcond=None); r2[f] = round(float(1 - ((y - Zm @ b_) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4)
I["linear_R2_of_each_new_reading_on_v2s_6_own_plus_z0"] = r2
R["identities"] = I; say("identities", I)

# ---- 5. audit A: independent recomputation from bars cut at the bar's close (plain pandas 3-min bars + plain loops)
rng = np.random.default_rng(12); adays = sorted(rng.choice(nd, 3, replace=False).tolist()); picks = [(d, sorted(rng.choice(np.arange(G0, G0 + 121), 5, replace=False).tolist())) for d in adays]
OWN_A = ["clv0", "body", "uwick", "lwick", "clv1"]; A = []; tot = ne_tot = 0; per = {f: 0 for f in meta["ms"] + OWN_A}; worst = {f: 0.0 for f in per}
for d, bl in picks:
    day = dates[d]; lim = close_min(day); lo = pd.Timestamp(day, tz=D.TZ); atr = np.asarray(L("raw_atr")[d]); filled = np.asarray(L("raw_filled")[d])
    for s_i, s in enumerate(SYM):
        if not (B1 / f"{s}.parquet").exists(): continue
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", lo + pd.Timedelta(days=1))])
        if not len(x): continue
        x = x.astype(float); ix = x.index.tz_convert(D.TZ); mi = np.asarray(ix.hour * 60 + ix.minute); x = x[(mi >= 570) & (mi < lim)]; mi = mi[(mi >= 570) & (mi < lim)] - 570
        for b in bl:
            if filled[b, s_i] != 0: continue                                       # the pack has a value only where the bar traded
            y = x[mi <= 3 * b + 2]; m = mi[mi <= 3 * b + 2]; assert len(y) and m.max() <= 3 * b + 2
            g = y.groupby(m // 3).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last")).reindex(range(b + 1))
            g["c"] = g.c.ffill().fillna(g.c.dropna().iloc[0])                       # no-trade bar = last close; before the first trade = the first close (Hunch's bars3)
            for q in "ohl": g[q] = g[q].fillna(g.c)
            o_, h_, l_, c_ = (g[q].to_numpy(float) for q in "ohlc"); T = mslib.ms_feats_slow([day] * (b + 1), o_, h_, l_, c_, atr[:b + 1, s_i].astype(float)).iloc[-1].to_dict()
            r_ = h_ - l_; cv = np.where(r_ > 0, ((c_ - l_) - (h_ - c_)) / np.where(r_ > 0, r_, 1), 0.0)
            T.update(clv0=cv[-1], clv1=cv[-2], body=(c_[-1] - o_[-1]) / r_[-1] if r_[-1] > 0 else 0.0, uwick=(h_[-1] - max(o_[-1], c_[-1])) / r_[-1] if r_[-1] > 0 else 0.0, lwick=(min(o_[-1], c_[-1]) - l_[-1]) / r_[-1] if r_[-1] > 0 else 0.0)
            for f in per:
                pv = float(np.float32(L(f)[d, b - G0, s_i])); iv = T[f]; i16 = float(np.float32(np.float16(iv))) if np.isfinite(iv) else np.nan; same = (pv == i16) or (np.isnan(pv) and np.isnan(i16)); tot += 1
                if not same: ne_tot += 1; per[f] += 1; worst[f] = max(worst[f], abs(pv - iv) if np.isfinite(pv) and np.isfinite(iv) else np.inf); len(A) < 40 and A.append(dict(date=day, b=int(b), symbol=s, reading=f, pack=pv, independent=iv))
    say("audit A", day, bl, "comparisons so far", tot, "not equal", ne_tot)
R["audit_A"] = dict(seed=12, picks=[(dates[d], [int(b) for b in bl]) for d, bl in picks], comparisons=tot, not_equal=ne_tot, not_equal_per_reading={f: n for f, n in per.items() if n}, worst_abs_diff={f: w for f, w in worst.items() if w}, examples=A)
say("audit A", {k: R["audit_A"][k] for k in ("picks", "comparisons", "not_equal", "not_equal_per_reading", "worst_abs_diff")})

# ---- 6. audit B: the builder itself on input cut at the bar's close (all features)
Bres = []; days_all = spy_days; orig = BD.load
for d, bl in picks:
    day = dates[d]; b = int(bl[2]); i = days_all.index(day); use = days_all[max(0, i - BD.WARM):i + 1]; n = len(Bres)
    BD.chunk((80 + n, use, [day])); zu = dict(np.load(SCR / f"chunk{80 + n:02d}.npz")); os.remove(SCR / f"chunk{80 + n:02d}.npz")          # same 25-session window, NOT cut
    BD.load = lambda days_, _c=(day, 3 * b + 2): orig(days_, None, _c); BD.chunk((90 + n, use, [day])); BD.load = orig
    z = dict(np.load(SCR / f"chunk{90 + n:02d}.npz")); os.remove(SCR / f"chunk{90 + n:02d}.npz"); j = b - G0
    trd = zu["raw_filled"][0, G0:G0 + 121] == 0                                     # bars that traded (not-cut build); only those can be guessable
    cnt = lambda a, c, m: int((~eqn(a, c) & m).sum())
    cu_at = {f: cnt(zu[f][0, j], z[f][0, j], trd[j]) for f in FE}; cu_prev = sum(cnt(zu[f][0, :j + 1], z[f][0, :j + 1], trd[:j + 1]) for f in FE)
    cu_raw = sum(cnt(zu["raw_" + f][0, :b + 1], z["raw_" + f][0, :b + 1], zu["raw_filled"][0, :b + 1] == 0) for f in BD.RAW)
    pk_at = {}; steps = {}
    for f in FE:
        a = np.asarray(L(f)[d, j]); c = z[f][0, j]; ne = ~eqn(a, c) & trd[j]
        if ne.any(): pk_at[f] = int(ne.sum()); steps[f] = float(np.nanmax(np.abs(a[ne].astype(np.float64) - c[ne].astype(np.float64)) / np.maximum(np.spacing(np.abs(a[ne])).astype(np.float64), np.spacing(np.abs(c[ne])).astype(np.float64))))
    up_at = {f: cnt(zu[f][0, j], np.asarray(L(f)[d, j]), trd[j]) for f in FE}
    ms_prev = sum(cnt(np.asarray(L(f)[d, :j + 1]), z[f][0, :j + 1], trd[:j + 1]) for f in meta["ms"])
    rec = dict(date=day, b=b, names_traded_at_bar=int(trd[j].sum()), features=len(FE), cells_at_bar=len(FE) * int(trd[j].sum()), cells_up_to_bar=len(FE) * int(trd[:j + 1].sum()),
               cut_vs_uncut_not_equal_at_bar=sum(cu_at.values()), cut_vs_uncut_features=[f for f, n_ in cu_at.items() if n_], cut_vs_uncut_not_equal_up_to_bar=cu_prev, cut_vs_uncut_raw_not_equal_up_to_bar=cu_raw,
               cut_vs_pack_not_equal_at_bar=sum(pk_at.values()), cut_vs_pack_features=pk_at, cut_vs_pack_max_float16_steps=steps, uncut_short_window_vs_pack_not_equal_at_bar=sum(up_at.values()),
               uncut_vs_pack_features={f: n_ for f, n_ in up_at.items() if n_}, new_reading_cells_not_equal_up_to_bar_vs_pack=ms_prev)
    Bres.append(rec); say("audit B", rec)
R["audit_B"] = Bres

# ---- 7. folds and row counts
F = []
for m, tr, te in pk.folds():
    dtr = np.unique(pk.dayof(tr)); dte = np.unique(pk.dayof(te))
    if not len(dtr): F.append(dict(month=m, train_rows=0, test_rows=int(len(te)), test_sessions=int(len(dte)))); continue
    F.append(dict(month=m, train_rows=int(len(tr)), test_rows=int(len(te)), train_sessions=int(len(dtr)), test_sessions=int(len(dte)), train_first=dates[dtr[0]], train_last=dates[dtr[-1]], test_first=dates[dte[0]], test_last=dates[dte[-1]], train_before_test=bool(dtr[-1] < dte[0])))
    say(F[-1])
dv = np.array(dates)[pk.dayof(v)]
R["folds"] = F; R["folds_total"] = dict(months=len(F), test_sessions=sum(f["test_sessions"] for f in F), test_rows=sum(f["test_rows"] for f in F),
    test_sessions_to_12_24=int(sum((np.array(dates) >= "2025-09") & (np.array(dates) <= "2026-12-24"))), test_rows_to_12_24=int(((dv >= "2025-09") & (dv <= "2026-12-24")).sum()),
    i11_pack_for_comparison=dict(valid=10495293, rows_with_ret1=10542600, test_rows=8069186, test_rows_to_12_24=7972429, sessions=438))
say(R["folds_total"]); R["seconds"] = round(time.time() - t0)
json.dump(R, open(OUTJ, "w"), indent=1, default=str); say("WROTE", OUTJ)
