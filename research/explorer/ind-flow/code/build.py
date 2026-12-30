"""I6 data pack (order-flow proxies): Hunch v1 / v2 inputs through the LIVE code (mcf.hunch.data / v2) exactly as I1's build (../../ind-vwap/code/build.py),
plus 13 new flow / heat readings (f_*), 5 controls (ctl_*) and the raw columns the checks need, on every guessable 3-min bar of Hunch's 200 names.
2-year backtest bars, 2025-03-03 on. Educational only - not financial advice.
usage: build.py BARS1_DIR OUT_DIR [workers]      env END=YYYY-MM-DD drops later sessions (main pack: END=2026-12-24); ONLY_LAST=1 builds the last 3 sessions only;
                                                 SYMS=A,B,C builds those names only (mechanics test; cross-name inputs are then meaningless)
OUT: meta.json (dates, symbols, column lists), <feature>.npy float16 (nd, 121, 200) for b = 6..126, raw_*.npy float32 (nd, 130, 200).

Point in time: a reading at bar b's close uses 1-min bars that ended at or before bar b's close, the same bar of the other names, and bars of EARLIER sessions.
Each chunk is built with 24 earlier sessions of warm-up. Signed volume of a bar = sign(close - open) x volume (the setups' and v2's rule) unless "tick rule" is said.

Definitions (PREREG.md table). 3-min bars = Hunch's own (a bar without a trade has volume 0 and adds nothing). 5-min bars = mcf.data.bars.resample of the session's
1-min bars, the frame the Live lab setups read (mcf.research.heat.heat_frame + mcf.research.setup_lab.extra_features, the SAME functions, run on the chunk's bars).
A 5-min value is read at bar b from the last 5-min bar that ENDED at or before bar b's close, same session (0 to 4 minutes old; raw_f5age = its age in minutes).
  in v2 already (BASE): flow5 = signed-volume share of the last 5 three-min bars of the session; clvflow5 = the same with close location in place of the sign
  f_bp5m      the setups' buyPressure ("flowsell" / "flowbuy"): signed-volume share of the last 19 five-min bars (95 min; runs across the session break, as Live), clipped +-1
  f_bp19      the same rule on 19 three-min bars (57 min; bar-count mapping; across the session break)
  f_flow3_5m  the setups' flow3: signed-volume share of the last 3 five-min bars (15 min; v2's flow5 is its 3-min-bar counterpart)
  f_shift5m   the setups' flow_shift = flow3 - flow9prev (flow9prev = share over the 9 five-min bars before the last 3)
  f_obv6      the arena's obv6 on three-min bars: sum over the last 6 bars of sign(close - previous close, same session) x volume / 20-bar mean volume
  f_heat      MarcoFlow heat (7 component scores + bonus, -100..100) on five-min bars        f_volheat   its volume component (unsigned; overlaps I3)
  f_tick3     tick rule inside bar b: each 1-min bar signed by its close against the previous 1-min close of the session (unchanged = the last sign; first minute: close - open);
              signed 1-min volume / volume of the bar          f_tick15    the same over the last 5 three-min bars of the session (15 min)
  f_turn      category: flow5 > 0 now and <= 0 three bars ago (+1), < 0 now and >= 0 three bars ago (-1), else 0
  f_div       category: price lower than 5 bars ago while flow5 > 0 (+1, buying into weakness); price higher while flow5 < 0 (-1, selling into strength); else 0
  f_spy       SPY's flow5 at the same bar (one number per bar)      f_breadth   share of the names with a traded bar b whose flow5 > 0
  controls (price over the same bars, no volume): ctl_oc1 = ln(close / open) of bar b in bp; ctl_oc5 = sum over the last 5 three-min bars of the session;
              ctl_oc19 = over 19 three-min bars; ctl_oc5m19 = over 19 five-min bars; ctl_spy_oc5 = SPY's ctl_oc5"""
import json, os, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from mcf.hunch import data as D, v2 as V
from mcf.data.bars import close_min, resample
from mcf.research.heat import heat_frame
from mcf.research.setup_lab import extra_features
warnings.simplefilter("ignore")
B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True, parents=True)
SYM = V.load().symbols; SI = {s: i for i, s in enumerate(SYM)}
USE = [s for s in os.environ.get("SYMS", "").split(",") if s] or SYM
WARM, STEP, G0, G1 = 24, 32, D.GUESS_FIRST, D.GUESS_LAST
BASE = list(dict.fromkeys(D.ALL_FEATURES + V.MICRO_FEATURES + V.SET_A + V.SET_B + ["tick_atr", "log_price"]))
FL = ["f_bp5m", "f_bp19", "f_flow3_5m", "f_shift5m", "f_obv6", "f_heat", "f_volheat", "f_tick3", "f_tick15", "f_turn", "f_div", "f_spy", "f_breadth"]
CTL = ["ctl_oc1", "ctl_oc5", "ctl_oc19", "ctl_oc5m19", "ctl_spy_oc5"]
INV2 = ["flow5", "clvflow5", "cbv_bp", "cbv_z", "pressure"]            # v2's own flow inputs (4 micro + 1 context): NO-FLOW removes these
RAW = ["c", "o", "h", "l", "v", "filled", "atr", "m1c", "f5age"]       # m1c = close of the FIRST minute of the bar (bounce check)

