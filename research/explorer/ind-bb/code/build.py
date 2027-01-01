"""Data pack for the Indicator Explorer (I14; from ../../ind-vwap/code/build.py): Hunch v1/v2 inputs through the LIVE code (mcf.hunch.data /
v2), plus the 15 Bollinger / z-score readings (bblib.py), on every guessable 3-min bar of Hunch's 200 names. 2-year backtest bars, 2025-03-03 on.
usage: build.py BARS1_DIR OUT_DIR [workers]
OUT: meta.json (dates, symbols, cols), <feature>.npy float16 (nd, 121, 200) for b = 6..126, raw_*.npy (nd, 130, 200).
Point in time: bars <= b only; each chunk is built with 24 earlier sessions of warm-up. Educational only."""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min
warnings.simplefilter("ignore")
B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True, parents=True)
SYM = V.load().symbols; SI = {s: i for i, s in enumerate(SYM)}
WARM, STEP, G0, G1 = 24, 32, D.GUESS_FIRST, D.GUESS_LAST
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
from bblib import OWN, MKT, BB, BB_CAT, NOZ, bb_feats
VW = BB
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c"]        # m1c = close of the FIRST minute of the bar (bounce check)

def chunk(a):
    k, days, keep = a; t0 = time.time(); lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in SYM:
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x): m1[s] = x.astype(float)
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_min); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all()
    vf = pd.concat([bb_feats(m1[s], g, close_min, D.TZ) for s, g in p.groupby("symbol", sort=False)], ignore_index=True)
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True), vf], axis=1); X = X.loc[:, ~X.columns.duplicated()]; live = X.filled == 0
    X["bb_xs20"] = X.bb_z20.where(live).groupby([X.date, X.b]).rank(pct=True)
    ky = pd.MultiIndex.from_arrays([X.date, X.b]); X["bb_spy20"] = X[X.symbol == "SPY"].set_index(["date", "b"]).bb_z20.reindex(ky).to_numpy()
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
    if os.environ.get("END"): days = [x for x in days if x <= os.environ["END"]]
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]; Z = [np.load(OUT / f"chunk{k:02d}.npz") for k, _, _ in J]
    for f in Z[0].files: np.save(OUT / f"{f}.npy", np.concatenate([z[f] for z in Z]))
    for k, _, _ in J: os.remove(OUT / f"chunk{k:02d}.npz")
    json.dump(dict(dates=use, symbols=SYM, base=BASE, vwap=[], bb=BB, bb_cat=BB_CAT, bb_own=OWN, noz=NOZ, micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0), open(OUT / "meta.json", "w")); print("DONE", len(use))
