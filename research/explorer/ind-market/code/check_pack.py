"""I11 pack validation. INPUT AGAINST INPUT ONLY: no label, no forward return, no R is read or compared with any reading.
Educational only - not financial advice.

usage: MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python check_pack.py BARS1_DIR PACK_DIR SCRATCH_DIR OUT_JSON
Checks
 1. meta.json: dates (first / last / count, nothing before 2025-03-03, nothing in the locked block), symbols, lists, I1 conventions.
 2. bars on disk: all 200 symbols have a parquet; earliest timestamp of every file is after the locked block.
 3. shapes and dtypes of every grid; raw files.
 4. the 14 new readings (+ the 2 own inputs): NaN share on the guessable rows (ielib.Pack.valid) and on all rows that exist, value ranges, category values.
 5. market-wide readings: one value per (day, bar) for every name that has a row; grid == mkt_minute.npz at minute 3b + 2; mk_spy950_bs identity.
 6. point-in-time audit A (independent code): 3 random days x 5 random bars (seed 11). The 1-min bars are cut after the bar's last minute and the
    readings are recomputed with plain pandas (day type / QQQ) and with the LIVE mcf.report.compass_live.compute (Compass), then compared with the pack.
 7. point-in-time audit B (the builder itself on cut input): for one of those bars per day, every 1-min bar after the bar's close (that day and all
    later days) is dropped, the builder's chunk() is re-run, and EVERY feature in the pack (Hunch inputs + mk_*) at that bar is compared.
    The same window is also built WITHOUT the cut: cut against not-cut is the clean look-ahead test; not-cut against the pack shows what the
    warm-up window's start alone changes (Hunch v2's rolling sums are float32 running totals from the first session loaded).
 8. ielib.Pack loads; folds() months and sizes (row counts only)."""
import json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
B1, PK, SCR, OUTJ = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
sys.argv = ["build.py", str(B1), str(SCR)]                     # build.py reads its paths at import; OUT = scratch (chunk() writes there)
import build as BD
import ielib
from mcf.report import compass_live as CL
from mcf.data.bars import close_min
SCR.mkdir(parents=True, exist_ok=True); R = {}; t0 = time.time()
def say(*a): print(*a, flush=True)
meta = json.load(open(PK / "meta.json")); dates = meta["dates"]; SYM = meta["symbols"]; nd = len(dates); G0 = meta["g0"]
LOCK = ("2024-11-01", "2025-02-28")

# ---- 1. meta
R["meta"] = dict(first=dates[0], last=dates[-1], n=nd, sorted_unique=dates == sorted(set(dates)), before_2025_03_03=sum(d < "2025-03-03" for d in dates),
                 in_locked=sum(LOCK[0] <= d <= LOCK[1] for d in dates), n_symbols=len(SYM), g0=G0, n_base=len(meta["base"]), n_micro=len(meta["micro"]), n_ctx=len(meta["ctx"]),
                 mkt=meta["mkt"], mkt_wide=meta["mkt_wide"], mkt16=meta["mkt16"], mkt_cat=meta["mkt_cat"], nomkt=meta["nomkt"], n_nomkt_wide=len(meta["nomkt_wide"]), vwap=meta["vwap"])
uni = [l.split("#")[0].strip() for l in open(Path(os.environ["MCF_ROOT"]) / "research/hunch/universe200.txt")]; uni = [s for s in uni if s]
R["meta"]["symbols_equal_universe200"] = sorted(uni) == sorted(SYM); R["meta"]["symbols_equal_v2_order"] = SYM == BD.SYM
# I1 conventions: same BASE expression / micro / ctx / g0 as I1's build (recomputed from the live Hunch code, the way I1's build.py does)
from mcf.hunch import data as D, v2 as V
i1_base = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
R["meta"]["base_equals_I1_expr"] = meta["base"] == i1_base; R["meta"]["micro_equals_v2"] = meta["micro"] == V.MICRO_FEATURES
R["meta"]["ctx_equals_v2"] = meta["ctx"] == [c for c in V.CTX_FEATURES if c != "sym_id"]; R["meta"]["g0_equals_GUESS_FIRST"] = G0 == D.GUESS_FIRST
R["meta"]["full_inputs_all_in_pack"] = all((PK / f"{f}.npy").exists() for f in set(meta["base"] + meta["micro"] + meta["ctx"] + meta["mkt"]))
R["meta"]["nomkt_all_in_ctx"] = all(f in meta["ctx"] for f in meta["nomkt"]); R["meta"]["nomkt_wide_all_in_ctx_or_micro"] = all(f in meta["ctx"] + meta["micro"] for f in meta["nomkt_wide"])
say("meta", R["meta"])

