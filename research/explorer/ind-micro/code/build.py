"""I12 data pack (bar micro-structure): Hunch v1 / v2 inputs through the LIVE code (mcf.hunch.data / v2) exactly as I1's build
(../../ind-vwap/code/build.py, newest form ../../ind-market/code/build.py), plus the 10 new bar micro-structure readings (ms_*, defined in
mslib.py, repeated in PREREG.md), on every guessable 3-min bar of Hunch's 200 names.
2-year backtest bars, 2025-03-03 on (the locked block 2024-11-01..2025-02-28 is never read). Educational only - not financial advice.

usage: MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python build.py BARS1_DIR OUT_DIR [workers=3]
           env END=YYYY-MM-DD drops later sessions; ONLY_LAST=1 builds the last 3 sessions only (as I1)
       MCF_ROOT=/home/user/mcf-code python build.py --selftest BARS1_DIR [n_days=3]
           env SYMS=A,B,.. limits the symbols (default: the first 40 on disk). Shapes, ranges, NaN shares, identities with Hunch v2's own inputs,
           plain-loop recomputation, and a point-in-time cut-off test. INPUT AGAINST INPUT ONLY: never a label, a forward return or an R.
OUT:   meta.json (dates, symbols, base, micro, ctx, g0 as I1; "vwap" kept as an empty list for I1-script compatibility;
                  ms = the 10 new readings, ms_b / ms_c / ms_d = their groups, ms_cat = the categorical ones, ms_own = v2's own inputs among the 16
                  scored readings, ms16 = the 16 scored readings, ms16_cat = categorical ones among the 16 (none of v2's own is),
                  nomicro = v2's own micro-structure inputs (T2 NOMICRO = FULL minus these), nomicro_wide = the described wider list),
       <feature>.npy float16 (nd, 121, 200) for b = 6..126 (every Hunch input in BASE + the 10 ms_*),
       raw_<c,o,h,l,v,filled,atr,m1c>.npy float32 (nd, 130, 200).   ielib.Pack(OUT_DIR) reads the pack unchanged (same grids and raw files as I1).

Point in time. A reading at Hunch bar b (minutes 3b .. 3b+2, closes at 09:33 + 3b) uses only that session's 3-min bars 0 .. b (each made of 1-min bars
that closed by then); ms_pin also uses Hunch's ATR(14) at bar b. The bars are Hunch's own (mcf.hunch.data.bars3 with the exchange close):
a 3-min bar with no trade carries the last close in o = h = l = c (it counts as an unchanged close, a zero range and an inside bar).
Known quirk of the live code, not changed: bars before a name's FIRST trade of a session are back-filled with that first close; those rows are never
guessable, and a guessable row (which has a trade) comes after that first trade, so nothing later than the bar itself enters a stored reading."""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
from mslib import MS, MS_B, MS_C, MS_D, MS_CAT, ms_feats, ms_feats_slow
warnings.simplefilter("ignore")
SELFTEST = len(sys.argv) > 1 and sys.argv[1] == "--selftest"
B1 = Path(sys.argv[2 if SELFTEST else 1]); OUT = None if SELFTEST else Path(sys.argv[2])
SYM = V.load().symbols; SI = {s: i for i, s in enumerate(SYM)}
WARM, STEP, G0, G1 = 24, 32, D.GUESS_FIRST, D.GUESS_LAST
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
MS_OWN = ["clv0", "body", "uwick", "lwick", "clv1", "m_last_clv"]                # Hunch v2's own inputs among the 16 scored readings (already in BASE)
MS16 = MS_OWN + MS                                                               # THE 16 READINGS (T1 Holm family, T4)
NOMICRO = ["clv0", "clv1", "body", "uwick", "lwick", "at_hi", "at_lo", "m_last_clv", "pressure"]   # T2 NOMICRO = FULL minus these 9 (8 micro half + pressure, context half)
NOMICRO_WIDE = NOMICRO + ["cbv_bp", "cbv_z", "clvflow5", "flow5"]                # described upper limit (13; the 4 added are micro half and overlap I6's NO-FLOW)
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c"]                          # m1c = close of the FIRST minute of the bar (bounce check)
assert all(f in BASE for f in NOMICRO_WIDE) and all(f in V.MICRO_FEATURES for f in NOMICRO_WIDE if f != "pressure") and "pressure" in D.ALL_FEATURES and len(MS16) == 16

def load(days, syms=None, cut=None):
    """1-min bars of `days`. cut = (day, minute): drop every 1-min bar that starts after that minute of that day, and every later day (self-test)"""
    lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in (syms or SYM):
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x):
            if cut is not None: x = x[x.index.tz_convert(D.TZ) < pd.Timestamp(cut[0], tz=D.TZ) + pd.Timedelta(minutes=570 + cut[1] + 1)]
            if len(x): m1[s] = x.astype(float)
    return m1