def flow_feats(m, b3):
    """one symbol: 1-min bars m (all sessions of the chunk), its Hunch 3-min panel rows b3 (every bar 0..129 of every session, sorted) -> readings, row for row"""
    idx = m.index.tz_convert(D.TZ); mi = np.asarray(idx.hour * 60 + idx.minute - 570); day = np.asarray(idx.strftime("%Y-%m-%d"))
    lim = {d: close_min(d) - 570 for d in np.unique(day)}; k = (mi >= 0) & (mi < np.array([lim[d] for d in day])); m, mi, day = m[k], mi[k], day[k]
    c1, o1, v1 = m.close.to_numpy(float), m.open.to_numpy(float), m.volume.to_numpy(float); new = np.r_[True, day[1:] != day[:-1]]
    t = pd.DataFrame({"d": day, "b": mi // 3, "pos": mi % 3, "v": v1, "c": c1})
    sg = pd.Series(np.sign(np.where(new, c1 - o1, c1 - np.r_[np.nan, c1[:-1]]))).replace(0, np.nan).groupby(day).ffill().fillna(0).to_numpy()   # tick rule on 1-min closes
    t["sv"] = sg * v1; tk = t.groupby(["d", "b"])[["sv", "v"]].sum(); fm = t[t.pos == 0].set_index(["d", "b"]).c.rename("m1c")
    d = b3.reset_index(drop=True); dd = d.date.astype(str); key = pd.MultiIndex.from_arrays([dd, d.b.astype(int)]); T = tk.reindex(key).fillna(0.0).reset_index(drop=True)
    c, o, v = d.c.astype(float), d.o.astype(float), d.v.astype(float); sv = np.sign(c - o) * v; oc = np.log(c / o) * 1e4; R5 = lambda x: x.groupby(dd).rolling(5, min_periods=1).sum().reset_index(level=0, drop=True).sort_index()
    out = pd.DataFrame(index=d.index); v5 = R5(v); fl5 = (R5(sv) / v5).where(v5 > 0, 0.0)                         # = v2's flow5 (checked against the pack in the mechanics test)
    out["f_bp19"] = (sv.rolling(19).sum() / v.rolling(19).sum().replace(0, np.nan)).clip(-1, 1)
    vr = v / v.rolling(20).mean().replace(0, np.nan); s1 = np.sign(c - c.groupby(dd).shift(1)) * vr
    out["f_obv6"] = s1.groupby(dd).rolling(6, min_periods=6).sum().reset_index(level=0, drop=True).sort_index().clip(-60, 60)
    out["f_tick3"] = (T.sv / T.v.where(T.v > 0)).clip(-1, 1); t5 = R5(T.v); out["f_tick15"] = (R5(T.sv) / t5.where(t5 > 0)).clip(-1, 1)
    p3 = fl5.groupby(dd).shift(3); out["f_turn"] = np.where(p3.isna(), np.nan, np.where((fl5 > 0) & (p3 <= 0), 1.0, np.where((fl5 < 0) & (p3 >= 0), -1.0, 0.0)))
    dp = np.sign(c - c.groupby(dd).shift(5)); out["f_div"] = np.where(dp.isna(), np.nan, np.where((dp < 0) & (fl5 > 0), 1.0, np.where((dp > 0) & (fl5 < 0), -1.0, 0.0)))
    out["ctl_oc1"] = oc; out["ctl_oc5"] = R5(oc); out["ctl_oc19"] = oc.rolling(19).sum(); out["_fl5"] = fl5
    # ---- the setups' own 5-min frame (the functions the Live lab strategies call), read at the last 5-min bar that ended by bar b's close
    d5 = resample(m[["open", "high", "low", "close", "volume"]], "5min"); f = heat_frame(d5); x = extra_features(d5, f); i5 = d5.index
    e5 = np.asarray(i5.hour * 60 + i5.minute - 570) + 5; g = pd.DataFrame({"f_bp5m": f.buyPressure.to_numpy(), "f_flow3_5m": x.flow3.to_numpy(), "f_shift5m": (x.flow3 - x.flow9prev).to_numpy(),
        "f_heat": f.heat.to_numpy(), "f_volheat": f.volumeHeat.to_numpy(), "ctl_oc5m19": (np.log(d5.close / d5.open) * 1e4).rolling(19).sum().to_numpy(), "end": e5.astype(float)})
    g.index = pd.MultiIndex.from_arrays([np.asarray(i5.strftime("%Y-%m-%d")), (e5 + 2) // 3 - 1]); assert g.index.is_unique      # first 3-min bar whose close is at or after the 5-min bar's end
    G = g.reindex(key).reset_index(drop=True).groupby(dd).ffill()
    for q in g.columns[:-1]: out[q] = G[q]
    out["f5age"] = (d.b.astype(int) + 1) * 3 - G["end"]; out["m1c"] = fm.reindex(key).to_numpy(); return out

def chunk(a):
    k, days, keep = a; t0 = time.time(); lo = pd.Timestamp(days[0], tz=D.TZ); hi = pd.Timestamp(days[-1], tz=D.TZ) + pd.Timedelta(days=1); m1 = {}
    for s in USE:
        x = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]) if (B1 / f"{s}.parquet").exists() else None
        if x is not None and len(x): m1[s] = x.astype(float)
    p = D.build_panel(list(m1), loader=lambda s: m1.get(s), close_for=close_min); p["date"] = p.date.astype(str)
    b3 = V.panel_bars3(m1, close_min); F = V.micro_features(b3, m1).drop(columns=["filled"]); F["b"] = F.b.astype(int)
    assert len(F) == len(p) and (F.symbol.to_numpy() == p.symbol.to_numpy()).all() and (F.date.to_numpy() == p.date.to_numpy()).all()
    ff = pd.concat([flow_feats(m1[s], g) for s, g in p.groupby("symbol", sort=False)], ignore_index=True)
    X = pd.concat([p.reset_index(drop=True), F.drop(columns=["symbol", "date", "b"]).reset_index(drop=True), ff], axis=1); X = X.loc[:, ~X.columns.duplicated()]; live = X.filled == 0
    assert np.allclose(X._fl5.to_numpy(float), X.flow5.to_numpy(float), atol=1e-6, equal_nan=True)                  # our flow5 = v2's flow5 (input against input)
    X["f_breadth"] = (X.flow5 > 0).astype(float).where(live).groupby([X.date, X.b]).transform("mean")
    ky = pd.MultiIndex.from_arrays([X.date, X.b])
    for a_, b_ in (("flow5", "f_spy"), ("ctl_oc5", "ctl_spy_oc5")): X[b_] = X[X.symbol == "SPY"].set_index(["date", "b"])[a_].reindex(ky).to_numpy() if "SPY" in m1 else np.nan
    X = X[X.date.isin(keep)].reset_index(drop=True); gb = (X.b >= G0) & (X.b <= G1); R = X[gb].reset_index(drop=True)
    ctx = V.context_features(b3, m1, R[["symbol", "date", "b", "ret1", "ret3", "fo", "vol20", "atr_pct"]], SYM); ctx = ctx.drop(columns=["sym_id"])
    di = {d: i for i, d in enumerate(keep)}; ix = (R.date.map(di).to_numpy(), R.b.to_numpy(int) - G0, R.symbol.map(SI).to_numpy()); out = {}
    for f in BASE + FL + CTL:
        g = np.full((len(keep), G1 - G0 + 1, len(SYM)), np.nan, np.float16); g[ix] = np.clip((ctx[f] if f in ctx else R[f]).to_numpy(np.float64), -6e4, 6e4); out[f] = g
    ix = (X.date.map(di).to_numpy(), X.b.to_numpy(int), X.symbol.map(SI).to_numpy())
    for f in RAW:
        g = np.full((len(keep), 130, len(SYM)), np.nan, np.float32); g[ix] = X[f].to_numpy(np.float64); out["raw_" + f] = g
    np.savez(OUT / f"chunk{k:02d}.npz", **out); print(k, keep[0], keep[-1], len(X), round(time.time() - t0), "s", flush=True); return k

if __name__ == "__main__":
    days = sorted(set(pd.read_parquet(B1 / "SPY.parquet").index.strftime("%Y-%m-%d"))); assert days[0] > "2025-02-28"      # the locked block 2024-11-01..2025-02-28 is never read
    if os.environ.get("END"): days = [d for d in days if d <= os.environ["END"]]
    if os.environ.get("ONLY_LAST"): days = days[-(WARM + 3):]
    J = [(k, days[max(0, i - WARM):i + STEP], days[i:i + STEP]) for k, i in enumerate(range(WARM, len(days), STEP))]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=1) as P: list(P.imap_unordered(chunk, J))
    use = days[WARM:]; Z = [np.load(OUT / f"chunk{k:02d}.npz") for k, _, _ in J]
    for f in Z[0].files: np.save(OUT / f"{f}.npy", np.concatenate([z[f] for z in Z]))
    for k, _, _ in J: os.remove(OUT / f"chunk{k:02d}.npz")
    json.dump(dict(dates=use, symbols=SYM, base=BASE, flow=FL, ctl=CTL, in_v2=INV2, micro=V.MICRO_FEATURES, ctx=[c for c in V.CTX_FEATURES if c != "sym_id"], g0=G0, end=os.environ.get("END", "")), open(OUT / "meta.json", "w")); print("DONE", len(use))