# ---- 2. bars on disk
miss = [s for s in uni if not (B1 / f"{s}.parquet").exists()]; first_ts, last_ts, nbars = {}, {}, 0
for s in uni:
    if s in miss: continue
    ix = pd.read_parquet(B1 / f"{s}.parquet", columns=["close"]).index; first_ts[s] = str(ix.min()); last_ts[s] = str(ix.max()); nbars += len(ix)
spy_days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d")))
R["bars"] = dict(n_universe=len(uni), n_parquet=len(uni) - len(miss), missing=miss, earliest=min(first_ts.values()), latest=max(last_ts.values()), total_1min_bars=int(nbars),
                 files_starting_before_2025_03_03=sum(v[:10] < "2025-03-03" for v in first_ts.values()), spy_sessions=len(spy_days), spy_first=spy_days[0], spy_last=spy_days[-1],
                 late_starters={s: v[:10] for s, v in first_ts.items() if v[:10] > "2025-03-03"}, pack_dates_equal_spy_days_after_warmup=dates == spy_days[BD.WARM:])
say("bars", {k: v for k, v in R["bars"].items()})

# ---- 3. shapes
bad = []; sz = 0
for f in set(meta["base"] + meta["mkt"]):
    a = np.load(PK / f"{f}.npy", mmap_mode="r"); sz += a.nbytes
    if a.shape != (nd, 121, len(SYM)) or a.dtype != np.float16: bad.append((f, a.shape, str(a.dtype)))
for f in BD.RAW:
    a = np.load(PK / f"raw_{f}.npy", mmap_mode="r"); sz += a.nbytes
    if a.shape != (nd, 130, len(SYM)) or a.dtype != np.float32: bad.append(("raw_" + f, a.shape, str(a.dtype)))
mm = np.load(PK / "mkt_minute.npz"); R["shapes"] = dict(n_feature_grids=len(set(meta["base"] + meta["mkt"])), grid_shape=[nd, 121, len(SYM)], raw_shape=[nd, 130, len(SYM)], bad=bad, bytes=int(sz),
    mkt_minute_keys=len(mm.files), mkt_minute_dates_equal=list(mm["dates"]) == dates, mkt_minute_shape=list(mm["mk_spy950"].shape), mark_table_shape=list(mm["m_votes"].shape))
say("shapes", R["shapes"])

# ---- 4. NaN shares and ranges  (rows only; nothing is compared with a label)
pk = ielib.Pack(PK); v = pk.valid; exist = np.isfinite(np.load(PK / "ret1.npy", mmap_mode="r").reshape(-1)); nex = int(exist.sum())
bv = pk.b(v); tb = pk.tod(v); R["rows"] = dict(valid=int(len(v)), rows_with_ret1=nex, grid_cells=int(np.prod(pk.shape)))
tab = []
for f in meta["mkt16"]:
    a = np.load(PK / f"{f}.npy", mmap_mode="r").reshape(-1); x = np.asarray(a[v], np.float32); ok = np.isfinite(x); allx = np.asarray(a, np.float32); fin = np.isfinite(allx)
    row = dict(reading=f, cat=f in meta["mkt_cat"], nan_valid=float(1 - ok.mean()), nan_first_bucket=float(1 - ok[tb == 0].mean()), nan_later=float(1 - ok[tb > 0].mean()), n_finite_grid=int(fin.sum()),
               finite_outside_ret1_rows=int((fin & ~exist).sum()), min=float(x[ok].min()), p01=float(np.quantile(x[ok][::7], 0.01)), median=float(np.median(x[ok][::7])), p99=float(np.quantile(x[ok][::7], 0.99)), max=float(x[ok].max()),
               first_bar_with_value=int(bv[ok].min()), n_inf=int(np.isinf(allx).sum()))
    if row["cat"]: u, c = np.unique(x[ok], return_counts=True); row["values"] = {f"{k:g}": round(float(n / ok.sum()), 4) for k, n in zip(u, c)}
    tab.append(row); say(row)
