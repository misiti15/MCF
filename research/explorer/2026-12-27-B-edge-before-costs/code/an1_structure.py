"""an1 (POST HOC, description only): is the 60-minute reversal after the 14 events explained by distance already travelled? python an1_structure.py
rev = -event direction x hedged 60-min return, bp: POSITIVE = fading pays (opposite sign to `move` in main.csv). chk = drift-checked (minus same day, bar, ATR-tercile average).
matched = chk of the event minus mean chk of NON-event stock-bars of the same day, hour bucket and distance bin (all eligible stock-bars, not a sample; at least 5 controls). All numbers = average of day averages, days with >= 3 rows. Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd, score as s
D, TMP = s.D, Path(os.environ["AN1_TMP"]); OUT = s.RES
E = np.array([-3, -2, -1.5, -1.25, -1, -.75, -.5, -.25, -.1, .1, .25, .5, .75, 1, 1.25, 1.5, 2, 3]); JE = np.array([-1.5, -1, -.5, -.2, .2, .5, 1, 1.5]); HB = np.array([11, 23, 35]); HN = ["0955-1025", "1030-1125", "1130-1225", "1230-1350"]
C = ["pc", "o950", "vw"]
def lab(b): return f"<{E[0]}" if b == 0 else f">{E[-1]}" if b == len(E) else f"{E[b-1]}..{E[b]}"
def dayavg(t, y, T, mn=3):
    f = np.isfinite(y); n = np.bincount(t[f], minlength=T); m = np.bincount(t[f], y[f], T) / np.maximum(n, 1); return np.where(n >= mn, m, np.nan)
def stat(t, y, T):
    f = np.isfinite(y); d = dayavg(t, y, T); z = d[np.isfinite(d)]
    if len(z) < 20: return dict(n=int(f.sum()), days=len(z))
    sg = np.sign(z.mean()) or 1; q = np.sort(sg * z)[::-1]; return dict(n=int(f.sum()), days=len(z), avg=z.mean(), t=z.mean() / (z.std(ddof=1) / len(z) ** .5), wo_best=sg * q[1:].mean(), best_share=q[0] / q.sum(), row_avg=y[f].mean())
def run(rg, per):
    R = {c: np.load(TMP / f"{rg}_{c}.npy") for c in ("i", "t", "k", "h", "b", "ter", "fl", "near", *C)}; dn = np.load(TMP / f"{rg}_days.npy"); T = len(dn); x = (R["h"] - R["b"]).astype(np.float32); t = R["t"].astype(np.int64); hr = np.searchsorted(HB, R["k"], side="right"); non = (R["fl"] == 0) & np.isfinite(x); strict = non & (R["near"] == 0)
    B = {c: np.where(np.isfinite(R[c]), np.searchsorted(E, R[c]), 99).astype(np.int8) for c in C}; nb = len(E) + 1; B["joint"] = np.where(np.isfinite(R["pc"]) & np.isfinite(R["o950"]) & np.isfinite(R["vw"]), np.searchsorted(JE, R["pc"]) * 9 + np.searchsorted(JE, R["vw"]), 99).astype(np.int8)   # joint = prior close x VWAP, coarse
    # curve: non-event bars by distance
    cur = []
    for c in C:
        for b in range(nb):
            for nm, g in (("non-event", non), ("strict", strict)):
                j = np.flatnonzero(g & (B[c] == b)); sd = -1 if b < 9 else 1; r = stat(t[j], -sd * x[j].astype(float), T); r["raw_hedged"] = np.nanmean(dayavg(t[j], -sd * R["h"][j].astype(float), T)); cur.append(dict(period=per, measure=c, bin=lab(b), ctrl=nm, **r))
    def ctl(g, m):
        w = 100; j = np.flatnonzero(g & (B[m] != 99)); key = (t[j] * 4 + hr[j]) * w + B[m][j]; n = np.bincount(key, minlength=T * 4 * w); mm = np.bincount(key, x[j], len(n)) / np.where(n >= 5, n, np.nan); return mm
    def ctd(m): w = 100; j = np.flatnonzero(non & (B[m] != 99)); key = (t[j] * 4 + hr[j]) * w + B[m][j]; n = np.bincount(key, minlength=T * 4 * w); return np.bincount(key, R[m][j], len(n)) / np.where(n >= 5, n, np.nan)
    M = {("non", m): ctl(non, m) for m in [*C, "joint"]}; M |= {("strict", m): ctl(strict, m) for m in C}; MD = {m: ctd(m) for m in C}
    # events -> rows
    e = pd.read_parquet(D / f"ev_{rg}.parquet", columns=["ev", "dir", "i", "t", "k", "ter", "date"]); o = pd.read_parquet(D / f"OUT_{rg}.parquet", columns=["h15", "h30", "h60", "h120", "b60"]); u = ~e.ev.isin([4, 16]) & (e.ter >= 0) & o[["h15", "h30", "h60", "h120"]].notna().all(axis=1) & (e.date >= dn[R["t"].min()]) & (e.date <= dn[R["t"].max()]); e, o = e[u].reset_index(drop=True), o[u].reset_index(drop=True)
    K = (R["i"].astype(np.int64) * T + t) * 78 + R["k"]; assert (np.diff(K) > 0).all(); ek = (e.i.to_numpy(np.int64) * T + e.t.to_numpy()) * 78 + e.k.to_numpy(); r = np.searchsorted(K, ek); assert (K[r] == ek).all(); del K
    print(per, len(e), "event rows; max |h60| gap", np.abs(R["h"][r] - o.h60).max(), "max |b60| gap", np.nanmax(np.abs(R["b"][r] - o.b60)))
    e["r"] = r; e["rev"] = -e.dir * o.h60.astype(float); e["chk"] = -e.dir * x[r].astype(float); e["h"] = hr[r]
    for m in C: e[f"d_{m}"] = e.dir * R[m][r]; e[f"b_{m}"] = B[m][r]
    for (g, m), v in M.items():
        a = v[(t[r] * 4 + hr[r]) * 100 + B[m][r]]; a[B[m][r] == 99] = np.nan; e[f"c_{g}_{m}"] = -e.dir * a; e[f"m_{g}_{m}"] = e.chk - e[f"c_{g}_{m}"]
    for m in C: e[f"gap_{m}"] = e[f"d_{m}"] - e.dir * MD[m][(t[r] * 4 + hr[r]) * 100 + B[m][r]]
    return e, cur, T, dn
MC = [f"m_{g}_{m}" for g, m in [("non", "pc"), ("non", "o950"), ("non", "vw"), ("non", "joint"), ("strict", "pc"), ("strict", "o950"), ("strict", "vw")]]
def main():
    ev, cv, pl = [], [], []; day = {}; n_cells = 0
    for rg, per in (("old", "MAIN"), ("new", "RECENT")):
        e, cur, T, dn = run(rg, per); cv += cur
        cr = {}
        for col in MC:                                                                                 # luck line over the 28 event x direction cells, per matching rule
            X = np.column_stack([dayavg(g.t.to_numpy(np.int64), g[col].to_numpy(), T) for _, g in e[e.ev > 0].groupby(["ev", "dir"])]); X = X[np.isfinite(X).any(1)]; X = X[:, np.isfinite(X).sum(0) >= 60]; cr[col] = s.tband(X)[0]
        for (a, d), g in e.groupby(["ev", "dir"]):
            tt = g.t.to_numpy(np.int64); row = dict(period=per, ev=a, name=s.NAME[a], dir="up" if d > 0 else "down", **{f"dist_{m}": g[f"d_{m}"].mean() for m in C})
            for col in ["rev", "chk", *MC]:
                z = stat(tt, g[col].to_numpy(), T); row |= {f"{col}_{k}": z.get(k) for k in (("n", "days", "avg", "t", "wo_best", "best_share"))}
                if col in cr: row[f"{col}_crit"] = cr[col]
            for m in [*C, "joint"]: row[f"exp_{m}"] = np.nanmean(dayavg(tt, g[f"c_non_{m}"].to_numpy(), T))
            for m in C: row[f"distgap_{m}"] = g[f"gap_{m}"].mean()
            ev.append(row)
        # pooled: one row per stock-bar and direction; same-event count of the day (known only after the close: description)
        q = e[e.ev > 0].copy(); cnt = q.groupby(["ev", "dir", "t"]).i.transform("size"); q["cnt"] = cnt; day_c = q.drop_duplicates(["ev", "dir", "t"]).copy(); lo = day_c.groupby(["ev", "dir"]).cnt.quantile(1 / 3).rename("lo"); hi = day_c.groupby(["ev", "dir"]).cnt.quantile(2 / 3).rename("hi"); q = q.join(lo, on=["ev", "dir"]).join(hi, on=["ev", "dir"]); q["crowd"] = np.where(q.cnt <= q.lo, "1 few", np.where(q.cnt <= q.hi, "2 mid", "3 many")); q["year"] = q.date.str[:4]; q["hour"] = np.array(HN)[q.h]; q["vol"] = q.ter.map({0: "1 low", 1: "2 mid", 2: "3 high"}); DB = np.array([-1, -.5, 0, .5, 1, 1.5, 2])
        for m in C: q[f"dist_{m}"] = np.where(q[f"d_{m}"].notna(), np.searchsorted(DB, q[f"d_{m}"]), -1)
        q["all"] = "all"; dl = lambda b: "?" if b < 0 else f"<{DB[0]}" if b == 0 else f">{DB[-1]}" if b == len(DB) else f"{DB[b-1]}..{DB[b]}"
        for w in ["all", "dist_pc", "dist_o950", "dist_vw", "hour", "crowd", "year", "vol"]:
            z = q.drop_duplicates(["r", "dir"]) if w != "crowd" else q.drop_duplicates(["r", "dir", "crowd"])
            for (d, b), g in z.groupby(["dir", w]):
                row = dict(period=per, dir="up" if d > 0 else "down", split=w, bin=dl(b) if w.startswith("dist") else b)
                for col in ("rev", "chk", "m_non_pc", "m_non_o950", "m_non_vw"): v = stat(g.t.to_numpy(np.int64), g[col].to_numpy(), T); row |= {f"{col}_{k}": v.get(k) for k in ("n", "days", "avg", "t", "wo_best", "best_share")}
                pl.append(row)
    ev, cv, pl = pd.DataFrame(ev), pd.DataFrame(cv), pd.DataFrame(pl); ev.to_csv(OUT / "an1_events.csv", index=False, float_format="%.3f"); cv.to_csv(OUT / "an1_curve.csv", index=False, float_format="%.3f"); pl.to_csv(OUT / "an1_pooled.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 500)
    a = cv.pivot_table(index=["measure", "bin"], columns=["ctrl", "period"], values=["avg", "t"], sort=False).round(2); print(a.to_string())
    for per, g in ev.groupby("period"): print(per, {c: round(g[f"{c}_crit"].iloc[0], 2) for c in MC}); print(g[["ev", "name", "dir", "chk_n", "chk_days", *[f"dist_{m}" for m in C], "rev_avg", "chk_avg", "chk_t", "exp_pc", "m_non_pc_avg", "m_non_pc_t", "exp_o950", "m_non_o950_avg", "m_non_o950_t", "exp_vw", "m_non_vw_avg", "m_non_vw_t", "m_non_joint_avg", "m_non_joint_t", "m_strict_o950_t", "m_strict_vw_t", "m_non_vw_n"]].round(2).to_string())
    print(pl[["period", "dir", "split", "bin", "rev_n", "rev_days", "rev_avg", "rev_t", "chk_avg", "chk_t", "chk_wo_best", "chk_best_share", "m_non_pc_avg", "m_non_pc_t", "m_non_o950_avg", "m_non_o950_t", "m_non_vw_avg", "m_non_vw_t"]].round(2).to_string())
    e = ev[ev.ev > 0]; w = e.pivot(index=["ev", "dir"], columns="period"); ok = (w["chk_days"] >= 60).all(axis=1) & (w.index.get_level_values(0) != 6)
    print("cells used", ok.sum())
    for m in [*C, "joint"]:
        for per in ("MAIN", "RECENT"): print(m, per, "corr(actual, expected from distance)", np.corrcoef(w["chk_avg"][per][ok], w[f"exp_{m}"][per][ok])[0, 1].round(2), "spread sd actual", w["chk_avg"][per][ok].std().round(2), "left", w[f"m_non_{m}_avg"][per][ok].std().round(2))
        print(m, "leftover MAIN vs RECENT corr", np.corrcoef(w[f"m_non_{m}_avg"]["MAIN"][ok], w[f"m_non_{m}_avg"]["RECENT"][ok])[0, 1].round(2))
    print("actual MAIN vs RECENT corr", np.corrcoef(w["chk_avg"]["MAIN"][ok], w["chk_avg"]["RECENT"][ok])[0, 1].round(2)); print("rows printed as cells: curve", len(cv), "events", len(e) * (2 + len(MC)), "placebo", (len(ev) - len(e)) * (2 + len(MC)), "pooled", len(pl) * 5)
if __name__ == "__main__": main()
