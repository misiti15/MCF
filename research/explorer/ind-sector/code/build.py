"""I13 data pack (sector / ETF leadership): Hunch v1 / v2 inputs through the LIVE code (mcf.hunch.data / v2) exactly as I1's build
(../../ind-vwap/code/build.py, newest form ../../ind-micro/code/build.py), plus the 12 new sector readings (sec_* / stk_*, defined in
seclib.py, repeated in PREREG.md), on every guessable 3-min bar of Hunch's 200 names.
2-year backtest bars, 2025-03-03 on (the locked block 2024-11-01..2025-02-28 is never read). Educational only - not financial advice.

usage: MCF_ROOT=/home/user/MCF-code OMP_NUM_THREADS=1 python build.py BARS1_DIR OUT_DIR [workers=3]
           env END=YYYY-MM-DD drops later sessions; ONLY_LAST=1 builds the last 3 sessions only (as I1)
       MCF_ROOT=/home/user/MCF-code python build.py --selftest BARS1_DIR [n_days=3]
           env SYMS=A,B,.. limits the symbols (default: the first 40 on disk). Shapes, ranges, NaN shares, identities with Hunch's own sector inputs,
           plain-loop recomputation, and a point-in-time cut-off test. INPUT AGAINST INPUT ONLY: never a label, a forward return or an R.
BARS1_DIR must hold Hunch's 200 names and the 17 sector funds of seclib.SECTOR17 (XLB and XLRE are not Hunch names; they are read for the readings only).
OUT:   meta.json (dates, symbols, base, micro, ctx, g0 as I1; "vwap" kept as an empty list for I1-script compatibility;
                  sec = the 12 new readings, sec_a / sec_b / sec_c = their groups, sec_mkt = the two market-wide ones, sec_cat = [] (no category),
                  sec_own = Hunch v2's own sector inputs (sector_ret1, sector_fo), sec14 = the 14 scored readings,
                  nosector = inputs T2 NOSECTOR drops (= sec_own), nosector_wide = the described wider list (+ v2's six peer_* inputs, I19's),
                  funds17 / spdr11 = the fund lists, map = {symbol: [fund, sign, kind]} as used),
       <feature>.npy float16 (nd, 121, 200) for b = 6..126 (every Hunch input in BASE + the 12 new readings),
       raw_<c,o,h,l,v,filled,atr,m1c>.npy float32 (nd, 130, 200).   ielib.Pack(OUT_DIR) reads the pack unchanged (same grids and raw files as I1).

Point in time. A reading at Hunch bar b (minutes 3b .. 3b+2, closes at 09:33 + 3b) uses only 1-min bars of that session that closed by then:
the name's, its mapped fund's, SPY's and the 17 funds' (seclib.py docstring). The map is the fixed hand table sector_map.csv.
Half days: 1-min bars at or after the exchange close are dropped, as Hunch's own bars (mcf.data.bars.close_min)."""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
import seclib as SL
from seclib import SEC, SEC_A, SEC_B, SEC_C, SEC_MKT, SECTOR17, SPDR11, minute_grid, market_part, sec_feats
warnings.simplefilter("ignore")
SELFTEST = len(sys.argv) > 1 and sys.argv[1] == "--selftest"
B1 = Path(sys.argv[2 if SELFTEST else 1]); OUT = None if SELFTEST else Path(sys.argv[2])
SYM = V.load().symbols; SI = {s: i for i, s in enumerate(SYM)}
WARM, STEP, G0, G1 = 24, 32, D.GUESS_FIRST, D.GUESS_LAST
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
SEC_OWN = ["sector_ret1", "sector_fo"]                                            # Hunch v2's own sector inputs (context half; already in BASE)
SEC14 = SEC_OWN + SEC                                                            # THE 14 READINGS (T1 Holm family, T4)
NOSECTOR = list(SEC_OWN)                                                         # T2 NOSECTOR = FULL minus these 2
NOSECTOR_WIDE = NOSECTOR + ["peer_corr", "peer_r1", "peer_fo", "peer_resid1", "peer_r1_lag", "peer_m1"]   # described upper limit (8; the six peer_* are I19's)
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c"]                          # m1c = close of the FIRST minute of the bar (bounce check)
MAP = SL.load_map(); XTRA = [e for e in SECTOR17 if e not in SYM]                # funds that are not Hunch names (XLB, XLRE): read for the readings only
assert set(SYM) <= set(MAP) and all(f in BASE for f in NOSECTOR_WIDE) and all(f in V.CTX_FEATURES for f in NOSECTOR_WIDE) and len(SEC14) == 14 and not set(SEC) & set(BASE)