R["readings"] = tab

# ---- 5. market-wide identity across names; grid == minute file; beta-sign identity
wide = {}; kk = 3 * np.arange(G0, G0 + 121) + 2
for f in meta["mkt_wide"]:
    a = np.load(PK / f"{f}.npy", mmap_mode="r"); spread = 0.0; cells = 0; mism = 0; nanmix = 0
    ref = mm[f][:, kk].astype(np.float16)                                           # (nd, 121) the minute-file value at the bar's last minute
    for i0 in range(0, nd, 40):
        x = np.asarray(a[i0:i0 + 40], np.float32); fin = np.isfinite(x); hi = np.where(fin, x, -np.inf).max(2); lo = np.where(fin, x, np.inf).min(2); any_ = fin.any(2)
        spread = max(spread, float((hi - lo)[any_].max()) if any_.any() else 0.0); cells += int(any_.sum())
        r = ref[i0:i0 + 40].astype(np.float32)[:, :, None]; ex = exist.reshape(pk.shape)[i0:i0 + 40]
        mism += int((ex & ~((x == r) | (np.isnan(x) & np.isnan(r)))).sum()); nanmix += int((fin.any(2) & (ex & ~fin).any(2)).sum())
    wide[f] = dict(max_spread_across_names=spread, day_bars_with_value=cells, rows_not_equal_minute_file=mism, day_bars_with_value_for_some_names_only=nanmix)
    say(f, wide[f])
R["market_wide"] = wide
bs = np.load(PK / "mk_spy950_bs.npy", mmap_mode="r").reshape(-1)[v].astype(np.float32); be = np.load(PK / "beta_spy.npy", mmap_mode="r").reshape(-1)[v].astype(np.float32); sp = np.load(PK / "mk_spy950.npy", mmap_mode="r").reshape(-1)[v].astype(np.float32)
want = np.where(np.isfinite(be) & (be != 0) & np.isfinite(sp), np.sign(be) * sp, np.nan)
# beta_spy is stored as float16: a beta that rounds to 0 in float16 but was not 0 before rounding keeps its sign in the pack (the sign is taken before rounding)
eq = (bs == want) | (np.isnan(bs) & np.isnan(want)); z = be == 0
R["beta_sign"] = dict(rows=int(len(v)), equal=int(eq.sum()), not_equal=int((~eq).sum()), not_equal_where_stored_beta_is_0=int((~eq & z).sum()), abs_equal=int((np.abs(bs) == np.abs(sp))[np.isfinite(bs)].sum()), finite=int(np.isfinite(bs).sum()),
                      share_negative_beta=float((be[np.isfinite(be)] < 0).mean()), nan_beta=float(1 - np.isfinite(be).mean()))
say("beta_sign", R["beta_sign"])

