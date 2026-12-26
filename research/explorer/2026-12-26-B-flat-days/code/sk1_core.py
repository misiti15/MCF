"""B14 skeptic 1 (REBUILD). Own code from the raw 5-minute parquet files; nothing imported from panel.py / lib.py / sim.py.
Bars are addressed by CLOCK MINUTES (start time), never by bar numbers. "known at c" = bars whose start + 5 min <= c. Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
D = Path(os.environ["B14_DATA"]); X = D.parent / "sk1"; X.mkdir(exist_ok=True); HERE = Path(__file__).resolve().parents[1]; RES = HERE / "results"
CLOCK = np.arange(570, 960, 5); CS = np.arange(630, 871, 30)                      # 09:30..15:55 bar starts; decisions 10:30..14:30
HALF = ["2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"]; GAPS = ["2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"]
FAC = None
def raw(sym, rg, cut=None):
    f = D / f"5Min_{rg}" / f"{sym.replace('/', '_')}.parquet"
    if not f.exists(): return None
    x = pd.read_parquet(f).drop_duplicates("ts"); t = pd.DatetimeIndex(x.ts).tz_convert("America/New_York"); u, q = np.unique(t.tz_localize(None).normalize().to_numpy().astype("datetime64[D]"), return_inverse=True); x["day"] = u.astype(str).astype(object)[q]; x["m"] = t.hour * 60 + t.minute
    assert not x.day.between("2024-11-01", "2025-02-28").any(), "locked block"
    x = x[(x.day <= "2026-12-23") & x.m.between(570, 955) & ~(x.day.isin(HALF) & (x.m >= 780))]
    if cut is not None: x = x[(x.day < cut[0]) | ((x.day == cut[0]) & (x.m + 5 <= cut[1]))]            # look-ahead test: delete everything not known at (day, c)
    return x
def table(x, col, cal): return x.pivot(index="day", columns="m", values=col).reindex(index=cal, columns=CLOCK).to_numpy(float)
class Px:
    """prices of one symbol on the full SPY calendar"""
    def __init__(s, x, cal):
        s.o, s.h, s.l, s.c, s.v = (table(x, n, cal) for n in ("open", "high", "low", "close", "volume")); s.cf = pd.DataFrame(s.c).ffill(axis=1).to_numpy()
        s.close = s.cf[:, -1]; s.pc = pd.Series(s.close).shift(1).to_numpy(); s.o930 = s.o[:, 0]; s.o950 = s.o[:, CLOCK == 590][:, 0]
    def last(s, c): return s.cf[:, CLOCK + 5 <= c][:, -1]                         # last trade known at c
    def open(s, m): return s.o[:, CLOCK == m][:, 0]
def past(x, w):
    """rows = days, the w rows strictly BEFORE each day; nan rows where there are not w of them"""
    p = np.vstack([np.full((w,) + x.shape[1:], np.nan), x]) if x.ndim > 1 else np.concatenate([np.full(w, np.nan), x]); return np.lib.stride_tricks.sliding_window_view(p, w, axis=0)[:-1]
def mean_past(x, w, mn): q = past(x, w); n = np.isfinite(q).sum(-1); return np.where(n >= mn, np.nansum(q, -1) / np.maximum(n, 1), np.nan)
def spy_state(rg, cut=None):
    x = raw("SPY", rg, cut); cal = sorted(x.day.unique()); P = Px(x, cal); use = np.array([d not in HALF + GAPS for d in cal]); mv, sr = [], []
    for c in CS: w = (CLOCK >= 590) & (CLOCK + 5 <= c); mv.append(np.abs(P.last(c) / P.o950 - 1)); sr.append((np.nanmax(P.h[:, w], 1) - np.nanmin(P.l[:, w], 1)) / P.o950)
    mv, sr = np.array(mv).T[use], np.array(sr).T[use]; T = len(mv); lab = np.full((T, 9), -1)
    for t in range(60, T): a, b = mv[t] <= np.median(mv[t - 60:t], 0), sr[t] <= np.median(sr[t - 60:t], 0); lab[t] = np.where(a & b, 0, np.where(~a & ~b, 2, 1))
    return dict(cal=cal, P=P, use=use, days=np.array(cal)[use], lab=lab, mv=mv, sr=sr)
def symbol(sym, rg, SP, fac, cut=None):
    """all day-level and slot-level quantities of one stock on the usable sessions"""
    x = raw(sym, rg, cut)
    if x is None or not len(x): return None
    P = Px(x, SP["cal"]); M = SP["P"]; u = SP["use"]; hi, lo = np.nanmax(P.h, 1), np.nanmin(P.l, 1); pc = P.pc; tr = np.fmax(hi, pc) - np.fmin(lo, pc); gap = P.o930 / pc - 1; big = np.abs(gap) > .4; tr[big] = np.nan
    dv = np.nansum(P.c * P.v, 1); dv[dv <= 0] = np.nan; pf = fac.reindex(SP["cal"]).shift(1).to_numpy()                  # factor of the PRIOR session
    q = lambda z: z[u]; ok930 = np.isfinite(P.o930) & ~big; r = {}; r["atr"] = mean_past(q(tr), 20, 20); r["adv"] = mean_past(q(dv), 20, 20); r["pc"], r["pf"], r["gap"] = q(pc), q(pf), q(gap)
    b5 = np.diff(np.column_stack([P.o930, P.cf]), axis=1) / np.column_stack([P.o930, P.cf])[:, :-1]; m5 = np.diff(np.column_stack([M.o930, M.cf]), axis=1) / np.column_stack([M.o930, M.cf])[:, :-1]
    b5[~ok930] = np.nan; xy, xx = q((b5 * m5).sum(1)), q(np.where(np.isfinite(b5).all(1), (m5 ** 2).sum(1), np.nan)); r["beta"] = np.clip(mean_past(xy, 60, 50) / mean_past(xx, 60, 50), .2, 2.5)
    ratio = r["atr"] / r["pc"]; r["el"] = (r["pc"] * r["pf"] >= 5) & (r["adv"] >= 50e6) & (ratio >= .015) & (ratio <= .12) & (np.abs(r["gap"]) <= .4) & np.isfinite(q(P.o930)) & np.isfinite(q(P.o950)) & np.isfinite(r["beta"])
    good = ok930 & np.isfinite(P.o950); T = u.sum(); Z = {k: np.full((T, 9), np.nan) for k in ("zA", "zP", "rp", "rvol", "rng", "pos", "entry", "r60", "r55", "m60", "m55", "live")}
    for j, c in enumerate(CS):
        w = (CLOCK >= 590) & (CLOCK + 5 <= c); f = CLOCK + 5 <= c
        for k, a, m in (("zA", P.last(c) / P.o950 - 1, M.last(c) / M.o950 - 1), ("zP", P.last(c) / (P.last(c - 60) if c - 60 > 570 else P.o930) - 1, M.last(c) / (M.last(c - 60) if c - 60 > 570 else M.o930) - 1)):
            a = q(np.where(good, a, np.nan)); m = q(m); rs = past(a, 60) - r["beta"][:, None] * past(m, 60); n = np.isfinite(rs).sum(1); rms = np.sqrt(np.where(n >= 50, np.nansum(rs ** 2, 1) / np.maximum(n, 1), np.nan)); Z[k][:, j] = (a - r["beta"] * m) / rms
            if k == "zP": Z["rp"][:, j] = a
        with np.errstate(all="ignore"): H, L = np.nanmax(np.where(w, P.h, np.nan), 1), np.nanmin(np.where(w, P.l, np.nan), 1); Z["rng"][:, j] = q(H - L) / r["atr"]; Z["pos"][:, j] = q((P.last(c) - L) / (H - L))
        v = q(np.where(good, np.nansum(P.v[:, f], 1), np.nan)); Z["rvol"][:, j] = v / mean_past(v, 20, 18); Z["live"][:, j] = q(np.isfinite(P.c[:, f][:, -3:]).any(1))
        e, me = P.open(c + 5), M.open(c + 5); Z["entry"][:, j] = q(e); Z["r60"][:, j] = q(P.open(c + 65) / e - 1); Z["m60"][:, j] = q(M.open(c + 65) / me - 1)
        x55 = P.open(955); x55 = np.where(np.isfinite(x55), x55, P.cf[:, -2]); Z["r55"][:, j] = q(x55 / e - 1); Z["m55"][:, j] = q(M.open(955) / me - 1)
    r |= Z; pts = np.column_stack([P.o930] + [P.last(m) for m in range(600, 961, 30)]); r30 = pts[:, 1:] / pts[:, :-1] - 1; r30[~ok930] = np.nan; r["r30"] = q(r30); r["P"] = P; return r
def firsts(m): return m & (np.cumsum(m, -1) == 1)
def classes(): k = pd.read_csv(HERE.parent / "2026-12-26-B-tradable-shorts/results/classes.csv", keep_default_na=False); k = k[k.kind.astype(str) == "STOCK"]; return [s for s in k.symbol if s != "SPY"], dict(zip(k.symbol, k.etb.astype(str) == "True"))
def factors(): f = pd.read_parquet(D / "factor.parquet"); return {s: g.set_index("date").f for s, g in f.groupby("symbol")}
