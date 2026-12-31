"""Data pack for the Indicator Explorer, I8 (ATR-scaled range / intraday volatility): Hunch v1/v2 inputs through the LIVE code
(mcf.hunch.data / v2), plus the I8 readings, on every guessable 3-min bar of Hunch's 200 names. 2-year backtest bars, 2025-03-03 on.
A copy of ../ind-vwap/code/build.py with vwap_feats replaced by vol_feats; every Hunch input, raw_* array and m1c is built as in I1.
usage: build.py BARS1_DIR OUT_DIR [workers]      env: ONLY_LAST=1 (smoke test: last 3 sessions), END=YYYY-MM-DD (optional last session)
OUT: meta.json (dates, symbols, cols), <feature>.npy float16 (nd, 121, 200) for b = 6..126, raw_*.npy (nd, 130, 200).
Point in time: bars <= b only; daily ATR and the prior day's range from PRIOR sessions only; each chunk is built with 24 earlier
sessions of warm-up. No outcome is read here. Educational only - not financial advice."""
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
UNSIGNED = ["r_bar_atr", "r_bar_datr", "r_exp6", "r_day_datr", "r_prev_datr", "r_comp6_datr", "r_datr_pct", "r_sq_day", "r_spy_exp6", "r_xs_exp6"]
SIGNED = ["s_exp6", "s_clv_exp", "s_expcat"]
VOL = UNSIGNED + SIGNED                                                # the 13 new I8 readings (v2's own atr_pct and rv10_sig are in BASE)
CTL = ["ctl_sgn"]                                                      # control, not a reading: sign of bar b's close - open
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c", "vwap"]        # m1c = close of the FIRST minute of the bar (bounce check)
EXP_CUT = 1.5                                                          # "expanded bar": range >= 1.5 x the mean range of the prior 6 bars (fixed in PREREG.md)