# ---- 6. audit A: independent recomputation from bars cut at the bar's close
rng = np.random.default_rng(11); adays = sorted(rng.choice(nd, 3, replace=False).tolist()); picks = [(d, sorted(rng.choice(np.arange(G0, G0 + 121), 5, replace=False).tolist())) for d in adays]
sgn = lambda x: 0.0 if not np.isfinite(x) else float(np.sign(x)); code = {v_: k_ for k_, v_ in CL.NAMES.items()}; st = {"UP": 1.0, "DOWN": -1.0, "MIXED": 0.0, "UNCONFIRMED": 0.0}
def independent(day, b, bars):
    """readings at Hunch bar b from `bars` = {symbol: that day's 1-min bars with start minute <= 3b + 2} only. Plain pandas + the live compass function."""
    K = 570 + 3 * b + 3; o = {}                                                    # the bar closes at minute-of-day K
    ref, cur, mins = {}, {}, {}
    for s in ("SPY", "QQQ", "IWM"):
        x = bars[s]; m = x.index.hour * 60 + x.index.minute; mins[s] = m; r = x[(m >= 585) & (m < 590)]; ref[s] = float(np.float32(r.close.iloc[-1])) if len(r) else np.nan; cur[s] = float(np.float32(x.close.iloc[-1]))
    r950 = {s: 100 * (cur[s] / ref[s] - 1) for s in ref}; sp, qq, iw = r950["SPY"], r950["QQQ"], r950["IWM"]
    o["mk_spy950"] = sp; o["mk_bkt"] = 1.0 if sp > 0.3 else (-1.0 if sp < -0.3 else 0.0); o["mk_qqq950"] = qq; o["mk_qqq_sign"] = sgn(qq); o["mk_qmS950"] = qq - sp
    o["mk_agree950"] = 1.0 if (sp > 0 and qq > 0 and iw > 0) else (-1.0 if (sp < 0 and qq < 0 and iw < 0) else 0.0)
    x = bars["SPY"]; m = mins["SPY"]; e = x[m < 590]; H, L = float(e.high.max()), float(e.low.min()); o["mk_rngpos"] = float(np.clip((cur["SPY"] - L) / (H - L) - 0.5, -5, 5)) if H > L else np.nan
    # minutes in a row in the current bucket, walking back from the last minute to 09:50 (a minute without a SPY bar carries the last close)
    cl = x.close.astype(np.float32).astype(float); cl.index = m; full = cl.reindex(range(570, K)).ffill(); bk = np.where(100 * (full / ref["SPY"] - 1) > 0.3, 1, np.where(100 * (full / ref["SPY"] - 1) < -0.3, -1, 0))[20:]
    run = 1
    while run < len(bk) and bk[-1 - run] == bk[-1]: run += 1
    o["mk_bkt_held"] = float(bk[-1] * run)
    rows = CL.compute(bars, day, pd.Timestamp(day, tz=CL.NY) + pd.Timedelta(days=1), names=SYM); rows = [r for r in rows if int(r["T"][:2]) * 60 + int(r["T"][3:]) <= K]
    if rows:
        r = rows[-1]; o.update(mk_w60v=float(r["votes"]), mk_w60c=float(code[r["w60"]]), mk_c30=float(code[r["c30"]]) if r["c30"] else np.nan, mk_gate1=st[r["gate1_state"]] if r["gate1_state"] else np.nan, mk_chk=st[r["checkpoint"]] if r["checkpoint"] else np.nan); o["_mark"] = r["T"]
    else: o.update(mk_w60v=np.nan, mk_w60c=np.nan, mk_c30=np.nan, mk_gate1=np.nan, mk_chk=np.nan); o["_mark"] = ""
    return o
A = []; tot = eqn = 0; worst = 0.0
for d, bl in picks:
    day = dates[d]; lim = close_min(day); lo = pd.Timestamp(day, tz=D.TZ); m1 = {}
    for s in SYM:
        if not (B1 / f"{s}.parquet").exists(): continue
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", lo + pd.Timedelta(days=1))])
        if len(x): x = x.astype(float); x.index = x.index.tz_convert(CL.NY); mi = x.index.hour * 60 + x.index.minute; m1[s] = x[(mi >= 570) & (mi < lim)]
    for b in bl:
        K = 570 + 3 * b + 3; bars = {s: x[(x.index.hour * 60 + x.index.minute) < K] for s, x in m1.items()}; bars = {s: x for s, x in bars.items() if len(x)}
        assert max(int((x.index.hour * 60 + x.index.minute).max()) for x in bars.values()) <= K - 1
        ind = independent(day, b, bars); rec = dict(date=day, b=b, closes=f"{K // 60:02d}:{K % 60:02d}", mark=ind["_mark"], n_names=len(bars))
        for f in meta["mkt_wide"]:
            col = np.asarray(np.load(PK / f"{f}.npy", mmap_mode="r")[d, b - G0], np.float32); fin = col[np.isfinite(col)]; pv = float(fin[0]) if len(fin) else np.nan; iv = ind[f]
            i16 = float(np.float16(iv)) if np.isfinite(iv) else np.nan; same = (pv == i16) or (np.isnan(pv) and np.isnan(i16)); df = 0.0 if same else (abs(pv - iv) if np.isfinite(pv) and np.isfinite(iv) else np.inf)
            tot += 1; eqn += same; worst = max(worst, df); rec[f] = pv; rec[f + "_indep"] = iv; rec[f + "_ok"] = bool(same)
        # per-name form: beta sign (pack, prior 20 sessions) x the independent SPY reading
        bsp = np.asarray(np.load(PK / "mk_spy950_bs.npy", mmap_mode="r")[d, b - G0], np.float32); bet = np.asarray(np.load(PK / "beta_spy.npy", mmap_mode="r")[d, b - G0], np.float32)
        k = np.isfinite(bsp) & (bet != 0); w = np.float16(np.sign(bet[k]) * ind["mk_spy950"]).astype(np.float32); rec["bs_names"] = int(k.sum()); rec["bs_equal"] = int((bsp[k] == w).sum()); rec["bs_negative_beta_names"] = [SYM[j] for j in np.flatnonzero(k & (bet < 0))]
        A.append(rec); say("audit A", day, b, rec["closes"], "mark", rec["mark"], "not equal:", [f for f in meta["mkt_wide"] if not rec[f + "_ok"]], "bs", rec["bs_equal"], "/", rec["bs_names"])
