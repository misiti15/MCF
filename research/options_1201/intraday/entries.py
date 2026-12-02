"""Part B entries from the underlying only (no option prices used).  Windows (decision minute g, entry in minute g):
W1 = 09:35-09:45 (g 5..15), W2 = 10:00-10:30 (g 30..60), W3 = 10:30-12:00 (g 60..150; g 60 belongs to W3 only).
Signal sources (first qualifying decision in the window, at most one per name-day-window-source):
  MOM  R10F-style in-play momentum: name in the day's top-K of the 11 by in-play score (rank |gap|/ATR + rank RVOL
       at g), the four momentum inputs agree in sign (strength vs sector z_rs, return since open z_ret, VWAP side,
       opening-range state; SPY uses the last three) and |S| >= theta, S = mean(clip(z_rs,3)/3, clip(z_ret,3)/3,
       clip(vwz,3)/3, orb).  Checked every 5 minutes.
  ORB  opening-range break event: close crosses above the high (long) / below the low (short) of the opening range
       (5-minute range in W1, 15-minute range in W2/W3) at g-1 after being inside it at g-2.
  VWAP reclaim / loss event: close crosses VWAP at g-1 after the prior k closes (k = 10; 4 in W1) on the other side.
  RAND control: one uniform random g in the window per name-day, random side (seed 1202).
  MAP  Part-A map: g = 30 (10:00), both sides, every name-day.
    python entries.py SPLIT [K THETA] -> OIDATA/entries_SPLIT.parquet
Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd
import idlib as L

WIN = {"W1": (5, 15), "W2": (30, 59), "W3": (60, 150)}
K_DEF, TH_DEF = 3, 0.5


def build(F, K=K_DEF, TH=TH_DEF, seed=1202):
    F = F.sort_values(["name", "date", "g"]).reset_index(drop=True)
    # in-play score: ranks among the names at the same (date, g)
    F["ip"] = F.groupby(["date", "g"]).gap_atr.transform(lambda x: x.abs().rank()) + \
        F.groupby(["date", "g"]).rvol.transform(lambda x: x.rank())
    F["iprk"] = F.groupby(["date", "g"]).ip.rank(ascending=False, method="first")
    c = lambda x: np.clip(x, -3, 3) / 3
    orb = np.where(F.g <= 15, F.orb5, F.orb15)
    rs = F.z_rs.fillna(0)
    S = np.where(F.name == "SPY", (c(F.z_ret) + c(F.vwz) + orb) / 3, (c(rs) + c(F.z_ret) + c(F.vwz) + orb) / 4)
    sg = np.sign(orb)
    agree = (sg != 0) & (np.sign(F.z_ret) == sg) & (np.sign(F.vwz) == sg) & ((F.name == "SPY") | (np.sign(rs) == sg))
    F["mom"] = np.where(agree & (np.abs(S) >= TH) & (F.iprk <= K) & (F.g % 5 == 0), sg, 0)
    # events need the previous minute's state
    key = F.name + F.date
    prev = lambda col: F.groupby(key)[col].shift(1)
    o5p, o15p = prev("orb5"), prev("orb15")
    F["orbev"] = np.where(F.g <= 15, np.where(o5p == 0, F.orb5, 0), np.where((o15p == 0) & (F.g > 15), F.orb15, 0))
    side = np.sign(F.vwz)
    F["_s"] = side
    roll = lambda k: F.groupby(key)._s.transform(lambda x: x.shift(1).rolling(k, min_periods=k).sum())
    r10, r4 = roll(10), roll(4)
    F["vwev"] = np.where(F.g <= 15, np.where(side * r4 == -4, side, 0), np.where(side * r10 == -10, side, 0))
    rows = []
    rng = np.random.default_rng(seed)
    for (n, d), g in F.groupby(["name", "date"], sort=True):
        gi = g.set_index("g")
        for w, (a, b) in WIN.items():
            sub = gi.loc[a:b] if w != "W2" else gi.loc[a:b]
            for src, col in (("MOM", "mom"), ("ORB", "orbev"), ("VWAP", "vwev")):
                hit = sub[sub[col] != 0]
                if len(hit):
                    gg = int(hit.index[0]); rows.append((n, d, w, src, gg, int(hit[col].iloc[0])))
            gg = int(rng.integers(a, b + 1)); s = int(rng.choice([-1, 1]))
            rows.append((n, d, w, "RAND", gg, s))
        rows.append((n, d, "MAP", "MAP", 30, 1)); rows.append((n, d, "MAP", "MAP", 30, -1))
    E = pd.DataFrame(rows, columns=["name", "date", "win", "src", "g", "side"])
    E = E.merge(F[["name", "date", "g", "px", "atr", "iprk"]], on=["name", "date", "g"], how="left")
    return E


def main(sp, K=K_DEF, TH=TH_DEF):
    F = pd.read_parquet(L.DATA / f"feat_{sp}.parquet")
    E = build(F, K, TH)
    E.to_parquet(L.DATA / f"entries_{sp}.parquet")
    print(sp, len(E)); print(E.groupby(["src", "win"]).size().unstack())


if __name__ == "__main__":
    main(sys.argv[1], *(float(x) for x in sys.argv[2:]))
