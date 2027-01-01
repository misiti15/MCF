"""I14 / T3 2-year screen: the band / z-score readings at a screen signal, from the screen's own 1-min bars with the SAME code as the pack (bblib.bb_feats, PREREG "T3" + critic clarification 7).
A screen signal sits on a frame row hh:mm (5-min grid, 09:50..15:00); the row's close is the close of minute hh:mm - 1, so "the last complete minute before the signal" is that minute and
M = minutes from 09:30 to hh:mm.
  bb_z20, bb_width20, bb_squeeze, kc_z20: 3-min bars STEPPED BACK from M inside the session: bar k covers minutes [p + 3k, p + 3k + 3) with p = M mod 3, the leading part-bar [0, p) dropped.
      Built for the three phases p = 0, 1, 2 through Hunch's own bars3 (1-min bars shifted back by p minutes; only whole bars), ATR = Hunch's Wilder 14-bar ATR on those bars
      (mcf.hunch.data._wilder, as _own_segment), then bblib.bb_feats unchanged; the reading is taken at the bar that ends at M. p = 0 is exactly the pack's own grid.
      Bar sigma (bb_width20) and ATR (kc_z20) carry over from earlier sessions of the same phase, as in the pack; same minimum bar counts as bblib.
  bb_z12_5m: bblib.z5m on the 09:30 five-minute grid, bar j = M // 5 - 1 (the last 5-min bar complete at M: the form the setups themselves read).
  bb_z20d: bblib's formula with the prior 19 session closes (the session's last Hunch close, phase 0) and the close of the bar that ends at M.
Readings are UNSIGNED here (t3_screen.py multiplies the signed ones by the side). A reading is missing when the name has not traded yet in the session by that bar (bars3 back-fills those bars).
POINT IN TIME: every reading at M uses minutes < M of that session and earlier sessions only. Nothing here reads an outcome.
usage (input side only, no R): t3_screen_bb.py SCREEN_DIR BARS_DIR[,BARS_DIR2] [PACK]   -> SCREEN_DIR/bb/<block>_<i>.parquet (symbol, date, tod, M, c, traded, 6 readings) + the pack check.
Educational only - not financial advice."""
import json, os, sys, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.simplefilter("ignore"); sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
import bblib  # noqa: E402
from mcf.hunch import data as D  # noqa: E402
from mcf.data.bars import close_min  # noqa: E402
READ = ["bb_z20", "bb_z12_5m", "bb_width20", "bb_squeeze", "kc_z20", "bb_z20d"]; PRIM = READ[:2]; SIGNED = ["bb_z20", "bb_z12_5m", "kc_z20", "bb_z20d"]; UNSIGNED = ["bb_width20", "bb_squeeze"]   # PREREG T3
NY = "America/New_York"; GRID = np.arange(20, 331, 5)      # frame rows 09:50 .. 15:00