def first_min(m1):
    """(symbol, date, b) -> close of the FIRST 1-min bar of the 3-min bar (NaN if that minute had no trade)"""
    o = []
    for s, m in m1.items():
        idx = m.index.tz_convert(D.TZ); mi = np.asarray(idx.hour * 60 + idx.minute - 570); k = (mi >= 0) & (mi < 390) & (mi % 3 == 0)
        o.append(pd.DataFrame({"symbol": s, "date": np.asarray(idx.strftime("%Y-%m-%d"))[k], "b": mi[k] // 3, "m1c": m.close.to_numpy(float)[k]}))
    return pd.concat(o, ignore_index=True).drop_duplicates(["symbol", "date", "b"]).set_index(["symbol", "date", "b"]).m1c

def frame(m1):
    """1-min bars -> one row per (symbol, date, b), every bar 0..129: Hunch v1 panel + v2 micro inputs + the 10 ms_* + m1c, and the 3-min bar panel"""
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_min); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) == len(b3) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all() and (F.b.to_numpy() == p.b.to_numpy()).all()
    assert (b3.symbol.to_numpy() == p.symbol.to_numpy()).all() and (b3.date.to_numpy() == p.date.to_numpy()).all() and (b3.b.to_numpy(int) == p.b.to_numpy(int)).all()
    ms = []
    for s, g in b3.groupby("symbol", sort=False):                                                 # float64 bars, the ones v2's clv0 / body / wicks are made from
        assert g.index[-1] - g.index[0] + 1 == len(g); ms.append(ms_feats(g.date, g.o, g.h, g.l, g.c, p.atr.to_numpy(float)[g.index[0]:g.index[-1] + 1]))
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True), pd.concat(ms, ignore_index=True)], axis=1); X = X.loc[:, ~X.columns.duplicated()]
    X["m1c"] = first_min(m1).reindex(pd.MultiIndex.from_arrays([X.symbol, X.date, X.b.astype(int)])).to_numpy()
    return X, b3

def chunk(a):
    k, days, keep = a; t0 = time.time(); m1 = load(days); X, b3 = frame(m1)
    X = X[X.date.isin(keep)].reset_index(drop=True); di = {d: i for i, d in enumerate(keep)}
    xd, xb, xs = X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(SI).to_numpy()
    gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], SYM); ctx = ctx.drop(columns=["sym_id"])
    ix = (R.date.map(di).to_numpy(), R.b.to_numpy(int) - G0, R.symbol.map(SI).to_numpy()); out = {}
    for f in BASE + MS:
        g = np.full((len(keep), G1 - G0 + 1, len(SYM)), np.nan, np.float16); g[ix] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    for f in RAW:
        g = np.full((len(keep), 130, len(SYM)), np.nan, np.float32); g[(xd, xb, xs)] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    np.savez(OUT / f"chunk{k:02d}.npz", **out); print(k, keep[0], keep[-1], len(X), round(time.time() - t0), "s", flush=True); return k