R["audit_A"] = dict(seed=11, picks=[(dates[d], bl) for d, bl in picks], comparisons=tot, equal=int(eqn), worst_abs_diff=worst, bs_names=sum(r["bs_names"] for r in A), bs_equal=sum(r["bs_equal"] for r in A), rows=A)

# ---- 7. audit B: the builder itself on input cut at the bar's close (all features)
Bres = []; days_all = spy_days; FE = meta["base"] + meta["mkt"]
for d, bl in picks:
    day = dates[d]; b = bl[2]; i = days_all.index(day); use = days_all[max(0, i - BD.WARM):i + 1]; cut_ts = pd.Timestamp(day, tz=D.TZ) + pd.Timedelta(minutes=570 + 3 * b + 3)
    orig = BD.load
    def cut_load(days_, _o=orig, _c=cut_ts):
        m = _o(days_); m = {s: x[x.index < _c] for s, x in m.items()}; return {s: x for s, x in m.items() if len(x)}
    BD.chunk((80 + len(Bres), use, [day])); zu = dict(np.load(SCR / f"chunk{80 + len(Bres):02d}.npz")); os.remove(SCR / f"chunk{80 + len(Bres):02d}.npz"); os.remove(SCR / f"mkmin{80 + len(Bres):02d}.npz")   # same 25-session window, NOT cut
    BD.load = cut_load; BD.chunk((90 + len(Bres), use, [day])); BD.load = orig
    ulp = {}; z = np.load(SCR / f"chunk{90 + len(Bres):02d}.npz"); z2 = np.load(SCR / f"mkmin{90 + len(Bres):02d}.npz"); nf = nneq = ncell = 0; badf = {}
    rows_b = np.isfinite(np.asarray(np.load(PK / "ret1.npy", mmap_mode="r")[d, b - G0], np.float32))
    for f in FE:
        a = np.asarray(np.load(PK / f"{f}.npy", mmap_mode="r")[d, b - G0]); c = z[f][0, b - G0]; ne = ~((a == c) | (np.isnan(a) & np.isnan(c))); nf += 1; ncell += len(a); nneq += int(ne.sum())
        if ne.any(): ulp[f] = float(np.nanmax(np.abs(a[ne].astype(np.float64) - c[ne].astype(np.float64)) / np.maximum(np.spacing(np.abs(a[ne])).astype(np.float64), np.spacing(np.abs(c[ne])).astype(np.float64))))
        if ne.any(): badf[f] = dict(n=int(ne.sum()), max_abs=float(np.nanmax(np.abs(a[ne].astype(np.float64) - c[ne].astype(np.float64)))) if np.isfinite(a[ne].astype(np.float64) - c[ne].astype(np.float64)).any() else None, nan_mismatch=int((np.isnan(a[ne]) != np.isnan(c[ne])).sum()))
    # earlier bars of the same day too (every guessable bar up to b), new readings only
    ne_prev = 0
    for f in meta["mkt"]:
        a = np.asarray(np.load(PK / f"{f}.npy", mmap_mode="r")[d, :b - G0 + 1]); c = z[f][0, :b - G0 + 1]; ne_prev += int((~((a == c) | (np.isnan(a) & np.isnan(c)))).sum())
    k0 = 3 * b + 2; mmneq = sum(int(not np.array_equal(mm[f][d, :k0 + 1], z2[f][0, :k0 + 1], equal_nan=True)) for f in meta["mkt_wide"])
    rawneq = sum(int((~((np.asarray(np.load(PK / f"raw_{f}.npy", mmap_mode="r")[d, :b + 1]) == z["raw_" + f][0, :b + 1]) | (np.isnan(np.load(PK / f"raw_{f}.npy", mmap_mode="r")[d, :b + 1]) & np.isnan(z["raw_" + f][0, :b + 1])))).sum()) for f in BD.RAW)
    # the clean point-in-time test: cut against NOT cut on the same session window (isolates "later bars" from "where the warm-up window starts")
    cu_all = sum(int((~((zu[f][0, b - G0] == z[f][0, b - G0]) | (np.isnan(zu[f][0, b - G0]) & np.isnan(z[f][0, b - G0])))).sum()) for f in FE)
    cu_prev = sum(int((~((zu[f][0, :b - G0 + 1] == z[f][0, :b - G0 + 1]) | (np.isnan(zu[f][0, :b - G0 + 1]) & np.isnan(z[f][0, :b - G0 + 1])))).sum()) for f in FE)
    cu_raw = sum(int((~((zu["raw_" + f][0, :b + 1] == z["raw_" + f][0, :b + 1]) | (np.isnan(zu["raw_" + f][0, :b + 1]) & np.isnan(z["raw_" + f][0, :b + 1])))).sum()) for f in BD.RAW)
    up_all = sum(int((~((zu[f][0, b - G0] == np.asarray(np.load(PK / f"{f}.npy", mmap_mode="r")[d, b - G0])) | (np.isnan(zu[f][0, b - G0]) & np.isnan(np.asarray(np.load(PK / f"{f}.npy", mmap_mode="r")[d, b - G0]))))).sum()) for f in FE)
    rec = dict(date=day, b=b, cut_vs_uncut_same_window=dict(cells_at_bar=ncell, not_equal_at_bar=cu_all, cells_up_to_bar=ncell * (b - G0 + 1), not_equal_up_to_bar=cu_prev, raw_not_equal_up_to_bar=cu_raw), uncut_short_window_vs_pack_not_equal_at_bar=up_all, max_diff_in_float16_steps=ulp, rows_at_bar=int(rows_b.sum()), features=nf, cells=ncell, cells_not_equal=nneq, features_not_equal=badf, new_reading_cells_not_equal_up_to_bar=ne_prev, minute_series_not_equal=mmneq, raw_cells_not_equal_up_to_bar=rawneq)
    Bres.append(rec); say("audit B", rec); os.remove(SCR / f"chunk{90 + len(Bres) - 1:02d}.npz"); os.remove(SCR / f"mkmin{90 + len(Bres) - 1:02d}.npz")