def phase_bars(m1, p, mi, day, lim):
    """Hunch 3-min bars of phase p (bar k = minutes [p + 3k, p + 3k + 3)), whole bars only, + Hunch's ATR. mi / day = minute from 09:30 and session of every 1-min row, lim = session length in minutes"""
    k = (mi >= p) & (mi < p + 3 * ((lim - p) // 3)); m = m1[k]; m = m.set_axis(m.index - pd.Timedelta(minutes=p))
    b3 = D.bars3(m, close_for=lambda d: 570 + 3 * ((close_min(d) - 570 - p) // 3)); c, h, l = b3.c, b3.h, b3.l; pc = c.shift(1)
    b3["atr"] = D._wilder(pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1), 14); b3["date"] = b3.date.astype(str); return m, b3
def z20d(c, dd, dc):
    """bblib's bb_z20d with the session closes given (prior 19 sessions only + the current price)"""
    S = dc.rolling(19, min_periods=19).sum().shift(1); Q = (dc ** 2).rolling(19, min_periods=19).sum().shift(1); Sm, Qm = dd.map(S).astype(float), dd.map(Q).astype(float)
    mean = (Sm + c) / 20; var = ((Qm + c * c) / 20 - mean ** 2).clip(lower=0); return ((c - mean) / np.sqrt(var).where(var > 1e-12)).clip(-8, 8)
def entry_grid(m1):
    """one symbol's 1-min bars (tz-aware ET index, all sessions of a block) -> one row per (date, frame row M): the 6 readings at M, the bar close and 'traded by that bar'"""
    m1 = m1.sort_index(); m1 = m1[~m1.index.duplicated()].astype(float); m1.index = m1.index.tz_convert(NY); z5 = bblib.z5m(m1, close_min, NY); out = []; dc = None
    idx = m1.index; mi = np.asarray(idx.hour * 60 + idx.minute - 570); dn = idx.normalize(); ud, inv = np.unique(dn.asi8, return_inverse=True); lim_u = np.array([close_min(str(pd.Timestamp(d, unit=dn.unit).date())) - 570 for d in ud]); lim = lim_u[inv]
    for p in (0, 1, 2):
        m, b3 = phase_bars(m1, p, mi, inv, lim); F = bblib.bb_feats(m.iloc[:1], b3, close_min, NY)      # bb_feats unchanged; its 1-min input only feeds bb_z12_5m and m1c, both replaced / unused here, so one row is passed (speed) dd = b3.date.reset_index(drop=True); c = b3.c.astype(float).reset_index(drop=True)
        dd = b3.date.reset_index(drop=True); c = b3.c.astype(float).reset_index(drop=True)
        if p == 0:
            dc = b3.groupby("date").c.last(); a, b = F.bb_z20d.to_numpy(), z20d(c, dd, dc).to_numpy(); assert (np.isnan(a) == np.isnan(b)).all() and np.nanmax(np.abs(a - b), initial=0) < 1e-9
        F["bb_z20d"] = z20d(c, dd, dc).to_numpy(); F["date"], F["k"], F["c"] = dd.to_numpy(), b3.b.to_numpy(int), c.to_numpy(); F["M"] = p + 3 * (F.k + 1)
        F["traded"] = F.k >= pd.Series(np.where(b3.filled.to_numpy() == 0, F.k, 10 ** 6)).groupby(F.date.to_numpy()).transform("min").to_numpy()
        out.append(F[F.M.isin(GRID)][["date", "M", "c", "traded"] + [r for r in READ if r != "bb_z12_5m"]])
    o = pd.concat(out, ignore_index=True).sort_values(["date", "M"]).reset_index(drop=True); o["bb_z12_5m"] = z5.reindex(pd.MultiIndex.from_arrays([o.date, o.M // 5 - 1])).to_numpy()
    for r in READ: o.loc[~o.traded, r] = np.nan
    o["tod"] = ((o.M + 570) // 60 * 100 + (o.M + 570) % 60).astype("int16"); assert not o.date.between("2024-11-01", "2025-02-28").any(); return o[["date", "tod", "M", "c", "traded"] + READ]
def load(dirs, s, a, z):
    lo, hi = pd.Timestamp(a, tz=NY), pd.Timestamp(z, tz=NY) + pd.Timedelta(days=1)
    for d in dirs:
        f = Path(d) / f"{s}.parquet"
        if f.exists(): return pd.read_parquet(f, filters=[("t", ">=", lo), ("t", "<", hi)])[["open", "high", "low", "close", "volume"]]
def pack_check(pack, B):
    """input against input: at M on a 3-min mark (phase 0) the 5 stepped-back readings, and at M on a 15-min mark bb_z12_5m too, must equal the pack's stored cell (float16)"""
    m = json.load(open(Path(pack) / "meta.json")); di = {d: i for i, d in enumerate(m["dates"])}; si = {s: i for i, s in enumerate(m["symbols"])}; g0 = m["g0"]; B = B[B.symbol.isin(si) & B.date.isin(di) & (B.M % 3 == 0)]; b = B.M // 3 - 1
    B = B[b.between(g0, g0 + 120)]; b = (B.M // 3 - 1 - g0).to_numpy(); i = B.date.map(di).to_numpy(); j = B.symbol.map(si).to_numpy(); fl = np.asarray(np.load(Path(pack) / "raw_filled.npy", mmap_mode="r")[i, b + g0, j]) == 0; o = {}
    for r in READ:
        P = np.asarray(np.load(Path(pack) / f"{r}.npy", mmap_mode="r")[i, b, j], float); A = B[r].to_numpy(float); k = fl & np.isfinite(P) & (np.ones(len(B), bool) if r != "bb_z12_5m" else (B.M % 15 == 0).to_numpy())
        d = np.abs(P - A)[k & np.isfinite(A)]; o[r] = dict(pack_cells=int(k.sum()), missing_here=int((k & ~np.isfinite(A)).sum()), differ_over_1pct_and_0p01=int((d > np.maximum(0.01, 0.01 * np.abs(P[k & np.isfinite(A)]))).sum()), max_abs_diff=float(d.max()) if len(d) else np.nan)
    return o


if __name__ == "__main__":
    X = Path(sys.argv[1]); dirs = sys.argv[2].split(","); PK = sys.argv[3] if len(sys.argv) > 3 else None; (X / "bb").mkdir(parents=True, exist_ok=True); syms = SE.symbols(X); t0 = time.time()
    for blk, (a, z, mon, off) in SE.BLOCKS.items():
        for i in range(0, len(syms), 50):
            f = X / "bb" / f"{blk}_{i // 50:02d}.parquet"
            if f.exists(): continue
            O = []
            for s in syms[i:i + 50]:
                m1 = load(dirs, s, a, z)
                if m1 is None or not len(m1): continue
                g = entry_grid(m1); g = g[g.date.str[:7].isin(mon) & (g.date <= SE.LAST)]; g.insert(0, "symbol", s); O.append(g)
            if O: o = pd.concat(O, ignore_index=True); o[READ + ["c"]] = o[READ + ["c"]].astype("float32"); o.to_parquet(f.with_suffix(".tmp"), index=False); f.with_suffix(".tmp").rename(f)
            print(blk, i, len(O), round(time.time() - t0), "s", flush=True)
    B = pd.concat([pd.read_parquet(f) for f in sorted((X / "bb").glob("*.parquet"))], ignore_index=True); print("rows", len(B), "symbols", B.symbol.nunique(), "sessions", B.date.nunique(), "| not traded yet", int((~B.traded).sum()), "| missing:", {r: int(B[r].isna().sum()) for r in READ})
    print(B[READ].describe(percentiles=[.01, .5, .99]).round(3).T.to_string())
    if PK:
        for r, v in pack_check(PK, B).items(): print("pack check", r, v)
