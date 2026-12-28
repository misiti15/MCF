"""Data pack for the Indicator Explorer (reusable for I2..I15): Hunch v1/v2 inputs through the LIVE code (mcf.hunch.data /
v2), plus the VWAP variants, on every guessable 3-min bar of Hunch's 200 names. 2-year backtest bars, 2025-03-03 on.
usage: build.py BARS1_DIR OUT_DIR [workers]
OUT: meta.json (dates, symbols, cols), <feature>.npy float16 (nd, 121, 200) for b = 6..126, raw_*.npy (nd, 130, 200).
Point in time: bars <= b only; each chunk is built with 24 earlier sessions of warm-up. Educational only."""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
warnings.simplefilter("ignore")
B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True, parents=True)
SYM = V.load().symbols; SI = {s: i for i, s in enumerate(SYM)}
WARM, STEP, G0, G1 = 24, 32, D.GUESS_FIRST, D.GUESS_LAST
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
VW = ["v_pct", "v_datr", "v_sd", "v_band", "v_slope5", "v_side", "v_cross", "v_reclaim", "v_width", "v_touch", "v_breadth", "v_spy_sd", "v_qqq_pct"]
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c", "vwap"]        # m1c = close of the FIRST minute of the bar (bounce check)

def vwap_feats(m, b3):
    """session VWAP + volume-weighted sd (mcf.features.vwap_std on 1-min bars) read at each 3-min close, and variants"""
    idx = m.index.tz_convert(D.TZ); mi = np.asarray(idx.hour * 60 + idx.minute - 570); day = np.asarray(idx.strftime("%Y-%m-%d"))
    lim = {d: close_min(d) - 570 for d in np.unique(day)}; k = (mi >= 0) & (mi < np.array([lim[d] for d in day])); m, mi, day = m[k], mi[k], day[k]
    tp = (m.high.to_numpy(float) + m.low.to_numpy(float) + m.close.to_numpy(float)) / 3; v = m.volume.to_numpy(float)
    t = pd.DataFrame({"d": day, "b": mi // 3, "pos": mi % 3, "v": v, "tp": tp, "c": m.close.to_numpy(float)}); ref = t.groupby("d").tp.transform("first"); x = t.tp - ref
    g = t.assign(a=v * x, q=v * x * x).groupby("d")[["v", "a", "q"]].cumsum(); mean = g.a / g.v; t["vw"] = ref + mean; t["sd"] = np.sqrt((g.q / g.v - mean ** 2).clip(lower=0))
    last = t.groupby(["d", "b"])[["vw", "sd"]].last(); fm = t[t.pos == 0].set_index(["d", "b"]).c.rename("m1c")
    d = b3.reset_index(drop=True); key = pd.MultiIndex.from_arrays([d.date.astype(str), d.b.astype(int)]); L = last.reindex(key); dd = d.date.astype(str)
    vw = L.vw.reset_index(drop=True).groupby(dd).ffill(); sd = L.sd.reset_index(drop=True).groupby(dd).ffill()
    c, h, l = d.c, d.h, d.l; r = np.log(c / c.groupby(dd).shift(1)) * 1e4; sig = np.maximum(np.sqrt(r.pow(2).ewm(span=60, ignore_na=True, min_periods=5).mean()), 1)
    s = d.groupby(dd).agg(h=("h", "max"), l=("l", "min"), c=("c", "last")); pc = s.c.shift(); tr = pd.concat([s.h - s.l, (s.h - pc).abs(), (s.l - pc).abs()], axis=1).max(axis=1)
    datr = dd.map(tr.rolling(14, min_periods=10).mean().shift(1)).astype(float); atr = d.atr.replace(0, np.nan); e = c - vw; side = np.sign(e)
    ps = side.groupby(dd).shift(1); flip = (side != ps) & ps.notna() & (side != 0); grp = flip.groupby(dd).cumsum(); run = grp.groupby([dd, grp]).cumcount() + 1
    o = pd.DataFrame({"v_pct": e / vw * 100, "v_datr": e / datr, "v_sd": (e / sd.where(sd > 0)).clip(-8, 8)})
    o["v_band"] = np.where(o.v_sd.isna(), np.nan, np.digitize(o.v_sd.fillna(0), [-2, -1, 0, 1, 2]) - 2.5); o["v_slope5"] = ((vw - vw.groupby(dd).shift(5)) / atr).clip(-20, 20)
    o["v_side"] = side * run; o["v_cross"] = (flip & (d.b >= G0)).groupby(dd).cumsum().astype(float)
    f = flip.astype(float) * side; o["v_reclaim"] = np.sign(f + f.groupby(dd).shift(1).fillna(0) * (f == 0) + f.groupby(dd).shift(2).fillna(0) * ((f == 0) & (f.groupby(dd).shift(1).fillna(0) == 0)))
    o["v_width"] = sd / c * 1e4 / sig; pc3 = c.groupby(dd).shift(1); pvw = vw.groupby(dd).shift(1)
    o["v_touch"] = np.where((pc3 < pvw) & (h >= vw) & (c < vw), -1.0, np.where((pc3 > pvw) & (l <= vw) & (c > vw), 1.0, 0.0))
    o["m1c"] = fm.reindex(key).to_numpy(); o["vwap"] = vw; return o

def chunk(a):
    k, days, keep = a; t0 = time.time(); lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in SYM:
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x): m1[s] = x.astype(float)
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_min); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all()
    vf = pd.concat([vwap_feats(m1[s], g) for s, g in p.groupby("symbol", sort=False)], ignore_index=True)
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True), vf], axis=1); X = X.loc[:, ~X.columns.duplicated()]; live = X.filled == 0
    X["v_breadth"] = (np.sign(X.v_pct) > 0).astype(float).where(live & X.v_pct.notna()).groupby([X.date, X.b]).transform("mean")
    ky = pd.MultiIndex.from_arrays([X.date, X.b])
    for s, a_, b_ in (("SPY", "v_sd", "v_spy_sd"), ("QQQ", "v_pct", "v_qqq_pct")): X[b_] = X[X.symbol == s].set_index(["date", "b"])[a_].reindex(ky).to_numpy()
    X = X[X.date.isin(keep)].reset_index(drop=True); gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], SYM); ctx = ctx.drop(columns=["sym_id"])
    di = {d: i for i, d in enumerate(keep)}; ix = (R.date.map(di).to_numpy(), R.b.to_numpy(int) - G0, R.symbol.map(SI).to_numpy()); out = {}
    for f in BASE + VW:
        g = np.full((len(keep), G1 - G0 + 1, len(SYM)), np.nan, np.float16); g[ix] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    ix = (X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(SI).to_numpy())
    for f in RAW:
        g = np.full((len(keep), 130, len(SYM)), np.nan, np.float32); g[ix] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    np.savez(OUT / f"chunk{k:02d}.npz", **out); print(k, keep[0], keep[-1], len(X), round(time.time() - t0), "s", flush=True); return k

if __name__ == "__main__":
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]; Z = [np.load(OUT / f"chunk{k:02d}.npz") for k, _, _ in J]
    for f in Z[0].files: np.save(OUT / f"{f}.npy", np.concatenate([z[f] for z in Z]))
    for k, _, _ in J: os.remove(OUT / f"chunk{k:02d}.npz")
    json.dump(dict(dates=use, symbols=SYM, base=BASE, vwap=VW, micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0), open(OUT / "meta.json", "w")); print("DONE", len(use))
