"""B1 Part 5 - fill STRESS CHECK (not a new engine): finalist shorts re-run on 1-minute bars. Educational only - not financial advice.
Agreement definitions fixed before the run: same sign of R as the panel; and |R - panel R| <= 0.25.
Variants (same 1R = 0.25 x daily ATR at the signal, stop/target re-anchored on the actual entry):
  v5 = VALIDATION: entry at signal close, 5-min bars rebuilt from 1-min, stop at its level, flat 15:55 always (the panel's rules)
  d0 = entry at signal close, 1-min path   d1 = next minute's open (minute starting at the bar close)   d2 = one minute later
d0/d1/d2: stop first inside a bar, stop gaps fill at the open, target at its price, flat 15:55 (12:55 on half days).
Costs = panel cost formula + common.py LR8 top-up (3 bp when the trade ends at <= -1R BEFORE the top-up, as in the panel)."""
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from common import stats
C = Path("/home/user/MCF/data/cache_hist/1Min"); PANEL = Path(os.environ["B1_PANEL"])
TMP = HERE.parents[4] / "tmp"; assert (TMP / "finalist_trades.csv").exists(), TMP
HALF = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}
GEOM = {"t05s1": .5, "t1s1": 1.0, "holdtr": 0.0}
V = ["v5", "d0", "d1", "d2"]
mult = lambda t: 2.1 if t < 950 else 1.4 if t < 1030 else 1.0

def path(e, risk, o, h, l, c, up, trail, gap):
    """Short from e over bars; returns exit price, kind (0 time, 1 target, 2 initial stop, 3 trailing stop)."""
    stop = np.full(len(h), e + risk)
    if trail:                                                     # 1R behind the best price once +1R, from the next bar
        mfe = np.r_[0., np.maximum.accumulate((e - l) / risk)[:-1]]
        stop = np.where(mfe >= 1, np.minimum(stop, e - (mfe - 1) * risk), stop)
    a = h >= stop; i = a.argmax() if a.any() else 10**6
    j = 10**6
    if up:
        b = l <= e - up * risk; j = b.argmax() if b.any() else 10**6
    if i <= j and i < 10**6:
        return (max(stop[i], o[i]) if gap else stop[i]), (3 if stop[i] < e + risk - 1e-9 else 2)
    return (e - up * risk, 1) if j < 10**6 else (c[-1], 0)

def score(e, x, kind, risk, tod, tier):
    ec = (.01 + e * 1e-4) * mult(tod); xc = 0. if kind == 1 else .01 + x * 1e-4 + (.02 if kind >= 2 else 0.)
    r = (e - x) / risk - tier * (ec + xc) / risk
    return r - (1.4e-4 + 3e-4 * (r <= -1)) * e / risk

def run():
    t = pd.read_csv(TMP / "finalist_trades.csv", keep_default_na=False)
    s = pd.read_csv(TMP / "s1_all_exits_trades.csv", keep_default_na=False)
    add = [s.assign(setup="S1_CLIMAX", exit=g, r=s[g])[["setup", "exit", "symbol", "date", "tod", "r", "row", "daytype"]] for g in ("t05s1", "t1s1")]
    t = pd.concat([t] + add, ignore_index=True)
    t["r"] = pd.to_numeric(t.r)
    assert not t.date.between("2024-11-01", "2025-02-28").any()
    rows = t.row.to_numpy(np.int64)
    t["atrp"] = np.load(PANEL / "a_atr_d_pct.npy", mmap_mode="r")[rows].astype(float)
    t["gap_"] = np.load(PANEL / "a_gap.npy", mmap_mode="r")[rows].astype(float)
    out = {k: np.full(len(t), np.nan) for k in V}; kinds = {k: np.full(len(t), -1) for k in V}
    late = {k: np.zeros(len(t)) for k in V}; slip = np.full(len(t), np.nan); why = np.array([""] * len(t), object)
    lo, hi = pd.Timestamp("2024-11-01", tz="America/New_York"), pd.Timestamp("2025-03-01", tz="America/New_York")
    for sym, g in t.groupby("symbol", sort=False):
        b = pd.read_parquet(C / f"{sym}.parquet", columns=["open", "high", "low", "close"], filters=[[("__index_level_0__", "<", lo)], [("__index_level_0__", ">=", hi)]])
        ix = b.index.tz_convert("America/New_York").tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64)
        O = b.to_numpy(float); dd, mm = ix // 1440, ix % 1440
        for i, date, tod, ex, atrp, gp in zip(g.index, g.date, g.tod, g.exit, g.atrp, g.gap_):
            d = np.datetime64(date, "D").astype(np.int64); a, z = np.searchsorted(dd, [d, d + 1])
            m, B = mm[a:z], O[a:z]; T = tod // 100 * 60 + tod % 100
            k = np.searchsorted(m, T)
            if k == 0: why[i] = "no bars before signal"; continue
            sc = B[k - 1, 3]; risk = .25 * atrp / 100 * sc; tier = 3. if abs(gp) >= 20 or sc < 5 else 1.
            up, tr = GEOM[ex], ex == "holdtr"
            e5 = np.searchsorted(m, 955)                          # panel rule: always flat 15:55
            if e5 > k:
                bk = m[k:e5] // 5; st = np.flatnonzero(np.r_[True, bk[1:] != bk[:-1]]); en = np.r_[st[1:] - 1, e5 - k - 1]; Q = B[k:e5]
                x, kd = path(sc, risk, Q[st, 0], np.maximum.reduceat(Q[:, 1], st), np.minimum.reduceat(Q[:, 2], st), Q[en, 3], up, tr, False)
                out["v5"][i], kinds["v5"][i] = score(sc, x, kd, risk, tod, tier), kd
            flat = 775 if date in HALF else 955; f = np.searchsorted(m, flat)
            if T >= flat: why[i] = "signal at/after half-day flat time"; continue
            for v, lag in (("d0", 0), ("d1", 0), ("d2", 1)):
                q = np.searchsorted(m, T + lag)
                if q >= f: why[i] = "no bar left to enter"; continue
                e = sc if v == "d0" else B[q, 0]
                if v == "d1": slip[i] = (sc - e) / risk
                late[v][i] = m[q] - T - lag
                Q = B[q:f]; x, kd = path(e, risk, Q[:, 0], Q[:, 1], Q[:, 2], Q[:, 3], up, tr, True)
                out[v][i], kinds[v][i] = score(e, x, kd, risk, tod, tier), kd
    for v in V: t["r_" + v], t["k_" + v] = out[v], kinds[v]
    t["late_d1"], t["late_d2"], t["slip_d1"], t["why"] = late["d1"], late["d2"], slip, why
    return t