def vol_feats(m, b3):
    """I8 readings for one symbol at each 3-min close (bars <= b; datr = mean true range of the previous 14 sessions, >= 10 needed),
    plus m1c and the session VWAP exactly as I1 stored them (raw arrays only)."""
    idx = m.index.tz_convert(D.TZ); mi = np.asarray(idx.hour * 60 + idx.minute - 570); day = np.asarray(idx.strftime("%Y-%m-%d"))
    lim = {d: close_min(d) - 570 for d in np.unique(day)}; k = (mi >= 0) & (mi < np.array([lim[d] for d in day])); m, mi, day = m[k], mi[k], day[k]
    tp = (m.high.to_numpy(float) + m.low.to_numpy(float) + m.close.to_numpy(float)) / 3; v = m.volume.to_numpy(float)
    t = pd.DataFrame({"d": day, "b": mi // 3, "pos": mi % 3, "v": v, "tp": tp, "c": m.close.to_numpy(float)}); ref = t.groupby("d").tp.transform("first"); x = t.tp - ref
    g = t.assign(a=v * x).groupby("d")[["v", "a"]].cumsum(); t["vw"] = ref + g.a / g.v
    last = t.groupby(["d", "b"])[["vw"]].last(); fm = t[t.pos == 0].set_index(["d", "b"]).c.rename("m1c")
    d = b3.reset_index(drop=True); key = pd.MultiIndex.from_arrays([d.date.astype(str), d.b.astype(int)]); dd = d.date.astype(str)
    vw = last.reindex(key).vw.reset_index(drop=True).groupby(dd).ffill()
    o_, c, h, l = d.o, d.c, d.h, d.l; rng = h - l; bb = d.b.astype(int)
    # daily true range from the regular-session 3-min bars; datr for day D uses days < D only (shift 1)
    s = d.groupby(dd).agg(h=("h", "max"), l=("l", "min"), c=("c", "last")); pc = s.c.shift(); tr = pd.concat([s.h - s.l, (s.h - pc).abs(), (s.l - pc).abs()], axis=1).max(axis=1)
    datr_d = tr.rolling(14, min_periods=10).mean().shift(1); datr = dd.map(datr_d).astype(float); datr = datr.where(datr > 0)
    patr = d.atr.shift(1); patr = patr.where(patr > 0)                                  # Hunch's Wilder-14 ATR of 3-min bars as of the bar BEFORE b
    s1 = rng.groupby(dd).shift(1); prior = s1.rolling(6, min_periods=6).mean()          # mean range of bars b-6..b-1, same day only (NaN for b < 6)
    hi = h.groupby(dd).cummax(); lo = l.groupby(dd).cummin(); dr = hi - lo
    c6 = (h.rolling(6, min_periods=6).max() - l.rolling(6, min_periods=6).min()).where(bb >= 5)   # bars b-5..b, same day only
    sgn = np.sign(c - o_); clv = (((c - l) - (h - c)) / rng.where(rng > 0)).fillna(0.0)
    o = pd.DataFrame({"r_bar_atr": (rng / patr).clip(0, 20), "r_bar_datr": (rng / datr).clip(0, 20)})
    o["r_exp6"] = (rng / prior.where(prior > 0)).clip(0, 10)
    o["r_day_datr"] = (dr / datr).clip(0, 20)
    o["r_prev_datr"] = dd.map(((s.h - s.l).shift(1) / datr_d.where(datr_d > 0)).clip(0, 20)).astype(float)
    o["r_comp6_datr"] = (c6 / datr).clip(0, 20)
    o["r_datr_pct"] = (datr / c * 100).clip(0, 50)
    o["r_sq_day"] = (c6 / dr.where(dr > 0)).clip(0, 1)
    big = (o.r_exp6 >= EXP_CUT).astype(float).where(o.r_exp6.notna())
    o["s_exp6"] = o.r_exp6 * sgn; o["s_clv_exp"] = clv * big; o["s_expcat"] = sgn * big; o["ctl_sgn"] = sgn
    o["m1c"] = fm.reindex(key).to_numpy(); o["vwap"] = vw; return o

def chunk(a):
    k, days, keep = a; t0 = time.time(); lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in SYM:
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x): m1[s] = x.astype(float)
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_min); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all()
    vf = pd.concat([vol_feats(m1[s], g) for s, g in p.groupby("symbol", sort=False)], ignore_index=True)
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True), vf], axis=1); X = X.loc[:, ~X.columns.duplicated()]; live = X.filled == 0
    # market-wide: SPY's range expansion and the cross-section median over the names with a traded bar b (same close: no look-ahead)
    X["r_xs_exp6"] = X.r_exp6.where(live).groupby([X.date, X.b]).transform("median")
    ky = pd.MultiIndex.from_arrays([X.date, X.b]); X["r_spy_exp6"] = X[X.symbol == "SPY"].set_index(["date", "b"]).r_exp6.reindex(ky).to_numpy()
    X = X[X.date.isin(keep)].reset_index(drop=True); gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], SYM); ctx = ctx.drop(columns=["sym_id"])
    di = {d: i for i, d in enumerate(keep)}; ix = (R.date.map(di).to_numpy(), R.b.to_numpy(int) - G0, R.symbol.map(SI).to_numpy()); out = {}
    for f in BASE + VOL + CTL:
        g = np.full((len(keep), G1 - G0 + 1, len(SYM)), np.nan, np.float16); g[ix] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    ix = (X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(SI).to_numpy())
    for f in RAW:
        g = np.full((len(keep), 130, len(SYM)), np.nan, np.float32); g[ix] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    np.savez(OUT / f"chunk{k:02d}.npz", **out); print(k, keep[0], keep[-1], len(X), round(time.time() - t0), "s", flush=True); return k

if __name__ == "__main__":
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"
    if os.environ.get("END"): days = [d for d in days if d <= os.environ["END"]]
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]; Z = [np.load(OUT / f"chunk{k:02d}.npz") for k, _, _ in J]
    for f in Z[0].files: np.save(OUT / f"{f}.npy", np.concatenate([z[f] for z in Z]))
    for k, _, _ in J: os.remove(OUT / f"chunk{k:02d}.npz")
    json.dump(dict(dates=use, symbols=SYM, base=BASE, vol=VOL, unsigned=UNSIGNED, signed=SIGNED, ctl=CTL, exp_cut=EXP_CUT, micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0), open(OUT / "meta.json", "w")); print("DONE", len(use))
