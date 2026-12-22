"""BLR-1222 skeptic checks (PREREG section 5) for the picked configs given on the command line:
  random  same symbol-days as the pick's CHECK (and FIT) trades, same side / geometry / costs, entry bar drawn uniformly
          from the idea's window (I29: only bars after the RANGEX1 trigger is unknowable here, so bars after the pick's
          own entry are excluded for every idea: the draw is from window bars at or before the signal bar... see note),
          200 draws -> percentile of the pick's avg R
  delay   entry one bar (5 min) later on the same symbol-day -> avg R
Note on the random pool: every idea's draw uses all window bars of the same symbol-day (the PREREG rule); for I29 the
pool is the bars after 10:00 that are above the open (its post-trigger condition), drawn the same way.
    python skeptic.py WORK CODE__GEOM [CODE__GEOM ...]   -> results/skeptic.json
Educational only - not financial advice."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as S  # noqa: E402

W = {"I01": (950, 1130), "I02": (950, 1200), "I03": (1000, 1400), "I04": (950, 1200), "I06": (1200, 1330),
     "I07": (950, 1400), "I08": (1030, 1500), "I09": (1000, 1500), "I11": (950, 1200), "I17": (950, 1130),
     "I26": (1430, 1500), "I27": (1100, 1330), "I28": (950, 1130), "I29": (1000, 1500), "I30": (950, 950)}


def r_rows(df, idx, side, geom):
    lab = df[f"r_{side}_{geom}"].to_numpy(float)[idx]
    win = df[f"win_{side}_{geom}"].to_numpy(float)[idx]
    px = df["close"].to_numpy(float)[idx]
    atr = df["atr_d"].to_numpy(float)[idx]
    tod = df["tod"].to_numpy(float)[idx]
    r = S.prod_r(lab, win, px, atr, geom, tod=tod)
    R = 0.25 * atr
    up, dn = S.GEOMK[geom]
    stop = (win != 1) & (lab + 2 * 0.01 / R <= -dn + 1e-6)
    r = r - np.where(stop, np.maximum(0.02, 4e-4 * px) - 0.02, 0.0) / R
    if side == "short":
        r = r - S.BORROW * px / R
    return r


def check(work: Path, name: str, draws: int = 200, seed: int = 20261222):
    code, geom = name.split("__")
    side = "long" if code.endswith("_L") else "short"
    lo, hi = W.get(code[:3], (950, 1500))
    t = pd.read_parquet(work / "trades" / f"{name}.parquet")
    t["split"] = t.date.map(S.split)
    rng = np.random.default_rng(seed)
    out = {"code": code, "geom": geom}
    cols = ["symbol", "date", "tod", "close", "atr_d", "fromOpen", f"r_{side}_{geom}", f"win_{side}_{geom}"]
    for sp in ("FIT", "CHECK"):
        tt = t[t.split == sp]
        if len(tt) < 10:
            continue
        months = sorted(set(tt.date.str[:7]))
        rand_sum = np.zeros(draws)
        n_tot = 0
        delay_r = []
        for m in months:
            df = S.lib.load_month(m, columns=cols)
            df["date"] = df["date"].astype(str)
            tm = tt[tt.date.str[:7] == m]
            keyd = df.symbol.astype(str) + "|" + df.date
            want = set(tm.symbol + "|" + tm.date)
            inw = (df.tod >= lo) & (df.tod <= hi) & keyd.isin(want) & np.isfinite(df[f"r_{side}_{geom}"])
            if code.startswith("I29"):
                inw &= df.fromOpen > 0
            pool = df[inw]
            grp = pool.groupby(keyd[inw]).indices
            idx_lists = [pool.index.to_numpy()[v] for v in grp.values()]
            for il in idx_lists:
                pick = il[rng.integers(0, len(il), draws)]
                rand_sum += r_rows(df, pick, side, geom)
                n_tot += 1
            # one-bar delay
            key3 = df.symbol.astype(str) + "|" + df.date + "|" + df.tod.astype(int).astype(str)
            pos = pd.Series(np.arange(len(df)), index=key3.to_numpy())
            pos = pos[~pos.index.duplicated()]
            nt = tm.tod.astype(int) + 5
            nt = np.where(nt % 100 == 60, nt + 40, nt)
            k2 = tm.symbol + "|" + tm.date + "|" + pd.Series(nt, index=tm.index).astype(str)
            rows = pos.reindex(k2.to_numpy()).dropna().astype(int).to_numpy()
            if len(rows):
                delay_r.append(r_rows(df, rows, side, geom))
        rand_avg = rand_sum / max(1, n_tot)
        pick_avg = float(tt.r.mean())
        dr = np.concatenate(delay_r) if delay_r else np.array([])
        out[sp] = {"n": int(len(tt)), "pick_avg": round(pick_avg, 4), "random_median": round(float(np.median(rand_avg)), 4),
                   "random_p95": round(float(np.percentile(rand_avg, 95)), 4),
                   "pick_pct": round(float((rand_avg < pick_avg).mean()), 3),
                   "delay1_avg": round(float(dr.mean()), 4) if len(dr) else None, "delay1_n": int(len(dr))}
    return out


if __name__ == "__main__":
    work = Path(sys.argv[1])
    res = [check(work, n) for n in sys.argv[2:]]
    p = HERE.parent / "results" / "skeptic.json"
    old = json.loads(p.read_text()) if p.exists() else []
    p.write_text(json.dumps(old + res, indent=1))
    print(json.dumps(res, indent=1))