def selftest(n):
    """no outcome anywhere: shapes, ranges, NaN shares, identities with v2's own inputs, plain-loop recomputation, truncation (no look-ahead) test"""
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"; days = days[-(n + 2):]; keep = days[-n:]
    syms = [s for s in os.environ.get("SYMS", "").split(",") if s] or [s for s in SYM if (B1 / f"{s}.parquet").exists()][:40]
    m1 = load(days, syms); X, _ = frame(m1); print("symbols:", len(m1), "window:", days[0], "..", days[-1], "kept:", keep, "rows:", len(X))
    K = X[X.date.isin(keep) & (X.b >= G0) & (X.b <= G1) & (X.filled == 0)].reset_index(drop=True); print("guessable-type rows (b 6..126, bar had a trade):", len(K))
    for f in MS16:
        a = K[f].to_numpy(float); ok = np.isfinite(a); u = np.unique(a[ok])
        print(f"{f:11s} NaN {1 - ok.mean():.4f} min {np.nanmin(a):+.3f} median {np.nanmedian(a):+.3f} max {np.nanmax(a):+.3f}" + (f" values {u.astype(int).tolist()}" if f in MS_CAT else ""))
    # 1. ranges and identities (input against input)
    g = lambda f: K[f].to_numpy(float)
    for f in MS_B: assert np.nanmax(np.abs(g(f))) <= 1 + 1e-9, f
    assert np.nanmax(np.abs(g("ms_streak"))) <= 8 and np.nanmax(np.abs(g("ms_hhll"))) <= 8 and np.nanmax(np.abs(g("ms_updn5"))) <= 5
    assert set(np.unique(g("ms_inout")[np.isfinite(g("ms_inout"))])) <= {-2, -1, 0, 1, 2} and all(set(np.unique(g(f)[np.isfinite(g(f))])) <= {-1, 0, 1} for f in ("ms_engulf", "ms_pin"))
    Xs = X.sort_values(["symbol", "date", "b"]).reset_index(drop=True); same = lambda k_: (Xs.symbol.shift(k_) == Xs.symbol) & (Xs.date.shift(k_) == Xs.date)
    c3 = ((Xs.clv0 + Xs.clv0.shift(1) + Xs.clv0.shift(2)) / 3).where(same(2)); d = (c3 - Xs.ms_clv3).abs(); print("ms_clv3 = mean of v2's clv0 over 3 bars: max abs diff", float(d.max()), "| both missing together:", bool((c3.isna() == Xs.ms_clv3.isna()).all()))
    assert d.max() < 1e-9 and (Xs.clv1.where(same(1)) - Xs.clv0.shift(1).where(same(1))).abs().max() < 1e-9
    pin = g("ms_pin"); assert ((pin == 1) <= (g("lwick") >= 2 / 3 - 1e-9)).all() and ((pin == -1) <= (g("uwick") >= 2 / 3 - 1e-9)).all(); st = g("ms_streak"); r1 = g("ret1")
    ok = np.isfinite(r1) & np.isfinite(st); print("sign(ms_streak) = sign(Hunch ret1) on", f"{(np.sign(st[ok]) == np.sign(r1[ok])).mean():.4%}", "of rows (float32 panel vs float64 bars; ties may differ)")
    io = g("ms_inout"); up = g("ms_updn5"); assert (np.abs(up[np.abs(st) >= 5]) == 5).all() and (np.sign(io[io != 0]) == np.sign(g("body")[io != 0])).all()
    print("identities ok (|.| <= 1, category sets, clv3 from clv0, clv1 = lag of clv0, pin implies its wick share, 5-run implies updn5 = +-5, in/out colour = sign(body))")
    # 2. plain-loop recomputation (independent code) on 3 symbols, whole window
    for s in list(m1)[:3]:
        q = X[X.symbol == s]; b3s = V.panel_bars3({s: m1[s]}, close_min); A = ms_feats_slow(b3s.date, b3s.o.to_numpy(), b3s.h.to_numpy(), b3s.l.to_numpy(), b3s.c.to_numpy(), q.atr.to_numpy(float))
        dd = [int((~np.isclose(A[f].to_numpy(), q[f].to_numpy(float), atol=1e-9, equal_nan=True)).sum()) for f in MS]; print(f"plain loops vs mslib, {s}: {len(q)} bars, cells that differ per reading {dd}"); assert sum(dd) == 0
    # 3. no look-ahead: drop every 1-min bar after minute k0 of the first kept day (and all later days) and rebuild; rows up to that bar must not change
    d0 = keep[0]; feats = MS + [f for f in D.ALL_FEATURES + V.MICRO_FEATURES if f in X and f != "b"]
    for k0 in (23, 62, 200, 332):
        X2, _ = frame(load(days, syms, cut=(d0, k0))); bmax = (k0 + 1) // 3 - 1
        A = X[(X.date < d0) | ((X.date == d0) & (X.b <= bmax))].set_index(["symbol", "date", "b"]); A = A[A.filled == 0]; Bq = X2.set_index(["symbol", "date", "b"]).reindex(A.index)
        bad = {f: int((~np.isclose(A[f].to_numpy(float), Bq[f].to_numpy(float), rtol=1e-6, atol=1e-9, equal_nan=True)).sum()) for f in feats}; bad = {f: v for f, v in bad.items() if v}
        print(f"cut after minute {k0} of {d0} (last whole bar {bmax}): {len(A)} traded bars x {len(feats)} features up to it", "UNCHANGED" if not bad else f"CHANGED {bad}")
        assert not any(f in bad for f in MS)

if __name__ == "__main__":
    if SELFTEST: selftest(int(sys.argv[3]) if len(sys.argv) > 3 else 3); sys.exit(0)
    OUT.mkdir(exist_ok=True, parents=True)
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"      # the locked block 2024-11-01..2025-02-28 is never read
    if os.environ.get("END"): days = [d for d in days if d <= os.environ["END"]]
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]; Z = [np.load(OUT / f"chunk{k:02d}.npz") for k, _, _ in J]
    for f in Z[0].files: np.save(OUT / f"{f}.npy", np.concatenate([z[f] for z in Z]))
    for k, _, _ in J: os.remove(OUT / f"chunk{k:02d}.npz")
    json.dump(dict(dates=use, symbols=SYM, base=BASE, vwap=[], ms=MS, ms_b=MS_B, ms_c=MS_C, ms_d=MS_D, ms_cat=MS_CAT, ms_own=MS_OWN, ms16=MS16, ms16_cat=MS_CAT, nomicro=NOMICRO, nomicro_wide=NOMICRO_WIDE,
                   micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0, end=os.environ.get("END", "")), open(OUT / "meta.json", "w")); print("DONE", len(use))