R["audit_B"] = Bres

# ---- 8. folds
F = []
for m, tr, te in pk.folds():
    dtr = np.unique(pk.dayof(tr)); dte = np.unique(pk.dayof(te))
    if not len(dtr): F.append(dict(month=m, train_rows=0, test_rows=int(len(te)), test_sessions=int(len(dte)))); continue
    F.append(dict(month=m, train_rows=int(len(tr)), test_rows=int(len(te)), train_sessions=int(len(dtr)), test_sessions=int(len(dte)), train_first=dates[dtr[0]], train_last=dates[dtr[-1]], test_first=dates[dte[0]], test_last=dates[dte[-1]], train_before_test=bool(dtr[-1] < dte[0])))
    say(F[-1])
R["folds"] = F; R["folds_total"] = dict(months=len(F), test_sessions=sum(f["test_sessions"] for f in F), test_rows=sum(f["test_rows"] for f in F),
    test_sessions_to_12_24=int(sum((np.array(dates) >= "2025-09") & (np.array(dates) <= "2026-12-24"))), test_rows_to_12_24=int(((np.array(dates)[pk.dayof(v)] >= "2025-09") & (np.array(dates)[pk.dayof(v)] <= "2026-12-24")).sum()))
say(R["folds_total"]); R["seconds"] = round(time.time() - t0)
json.dump(R, open(OUTJ, "w"), indent=1, default=str); say("WROTE", OUTJ)
