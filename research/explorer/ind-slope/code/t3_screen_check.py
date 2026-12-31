"""I9 / T3 2-year screen: INPUT-ONLY checks of the readings at the signal rows. Never reads the R column (the signal files are opened with the reading columns only).
usage: t3_screen_check.py SCREEN_DIR [BARS1]        (after t3_screen_build_signals.py; DRY=1 for a dry folder)        Scores 0 configurations.
 1. hand re-computation at up to 3,000 sampled signal rows from the frame's raw columns: slope6_atr = np.polyfit slope of the last 6 same-day frame closes / atr_d; emaDiff = the frame
    column; emaDiff_chg3 = emaDiff - emaDiff 3 rows back; sma20_slope_pct = the frame column; fromOpen_atr = (close - close / (1 + fromOpen / 100)) / atr_d; a950_datr = (close - 09:50-row close) / atr_d.
 2. no look-ahead in compute(): frames cut after the 10:30, 12:00 and 14:00 rows give identical readings on every row up to the cut.
 3. (with BARS1) no look-ahead in the frame columns themselves: 3 names rebuilt from 1-min bars cut at 11:00 of the last day; close, atr_d, emaDiff, sma20_slope_pct, fromOpen
    of that day's rows up to 11:00 are identical.
Educational only - not financial advice."""
import glob, sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
X = SE.claim(sys.argv[1]); BF, lib = SE.patch(X)
from mcf.research.arena import indicators as IN  # noqa: E402
K = ["symbol", "date", "tod"]; s = pd.concat([pd.read_parquet(f, columns=K + SE.READ) for f in sorted(glob.glob(str(X / "ck" / "*.sig")))], ignore_index=True).drop_duplicates(K); s = s.sample(min(3000, len(s)), random_state=0)
C = ["symbol", "date", "tod", "close", "atr_d", "emaDiff", "sma20_slope_pct", "fromOpen", "adv20", "gap", "high", "low"]; worst = {x: 0. for x in SE.READ}; nchk = 0; cut_bad = 0; cut_n = 0
for m in sorted(s.date.str[:7].unique()):
    f = lib.load_month(m, columns=C); f["symbol"] = f.symbol.astype(str); f["date"] = f.date.astype(str); f = f[f.symbol.isin(s.symbol.unique())].reset_index(drop=True); G = {k: g for k, g in f.groupby(["symbol", "date"])}
    for r in s[s.date.str[:7] == m].itertuples():
        g = G[(r.symbol, r.date)]; g = g[g.tod <= r.tod]; c = g.close.to_numpy(float); a = float(g.atr_d.iloc[-1]); e = g.emaDiff.to_numpy(float); full = lambda k: len(g) >= k and (g.tod.diff().dropna().tail(k - 1).isin([5, 45])).all()
        h = dict(slope6_atr=np.polyfit(np.arange(6), c[-6:], 1)[0] / a if full(6) else np.nan, emaDiff=e[-1], emaDiff_chg3=e[-1] - e[-4] if full(4) else np.nan, sma20_slope_pct=float(g.sma20_slope_pct.iloc[-1]),
                 fromOpen_atr=(c[-1] - c[-1] / (1 + float(g.fromOpen.iloc[-1]) / 100)) / a, a950_datr=(c[-1] - c[0]) / a if g.tod.iloc[0] == 950 and r.tod > 950 else np.nan); nchk += 1
        for x in SE.READ:
            v = getattr(r, x); assert np.isnan(v) == np.isnan(h[x]), (x, r, h[x]); worst[x] = max(worst[x], 0 if np.isnan(v) else abs(v - h[x]) / max(1e-3, abs(h[x])))
    ref = IN.compute(f, names=SE.IND, context=False)
    for T in (1030, 1200, 1400):
        k = (f.tod <= T).to_numpy(); q = IN.compute(f[k].reset_index(drop=True), names=SE.IND, context=False); cut_bad += int((~np.isclose(q.to_numpy(float), ref[k].to_numpy(float), equal_nan=True, rtol=0, atol=0)).sum()); cut_n += q.size
print(SE.LABEL, "| hand re-computation at", nchk, "signal rows, worst relative gap per reading:", {k: float(f"{v:.1e}") for k, v in worst.items()}); assert max(worst.values()) < 2e-3, worst
print("cut-off test in compute():", cut_n, "cells compared,", cut_bad, "differ"); assert cut_bad == 0
if len(sys.argv) > 2:
    from mcf.data.bars import resample; from mcf.research.setup_lab import build
    B1 = Path(sys.argv[2]); a, z = min(b[0] for b in SE.BLOCKS.values()), max(b[1] for b in SE.BLOCKS.values()); bad = n = 0; W = ["close", "atr_d", "emaDiff", "sma20_slope_pct", "fromOpen"]
    for sym in list(s.symbol.value_counts().index[:3]):
        g = pd.read_parquet(B1 / f"{sym}.parquet"); g = g[(g.index >= pd.Timestamp(SE.BLOCKS[list(SE.BLOCKS)[-1]][0], tz=g.index.tz)) & (g.index < pd.Timestamp(SE.LAST, tz=g.index.tz) + pd.Timedelta(days=1))].astype("float64"); g.index.name = None
        cut = pd.Timestamp(str(g.index[-1].date()) + " 11:00", tz=g.index.tz); A = build({sym: resample(g, "5min")}, log=lambda *_: None); B = build({sym: resample(g[g.index < cut], "5min")}, log=lambda *_: None)
        d = g.index[-1].date(); A = A[(A.date == d) & (A.tod <= 1100)]; B = B[(B.date == d) & (B.tod <= 1100)]; assert len(A) == len(B) > 0; bad += int((~np.isclose(A[W].to_numpy(float), B[W].to_numpy(float), equal_nan=True, rtol=0, atol=0)).sum()); n += A[W].size
    print("cut-off test in the frame build (1-min bars cut at 11:00):", n, "cells compared,", bad, "differ"); assert bad == 0
print("t3_screen_check ok | CONFIGS scored: 0")
