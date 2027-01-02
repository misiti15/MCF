"""Data pack for the Indicator Explorer (I16; from ../../ind-bb/code/build.py with bblib swapped for pdlib): Hunch v1/v2 inputs through the
LIVE code (mcf.hunch.data / v2), plus the 9 new prior-day-level / round-number readings (pdlib.py), on every guessable 3-min bar of Hunch's
200 names. 2-year backtest bars, 2025-03-03 on (the locked block 2024-11-01..2025-02-28 is never read). Educational only.
usage: MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python build.py BARS1_DIR OUT_DIR [workers=3]
           env END=YYYY-MM-DD drops later sessions; ONLY_LAST=1 builds the last 3 sessions only
       MCF_ROOT=/home/user/mcf-code python build.py --selftest BARS1_DIR [SYM,SYM,...] [n_days=3]
           input against input only (never a label, forward return or R): plain-loop recomputation, point-in-time cut test, identities.
OUT: meta.json (dates, symbols, base, pd, pd_cat, pd_own, pd15, nolev, micro, ctx, g0; "vwap" kept as an empty list for I1-script compatibility),
     <feature>.npy float16 (nd, 121, 200) for b = 6..126, raw_<c,o,h,l,v,filled,atr,m1c>.npy float32 (nd, 130, 200).
Point in time: bars <= b only; each chunk is built with 24 earlier sessions of warm-up (prior-day levels need 1, the daily ATR 15)."""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
warnings.simplefilter("ignore")
SELFTEST = len(sys.argv) > 1 and sys.argv[1] == "--selftest"
B1 = Path(sys.argv[2 if SELFTEST else 1]); OUT = None if SELFTEST else Path(sys.argv[2])
SYM = V.load().symbols; SI = {s: i for i, s in enumerate(SYM)}
WARM, STEP, G0, G1 = 24, 32, D.GUESS_FIRST, D.GUESS_LAST
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
from pdlib import PD, PD_OWN, PD15, PD_CAT, NOLEV, LEV, pd_feats, pd_loops
CTX = [c for c in V.CTX_FEATURES if c != "sym_id"]
assert all(f in BASE for f in PD_OWN) and not set(PD) & set(BASE) and len(PD15) == 15 and set(PD_CAT) <= set(PD15)
assert [f for f in NOLEV if f in CTX] == ["pdh", "pdl"] and [f for f in NOLEV if f in V.MICRO_FEATURES] == ["d05", "d10", "d100", "on_round"]   # where v2 reads them
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c"]        # m1c = close of the FIRST minute of the bar (bounce check)

def chunk(a):
    k, days, keep = a; t0 = time.time(); lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in SYM:
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x): m1[s] = x.astype(float)
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_min); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all()
    vf = pd.concat([pd_feats(m1[s], g, close_min, D.TZ) for s, g in p.groupby("symbol", sort=False)], ignore_index=True).drop(columns=LEV)
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True), vf], axis=1); X = X.loc[:, ~X.columns.duplicated()]
    X = X[X.date.isin(keep)].reset_index(drop=True); gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], SYM); ctx = ctx.drop(columns=["sym_id"])
    di = {d: i for i, d in enumerate(keep)}; ix = (R.date.map(di).to_numpy(), R.b.to_numpy(int) - G0, R.symbol.map(SI).to_numpy()); out = {}
    for f in BASE + PD:
        g = np.full((len(keep), G1 - G0 + 1, len(SYM)), np.nan, np.float16); g[ix] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    ix = (X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(SI).to_numpy())
    for f in RAW:
        g = np.full((len(keep), 130, len(SYM)), np.nan, np.float32); g[ix] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    np.savez(OUT / f"chunk{k:02d}.npz", **out); print(k, keep[0], keep[-1], len(X), round(time.time() - t0), "s", flush=True); return k