if __name__ == "__main__":
    pk = TMP / "p5_trades.pkl"
    if "--report" not in sys.argv: run().to_pickle(pk)
    t = pd.read_pickle(pk); L = []; A = []
    t["name"] = t.setup + "_" + t.exit
    print(t.why.value_counts(), "\nlate>0 min d1/d2", (t.late_d1 > 0).mean(), (t.late_d2 > 0).mean(), ">5", (t.late_d1 > 5).sum())
    for nm, g0 in t.groupby("name", sort=False):
        ok = g0[["r_d0", "r_d1", "r_d2"]].notna().all(axis=1); g = g0[ok]
        for basis, col in [("panel_all", None), ("panel", "r")] + [(v, "r_" + v) for v in V]:
            q = g0 if col is None else g; c = col or "r"; q = q[q[c].notna()]
            for cut, w in (("all", q.date > ""), ("FIT", q.date < "2026"), ("VALID", q.date >= "2026"), ("up", q.daytype == "up"), ("flat", q.daytype == "flat"), ("down", q.daytype == "down"),
                           ("up_ex0407", (q.daytype == "up") & (q.date != "2025-04-07")), ("all_ex0407", q.date != "2025-04-07"),
                           ("ex_both_spikes", ~q.date.isin(["2025-04-07", "2026-04-02"])), ("up_FIT", (q.daytype == "up") & (q.date < "2026")), ("up_VALID", (q.daytype == "up") & (q.date >= "2026"))):
                L.append({"setup": nm, "basis": basis, "cut": cut, **stats(q.loc[w, c], q.loc[w, "date"].to_numpy(str))})
        for v in V:
            d = g["r_" + v] - g.r; k = g["k_" + v]; dd = stats(d, g.date.to_numpy(str))
            big = d.groupby(g.date).sum()
            A.append({"setup": nm, "variant": v, "n": len(g), "dropped": int((~ok).sum()), "same_sign": ((g["r_" + v] > 0) == (g.r > 0)).mean(), "within_0.25R": (d.abs() <= .25).mean(), "within_0.02R": (d.abs() <= .02).mean(),
                      "median_abs_diff": d.abs().median(), "corr": g.r.corr(g["r_" + v]), "mean_diff": d.mean(), "diff_t": dd["t"], "mean_diff_up": d[g.daytype == "up"].mean(),
                      "time": (k == 0).mean(), "target": (k == 1).mean(), "stop": (k == 2).mean(), "trail": (k == 3).mean(), "worst_r": g["r_" + v].min(), "slip_d1_mean": g.slip_d1.mean(), "worst_diff_day": big.idxmin(), "worst_diff_day_sumR": big.min()})
    L, A = pd.DataFrame(L), pd.DataFrame(A)
    L.round(4).to_csv(HERE.parent / "results/p5_fill_stress.csv", index=False); A.round(4).to_csv(HERE.parent / "results/p5_agreement.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 500)
    print(A.round(3).to_string()); print(L.drop(columns="days").round(3).to_string())