def load(days, syms=None, cut=None):
    """1-min bars of `days`. cut = (day, minute): drop every 1-min bar that starts after that minute of that day, and every later day (self-test)"""
    lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in (SYM if syms is None else syms):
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

def sec_cols(X, m1, mx):
    """the 12 new readings, row for row with X (symbol, date, b), through seclib.sec_feats. mx = 1-min bars of the funds that are not in m1"""
    dates = sorted(X.date.unique()); dix = {d: i for i, d in enumerate(dates)}; get = lambda s: m1[s] if s in m1 else mx.get(s)
    G = lambda s: minute_grid(get(s), dates, close_min); M = market_part(G("SPY"), [G(e) if get(e) is not None else None for e in SECTOR17])
    out = {f: np.full(len(X), np.nan) for f in SEC}; di = X.date.map(dix).to_numpy(); bb = X.b.to_numpy(int)
    for s, ix in X.groupby("symbol", sort=False).indices.items():
        etf, sign, kind = MAP[s]; F = sec_feats(G(s) if kind == "stock" else None, etf, sign, kind, M)
        for f in SEC: out[f][ix] = F[f][di[ix], bb[ix]]
    return pd.DataFrame(out)

def frame(m1, mx):
    """1-min bars -> one row per (symbol, date, b), every bar 0..129: Hunch v1 panel + v2 micro inputs + the 12 sector readings + m1c, and the 3-min bar panel"""
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_min); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) == len(b3) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all() and (F.b.to_numpy() == p.b.to_numpy()).all()
    assert (b3.symbol.to_numpy() == p.symbol.to_numpy()).all() and (b3.date.to_numpy() == p.date.to_numpy()).all() and (b3.b.to_numpy(int) == p.b.to_numpy(int)).all()
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True)], axis=1); X = X.loc[:, ~X.columns.duplicated()]
    X = pd.concat([X, sec_cols(X, m1, mx)], axis=1)
    X["m1c"] = first_min(m1).reindex(pd.MultiIndex.from_arrays([X.symbol, X.date, X.b.astype(int)])).to_numpy()
    return X, b3

def chunk(a):
    k, days, keep = a; t0 = time.time(); m1 = load(days); X, b3 = frame(m1, load(days, XTRA))
    X = X[X.date.isin(keep)].reset_index(drop=True); di = {d: i for i, d in enumerate(keep)}
    xd, xb, xs = X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(SI).to_numpy()
    gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], SYM); ctx = ctx.drop(columns=["sym_id"])
    ix = (R.date.map(di).to_numpy(), R.b.to_numpy(int) - G0, R.symbol.map(SI).to_numpy()); out = {}
    for f in BASE + SEC:
        g = np.full((len(keep), G1 - G0 + 1, len(SYM)), np.nan, np.float16); g[ix] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    for f in RAW:
        g = np.full((len(keep), 130, len(SYM)), np.nan, np.float32); g[(xd, xb, xs)] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    np.savez(OUT / f"chunk{k:02d}.npz", **out); print(k, keep[0], keep[-1], len(X), round(time.time() - t0), "s", flush=True); return k