def _eq(a, b, tol=1e-9):
    a, b = np.asarray(a, float), np.asarray(b, float); nn = int((np.isnan(a) != np.isnan(b)).sum()); k = np.isfinite(a) & np.isfinite(b)
    return nn, float(np.abs(a[k] - b[k]).max()) if k.any() else 0.0, int((np.abs(a[k] - b[k]) > tol).sum())

def selftest(names, n, nsess=30, ncut=12):
    """no outcome anywhere: plain-loop recomputation, point-in-time cut, identities against Hunch's own inputs, ranges"""
    names = [s for s in names if (B1 / f"{s}.parquet").exists()]; bad = 0; m1 = {}
    for s in names:
        x = pd.read_parquet(B1 / f"{s}.parquet").astype(float); assert x.index[0] > pd.Timestamp("2025-03-01", tz=D.TZ)
        days = sorted(set(x.index.strftime("%Y-%m-%d")))[-nsess:]; m1[s] = x[x.index >= pd.Timestamp(days[0], tz=D.TZ)]
    P = D.build_panel(names, loader=lambda s: m1.get(s), close_for=close_min); P["date"] = P.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1); F["b"] = F.b.astype(int)
    assert (F.symbol.to_numpy() == P.symbol.to_numpy()).all() and (F.date.to_numpy() == P.date.to_numpy()).all() and (F.b.to_numpy() == P.b.to_numpy()).all()
    print("selftest (inputs only). names:", names, "| sessions loaded:", nsess, "| checked: last", n, "sessions, bars", G0, "..", G1)
    for s in names:
        p = P[P.symbol == s].reset_index(drop=True); f = F[F.symbol == s].reset_index(drop=True); days = sorted(set(p.date)); chk = days[-n:]
        v = pd_feats(m1[s], p, close_min, D.TZ); lp = pd_loops(p); k = p.date.isin(chk).to_numpy(); g = k & (p.b >= G0).to_numpy() & (p.b <= G1).to_numpy(); msg = []
        for c in PD:                                                            # A. plain loops, every bar of the checked sessions
            nn, mx, nb = _eq(v[c][k], lp[c][k]); bad += nn + nb; msg.append(f"{c} {nn}/{mx:.1e}")
        print(f"{s:5s} A loops vs vectorised, {int(k.sum())} bars (NaN mismatches / largest diff):", "; ".join(msg))
        # C. identities against Hunch's own inputs (float32 panel): pdh / pdl from pdlib's levels, d100 = |rn_side|, zone / position / near
        a = p.atr.astype(float).replace(0, np.nan); c = p.c.astype(float); r = []
        for nm, lev in (("pdh", "PDH"), ("pdl", "PDL")):
            nn, mx, nb = _eq(((c - v[lev]) / a).clip(-20, 20)[k], p[nm][k], 2e-4); bad += nn + nb; r.append(f"{nm} {nn}/{mx:.1e}")
        nn, mx, nb = _eq(v.rn_side.abs()[k], f.d100[k]); bad += nn + nb; r.append(f"d100=|rn_side| {nn}/{mx:.0e}")
        nn, mx, nb = _eq((v.rn_side == 0) | (v.rn_side == 50), f.on_round == 1, 0); bad += nn + nb; r.append(f"on_round {nb}")
        in_ = (p.pdh.abs() < 19.9) & (p.pdl.abs() < 19.9) & v.pd_zone.notna() & k
        z = np.where(p.pdh > 0, 2, np.where(p.pdl < 0, -2, np.sign(v.pd_pos - 0.5) + (v.pd_pos == 0.5))); e = int((z[in_] != v.pd_zone[in_]).sum()); bad += e; r.append(f"zone vs pdh/pdl/pd_pos {e}")
        nn, mx, nb = _eq(np.minimum(p.pdh.abs(), p.pdl.abs())[in_], v.pd_near[in_], 2e-4); bad += nn + nb; r.append(f"pd_near {nn}/{mx:.1e}")
        e = int(((v.pd_break.abs() == 1) & (np.sign(v.pd_break) * 2 != v.pd_zone))[k].sum() + ((v.pd_break.abs() == 2) & (v.pd_zone.abs() != 1))[k].sum() + ((v.pd_touch != 0) & (v.pd_zone.abs() != 1))[k].sum()); bad += e; r.append(f"break/touch vs zone {e}")
        first = p.date == days[0]; e = int(v.loc[first, ["pd_pos", "pdc_atr", "pd_near", "pd_zone", "pd_break", "pd_touch", "rn_atr"]].notna().sum().sum()); bad += e; r.append(f"first loaded session has no prior-day value {e == 0}")
        print(f"{s:5s} C identities:", "; ".join(r))
        # B. point in time: cut the 1-min data after bar b's last minute, rebuild panel + readings, the reading at b must not change
        rs = np.random.RandomState(0); cuts = [(d, int(b)) for d in chk for b in sorted(rs.choice(np.arange(G0, min(G1, D.n_buckets(close_min(d)) - 1) + 1), ncut // len(chk) + 1, replace=False))]; nd = 0; mxd = 0.0
        for d, b in cuts:
            end = pd.Timestamp(d, tz=D.TZ) + pd.Timedelta(minutes=570 + 3 * (b + 1)); mc = m1[s][m1[s].index < end]
            pc = D.own_features(D.bars3(mc, close_min)); pc["date"] = pc.date.astype(str)
            for q in ("o", "h", "l", "c", "atr"): pc[q] = pc[q].astype(np.float32)
            vc = pd_feats(mc, pc.reset_index(drop=True), close_min, D.TZ); i0 = np.flatnonzero((p.date == d).to_numpy() & (p.b == b).to_numpy())[0]; i1 = np.flatnonzero((pc.date == d).to_numpy() & (pc.b == b).to_numpy())[0]
            nn, mx, nb = _eq(v.loc[i0, PD + ["m1c"] + LEV].to_numpy(float), vc.loc[i1, PD + ["m1c"] + LEV].to_numpy(float), 0); nd += nn + nb; mxd = max(mxd, mx)
        bad += nd; print(f"{s:5s} B point-in-time cut at {len(cuts)} bars: values changed {nd} (largest diff {mxd:.1e})")
        q = v[g]; print(f"{s:5s}   ranges on guessable bars ({int(g.sum())}): " + "; ".join(f"{c} NaN {q[c].isna().mean():.3f} [{q[c].min():+.2f}, {q[c].max():+.2f}]" + (f" values {sorted(q[c].dropna().unique().tolist())}" if c in PD_CAT else "") for c in PD))
    print("SELFTEST", "OK: 0 mismatches" if bad == 0 else f"FAILED: {bad} mismatches")
    return bad

if __name__ == "__main__":
    if SELFTEST:
        nm = sys.argv[3].split(",") if len(sys.argv) > 3 else ["AAPL", "SPY", "SOXS", "CIFR", "COST"]
        sys.exit(1 if selftest(nm, int(sys.argv[4]) if len(sys.argv) > 4 else 3) else 0)
    OUT.mkdir(exist_ok=True, parents=True)
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"
    if os.environ.get("END"): days = [x for x in days if x <= os.environ["END"]]
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]; Z = [np.load(OUT / f"chunk{k:02d}.npz") for k, _, _ in J]
    for f in Z[0].files: np.save(OUT / f"{f}.npy", np.concatenate([z[f] for z in Z]))
    for k, _, _ in J: os.remove(OUT / f"chunk{k:02d}.npz")
    json.dump(dict(dates=use, symbols=SYM, base=BASE, vwap=[], pd=PD, pd_cat=PD_CAT, pd_own=PD_OWN, pd15=PD15, nolev=NOLEV, micro=V.MICRO_FEATURES, ctx=CTX, g0=G0), open(OUT / "meta.json", "w")); print("DONE", len(use))