def selftest(n):
    """no outcome anywhere: shapes, ranges, NaN shares, identities with Hunch's own sector inputs, plain-loop recomputation, truncation (no look-ahead) test"""
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"; days = days[-(n + 2):]; keep = days[-n:]
    syms = [s for s in os.environ.get("SYMS", "").split(",") if s] or [s for s in SYM if (B1 / f"{s}.parquet").exists()][:40]
    xs = [e for e in SECTOR17 if e not in syms]; m1 = load(days, syms); mx = load(days, xs); X, _ = frame(m1, mx)
    print("symbols:", len(m1), "+ funds read only:", sorted(mx), "| funds missing:", [e for e in SECTOR17 if e not in m1 and e not in mx], "| window:", days[0], "..", days[-1], "kept:", keep, "rows:", len(X))
    K = X[X.date.isin(keep) & (X.b >= G0) & (X.b <= G1) & (X.filled == 0)].reset_index(drop=True); print("guessable-type rows (b 6..126, bar had a trade):", len(K))
    kind = K.symbol.map(lambda s: MAP[s][2]).to_numpy()
    for f in SEC14:
        a = K[f].to_numpy(float); ok = np.isfinite(a)
        print(f"{f:12s} NaN {1 - ok.mean():.4f} (stocks {1 - ok[kind == 'stock'].mean() if (kind == 'stock').any() else np.nan:.4f}) min {np.nanmin(a):+.3f} median {np.nanmedian(a):+.3f} max {np.nanmax(a):+.3f}")
    # 1. ranges and identities (input against input)
    g = lambda f: K[f].to_numpy(float); fin = lambda a: a[np.isfinite(a)]
    assert all(len(fin(g(f))) == 0 or (fin(g(f)).min() >= 0 and fin(g(f)).max() <= 1) for f in ("sec_rank950", "sec_lead950")) and (len(fin(g("sec_disp950"))) == 0 or fin(g("sec_disp950")).min() >= 0)
    assert not np.isfinite(K.loc[kind != "stock", SEC_B].to_numpy(float)).any() and not np.isfinite(K.loc[kind == "none", [f for f in SEC if f not in SEC_MKT]].to_numpy(float)).any()
    for f in SEC_MKT: assert K.groupby(["date", "b"])[f].agg(lambda x: x.dropna().nunique()).max() <= 1, f                      # one number per bar for every name
    for s, src in D.SECTOR.items():                                                     # Hunch's own 12 mapped names: sector_fo - spy_fo and sector_ret1 - spy_ret1 are my from-open and 1-bar forms
        q = K[K.symbol == s]
        if not len(q): continue
        assert MAP[s][0] == src, (s, MAP[s], src); sg = MAP[s][1]
        d1 = np.nanmax(np.abs(sg * (q.sector_fo - q.spy_fo).to_numpy(float) - q.sec_rsfo.to_numpy(float))); d2 = np.nanmax(np.abs(sg * (q.sector_ret1 - q.spy_ret1).to_numpy(float) - q.sec_rs1.to_numpy(float)))
        print(f"{s}: Hunch sector_fo - spy_fo vs sec_rsfo max abs diff {d1:.2e}; sector_ret1 - spy_ret1 vs sec_rs1 {d2:.2e} (float32 panel; a fund whose first 3-min bar did not trade can differ in the from-open form)")
        assert d2 < 1e-3
    un = K[~K.symbol.isin(list(D.SECTOR))]; print("names Hunch does not map:", un.symbol.nunique(), "| their sector_fo = spy_fo on", f"{np.isclose(un.sector_fo, un.spy_fo, equal_nan=True).mean():.4%}", "of rows (known: v2's own sector inputs are SPY's for them)")
    # 2. plain-loop recomputation (independent code) on 3 symbols, one kept day
    both = {**m1, **mx}
    for s in [x for x in m1 if MAP[x][2] == "stock"][:2] + [x for x in m1 if MAP[x][2] in ("lev", "etf")][:1]:
        A = SL._slow(both, s, keep[-1:], *MAP[s]); q = X[(X.symbol == s) & (X.date == keep[-1])].sort_values("b"); lim = len(q)
        dd = [int((~np.isclose(A[f][0, :lim], q[f].to_numpy(float), atol=1e-9, equal_nan=True)).sum()) for f in SEC]; print(f"plain loops vs build, {s} {keep[-1]}: {lim} bars, cells that differ per reading {dd}"); assert sum(dd) == 0
    # 3. no look-ahead: drop every 1-min bar after minute k0 of the first kept day (and all later days) and rebuild; rows up to that bar must not change
    d0 = keep[0]; feats = SEC + [f for f in D.ALL_FEATURES + V.MICRO_FEATURES if f in X and f != "b"]
    for k0 in (23, 62, 200, 332):
        X2, _ = frame(load(days, syms, cut=(d0, k0)), load(days, xs, cut=(d0, k0))); bmax = (k0 + 1) // 3 - 1
        A = X[(X.date < d0) | ((X.date == d0) & (X.b <= bmax))].set_index(["symbol", "date", "b"]); A = A[A.filled == 0]; Bq = X2.set_index(["symbol", "date", "b"]).reindex(A.index)
        bad = {f: int((~np.isclose(A[f].to_numpy(float), Bq[f].to_numpy(float), rtol=1e-6, atol=1e-9, equal_nan=True)).sum()) for f in feats}; bad = {f: v for f, v in bad.items() if v}
        print(f"cut after minute {k0} of {d0} (last whole bar {bmax}): {len(A)} traded bars x {len(feats)} features up to it", "UNCHANGED" if not bad else f"CHANGED {bad}")
        assert not any(f in bad for f in SEC)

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
    json.dump(dict(dates=use, symbols=SYM, base=BASE, vwap=[], sec=SEC, sec_a=SEC_A, sec_b=SEC_B, sec_c=SEC_C, sec_mkt=SEC_MKT, sec_cat=[], sec_own=SEC_OWN, sec14=SEC14, nosector=NOSECTOR, nosector_wide=NOSECTOR_WIDE,
                   funds17=SECTOR17, spdr11=SPDR11, map={s: list(MAP[s]) for s in SYM},
                   micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0, end=os.environ.get("END", "")), open(OUT / "meta.json", "w")); print("DONE", len(use))
